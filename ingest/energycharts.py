"""Day-ahead electricity prices from the Energy-Charts API (Fraunhofer ISE).

We use only bidding zones that Energy-Charts publishes under CC BY 4.0, with
Bundesnetzagentur | SMARD.de as the original source. Other zones on Energy-Charts
(including NO1, NO3, NO4 and NO5) are for private use only and must not be published.
API docs and licence notes: https://api.energy-charts.info/

Zones: NO2 and the zones it has direct cables to and that are openly licensed
(Germany via NordLink, the Netherlands via NorNed, DK1 via Skagerrak), plus SE4.
Great Britain (North Sea Link) is not available under an open licence here.

Germany was one bidding zone with Austria (DE-AT-LU) until 30 September 2018 and
DE-LU from 1 October 2018. The processed series ``DE`` joins the two.

Resolution: hourly until 30 September 2025, 15 minutes since 1 October 2025 (the
European day-ahead market moved to 15-minute products). Raw data keeps the native
resolution; processed data has hourly means (mean of four quarters where needed) and
daily statistics by Norwegian calendar day.

Storage:
- ``data/raw/energycharts/YYYY-MM.parquet``: one row per zone and price period, as returned
- ``data/processed/prices/hourly/YYYY-MM.parquet``: zone, hour (UTC), mean price
- ``data/processed/prices/daily/<year>.parquet``: zone, date (Europe/Oslo), mean/min/max

Monthly files keep daily updates small in git: a run rewrites only the current month.

Run ``uv run python -m ingest.energycharts`` (add ``--backfill`` to fetch from 2015).
"""

from __future__ import annotations

import argparse
import datetime as dt
import time
from dataclasses import dataclass
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw_by_month, latest, read_years

URL = "https://api.energy-charts.info/price"
OPEN_LICENCE = "CC BY 4.0"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw" / "energycharts"
HOURLY_DIR = DATA_DIR / "processed" / "prices" / "hourly"
DAILY_DIR = DATA_DIR / "processed" / "prices" / "daily"

FIRST_YEAR = 2015
REFETCH_DAYS = 7  # window refetched on each run, to pick up late corrections
REQUEST_PAUSE_S = 5  # the API rate-limits bursts of requests

# 1 October 2018 00:00 in Germany (CEST, UTC+2).
DE_SPLIT = dt.datetime(2018, 9, 30, 22, tzinfo=dt.UTC)

# Harmonised limits in the European day-ahead market (EUR/MWh), used as a sanity check.
PRICE_RANGE = (-500.0, 4000.0)

RAW_KEY = ["bzn", "time_utc"]


@dataclass(frozen=True)
class Source:
    zone: str  # name in processed data
    bzn: str  # Energy-Charts bidding zone code
    valid_from: dt.datetime | None = None  # UTC, inclusive
    valid_to: dt.datetime | None = None  # UTC, exclusive


SOURCES = [
    Source("NO2", "NO2"),
    Source("DE", "DE-AT-LU", valid_to=DE_SPLIT),
    Source("DE", "DE-LU", valid_from=DE_SPLIT),
    Source("NL", "NL"),
    Source("DK1", "DK1"),
    Source("SE4", "SE4"),
]
ZONES = sorted({s.zone for s in SOURCES})
CORE_ZONES = {"NO2", "DE"}  # gaps here stop the update; elsewhere they are warnings

RAW_SCHEMA = {"bzn": pl.String, "time_utc": pl.Datetime("us", "UTC"), "price": pl.Float64}


def _get(params: dict, attempts: int = 5) -> httpx.Response:
    """GET with retries: the free API answers 429 to bursts and sometimes times out."""
    for attempt in range(1, attempts + 1):
        try:
            response = httpx.get(URL, params=params, timeout=120)
        except httpx.TransportError as error:
            if attempt == attempts:
                raise
            print(f"Energy-Charts: {type(error).__name__}, retrying")
        else:
            if response.status_code != 429 and response.status_code < 500:
                return response
            if attempt == attempts:
                response.raise_for_status()
            print(f"Energy-Charts: HTTP {response.status_code}, retrying")
        time.sleep(30 * 2 ** (attempt - 1))
    raise AssertionError("unreachable")


