"""Daily weather from Open-Meteo's historical weather API (ERA5 reanalysis + weather models).

Two kinds of series, both as daily means:
- wind speed at 100 m (turbine height) at five points in northern Germany and the German
  North Sea, as a proxy for wind conditions on the continent (not wind power production)
- 2 m temperature in one large city per Norwegian price area

Open, no key. Free for non-commercial use with attribution (CC BY 4.0):
https://open-meteo.com/en/docs/historical-weather-api

The last days are partly model forecasts and may be revised, so we stop two days before
today and refetch a recent window on every run; revisions are kept in raw (see
``ingest.storage``).

Storage (one file per year, so updates only rewrite the current year):
- ``data/raw/openmeteo/<year>.parquet``: one row per point and day, as returned
- ``data/processed/weather/<year>.parquet``: one row per series and day

Run ``uv run python -m ingest.openmeteo`` (add ``--backfill`` to fetch from 1991).
"""

from __future__ import annotations

import argparse
import datetime as dt
import time
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw_by_year, latest, read_years

URL = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES = ["wind_speed_100m_mean", "temperature_2m_mean"]

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw" / "openmeteo"
PROCESSED_DIR = DATA_DIR / "processed" / "weather"

# point id -> (name, latitude, longitude, series it belongs to)
POINTS = {
    "de_north_sea": ("Nordsjøen, tysk sektor", 54.4, 6.5, "wind_de_north"),
    "de_schleswig_holstein": ("Schleswig-Holstein", 54.3, 9.5, "wind_de_north"),
    "de_lower_saxony": ("Niedersachsen", 53.0, 8.5, "wind_de_north"),
    "de_mecklenburg": ("Mecklenburg-Vorpommern", 53.8, 12.5, "wind_de_north"),
    "de_brandenburg": ("Nord-Brandenburg", 52.9, 12.8, "wind_de_north"),
    "no1_oslo": ("Oslo", 59.91, 10.75, "temp_NO1"),
    "no2_stavanger": ("Stavanger", 58.97, 5.73, "temp_NO2"),
    "no3_trondheim": ("Trondheim", 63.43, 10.40, "temp_NO3"),
    "no4_tromso": ("Tromsø", 69.65, 18.96, "temp_NO4"),
    "no5_bergen": ("Bergen", 60.39, 5.32, "temp_NO5"),
}
RAW_KEY = ["point", "date"]

FIRST_DATE = dt.date(1991, 1, 1)  # start of the WMO 1991-2020 climate normal
LAG_DAYS = 2  # the most recent days are partly forecasts
REFETCH_DAYS = 60  # window refetched on each run to pick up revisions

# Plausible ranges for daily means, used by validate().
PLAUSIBLE = {"wind_de_north": (0.0, 35.0), "temp": (-40.0, 35.0)}


def _get_json(params: dict, attempts: int = 4) -> list[dict]:
    """GET with retries and growing waits: the free API sometimes times out or rate-limits."""
    for attempt in range(1, attempts + 1):
        try:
            response = httpx.get(URL, params=params, timeout=60)
            if response.status_code == 429 or response.status_code >= 500:
                raise httpx.HTTPStatusError(
                    "retryable", request=response.request, response=response
                )
            response.raise_for_status()
            return response.json()
        except (httpx.TransportError, httpx.HTTPStatusError) as error:
            retryable = not isinstance(error, httpx.HTTPStatusError) or (
                error.response.status_code == 429 or error.response.status_code >= 500
            )
            if attempt == attempts or not retryable:
                raise
            wait = 10 * 2 ** (attempt - 1)
            print(f"Open-Meteo: {type(error).__name__}, retrying in {wait} s")
            time.sleep(wait)
    raise AssertionError("unreachable")


def fetch(start: dt.date, end: dt.date) -> pl.DataFrame:
    """Daily wind and temperature for all POINTS between start and end (inclusive)."""
    ids = list(POINTS)
    params = {
        "latitude": ",".join(str(POINTS[p][1]) for p in ids),
        "longitude": ",".join(str(POINTS[p][2]) for p in ids),
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": ",".join(VARIABLES),
        "wind_speed_unit": "ms",
        "timezone": "UTC",
    }
    locations = _get_json(params)  # one entry per point, in request order
    frames = []
    for point, location in zip(ids, locations, strict=True):
        daily = location["daily"]
        frames.append(
            pl.DataFrame(
                {
                    "point": point,
                    "date": pl.Series(daily["time"]).str.to_date(),
                    **{v: pl.Series(daily[v], dtype=pl.Float64) for v in VARIABLES},
                }
            )
        )
    return pl.concat(frames)


