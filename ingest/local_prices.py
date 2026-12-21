"""Day-ahead prices for Nordic zones without an open licence. LOCAL ONLY, never committed.

Source: Energy-Charts (https://api.energy-charts.info/price), which marks these zones as
"for private and internal use only". They are used to fit models on August's machine. The
folder ``data/local/`` is gitignored, and no page may show these numbers. The openly licensed
zones come from ``ingest.energycharts``, and the Norwegian zones since December 2021 on the
site come from ``ingest.hvakosterstrommen``.

    uv run python -m ingest.local_prices      # from 2015; finished years are not refetched

Writes ``data/local/prices/<zone>_<year>.parquet``: zone, time_utc (hour), price (EUR/MWh,
mean of the quarter-hours from October 2025).
"""

from __future__ import annotations

import datetime as dt
import time
from pathlib import Path

import httpx
import polars as pl

URL = "https://api.energy-charts.info/price"
LOCAL_DIR = Path(__file__).resolve().parent.parent / "data" / "local" / "prices"
ZONES = ("NO1", "NO3", "NO4", "NO5", "SE1", "SE2", "SE3", "FI")
FIRST_YEAR = 2015
SCHEMA = {"zone": pl.String, "time_utc": pl.Datetime("us", "UTC"), "price": pl.Float64}


def fetch(zone: str, start: dt.date, end: dt.date, attempts: int = 6) -> pl.DataFrame:
    """Hourly prices from ``start`` to ``end``, both included."""
    for attempt in range(attempts):
        response = httpx.get(URL, params={"bzn": zone, "start": start, "end": end}, timeout=120)
        if response.status_code == 200:
            break
        time.sleep(10 * 2**attempt)
    else:
        raise RuntimeError(f"Energy-Charts: HTTP {response.status_code} for {zone} {start}")
    data = response.json()
    return (
        pl.DataFrame({"s": data["unix_seconds"], "price": data["price"]}, strict=False)
        .drop_nulls()
        .group_by(time_utc=pl.from_epoch("s").dt.truncate("1h"))
        .agg(pl.col("price").cast(pl.Float64).mean())
        .select(
            zone=pl.lit(zone), time_utc=pl.col("time_utc").cast(SCHEMA["time_utc"]), price="price"
        )
        .sort("time_utc")
    )


def load() -> pl.DataFrame:
    """All stored prices; empty if the module has never been run on this machine."""
    files = sorted(LOCAL_DIR.glob("*.parquet"))
    return pl.concat(pl.read_parquet(f) for f in files) if files else pl.DataFrame(schema=SCHEMA)


def update() -> None:
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    today = dt.date.today()
    for zone in ZONES:
        for year in range(FIRST_YEAR, today.year + 1):
            path = LOCAL_DIR / f"{zone}_{year}.parquet"
            if path.exists() and year < today.year:
                continue
            df = fetch(zone, dt.date(year, 1, 1), min(dt.date(year, 12, 31), today))
            df.write_parquet(path)
            print(f"{zone} {year}: {df.height} hours", flush=True)


if __name__ == "__main__":
    update()