def fetch(bzn: str, start: dt.date, end: dt.date) -> pl.DataFrame:
    """Prices for one bidding zone between two calendar days (inclusive, German local time).

    Returns an empty frame if the API has no data for the period (HTTP 404).
    Raises if the zone is not published under an open licence.
    """
    response = _get({"bzn": bzn, "start": start.isoformat(), "end": end.isoformat()})
    if response.status_code == 404:
        print(f"Energy-Charts: no data for {bzn} {start} to {end}")
        return pl.DataFrame(schema=RAW_SCHEMA)
    response.raise_for_status()
    body = response.json()
    licence = body.get("license_info") or ""
    if not licence.startswith(OPEN_LICENCE):
        raise ValueError(f"{bzn} is not openly licensed on Energy-Charts: {licence!r}")
    df = pl.DataFrame(
        {
            "bzn": bzn,
            "time_utc": pl.Series(body["unix_seconds"], dtype=pl.Int64),
            "price": pl.Series(body["price"], dtype=pl.Float64),
        }
    ).with_columns(pl.from_epoch("time_utc", time_unit="s").dt.replace_time_zone("UTC"))
    # Missing periods come back as nulls; leave them out so validate() sees them as gaps.
    return df.drop_nulls("price").cast(RAW_SCHEMA)


def fetch_range(bzn: str, start: dt.date, end: dt.date) -> pl.DataFrame:
    """``fetch`` in yearly chunks with a pause between requests."""
    frames = []
    chunk_start = start
    while chunk_start <= end:
        chunk_end = min(dt.date(chunk_start.year, 12, 31), end)
        frames.append(fetch(bzn, chunk_start, chunk_end))
        chunk_start = chunk_end + dt.timedelta(days=1)
        time.sleep(REQUEST_PAUSE_S)
    return pl.concat(frames)


def to_native(raw: pl.DataFrame) -> pl.DataFrame:
    """One row per zone and price period (UTC), at the resolution the market used.

    Hourly before October 2025, quarter-hourly after. Keeps the latest fetch of each value
    and joins DE-AT-LU and DE-LU into one German series ``DE`` at the zone split.
    """
    current = latest(raw, RAW_KEY)
    parts = []
    for source in SOURCES:
        part = current.filter(pl.col("bzn") == source.bzn)
        if source.valid_from is not None:
            part = part.filter(pl.col("time_utc") >= source.valid_from)
        if source.valid_to is not None:
            part = part.filter(pl.col("time_utc") < source.valid_to)
        parts.append(part.with_columns(zone=pl.lit(source.zone)))
    return pl.concat(parts).select("zone", "time_utc", "price").sort("zone", "time_utc")


def to_hourly(raw: pl.DataFrame) -> pl.DataFrame:
    """One row per zone and hour (UTC): the mean over the hour's price periods."""
    return (
        to_native(raw)
        .group_by("zone", pl.col("time_utc").dt.truncate("1h"))
        .agg(price=pl.col("price").mean(), n_values=pl.len())
        .sort("zone", "time_utc")
    )


def to_daily(hourly: pl.DataFrame) -> pl.DataFrame:
    """Daily mean, min and max of hourly prices per zone, by Norwegian calendar day."""
    return (
        hourly.with_columns(date=pl.col("time_utc").dt.convert_time_zone("Europe/Oslo").dt.date())
        .group_by("zone", "date")
        .agg(
            price_mean=pl.col("price").mean(),
            price_min=pl.col("price").min(),
            price_max=pl.col("price").max(),
            n_hours=pl.len(),
        )
        .sort("zone", "date")
    )