def fetch_range(start: dt.date, end: dt.date) -> pl.DataFrame:
    """``fetch`` in yearly chunks, to stay within the API's per-request limits."""
    frames = []
    chunk_start = start
    while chunk_start <= end:
        chunk_end = min(dt.date(chunk_start.year, 12, 31), end)
        frames.append(fetch(chunk_start, chunk_end))
        chunk_start = chunk_end + dt.timedelta(days=1)
        if chunk_start <= end:
            time.sleep(1)  # be polite to a free service
    return pl.concat(frames)


def process(raw: pl.DataFrame) -> pl.DataFrame:
    """One row per series and day: wind averaged over the German points, temperature per area."""
    points = pl.DataFrame({"point": list(POINTS), "series": [v[3] for v in POINTS.values()]})
    current = latest(raw, RAW_KEY).join(points, on="point")
    wind = (
        current.filter(pl.col("series") == "wind_de_north")
        .group_by("series", "date")
        .agg(value=pl.col("wind_speed_100m_mean").mean(), n_points=pl.len())
    )
    temperature = (
        current.filter(pl.col("series").str.starts_with("temp_"))
        .group_by("series", "date")
        .agg(value=pl.col("temperature_2m_mean").mean(), n_points=pl.len())
    )
    return pl.concat([wind, temperature]).sort("series", "date")


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if the processed table looks wrong."""
    problems = []
    expected = {v[3] for v in POINTS.values()}
    if missing := expected - set(df["series"].unique()):
        problems.append(f"missing series: {sorted(missing)}")

    n_expected = {s: sum(v[3] == s for v in POINTS.values()) for s in expected}
    incomplete = df.filter(pl.col("n_points") != pl.col("series").replace_strict(n_expected))
    if incomplete.height:
        problems.append(f"{incomplete.height} series-days are missing a point")

    gaps = df.with_columns(step=pl.col("date").diff().over("series")).filter(
        pl.col("step").is_not_null() & (pl.col("step") != dt.timedelta(days=1))
    )
    if gaps.height:
        problems.append(f"{gaps.height} gaps in daily series, e.g. {gaps.row(0, named=True)}")

    if df["value"].null_count():
        problems.append(f"{df['value'].null_count()} missing values")

    for prefix, (lo, hi) in PLAUSIBLE.items():
        bad = df.filter(
            pl.col("series").str.starts_with(prefix) & ~pl.col("value").is_between(lo, hi)
        )
        if bad.height:
            problems.append(f"{bad.height} {prefix} values outside [{lo}, {hi}]")

    if problems:
        raise ValueError("Open-Meteo weather data failed validation:\n- " + "\n- ".join(problems))


def update(backfill: bool = False) -> pl.DataFrame:
    """Fetch new and recent days, append to raw, rebuild and validate processed."""
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    end = dt.date.today() - dt.timedelta(days=LAG_DAYS)
    if backfill or not any(RAW_DIR.glob("*.parquet")):
        start = FIRST_DATE
    else:
        last = read_years(RAW_DIR)["date"].max()
        start = max(FIRST_DATE, last - dt.timedelta(days=REFETCH_DAYS))

    new = fetch_range(start, end)
    n = append_raw_by_year(new, RAW_DIR, RAW_KEY, fetched_at)
    print(f"Open-Meteo: fetched {start} to {end}, appended {n} rows to raw")

    processed = process(read_years(RAW_DIR))
    validate(processed)
    # Rewrite only the years that may have changed.
    for (year,), part in processed.group_by(pl.col("date").dt.year()):
        if year >= start.year:
            PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
            part.sort("series", "date").write_parquet(PROCESSED_DIR / f"{year}.parquet")
    print(f"Open-Meteo: processed {processed.height} series-days")
    return processed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch daily weather from Open-Meteo.")
    parser.add_argument("--backfill", action="store_true", help="refetch everything from 1991")
    update(backfill=parser.parse_args().backfill)
