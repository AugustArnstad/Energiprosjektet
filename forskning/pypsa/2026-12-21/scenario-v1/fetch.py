"""Fetch the open data for the scenario tool into cache/ (skips what is already there).

Energy-Charts API (CC BY 4.0 unless stated otherwise): German load, wind and solar, Norwegian
load and production, and scheduled exchange on each Norwegian cable. Elexon: British market
index price. ECB: pounds per euro.

    uv run python fetch.py
"""

import datetime as dt
import json
import time
from pathlib import Path

import httpx

CACHE = Path(__file__).parent / "cache"
EC = "https://api.energy-charts.info"
YEARS = (2025, 2026, 2024)


def get(url, params=None):
    for _ in range(12):
        r = httpx.get(url, params=params, timeout=180)
        if r.status_code == 200:
            return r
        wait = int(r.headers.get("Retry-After", 60))
        print(f"  HTTP {r.status_code}, waiting {wait} s", flush=True)
        time.sleep(min(wait, 300) + 1)
    r.raise_for_status()


def save(name, fetcher):
    path = CACHE / name
    if not path.exists():
        path.write_text(fetcher())
        print("saved", name, path.stat().st_size, flush=True)


def elexon(year):
    rows, day = [], dt.date(year - 1, 12, 31)
    while day <= min(dt.date(year + 1, 1, 1), dt.date(2026, 12, 20)):
        end = min(day + dt.timedelta(days=6), dt.date(2026, 12, 20), dt.date(year + 1, 1, 1))
        url = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"
        p = {"from": f"{day}T00:00Z", "to": f"{end + dt.timedelta(days=1)}T00:00Z"}
        rows += get(url, p | {"format": "json"}).json()["data"]
        day = end + dt.timedelta(days=1)
        time.sleep(0.3)
    keep = ("startTime", "dataProvider", "price", "volume")
    return json.dumps([{k: r[k] for k in keep} for r in rows])


def main():
    CACHE.mkdir(exist_ok=True)
    ecb = "https://data-api.ecb.europa.eu/service/data/EXR/D.GBP.EUR.SP00.A"
    save("eurgbp.csv", lambda: get(ecb, {"startPeriod": "2023-12-01", "format": "csvdata"}).text)
    for y in YEARS:
        save(f"gb_{y}.json", lambda y=y: elexon(y))
        end = min(dt.date(y, 12, 31), dt.date(2026, 12, 20))
        for ep, c in (("cbet", "no"), ("public_power", "de"), ("public_power", "no")):
            p = {"country": c, "start": f"{y}-01-01", "end": str(end)}
            save(f"{ep}_{c}_{y}.json", lambda ep=ep, p=p: get(f"{EC}/{ep}", p).text)


if __name__ == "__main__":
    main()
