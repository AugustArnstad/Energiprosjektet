"""Daily EUR/NOK exchange rate from Norges Bank, to show NO2 prices before December 2021 in øre/kWh.

API: https://data.norges-bank.no (SDMX, open, no key). Series EXR B.EUR.NOK.SP: middle rate
on business days, NOK per EUR. Norges Bank's terms (https://www.norges-bank.no/en/disclaimer/)
allow copies when Norges Bank is credited as the source. The rates are only used to convert prices
on the site and are not shown on their own.

From December 2021 the site uses the rate implied by hvakosterstrommen.no (which also converts
with Norges Bank's rate), so this is fetched once for the years before and needs no schedule.

Storage:
- ``data/raw/norgesbank/eur_nok.parquet``: rates as given, with fetch time
- ``data/processed/eur_nok.parquet``: date, eur_nok (every calendar day, weekends carried forward)

    uv run python -m ingest.norgesbank                     # 2015-01-01 to today
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw, latest

URL = "https://data.norges-bank.no/api/data/EXR/B.EUR.NOK.SP"
ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "norgesbank" / "eur_nok.parquet"
PROCESSED_PATH = ROOT / "data" / "processed" / "eur_nok.parquet"
FIRST_DAY = dt.date(2015, 1, 1)


def parse(text: str) -> pl.DataFrame:
    """The semicolon-separated CSV from the API to (date, eur_nok)."""
    df = pl.read_csv(io.StringIO(text), separator=";")
    return df.select(
        date=pl.col("TIME_PERIOD").str.to_date(), eur_nok=pl.col("OBS_VALUE").cast(pl.Float64)
    ).sort("date")


def fetch(start: dt.date, end: dt.date) -> pl.DataFrame:
    params = {"format": "csv", "locale": "en", "startPeriod": str(start), "endPeriod": str(end)}
    response = httpx.get(URL, params=params, timeout=60)
    response.raise_for_status()
    return parse(response.text)


def process(raw: pl.DataFrame) -> pl.DataFrame:
    """One row per calendar day; days without a rate (weekends, holidays) keep the last rate."""
    rates = latest(raw, ["date"]).select("date", "eur_nok").sort("date")
    days = pl.date_range(rates["date"].min(), rates["date"].max(), "1d", eager=True)
    return (
        pl.DataFrame({"date": days})
        .join(rates, on="date", how="left")
        .with_columns(pl.col("eur_nok").forward_fill())
    )


def validate(df: pl.DataFrame) -> None:
    problems = []
    if df["eur_nok"].null_count():
        problems.append("missing rates")
    if not df["eur_nok"].is_between(7, 15).all():
        problems.append("rates outside 7 to 15 NOK per EUR")
    if df["date"].is_duplicated().any():
        problems.append("duplicate dates")
    if problems:
        raise ValueError("Norges Bank EUR/NOK failed:\n- " + "\n- ".join(problems))


def update(start: dt.date = FIRST_DAY) -> None:
    new = fetch(start, dt.date.today())
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    n = append_raw(new, RAW_PATH, ["date"], fetched_at)
    rates = process(pl.read_parquet(RAW_PATH))
    validate(rates)
    rates.write_parquet(PROCESSED_PATH)
    print(f"Norges Bank EUR/NOK from {start}: {n} new rows, {rates.height} days")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", type=dt.date.fromisoformat, default=FIRST_DAY)
    update(parser.parse_args().since)