def validate(hourly: pl.DataFrame) -> list[str]:
    """Raise ValueError if the hourly table looks wrong; return warnings that do not stop us.

    Gaps and incomplete hours are errors in the core zones (NO2 and Germany), which the
    site and the model rely on. In the other zones they are warnings: the source
    sometimes publishes a day late, and one missing day in NL should not stop the update
    of NO2. The charts show such gaps as breaks.
    """
    problems, warnings = [], []
    if missing := set(ZONES) - set(hourly["zone"].unique()):
        problems.append(f"missing zones: {sorted(missing)}")

    if (dups := hourly.select("zone", "time_utc").is_duplicated().sum()) > 0:
        problems.append(f"{dups} duplicate zone-hours")

    lo, hi = PRICE_RANGE
    if (bad := hourly.filter(~pl.col("price").is_between(lo, hi))).height:
        problems.append(f"{bad.height} prices outside [{lo}, {hi}] EUR/MWh")

    # Each hour is either one hourly price or four 15-minute prices.
    odd = hourly.filter(~pl.col("n_values").is_in([1, 4]))
    gaps = hourly.with_columns(step=pl.col("time_utc").diff().over("zone")).filter(
        pl.col("step").is_not_null() & (pl.col("step") != dt.timedelta(hours=1))
    )
    for zone in ZONES:
        target = problems if zone in CORE_ZONES else warnings
        if (n := odd.filter(pl.col("zone") == zone).height) > 0:
            target.append(f"{zone}: {n} hours with an incomplete set of 15-minute prices")
        zone_gaps = gaps.filter(pl.col("zone") == zone)
        if zone_gaps.height:
            first = zone_gaps.row(0, named=True)
            target.append(
                f"{zone}: {zone_gaps.height} gaps in hourly series, e.g. "
                f"{first['step']} before {first['time_utc']}"
            )

    if problems:
        raise ValueError("Energy-Charts prices failed validation:\n- " + "\n- ".join(problems))
    for warning in warnings:
        print(f"Energy-Charts warning: {warning}")
    return warnings


def _write_partitions(df: pl.DataFrame, directory: Path, since: dt.datetime, monthly: bool):
    """Write the partitions of ``df`` at or after ``since`` (older ones cannot have changed)."""
    directory.mkdir(parents=True, exist_ok=True)
    col = "time_utc" if monthly else "date"
    keys = [pl.col(col).dt.year().alias("_y")]
    if monthly:
        keys.append(pl.col(col).dt.month().alias("_m"))
    for key, part in df.group_by(keys):
        year, month = (key[0], key[1]) if monthly else (key[0], 1)
        if (year, month) < (since.year, since.month if monthly else 1):
            continue
        name = f"{year:04d}-{month:02d}.parquet" if monthly else f"{year:04d}.parquet"
        part.sort(df.columns[:2]).write_parquet(directory / name)


def update(backfill: bool = False) -> pl.DataFrame:
    """Fetch new and recent days, append to raw, rebuild and validate processed data."""
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    end = dt.date.today() + dt.timedelta(days=1)  # tomorrow's prices are out after ~13:00 CET
    have_raw = any(RAW_DIR.glob("*.parquet"))
    last_by_bzn = {}
    if have_raw and not backfill:
        raw_old = read_years(RAW_DIR)
        last_by_bzn = dict(raw_old.group_by("bzn").agg(pl.col("time_utc").max()).iter_rows())

    earliest_start = end
    for source in SOURCES:
        first = dt.date(FIRST_YEAR, 1, 1)
        if source.valid_from is not None:
            first = max(first, source.valid_from.date())
        stop = end if source.valid_to is None else min(end, source.valid_to.date())
        last = last_by_bzn.get(source.bzn)
        if last is not None:
            start = max(first, last.date() - dt.timedelta(days=REFETCH_DAYS))
            if source.valid_to is not None and last >= source.valid_to - dt.timedelta(hours=1):
                continue  # a closed historical zone that is already complete
        else:
            start = first
        new = fetch_range(source.bzn, start, stop)
        n = append_raw_by_month(new, RAW_DIR, RAW_KEY, fetched_at)
        print(f"Energy-Charts: {source.bzn} {start} to {stop}: {new.height} rows, {n} new")
        earliest_start = min(earliest_start, start)

    hourly = to_hourly(read_years(RAW_DIR))
    validate(hourly)
    since = dt.datetime.combine(earliest_start, dt.time(), tzinfo=dt.UTC) - dt.timedelta(days=1)
    if not any(HOURLY_DIR.glob("*.parquet")) or not any(DAILY_DIR.glob("*.parquet")):
        since = dt.datetime(FIRST_YEAR, 1, 1, tzinfo=dt.UTC)  # first run: write everything
    _write_partitions(hourly, HOURLY_DIR, since, monthly=True)
    _write_partitions(to_daily(hourly), DAILY_DIR, since, monthly=False)
    print(f"Energy-Charts: processed {hourly.height} zone-hours")
    return hourly


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch day-ahead prices from Energy-Charts.")
    parser.add_argument("--backfill", action="store_true", help="refetch everything from 2015")
    update(backfill=parser.parse_args().backfill)
