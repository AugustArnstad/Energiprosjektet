"""Statistics Norway (SSB) table 08307: yearly production, trade and use of electricity.

Open API, no key: https://data.ssb.no/api/v0/no/table/08307. Licence CC BY 4.0
(https://www.ssb.no/diverse/lisens), credit "Statistisk sentralbyrå (SSB)". Values are GWh.
Yearly from 1960; SSB adds a new year once a year, in spring.

Storage:
- ``data/raw/ssb/power_balance.parquet``: append-only log, one row per year and series with
  SSB's own series codes; see ``ingest.storage``.
- ``data/processed/power_balance.parquet``: one row per year, in TWh, with ``surplus_twh``
  (production minus consumption, which equals net export).

    uv run python -m ingest.ssb
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw, latest

URL = "https://data.ssb.no/api/v0/no/table/08307"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_PATH = DATA_DIR / "raw" / "ssb" / "power_balance.parquet"
PROCESSED_PATH = DATA_DIR / "processed" / "power_balance.parquet"
KEY = ["year", "series"]

SERIES = {
    "ProdTotal": "production_twh",
    "VannKraft": "hydro_twh",
    "VindKraft": "wind_twh",
    "Solkraft": "solar_twh",
    "VarmeKraft": "thermal_twh",
    "Import": "import_twh",
    "Eksport": "export_twh",
    "Bruttoforbruk": "consumption_twh",
}
FIRST_YEAR = 1990


def parse(payload: dict) -> pl.DataFrame:
    """Long table (year, series, gwh) from a json-stat2 response."""
    if payload["id"] != ["ContentsCode", "Tid"]:
        raise ValueError(f"unexpected dimensions from SSB: {payload['id']}")
    index = {d: payload["dimension"][d]["category"]["index"] for d in payload["id"]}
    n_years = len(index["Tid"])
    return pl.DataFrame(
        [
            {"year": int(year), "series": series, "gwh": payload["value"][i * n_years + j]}
            for series, i in index["ContentsCode"].items()
            for year, j in index["Tid"].items()
        ],
        schema={"year": pl.Int64, "series": pl.String, "gwh": pl.Float64},
    )


def fetch() -> pl.DataFrame:
    query = {"query": [], "response": {"format": "json-stat2"}}
    response = httpx.post(URL, json=query, timeout=60)
    response.raise_for_status()
    return parse(response.json())


def process(raw: pl.DataFrame) -> pl.DataFrame:
    """One row per year from 1990, in TWh. Series SSB did not report that year are null."""
    wide = (
        latest(raw, KEY)
        .filter(pl.col("series").is_in(list(SERIES)) & (pl.col("year") >= FIRST_YEAR))
        .with_columns(twh=pl.col("gwh") / 1000)
        .pivot(on="series", index="year", values="twh")
    )
    missing = set(SERIES) - set(wide.columns)
    if missing:
        raise ValueError(f"SSB series missing: {sorted(missing)}")
    return (
        wide.rename(SERIES)
        .select("year", *SERIES.values())
        .with_columns(surplus_twh=pl.col("production_twh") - pl.col("consumption_twh"))
        .sort("year")
    )


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if the processed table looks wrong."""
    problems = []
    if (df["year"].diff().drop_nulls() != 1).any():
        problems.append("missing or duplicate years")
    always = ["production_twh", "hydro_twh", "import_twh", "export_twh", "consumption_twh"]
    if df.select(pl.any_horizontal(pl.col(always).is_null()).any()).item():
        problems.append("missing values in the main series")
    for col, (low, high) in {"production_twh": (90, 260), "consumption_twh": (90, 260)}.items():
        if not df[col].is_between(low, high).all():
            problems.append(f"{col} outside [{low}, {high}]")
    # The table is an accounting identity: production + import = consumption + export.
    net_export = df["export_twh"] - df["import_twh"]
    if (df["surplus_twh"] - net_export).abs().max() > 0.05:
        problems.append("production - consumption differs from export - import")
    parts = df.select(
        pl.sum_horizontal("hydro_twh", "wind_twh", "solar_twh", "thermal_twh")
    ).to_series()
    if (parts - df["production_twh"]).abs().max() > 0.05:
        problems.append("production by source does not add up to the total")
    if problems:
        raise ValueError("SSB power balance failed validation:\n- " + "\n- ".join(problems))


def update() -> pl.DataFrame:
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    added = append_raw(fetch(), RAW_PATH, KEY, fetched_at)
    processed = process(pl.read_parquet(RAW_PATH))
    validate(processed)
    processed.write_parquet(PROCESSED_PATH)
    print(f"SSB: {added} new raw rows, {processed.height} years to {processed['year'].max()}")
    return processed


if __name__ == "__main__":
    update()
