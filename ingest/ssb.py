"""Statistics Norway (SSB): yearly production, trade and use of electricity.

Open API, no key: https://data.ssb.no/api/v0/no/table/<table>. Licence CC BY 4.0
(https://www.ssb.no/diverse/lisens), credit "Statistisk sentralbyrå (SSB)". Values are GWh.
SSB adds a new year once a year, in spring.
- Table 08307: production, trade and use, from 1960.
- Table 14489: use by consumer group, from 1993.

Storage:
- ``data/raw/ssb/power_balance.parquet``: append-only log, one row per year and series with
  SSB's own series codes; see ``ingest.storage``.
- ``data/processed/power_balance.parquet``: one row per year, in TWh, with ``surplus_twh``
  (production minus consumption, which equals net export).
- ``data/raw/ssb/consumption.parquet`` and ``data/processed/consumption.parquet``: use by
  consumer group, the processed one in TWh with the groups in ``GROUPS``.

    uv run python -m ingest.ssb
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw, latest

URL = "https://data.ssb.no/api/v0/no/table/08307"
CONSUMPTION_URL = "https://data.ssb.no/api/v0/no/table/14489"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_PATH = DATA_DIR / "raw" / "ssb" / "power_balance.parquet"
PROCESSED_PATH = DATA_DIR / "processed" / "power_balance.parquet"
CONSUMPTION_RAW_PATH = DATA_DIR / "raw" / "ssb" / "consumption.parquet"
CONSUMPTION_PATH = DATA_DIR / "processed" / "consumption.parquet"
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

# SSB has the groups from 2008, but use in oil and gas jumps until 2010.
CONSUMPTION_FIRST_YEAR = 2010

# Our consumer groups -> SSB's codes in table 14489 as (added, subtracted). The groups do not
# overlap and add up to the total ("0").
GROUPS = {
    "homes": (["4"], []),
    "energy_intensive_industry": (["2.2"], []),
    "other_industry": (["2.3"], []),
    "oil_and_gas": (["2.12"], []),
    "it_and_communication": (["3.04"], []),
    "other_services": (["3"], ["3.04"]),
    "other": (["1", "2.11", "2.4"], []),
}


def parse(payload: dict, dimension: str = "ContentsCode") -> pl.DataFrame:
    """Long table (year, series, gwh) from a json-stat2 response.

    ``dimension`` holds the series; any other dimension than time must have a single value.
    """
    size = dict(zip(payload["id"], payload.get("size", []), strict=False))
    ids = [d for d in payload["id"] if size.get(d) != 1 or d in (dimension, "Tid")]
    if ids != [dimension, "Tid"]:
        raise ValueError(f"unexpected dimensions from SSB: {payload['id']}")
    index = {d: payload["dimension"][d]["category"]["index"] for d in ids}
    n_years = len(index["Tid"])
    return pl.DataFrame(
        [
            {"year": int(year), "series": series, "gwh": payload["value"][i * n_years + j]}
            for series, i in index[dimension].items()
            for year, j in index["Tid"].items()
        ],
        schema={"year": pl.Int64, "series": pl.String, "gwh": pl.Float64},
    )


def fetch() -> pl.DataFrame:
    query = {"query": [], "response": {"format": "json-stat2"}}
    response = httpx.post(URL, json=query, timeout=60)
    response.raise_for_status()
    return parse(response.json())


def fetch_consumption() -> pl.DataFrame:
    # Without an explicit selection, SSB leaves out the consumer groups.
    every = {"code": "Forbrukargruppe", "selection": {"filter": "all", "values": ["*"]}}
    query = {"query": [every], "response": {"format": "json-stat2"}}
    response = httpx.post(CONSUMPTION_URL, json=query, timeout=60)
    response.raise_for_status()
    return parse(response.json(), "Forbrukargruppe")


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


def process_consumption(raw: pl.DataFrame) -> pl.DataFrame:
    """Use per year and consumer group in TWh: year, group, twh."""
    current = latest(raw, KEY).filter(pl.col("year") >= CONSUMPTION_FIRST_YEAR)
    codes = {c for plus, minus in GROUPS.values() for c in plus + minus}
    missing = codes - set(current["series"])
    if missing:
        raise ValueError(f"SSB consumer groups missing: {sorted(missing)}")
    parts = []
    for group, (plus, minus) in GROUPS.items():
        signed = (
            pl.when(pl.col("series").is_in(minus)).then(-pl.col("gwh")).otherwise(pl.col("gwh"))
        )
        rows = current.filter(pl.col("series").is_in(plus + minus))
        total = rows.group_by("year").agg(twh=signed.sum() / 1000)
        parts.append(total.select("year", group=pl.lit(group), twh="twh"))
    return pl.concat(parts).sort("year", "group")


def validate_consumption(df: pl.DataFrame, raw: pl.DataFrame) -> None:
    """Raise ValueError if the consumer groups look wrong."""
    problems = []
    years = df["year"].unique().sort()
    if (years.diff().drop_nulls() != 1).any() or df.height != len(years) * len(GROUPS):
        problems.append("missing years or groups")
    total = latest(raw, KEY).filter(series="0").select("year", total=pl.col("gwh") / 1000)
    summed = df.group_by("year").agg(pl.col("twh").sum()).join(total, on="year")
    if summed.height != len(years) or (summed["twh"] - summed["total"]).abs().max() > 0.05:
        problems.append("the groups do not add up to the total")
    if (df["twh"] < 0).any():
        problems.append("negative use")
    if problems:
        raise ValueError("SSB consumption failed validation:\n- " + "\n- ".join(problems))


def update_consumption() -> pl.DataFrame:
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    added = append_raw(fetch_consumption(), CONSUMPTION_RAW_PATH, KEY, fetched_at)
    raw = pl.read_parquet(CONSUMPTION_RAW_PATH)
    processed = process_consumption(raw)
    validate_consumption(processed, raw)
    processed.write_parquet(CONSUMPTION_PATH)
    print(f"SSB consumption: {added} new raw rows, to {processed['year'].max()}")
    return processed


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
    update_consumption()
