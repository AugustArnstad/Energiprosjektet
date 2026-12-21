"""Fetch the inputs that are not in data/processed/ into data/local/scenario/ (git-ignored).

    uv run python -m ingest.local_prices     # Swedish prices, needed too
    uv run python -m scenarios.fetch         # skips what is already there

- Use per area from ENTSO-E (article 6.1.A). NOT open for publication: local use only.
- German use, wind and solar power from Energy-Charts (CC BY 4.0).
- British market index price from Elexon, and pounds per euro from the ECB.
"""

from __future__ import annotations

import datetime as dt
import json
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import httpx
import polars as pl

from ingest import entsoe
from scenarios.data import CACHE, NO, SWEDEN

ENERGY_CHARTS = "https://api.energy-charts.info/public_power"
ELEXON = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"
ECB = "https://data-api.ecb.europa.eu/service/data/EXR/D.GBP.EUR.SP00.A"
YEARS = (2024, 2025, 2026)


def get(url: str, params: dict, attempts: int = 8) -> httpx.Response:
    for _ in range(attempts):
        response = httpx.get(url, params=params, timeout=180)
        if response.status_code == 200:
            return response
        if response.status_code not in (429, 500, 502, 503, 504):
            break
        time.sleep(min(int(response.headers.get("Retry-After", 60)), 300) + 1)
    raise RuntimeError(f"HTTP {response.status_code} from {url}")


def yesterday() -> dt.date:
    return dt.date.today() - dt.timedelta(days=1)


def british_prices(year: int) -> str:
    rows, day = [], dt.date(year - 1, 12, 31)
    last = min(dt.date(year + 1, 1, 1), yesterday())
    while day <= last:
        end = min(day + dt.timedelta(days=6), last)
        window = {"from": f"{day}T00:00Z", "to": f"{end + dt.timedelta(days=1)}T00:00Z"}
        rows += get(ELEXON, window | {"format": "json"}).json()["data"]
        day = end + dt.timedelta(days=1)
        time.sleep(0.3)
    keep = ("startTime", "dataProvider", "price", "volume")
    return json.dumps([{k: row[k] for k in keep} for row in rows])


def parse_load(xml: str) -> pl.DataFrame:
    """Mean MW per hour (UTC) from an ENTSO-E load document. A left-out point repeats the last."""
    tag, rows = entsoe._local, []
    for period in (e for e in ET.fromstring(xml).iter() if tag(e.tag) == "Period"):
        fields = {tag(e.tag): e.text for e in period.iter()}
        step = dt.timedelta(minutes=entsoe.RESOLUTION[fields["resolution"]])
        start, end = (dt.datetime.fromisoformat(fields[k]) for k in ("start", "end"))
        points = {}
        for point in (e for e in period if tag(e.tag) == "Point"):
            values = {tag(e.tag): e.text for e in point}
            points[int(values["position"])] = float(values["quantity"])
        value = None
        for i in range(int((end - start) / step)):
            value = points.get(i + 1, value)
            rows.append((start + step * i, value))
    schema = {"t": pl.Datetime("us", "UTC"), "mw": pl.Float64}
    return (
        pl.DataFrame(rows, schema=schema, orient="row")
        .group_by(pl.col("t").dt.truncate("1h"))
        .agg(pl.col("mw").mean())
        .sort("t")
    )


def fetch_load(area: str, year: int) -> str:
    path = CACHE / f"load_{area}_{year}.parquet"
    if path.exists():
        return f"{area} {year}: stored"
    end = min(dt.date(year + 1, 1, 1), dt.date.today())
    xml = entsoe._get(
        {
            "documentType": "A65",
            "processType": "A16",
            "outBiddingZone_Domain": entsoe.AREAS[area],
            "periodStart": f"{year}01010000",
            "periodEnd": f"{end:%Y%m%d}0000",
        }
    )
    df = parse_load(xml)
    df.write_parquet(path)
    return f"{area} {year}: {df.height} hours, mean {df['mw'].mean():.0f} MW"


def save(name: str, text) -> None:
    path = CACHE / name
    if not path.exists():
        path.write_text(text())
        print("saved", name, flush=True)


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    save("eurgbp.csv", lambda: get(ECB, {"startPeriod": "2023-12-01", "format": "csvdata"}).text)
    for year in YEARS:
        save(f"gb_{year}.json", lambda year=year: british_prices(year))
        end = min(dt.date(year, 12, 31), yesterday())
        params = {"country": "de", "start": f"{year}-01-01", "end": str(end)}
        save(f"public_power_de_{year}.json", lambda p=params: get(ENERGY_CHARTS, p).text)
    jobs = [(area, year) for year in YEARS for area in (*NO, *SWEDEN)]
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(lambda job: fetch_load(*job), jobs):
            print(line, flush=True)


if __name__ == "__main__":
    main()
