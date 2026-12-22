"""Hourly load per area from ENTSO-E. LOCAL ONLY: article 6.1.A is not open for publication.

Run from a checkout with ingest/entsoe.py and a .env:  uv run python <this file>
"""

import datetime as dt
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path.cwd()))
from ingest import entsoe  # noqa: E402

CACHE = Path(__file__).parent / "cache"
AREAS = ("NO1", "NO2", "NO3", "NO4", "NO5", "SE1", "SE2", "SE3")
YEARS = (2024, 2025, 2026)


def fetch(job):
    area, year = job
    path = CACHE / f"load_{area}_{year}.parquet"
    if path.exists():
        return f"{area} {year}: stored"
    xml = entsoe._get(
        {
            "documentType": "A65", "processType": "A16",
            "outBiddingZone_Domain": entsoe.AREAS[area],
            "periodStart": f"{year}01010000",
            "periodEnd": min(dt.datetime(year + 1, 1, 1), dt.datetime.now(dt.UTC).replace(tzinfo=None)).strftime("%Y%m%d0000"),
        }
    )  # fmt: skip
    root, rows = ET.fromstring(xml), []
    tag = entsoe._local
    for period in (e for e in root.iter() if tag(e.tag) == "Period"):
        f = {tag(e.tag): e.text for e in period.iter()}
        minutes = entsoe.RESOLUTION[f["resolution"]]
        start, end = (dt.datetime.fromisoformat(f[k]) for k in ("start", "end"))
        pts = {}
        for p in (e for e in period if tag(e.tag) == "Point"):
            v = {tag(e.tag): e.text for e in p}
            pts[int(v["position"])] = float(v["quantity"])
        value = None
        for i in range(int((end - start) / dt.timedelta(minutes=minutes))):
            value = pts.get(i + 1, value)
            rows.append((start + dt.timedelta(minutes=minutes * i), value))
    df = (
        pl.DataFrame(rows, schema={"t": pl.Datetime("us", "UTC"), "mw": pl.Float64}, orient="row")
        .group_by(pl.col("t").dt.truncate("1h")).agg(pl.col("mw").mean()).sort("t")
    )  # fmt: skip
    df.write_parquet(path)
    return f"{area} {year}: {df.height} hours, mean {df['mw'].mean():.0f} MW"


if __name__ == "__main__":
    with ThreadPoolExecutor(8) as pool:
        for line in pool.map(fetch, [(a, y) for y in YEARS for a in AREAS]):
            print(line, flush=True)
