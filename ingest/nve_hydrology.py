"""NVE's weekly hydrology for the power system: snow, soil water, inflow and balance.

NVE publishes the table on the page below, with an export button for visitors:
https://www.nve.no/energi/analyser-og-statistikk/hydrologiske-data-til-kraftsituasjonsrapporten/

The page is a Power BI report. There is no documented API, so this module makes the same
export request as the button does: it reads the access token that the page hands to every
visitor, and asks for the table. If NVE rebuilds the report, the request fails and the
weekly job opens an issue; the rest of the site is not affected.

All energy is in GWh in the source, and in TWh in the processed table. The series start in
1958. Snow and soil water come from NVE's HBV model, not from direct measurement. The newest
week is a forecast until the reservoir statistics for that week are published.

Storage:
- ``data/raw/nve_hydrology/table.parquet``: append-only log of the table as exported, plus
  ``fetched_at``. NVE revises old weeks, and earlier versions stay visible there.
- ``data/processed/nve_hydrology.parquet``: the latest version, one row per area and week.

Run ``uv run python -m ingest.nve_hydrology``.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import json
import re

import httpx
import polars as pl

from ingest.nve import DATA_DIR
from ingest.storage import append_raw, latest

PAGE_URL = "https://www.nve.no/energi/analyser-og-statistikk/hydrologiske-data-til-kraftsituasjonsrapporten/"
EXPORT_URL = "https://wabi-west-europe-g-primary-redirect.analysis.windows.net/export/xlsx"
# Identify the table inside the report, as sent by the page's own export button.
MODEL_ID = 2395168
ARTIFACT_ID = 2911580

RAW_PATH = DATA_DIR / "raw" / "nve_hydrology" / "table.parquet"
PROCESSED_PATH = DATA_DIR / "processed" / "nve_hydrology.parquet"

AREAS = ["NO", "NO1", "NO2", "NO3", "NO4", "NO5"]
KEY = ["Omraade", "Iso-year", "Iso-uke"]
VALUES = {
    "Nedborsenergi": "precipitation_twh",
    "Nyttbart tilsig, HBV": "inflow_model_twh",
    "Nyttbart tilsig, avlest": "inflow_observed_twh",
    "Hydrologisk balanse": "balance_twh",
    "Magasinavvik": "reservoir_deviation_twh",
    "Mark-og grunnvann": "ground_twh",
    "Snow": "snow_twh",
    "Avvik snow, mark og grunnvann": "snow_ground_deviation_twh",
}
COLUMNS = [*KEY, *VALUES]


# --- Fetch ---------------------------------------------------------------------------


def _token(page: str) -> str:
    """The embed token that the page gives to every visitor."""
    match = re.search(r'ng-init="vm\.initializeController\((.*?)\)"', page, re.DOTALL)
    if match is None:
        raise ValueError("NVE hydrology: the page no longer holds the report settings")
    settings, _ = json.JSONDecoder().raw_decode(html.unescape(match.group(1)))
    return settings["EmbedTokenString"]


def _export_request() -> dict:
    """The body of the export request: all columns, all areas, all weeks."""
    select = []
    for name in COLUMNS:
        column = {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": name}}
        value = {"Aggregation": {"Expression": column, "Function": 0}} if name in VALUES else column
        select.append({**value, "Name": name})
    projections = list(range(len(COLUMNS)))
    query = {
        "Query": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": "Tabell", "Type": 0}],
            "Select": select,
        },
        "Binding": {
            "Primary": {"Groupings": [{"Projections": projections}]},
            "DataReduction": {"Primary": {"Top": {"Count": 1_000_000}}},
            "Version": 1,
        },
    }
    export = {
        "Columns": [{"QueryName": name, "Name": name} for name in COLUMNS],
        "Ordering": projections,
        "FiltersDescription": "",
    }
    commands = [{"SemanticQueryDataShapeCommand": query}, {"ExportDataCommand": export}]
    return {
        "exportDataType": 2,
        "executeSemanticQueryRequest": {
            "version": "1.0.0",
            "queries": [{"Query": {"Commands": commands}}],
            "cancelQueries": [],
            "modelId": MODEL_ID,
            "userPreferredLocale": "nb-NO",
        },
        "artifactId": ARTIFACT_ID,
        "rowLimitOption": 0,
    }


def fetch() -> pl.DataFrame:
    """The whole table as exported, in GWh."""
    page = httpx.get(PAGE_URL, timeout=60, follow_redirects=True)
    page.raise_for_status()
    response = httpx.post(
        EXPORT_URL,
        json=_export_request(),
        headers={"Authorization": f"EmbedToken {_token(page.text)}"},
        timeout=180,
    )
    response.raise_for_status()
    return parse(response.content)


def parse(content: bytes) -> pl.DataFrame:
    """Read the exported workbook. Everything but the area is a whole number."""
    table = pl.read_excel(io.BytesIO(content), infer_schema_length=0)
    missing = set(COLUMNS) - set(table.columns)
    if missing:
        raise ValueError(f"NVE hydrology: columns missing from the export: {sorted(missing)}")
    return table.select(
        "Omraade", *[pl.col(c).cast(pl.Float64).cast(pl.Int64) for c in COLUMNS[1:]]
    )


# --- Process and validate ------------------------------------------------------------


def process(raw: pl.DataFrame) -> pl.DataFrame:
    """Latest version of each week, in TWh, with English names and the Sunday of the week."""
    return (
        latest(raw, KEY)
        .rename({"Omraade": "area", "Iso-year": "iso_year", "Iso-uke": "iso_week"})
        .with_columns(
            pl.col("iso_year", "iso_week").cast(pl.Int32),
            *[(pl.col(old) / 1000).alias(new) for old, new in VALUES.items()],
        )
        .with_columns(
            week_end=pl.format(
                "{}-W{}-7", "iso_year", pl.col("iso_week").cast(pl.String).str.zfill(2)
            ).str.to_date("%G-W%V-%u"),
            # NVE uses observed inflow (from production and reservoirs) from 2015.
            inflow_twh=pl.when(pl.col("iso_year") >= 2015)
            .then(pl.col("Nyttbart tilsig, avlest") / 1000)
            .otherwise(pl.col("Nyttbart tilsig, HBV") / 1000),
            # The balance needs the reservoir statistics, so it is missing for the newest week.
            is_forecast=pl.col("Hydrologisk balanse").is_null() & (pl.col("iso_year") >= 2015),
        )
        .select("area", "week_end", "iso_year", "iso_week", "inflow_twh", *VALUES.values(),
                "is_forecast")
        .sort("area", "week_end")
    )  # fmt: skip


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if the processed table looks wrong."""
    problems: list[str] = []
    if set(df["area"].unique()) != set(AREAS):
        problems.append(f"unexpected areas: {sorted(df['area'].unique())}")
    if df.select(pl.struct("area", "week_end").is_duplicated().any()).item():
        problems.append("duplicate (area, week_end) rows")
    steps = df.select(pl.col("week_end").diff().over("area")).to_series().drop_nulls()
    if (steps != dt.timedelta(days=7)).any():
        problems.append("gaps in the weekly series")
    # The largest value since 1958 is about 100 TWh for the whole country.
    if df["snow_twh"].null_count() or not df["snow_twh"].is_between(0, 130).all():
        problems.append("snow_twh missing or outside 0-130 TWh")

    national = df.filter(pl.col("area") == "NO").select("week_end", total="snow_twh")
    areas = df.filter(pl.col("area") != "NO").group_by("week_end").agg(pl.col("snow_twh").sum())
    apart = (
        national.join(areas, on="week_end")
        .select((pl.col("total") - pl.col("snow_twh")).abs().max())
        .item()
    )
    if apart is None or apart > 0.05:
        problems.append(f"snow in the areas does not add up to the country (off by {apart} TWh)")

    residual = df.select(
        (
            pl.col("balance_twh")
            - pl.col("reservoir_deviation_twh")
            - pl.col("snow_ground_deviation_twh")
        )
        .abs()
        .max()
    ).item()
    if residual is None or residual > 0.05:
        problems.append(f"the hydrological balance does not add up (off by {residual} TWh)")
    if df.filter("is_forecast").group_by("area").len()["len"].max() not in (None, 1, 2):
        problems.append("more than two weeks without a hydrological balance")
    if problems:
        raise ValueError("NVE hydrology data failed validation:\n- " + "\n- ".join(problems))


def update() -> pl.DataFrame:
    """Fetch the table, append changes to raw, rebuild and validate the processed table."""
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    n = append_raw(fetch(), RAW_PATH, KEY, fetched_at)
    print(f"NVE hydrology: appended {n} rows to raw")
    processed = process(pl.read_parquet(RAW_PATH))
    validate(processed)
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    processed.write_parquet(PROCESSED_PATH)
    print(
        f"NVE hydrology: wrote {processed.height} rows, newest week {processed['week_end'].max()}"
    )
    return processed


if __name__ == "__main__":
    update()
