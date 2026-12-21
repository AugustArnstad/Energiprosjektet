"""Day-ahead prices for all five Norwegian zones, from hvakosterstrommen.no.

API: https://www.hvakosterstrommen.no/strompris-api. Open, no key. One static file per zone
and day, hourly prices in EUR and NOK without VAT, from 1 December 2021. Terms on that page:
free for anyone, for any use, with a wish to be credited ("Strømpriser levert av
Hva koster strømmen.no"). They get the prices from ENTSO-E and convert to NOK with the last
exchange rate from Norges Bank.

Storage:
- ``data/raw/hvakosterstrommen/YYYY-MM.parquet``: append-only log of hourly prices as given
- ``data/processed/prices_no/YYYY.parquet``: zone, time_utc, eur_mwh, ore_kwh (no VAT)

    uv run python -m ingest.hvakosterstrommen              # days that are missing, and tomorrow
    uv run python -m ingest.hvakosterstrommen --since 2021-12-01
"""

from __future__ import annotations

import argparse
import datetime as dt
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
import polars as pl

from ingest.storage import append_raw_by_month, latest, read_years

URL = "https://www.hvakosterstrommen.no/api/v1/prices/{day:%Y/%m-%d}_{zone}.json"
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw" / "hvakosterstrommen"
PROCESSED_DIR = ROOT / "data" / "processed" / "prices_no"

ZONES = ("NO1", "NO2", "NO3", "NO4", "NO5")
FIRST_DAY = dt.date(2021, 12, 1)
OSLO = ZoneInfo("Europe/Oslo")
KEY = ["zone", "time_utc"]
SCHEMA = {
    "zone": pl.String, "time_utc": pl.Datetime("us", "UTC"), "eur_kwh": pl.Float64,
    "nok_kwh": pl.Float64,
}  # fmt: skip
WORKERS = 4  # a small, free service: do not press it


def parse(zone: str, rows: list[dict]) -> pl.DataFrame:
    data = [
        (
            zone,
            dt.datetime.fromisoformat(r["time_start"]).astimezone(dt.UTC),
            float(r["EUR_per_kWh"]),
            float(r["NOK_per_kWh"]),
        )
        for r in rows
    ]
    return pl.DataFrame(data, schema=SCHEMA, orient="row")


def fetch_day(client: httpx.Client, zone: str, day: dt.date, attempts: int = 4) -> pl.DataFrame:
    """One zone and day. Empty if the prices are not published yet (HTTP 404)."""
    for attempt in range(attempts):
        if attempt:
            time.sleep(5 * 2**attempt)
        try:
            response = client.get(URL.format(day=day, zone=zone))
        except httpx.TransportError:
            continue
        if response.status_code == 404:
            return pl.DataFrame(schema=SCHEMA)
        if response.status_code == 200:
            return parse(zone, response.json())
    raise RuntimeError(f"hvakosterstrommen.no: no answer for {zone} {day}")


def fetch(start: dt.date, end: dt.date) -> pl.DataFrame:
    """All zones from ``start`` to ``end``, both included."""
    days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    with httpx.Client(timeout=30) as client, ThreadPoolExecutor(WORKERS) as pool:
        jobs = [(z, d) for d in days for z in ZONES]
        return pl.concat(pool.map(lambda job: fetch_day(client, *job), jobs))


def process(raw: pl.DataFrame) -> pl.DataFrame:
    """Hourly mean per zone, in EUR/MWh and øre/kWh."""
    return (
        latest(raw, KEY)
        .group_by("zone", pl.col("time_utc").dt.truncate("1h"))
        .agg(eur_mwh=pl.col("eur_kwh").mean() * 1000, ore_kwh=pl.col("nok_kwh").mean() * 100)
        .sort(KEY)
    )


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if the prices look wrong."""
    problems = []
    if missing := set(ZONES) - set(df["zone"].unique()):
        problems.append(f"missing zones: {sorted(missing)}")
    if not df["eur_mwh"].is_between(-500, 5000).all():
        problems.append("prices outside -500 to 5000 EUR/MWh")
    for (zone,), part in df.group_by("zone"):
        hours = (part["time_utc"].max() - part["time_utc"].min()).total_seconds() / 3600 + 1
        if part.height < 0.995 * hours:
            problems.append(f"{zone}: {hours - part.height:.0f} hours are missing")
    if problems:
        raise ValueError("hvakosterstrommen prices failed:\n- " + "\n- ".join(problems))


def update(since: dt.date | None = None) -> None:
    tomorrow = dt.datetime.now(OSLO).date() + dt.timedelta(days=1)
    if since is None:
        stored = read_years(RAW_DIR)
        since = stored["time_utc"].max().astimezone(OSLO).date() - dt.timedelta(days=2)
    new = fetch(since, tomorrow)
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    n = append_raw_by_month(new, RAW_DIR, KEY, fetched_at, "time_utc")
    prices = process(read_years(RAW_DIR))
    validate(prices)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for (year,), part in prices.group_by(pl.col("time_utc").dt.year()):
        if year >= since.year:
            part.sort(KEY).write_parquet(PROCESSED_DIR / f"{year}.parquet")
    print(f"hvakosterstrommen.no {since} to {tomorrow}: {n} new rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", type=dt.date.fromisoformat, help="first day to fetch")
    update(parser.parse_args().since)
