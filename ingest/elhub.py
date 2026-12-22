"""Elhub open data: data centres, Norgespris (the fixed-price scheme) and balance per area.

Open files, no key: https://elhub.no/data/apnedata/. Licence CC BY 4.0, credit "Elhub".

These datasets are fetched by the monthly job (``uv run python -m ingest.elhub``):
- ``consumption_datacenter_per_mba_day``: kWh per day and price area, for metering points
  registered with industry codes 63.100 and 63.110 (SN2025).
- ``norgespris_count_per_mba_consumption_group``: metering points with Norgespris, and all
  metering points, per day and price area, for homes and holiday homes.
- ``production_per_group_mba_hour`` (also per source: ``production_sources.parquet``),
  ``consumption_per_group_mba_hour`` and ``gridloss_per_hour_mba``: hourly and large (up to
  120 MB), so they are summed to GWh per month and price area before they are stored.
  Production minus use minus losses is what the area sends to its neighbours.
  Summed over Norway it matches SSB's net export.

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
from concurrent.futures import ThreadPoolExecutor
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


# Balance per price area --------------------------------------------------------------

# kind -> (dataset, value column, number of values per GWh)
BALANCE = {
    "production": ("production_per_group_mba_hour", "VOLUME_KWH", 1e6),
    "consumption": ("consumption_per_group_mba_hour", "VOLUME_KWH", 1e6),
    "loss": ("gridloss_per_hour_mba", "GRIDLOSS_MWH", 1e3),
}
BALANCE_NAME = "balance.parquet"
BALANCE_KEY = ["month", "area", "kind"]


def sum_months(csv: bytes, kind: str) -> pl.DataFrame:
    """GWh per month and area, with the number of hours that have data."""
    _, column, per_gwh = BALANCE[kind]
    return (
        pl.scan_csv(csv, infer_schema_length=None)
        .group_by(
            month=(pl.col("START_TIME").str.slice(0, 7) + "-01").str.to_date(),
            area="PRICE_AREA",
        )
        .agg(gwh=pl.col(column).sum() / per_gwh, hours=pl.col("START_TIME").n_unique())
        .select("month", "area", pl.lit(kind).alias("kind"), "gwh", "hours")
        .sort("month", "area")
        .collect()
    )


def fetch_balance() -> pl.DataFrame:
    def one(kind: str) -> pl.DataFrame:
        response = httpx.get(_url(BALANCE[kind][0]), timeout=600, follow_redirects=True)
        response.raise_for_status()
        return sum_months(response.content, kind)

    # The server is slow, so fetch the three files at the same time.
    with ThreadPoolExecutor() as pool:
        return pl.concat(pool.map(one, BALANCE))


def process_balance(raw: pl.DataFrame) -> pl.DataFrame:
    """One row per month and area, only months where all three series are complete."""
    days = pl.col("month").dt.month_end().dt.day().cast(pl.Int64)
    # One hour less in March and one more in October, because of daylight saving time.
    complete = (pl.col("hours").cast(pl.Int64) - 24 * days).abs() <= 1
    return (
        latest(raw, BALANCE_KEY)
        .filter(complete)
        .pivot(on="kind", index=["month", "area"], values="gwh")
        .drop_nulls()
        .select("month", "area", *BALANCE)
        .with_columns(surplus=pl.col("production") - pl.col("consumption") - pl.col("loss"))
        .sort("month", "area")
    )


def validate_balance(df: pl.DataFrame) -> None:
    problems = []
    months = df["month"].unique().sort()
    expected = pl.date_range(months.min(), months.max(), "1mo", eager=True)
    if len(months) != len(expected) or df.height != len(months) * len(AREAS):
        problems.append("missing months or areas")
    if (df.select("production", "consumption", "loss").min_horizontal() < 0).any():
        problems.append("negative values")
    share = df["loss"].sum() / df["consumption"].sum()
    if not 0.03 < share < 0.10:
        problems.append(f"grid losses are {share:.0%} of use")
    if problems:
        raise ValueError("Elhub balance failed validation:\n- " + "\n- ".join(problems))


def update_balance() -> None:
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    added = append_raw(fetch_balance(), RAW_DIR / BALANCE_NAME, BALANCE_KEY, fetched_at)
    df = process_balance(pl.read_parquet(RAW_DIR / BALANCE_NAME))
    validate_balance(df)
    df.write_parquet(PROCESSED_DIR / BALANCE_NAME)
    print(f"Elhub {BALANCE_NAME}: {added} new raw rows, to {df['month'].max()}")


# Production per source and price area -------------------------------------------------

SOURCES = {
    "Hydro unspecified": "vann", "Wind unspecified": "vind", "Solar unspecified": "sol",
    "Thermal unspecified": "varme", "Other unspecified": "annet",
}  # fmt: skip
SOURCES_NAME = "production_sources.parquet"
SOURCES_KEY = ["month", "area", "source"]


def sum_sources(csv: bytes) -> pl.DataFrame:
    """GWh per month, area and source, with the number of hours that have data.

    The group "*" (a few MWh since August 2025, source not given) is left out.
    """
    return (
        pl.scan_csv(csv, infer_schema_length=None)
        .filter(pl.col("PRODUCTION_GROUP").is_in(list(SOURCES)))
        .group_by(
            month=(pl.col("START_TIME").str.slice(0, 7) + "-01").str.to_date(),
            area="PRICE_AREA",
            source=pl.col("PRODUCTION_GROUP").replace_strict(SOURCES),
        )
        .agg(gwh=pl.col("VOLUME_KWH").sum() / 1e6, hours=pl.col("START_TIME").n_unique())
        .sort("month", "area", "source")
        .collect()
    )


def process_sources(raw: pl.DataFrame) -> pl.DataFrame:
    """Complete months only (all hours of the month present for hydro)."""
    days = pl.col("month").dt.month_end().dt.day().cast(pl.Int64)
    df = latest(raw, SOURCES_KEY)
    complete = (
        df.filter(pl.col("source") == "vann")
        .filter((pl.col("hours").cast(pl.Int64) - 24 * days).abs() <= 1)
        .select("month", "area")
    )
    return (
        df.join(complete, on=["month", "area"])
        .select("month", "area", "source", "gwh")
        .sort("month", "area", "source")
    )


def validate_sources(df: pl.DataFrame) -> None:
    problems = []
    if set(df["area"].unique()) != set(AREAS):
        problems.append("missing areas")
    if (df["gwh"] < -1).any():
        problems.append("negative production")
    total = df.group_by("month").agg(pl.col("gwh").sum())["gwh"]
    if not total.is_between(5_000, 20_000).all():  # Norway makes 8-15 TWh a month
        problems.append("monthly totals outside 5-20 TWh")
    if problems:
        raise ValueError(
            "Elhub production per source failed validation:\n- " + "\n- ".join(problems)
        )


def update_sources() -> None:
    response = httpx.get(_url(BALANCE["production"][0]), timeout=600, follow_redirects=True)
    response.raise_for_status()
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    added = append_raw(
        sum_sources(response.content), RAW_DIR / SOURCES_NAME, SOURCES_KEY, fetched_at
    )
    df = process_sources(pl.read_parquet(RAW_DIR / SOURCES_NAME))
    validate_sources(df)
    df.write_parquet(PROCESSED_DIR / SOURCES_NAME)
    print(f"Elhub {SOURCES_NAME}: {added} new raw rows, to {df['month'].max()}")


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
        update_balance()
        update_sources()
