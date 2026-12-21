"""Physical power flows across Norwegian borders and between price areas, from ENTSO-E.

API: https://web-api.tp.entsoe.eu/api, needs a free key in ``ENTSOE_API_KEY`` (environment
or a local ``.env``). The key is part of the URL, so error messages never include the URL.

Licence: only physical flows are fetched here, because ENTSO-E's list of data for free
re-use (18 October 2023, CC BY 4.0) covers "Physical flows" (article 12.1.G). Day-ahead
prices (12.1.D), actual load (6.1.A) and actual generation (16.1) are NOT on that list and
must not be published from this source:
https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961

Values are MW, hourly before and quarter-hourly after the change to 15 minutes. The two
directions of a border are combined to one net flow, and quarter-hours are averaged to
hours. A positive value means that power goes from the first area to the second. Points
that repeat the value before are left out by ENTSO-E (curve type A03) and are filled in.

Storage:
- ``data/raw/entsoe/flows/YYYY-MM.parquet``: append-only log of net hourly flow per border
- ``data/processed/flows/YYYY.parquet``: border, hour (UTC), net flow in MW

    uv run python -m ingest.entsoe               # the newest days
    uv run python -m ingest.entsoe --backfill CACHE_DIR   # from 2015; slow, can be resumed
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import polars as pl

from ingest.storage import append_raw_by_month, latest, read_years

URL = "https://web-api.tp.entsoe.eu/api"
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw" / "entsoe" / "flows"
PROCESSED_DIR = ROOT / "data" / "processed" / "flows"

AREAS = {
    "NO1": "10YNO-1--------2", "NO2": "10YNO-2--------T", "NO3": "10YNO-3--------J",
    "NO4": "10YNO-4--------9", "NO5": "10Y1001A1001A48H", "DE": "10Y1001A1001A82H",
    "GB": "10YGB----------A", "NL": "10YNL----------L", "DK1": "10YDK-1--------W",
    "SE1": "10Y1001A1001A44P", "SE2": "10Y1001A1001A45N", "SE3": "10Y1001A1001A46L",
    "FI": "10YFI-1--------U",
}  # fmt: skip
FIRST_DAY = dt.date(2015, 1, 1)
# Border -> first day with data (None: from FIRST_DAY).
ABROAD = {
    "NO1-SE3": None, "NO2-DE": dt.date(2020, 12, 9), "NO2-DK1": None,
    "NO2-GB": dt.date(2021, 10, 1), "NO2-NL": None, "NO3-SE2": None, "NO4-FI": None,
    "NO4-SE1": None, "NO4-SE2": None,
}  # fmt: skip
INTERNAL = {
    "NO1-NO2": None, "NO1-NO3": None, "NO1-NO5": None, "NO2-NO5": None,
    "NO3-NO4": None, "NO3-NO5": None,
}  # fmt: skip
BORDERS = ABROAD | INTERNAL
KEY = ["border", "time_utc"]
SCHEMA = {"border": pl.String, "time_utc": pl.Datetime("us", "UTC"), "mw": pl.Float64}
RESOLUTION = {"PT15M": 15, "PT30M": 30, "PT60M": 60}
REFETCH_DAYS = 10
WORKERS = 8  # each answer takes up to a minute whatever its size; the limit is 400 a minute
# A few single hours are impossible (7 315 MW between NO1 and NO2, which else stays below
# 4 300). Values above SPIKE times the border's own 99.9 % level are left out of processed/.
SPIKE = 1.5
MAX_SPIKES = 60  # more than this is not a few errors, so stop and look


def api_key() -> str:
    if key := os.environ.get("ENTSOE_API_KEY"):
        return key
    env = ROOT / ".env"
    for line in env.read_text().splitlines() if env.exists() else []:
        name, _, value = line.partition("=")
        if name.strip() == "ENTSOE_API_KEY" and value.strip():
            return value.strip().strip("\"'")
    raise RuntimeError("ENTSOE_API_KEY is missing (environment or .env)")


def _get(params: dict, attempts: int = 6) -> str:
    """GET with retries. The key is in the URL, so never let an httpx error through."""
    problem = ""
    for attempt in range(attempts):
        if attempt:
            time.sleep(min(10 * 2**attempt, 120))
        try:
            response = httpx.get(URL, params={"securityToken": api_key(), **params}, timeout=180)
        except httpx.TransportError as error:
            problem = type(error).__name__
            continue
        if response.status_code == 200:
            return response.text
        problem = f"HTTP {response.status_code}"
        if response.status_code in (400, 401, 403):
            break
    raise RuntimeError(f"ENTSO-E request failed: {problem}")


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def parse(xml: str) -> pl.DataFrame:
    """time_utc, minutes and mw from a flow document. Empty if ENTSO-E has no data."""
    schema = {"time_utc": pl.Datetime("us", "UTC"), "minutes": pl.Int64, "mw": pl.Float64}
    root = ET.fromstring(xml)
    kind = _local(root.tag)
    if kind == "Acknowledgement_MarketDocument":
        text = " ".join(e.text or "" for e in root.iter() if _local(e.tag) == "text")
        if "No matching data" not in text:
            raise RuntimeError(f"ENTSO-E answered: {text[:200]}")
        return pl.DataFrame(schema=schema)
    if kind != "Publication_MarketDocument":
        raise ValueError(f"unexpected document from ENTSO-E: {kind}")
    rows = []
    for period in (e for e in root.iter() if _local(e.tag) == "Period"):
        fields = {_local(e.tag): e.text for e in period.iter()}
        minutes = RESOLUTION[fields["resolution"]]
        start, end = (dt.datetime.fromisoformat(fields[k]) for k in ("start", "end"))
        points = {}
        for point in (e for e in period if _local(e.tag) == "Point"):
            values = {_local(e.tag): e.text for e in point}
            points[int(values["position"])] = float(values["quantity"])
        value = None
        for i in range(int((end - start) / dt.timedelta(minutes=minutes))):
            value = points.get(i + 1, value)  # a missing point repeats the one before
            if value is not None:
                rows.append((start + dt.timedelta(minutes=minutes * i), minutes, value))
    return pl.DataFrame(rows, schema=schema, orient="row").unique("time_utc").sort("time_utc")


def to_hours(df: pl.DataFrame) -> pl.DataFrame:
    """Mean MW per hour, only hours where every period is present."""
    return (
        df.group_by(pl.col("time_utc").dt.truncate("1h"))
        .agg(pl.col("mw").mean(), covered=pl.col("minutes").sum())
        .filter(pl.col("covered") == 60)
        .drop("covered")
    )


def fetch(border: str, start: dt.date, end: dt.date) -> pl.DataFrame:
    """Net hourly flow over one border, from ``start`` up to, not including, ``end`` (UTC)."""
    first, second = border.split("-")
    parts = []
    for source, target in ((first, second), (second, first)):
        xml = _get(
            {
                "documentType": "A11", "out_Domain": AREAS[source], "in_Domain": AREAS[target],
                "periodStart": f"{start:%Y%m%d}0000", "periodEnd": f"{end:%Y%m%d}0000",
            }
        )  # fmt: skip
        parts.append(to_hours(parse(xml)))
    # An hour counts only if both directions are reported; otherwise the net is unknown.
    both = parts[0].join(parts[1], on="time_utc", suffix="_back")
    lower, upper = (dt.datetime.combine(d, dt.time(), tzinfo=dt.UTC) for d in (start, end))
    return (
        both.filter(pl.col("time_utc").is_between(lower, upper, closed="left"))
        .select(border=pl.lit(border), time_utc="time_utc", mw=pl.col("mw") - pl.col("mw_back"))
        .cast(SCHEMA)
        .sort("time_utc")
    )


def validate(df: pl.DataFrame) -> list[str]:
    """Raise ValueError if the flows look wrong. Gaps in the source are returned as warnings."""
    problems, warnings = [], []
    if missing := set(BORDERS) - set(df["border"].unique()):
        problems.append(f"missing borders: {sorted(missing)}")
    if df.select(KEY).is_duplicated().any():
        problems.append("duplicate hours")
    if problems:
        raise ValueError("ENTSO-E flows failed validation:\n- " + "\n- ".join(problems))
    for border, part in df.group_by("border"):
        hours = (part["time_utc"].max() - part["time_utc"].min()).total_seconds() / 3600 + 1
        if (share := part.height / hours) < 0.98:
            warnings.append(f"{border[0]}: {1 - share:.0%} of the hours are missing")
    return sorted(warnings)


def process(raw: pl.DataFrame) -> pl.DataFrame:
    """Newest value per hour, without impossible single hours."""
    df = latest(raw, KEY).select(*SCHEMA).sort(KEY)
    size = pl.col("mw").abs()
    kept = df.filter(size <= SPIKE * size.quantile(0.999).over("border"))
    if (n := df.height - kept.height) > MAX_SPIKES:
        raise ValueError(f"ENTSO-E flows: {n} hours are far above the normal level")
    return kept


def _save(df: pl.DataFrame) -> int:
    fetched_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
    return append_raw_by_month(df, RAW_DIR, KEY, fetched_at, "time_utc") if df.height else 0


def _write_processed(since_year: int) -> None:
    flows = process(read_years(RAW_DIR))
    for warning in validate(flows):
        print(f"ENTSO-E warning: {warning}")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for (year,), part in flows.group_by(pl.col("time_utc").dt.year()):
        if year >= since_year:
            part.sort(KEY).write_parquet(PROCESSED_DIR / f"{year}.parquet")


def update() -> None:
    end = dt.datetime.now(dt.UTC).date() + dt.timedelta(days=1)
    start = end - dt.timedelta(days=REFETCH_DAYS)
    if any(RAW_DIR.glob("*.parquet")):  # after a longer break, continue where we stopped
        last = read_years(RAW_DIR)["time_utc"].max().date()
        start = min(start, last - dt.timedelta(days=2))
    with ThreadPoolExecutor(WORKERS) as pool:
        parts = list(pool.map(lambda b: fetch(b, start, end), BORDERS))
    print(f"ENTSO-E flows {start} to {end}: {_save(pl.concat(parts))} new rows")
    _write_processed(start.year)


def backfill(cache: Path) -> None:
    """Fetch year by year. Each finished piece is cached, so a new run continues."""
    cache.mkdir(parents=True, exist_ok=True)
    today = dt.datetime.now(dt.UTC).date()
    jobs = []
    for border, first in BORDERS.items():
        first = first or FIRST_DAY
        for year in range(first.year, today.year + 1):
            start = max(first, dt.date(year, 1, 1))
            jobs.append((border, start, min(dt.date(year + 1, 1, 1), today)))

    def one(job: tuple[str, dt.date, dt.date]) -> None:
        border, start, end = job
        path = cache / f"{border}_{start.year}.parquet"
        if not path.exists():
            began = time.time()
            df = fetch(border, start, end)
            df.write_parquet(path)
            took = time.time() - began
            print(f"{border} {start.year}: {df.height} hours, {took:.0f} s", flush=True)

    def safe(job: tuple[str, dt.date, dt.date]) -> str | None:
        try:
            return one(job)
        except RuntimeError as error:
            return f"{job[0]} {job[1].year}: {error}"

    with ThreadPoolExecutor(WORKERS) as pool:
        failed = [f for f in pool.map(safe, jobs) if f]
    if failed:
        raise RuntimeError("run again to retry:\n- " + "\n- ".join(failed))
    df = pl.concat(pl.read_parquet(p) for p in sorted(cache.glob("*.parquet")))
    print(f"ENTSO-E backfill: {_save(df)} new rows")
    _write_processed(FIRST_DAY.year)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backfill", type=Path, metavar="CACHE_DIR", help="fetch from 2015")
    args = parser.parse_args()
    if args.backfill:
        backfill(args.backfill)
    else:
        update()
