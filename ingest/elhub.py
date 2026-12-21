"""Elhub open data: electricity use in data centres, and Norgespris (the fixed-price scheme).

Open files, no key: https://elhub.no/data/apnedata/. Licence CC BY 4.0, credit "Elhub".

Two datasets are fetched by the monthly job (``uv run python -m ingest.elhub``):
- ``consumption_datacenter_per_mba_day``: kWh per day and price area, for metering points
  registered with industry codes 63.100 and 63.110 (SN2025).
- ``norgespris_count_per_mba_consumption_group``: metering points with Norgespris, and all
  metering points, per day and price area, for homes and holiday homes.

One dataset is a closed extract (1 October 2023 to 30 April 2026) and is never updated:
hourly use for homes in NO1, NO2 and NO5, split by yearly use and by when, if at all, the
customer ordered Norgespris. It covers only homes with the same customer and an active
meter in the whole period. The CSV is 62 MB, so the repo keeps two small tables made from it:

    curl -L --compressed -o norgespris.csv <NORGESPRIS_EXTRACT_URL>
    uv run python -m ingest.elhub --norgespris norgespris.csv
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw, latest

BASE = "https://data.elhub.no/download"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw" / "elhub"
PROCESSED_DIR = DATA_DIR / "processed" / "elhub"
AREAS = ["NO1", "NO2", "NO3", "NO4", "NO5"]


def _url(dataset: str) -> str:
    return f"{BASE}/{dataset}/{dataset}-all-en-0000-00-00.csv"


DATACENTRES = "consumption_datacenter_per_mba_day"
COUNTS = "norgespris_count_per_mba_consumption_group"
NORGESPRIS_EXTRACT_URL = _url(
    "consumption_per_norgespris_order_status_eac_group_mba_hour_20231001_20260430"
)

# dataset -> (file name, key, Elhub's column -> ours)
DATASETS = {
    DATACENTRES: (
        "datacentres.parquet",
        ["date", "area"],
        {
            "USAGE_DATE": "date", "PRICE_AREA": "area", "VOLUME_KWH": "kwh",
            "METERINGPOINT_COUNT": "metering_points",
        },
    ),
    COUNTS: (
        "norgespris_counts.parquet",
        ["date", "area", "group"],
        {
            "DATE": "date", "PRICE_AREA": "area", "CONSUMPTION_GROUP": "group",
            "COUNT_NORWAYPRICE": "with_norgespris", "COUNT": "metering_points",
        },
    ),
}  # fmt: skip
GROUPS = {"Household": "home", "Cabins and holiday properties": "holiday_home"}


def parse(text: str, columns: dict[str, str]) -> pl.DataFrame:
    df = pl.read_csv(io.StringIO(text), infer_schema_length=None)
    missing = set(columns) - set(df.columns)
    if missing:
        raise ValueError(f"columns missing from the Elhub file: {sorted(missing)}")
    return df.select(list(columns)).rename(columns).with_columns(pl.col("date").str.to_date())


def fetch(dataset: str) -> pl.DataFrame:
    response = httpx.get(_url(dataset), timeout=120, follow_redirects=True)
    response.raise_for_status()
    return parse(response.text, DATASETS[dataset][2])


def drop_incomplete_days(df: pl.DataFrame) -> pl.DataFrame:
    """Remove the newest days if not all metering points have reported yet."""
    points = df.group_by("date").agg(n=pl.col("metering_points").sum()).sort("date").tail(14)
    complete = points.filter(pl.col("n") >= 0.95 * pl.col("n").median())["date"].max()
    return df.filter(pl.col("date") <= complete)


def process(dataset: str, raw: pl.DataFrame) -> pl.DataFrame:
    key = DATASETS[dataset][1]
    df = drop_incomplete_days(latest(raw, key))
    if dataset == COUNTS:
        df = df.with_columns(pl.col("group").replace_strict(GROUPS))
    return df.drop("fetched_at", strict=False).sort(key)


def validate(dataset: str, df: pl.DataFrame) -> None:
    """Raise ValueError if a processed table looks wrong."""
    problems = []
    key = DATASETS[dataset][1]
    if df.select(key).is_duplicated().any():
        problems.append("duplicate rows")
    if df.null_count().sum_horizontal().item():
        problems.append("missing values")
    if sorted(df["area"].unique()) != AREAS:
        problems.append("unexpected price areas")
    first, last = df["date"].min(), df["date"].max()
    n_series = df.select(key[1:]).n_unique()
    if df.height != ((last - first).days + 1) * n_series:
        problems.append("missing days")
    if dataset == DATACENTRES:
        daily = df.group_by("date").agg(pl.col("kwh").sum())["kwh"] / 1e6
        if not daily.is_between(1, 100).all():
            problems.append("total use per day outside [1, 100] GWh")
    elif (df["with_norgespris"] > df["metering_points"]).any():
        problems.append("more metering points with Norgespris than in total")
    if problems:
        raise ValueError(f"Elhub {dataset} failed validation:\n- " + "\n- ".join(problems))


def update() -> None:
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for dataset, (name, key, _) in DATASETS.items():
        added = append_raw(fetch(dataset), RAW_DIR / name, key, fetched_at)
        df = process(dataset, pl.read_parquet(RAW_DIR / name))
        validate(dataset, df)
        df.write_parquet(PROCESSED_DIR / name)
        print(f"Elhub {name}: {added} new raw rows, to {df['date'].max()}")


# The Norgespris extract -----------------------------------------------------------------

STATUS = {"Not ordered": "none", "Ordered early": "early", "Ordered late": "late"}
SIZES = {"Household Low": "low", "Household Medium": "medium", "Household High": "high"}


def aggregate_norgespris(csv: Path) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Use per metering point (kWh): per day, and per month and hour of the day.

    ``homes`` is the largest number of metering points in the period. Dates and hours are
    Norwegian time, as in the source.
    """
    start = pl.col("START_TIME")
    cell = ["area", "size", "status"]
    hourly = (
        pl.scan_csv(csv)
        .select(
            date=start.str.slice(0, 10).str.to_date(),
            hour=start.str.slice(11, 2).cast(pl.Int8),
            area="PRICE_AREA",
            size=pl.col("ESTIMATED_ANNUAL_CONSUMPTION_GROUP").replace_strict(SIZES),
            status=pl.col("NORGESPRIS_ORDER_STATUS").replace_strict(STATUS),
            kwh=pl.col("CONSUMPTION") / pl.col("METERINGPOINT_COUNT"),
            homes="METERINGPOINT_COUNT",
        )
        .collect()
    )
    homes = pl.col("homes").max()
    daily = hourly.group_by(*cell, "date").agg(pl.col("kwh").sum(), homes).sort(*cell, "date")
    by_hour = (
        hourly.group_by(*cell, "hour", month=pl.col("date").dt.truncate("1mo"))
        .agg(pl.col("kwh").mean(), homes)
        .sort(*cell, "month", "hour")
    )
    return daily, by_hour


def save_norgespris(csv: Path) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, df in zip(("daily", "hourly"), aggregate_norgespris(csv), strict=True):
        df.write_parquet(PROCESSED_DIR / f"norgespris_{name}.parquet")
        print(f"Elhub norgespris_{name}: {df.height} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--norgespris", type=Path, help="path to the downloaded extract")
    args = parser.parse_args()
    if args.norgespris:
        save_norgespris(args.norgespris)
    else:
        update()
