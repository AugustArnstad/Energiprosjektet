"""Statistics Norway (SSB): what households pay for electricity, per county and year.

Open API, no key, licence CC BY 4.0, credit "Statistisk sentralbyrå (SSB)".
- Table 11011: power price, grid rent, taxes, support and total (øre/kWh), from 2008.
- Table 14701: consumer price index, used to express prices in today's money.

Counties were merged in 2018 and 2020, and some were split again in 2024. The processed table
follows today's 15 counties back in time through ``COUNTIES``. Where a county was made of two
old ones, the old value is their plain average.

Storage:
- ``data/raw/ssb/county_prices.parquet``, ``data/raw/ssb/cpi.parquet``: append-only logs
- ``data/processed/county_prices.parquet``: year, county, power, grid, taxes, support, total,
  and ``cpi`` (the last year = 1)

    uv run python -m ingest.ssb_prices
"""

from __future__ import annotations

import datetime as dt
import itertools

import httpx
import polars as pl

from ingest.ssb import DATA_DIR
from ingest.storage import append_raw, latest

API = "https://data.ssb.no/api/v0/no/table"
RAW_PATH = DATA_DIR / "raw" / "ssb" / "county_prices.parquet"
CPI_RAW_PATH = DATA_DIR / "raw" / "ssb" / "cpi.parquet"
PROCESSED_PATH = DATA_DIR / "processed" / "county_prices.parquet"
KEY = ["year", "region", "series"]

SERIES = {
    "Kraftpris": "power",
    "Nettleige": "grid",
    "Avgifter": "taxes",
    "StroemStoette": "support",
    "SamlaKraftNettlAvg": "total",
}
# County today -> SSB region codes until 2019, in 2020-2023, and from 2024.
COUNTIES = {
    "Norge": (["0N"], "0N", "0N"),
    "Østfold": (["01"], "30", "31"),
    "Akershus": (["02"], "30", "32"),
    "Buskerud": (["06"], "30", "33"),
    "Oslo": (["03"], "03", "03"),
    "Innlandet": (["04", "05"], "34", "34"),
    "Vestfold": (["07"], "38", "39"),
    "Telemark": (["08"], "38", "40"),
    "Agder": (["09", "10"], "42", "42"),
    "Rogaland": (["11"], "11", "11"),
    "Vestland": (["12", "14"], "46", "46"),
    "Møre og Romsdal": (["15"], "15", "15"),
    "Trøndelag": (["16", "17", "50"], "50", "50"),  # merged already in 2018
    "Nordland": (["18"], "18", "18"),
    "Troms": (["19"], "54", "55"),
    "Finnmark": (["20"], "54", "56"),
}


def rows(payload: dict) -> pl.DataFrame:
    """One row per cell of a json-stat2 response, with the codes of each dimension."""
    dims = payload["id"]
    codes = [
        sorted(payload["dimension"][d]["category"]["index"].items(), key=lambda item: item[1])
        for d in dims
    ]
    cells = itertools.product(*[[code for code, _ in c] for c in codes])
    data = [(*cell, value) for cell, value in zip(cells, payload["value"], strict=True)]
    schema = {d: pl.String for d in dims} | {"value": pl.Float64}
    return pl.DataFrame(data, schema=schema, orient="row").drop_nulls("value")


def _query(table: str, dimension: str, selection: dict) -> pl.DataFrame:
    query = {
        "query": [{"code": dimension, "selection": selection}],
        "response": {"format": "json-stat2"},
    }
    response = httpx.post(f"{API}/{table}", json=query, timeout=60)
    response.raise_for_status()
    return rows(response.json())


def fetch() -> pl.DataFrame:
    df = _query("11011", "Region", {"filter": "all", "values": ["*"]})
    return df.select(
        year=pl.col("Tid").cast(pl.Int64), region="Region", series="ContentsCode", ore="value"
    )


def fetch_cpi() -> pl.DataFrame:
    df = _query("14701", "VareTjenesteGrp", {"filter": "item", "values": ["00"]})
    df = df.filter(ContentsCode="KpiAar")
    return df.select(year=pl.col("Tid").cast(pl.Int64), index="value")


def process(raw: pl.DataFrame, cpi_raw: pl.DataFrame) -> pl.DataFrame:
    current = latest(raw, KEY).filter(pl.col("series").is_in(list(SERIES)))
    links = []
    for county, (before, middle, now) in COUNTIES.items():
        links += [(county, code, 0, 2019) for code in before]
        links += [(county, middle, 2020, 2023), (county, now, 2024, 9999)]
    links = pl.DataFrame(links, schema=["county", "region", "first", "last"], orient="row")
    wide = (
        current.join(links, on="region")
        .filter(pl.col("year").is_between(pl.col("first"), pl.col("last")))
        .group_by("year", "county", "series")
        .agg(pl.col("ore").mean())
        .with_columns(pl.col("series").replace_strict(SERIES))
        .pivot(on="series", index=["year", "county"], values="ore")
    )
    cpi = latest(cpi_raw, ["year"]).select("year", "index")
    base = cpi.filter(year=wide["year"].max())["index"].item()
    return (
        wide.join(cpi, on="year")
        .select("year", "county", *SERIES.values(), cpi=pl.col("index") / base)
        .sort("year", "county")
    )


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if the processed table looks wrong."""
    problems = []
    years = df["year"].max() - df["year"].min() + 1
    if df.height != years * len(COUNTIES) or df.select("year", "county").is_duplicated().any():
        problems.append("missing or duplicate counties or years")
    always = ["power", "grid", "taxes", "total"]
    if df.select(always).null_count().sum_horizontal().item():
        problems.append("missing prices")
    if ((df["power"] + df["grid"] + df["taxes"] - df["total"]).abs() > 0.2).any():
        problems.append("the parts do not add up to the total")
    if not df["power"].is_between(0, 500).all():
        problems.append("power price outside [0, 500] øre/kWh")
    if problems:
        raise ValueError("SSB county prices failed validation:\n- " + "\n- ".join(problems))


def update() -> pl.DataFrame:
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    added = append_raw(fetch(), RAW_PATH, KEY, fetched_at)
    append_raw(fetch_cpi(), CPI_RAW_PATH, ["year"], fetched_at)
    df = process(pl.read_parquet(RAW_PATH), pl.read_parquet(CPI_RAW_PATH))
    validate(df)
    df.write_parquet(PROCESSED_PATH)
    print(f"SSB county prices: {added} new raw rows, {df['year'].min()} to {df['year'].max()}")
    return df


if __name__ == "__main__":
    update()
