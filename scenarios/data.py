"""Hourly table for whole weeks: prices, flows and use for Norway, Sweden and the neighbours.

Open data comes from data/processed/. Swedish prices, use per area and the raw downloads come
from data/local/ (git-ignored, see fetch.py): they may be used here, but not published.
"""

from __future__ import annotations

import datetime as dt
import io
import json
from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "local" / "scenario"
PRICES = ROOT / "data" / "processed" / "prices" / "hourly"
LOCAL_PRICES = ROOT / "data" / "local" / "prices"
FLOWS = ROOT / "data" / "processed" / "flows"

# Areas that answer to a change. SEN = SE1 + SE2, SES = SE3.
NODES = ("NO1", "NO2", "NO3", "NO4", "NO5", "SEN", "SES", "DE")
NO = NODES[:5]
SWEDEN = ("SE1", "SE2", "SE3")
NODE_OF = {"SE1": "SEN", "SE2": "SEN", "SE3": "SES"} | {n: n for n in NODES}
BORDERS = (
    "NO1-NO2", "NO1-NO3", "NO1-NO5", "NO2-NO5", "NO3-NO4", "NO3-NO5",
    "NO1-SE3", "NO3-SE2", "NO4-SE1", "NO4-SE2", "NO4-FI",
    "NO2-DE", "NO2-DK1", "NO2-NL", "NO2-GB",
)  # fmt: skip
LOSS = {"NO2-DE": 0.031, "NO2-DK1": 0.029, "NO2-NL": 0.032, "NO2-GB": 0.027}  # GB: assumption
GERMANY = {
    "load_DE": ("Load",),
    "wind_DE": ("Wind offshore", "Wind onshore"),
    "solar_DE": ("Solar",),
}


def germany(year: int) -> pl.DataFrame:
    """Hourly use, wind and solar power in Germany (MW)."""
    d = json.loads((CACHE / f"public_power_de_{year}.json").read_text())
    series = {p["name"]: p["data"] for p in d["production_types"]}
    rows = {"t": d["unix_seconds"]}
    for name, parts in GERMANY.items():
        columns = [series[p] for p in parts if p in series]
        rows[name] = np.nansum(np.array(columns, dtype=float), axis=0)
    return (
        pl.DataFrame(rows, strict=False)
        .with_columns(
            pl.from_epoch("t", time_unit="s").dt.replace_time_zone("UTC").dt.truncate("1h")
        )
        .group_by("t")
        .agg(pl.all().mean())
        .sort("t")
    )


def britain(year: int) -> pl.DataFrame:
    """Hourly British market index price in EUR/MWh."""
    rows = json.loads((CACHE / f"gb_{year}.json").read_text())
    price = (
        pl.DataFrame(rows)
        .filter((pl.col("dataProvider") == "APXMIDP") & (pl.col("volume") > 0))
        .with_columns(t=pl.col("startTime").str.to_datetime(time_zone="UTC").dt.truncate("1h"))
        .group_by("t")
        .agg((pl.col("price") * pl.col("volume")).sum() / pl.col("volume").sum())
        .sort("t")
    )
    rate = pl.read_csv(io.StringIO((CACHE / "eurgbp.csv").read_text())).select(
        t=pl.col("TIME_PERIOD").str.to_datetime(time_zone="UTC").dt.cast_time_unit("us"),
        rate="OBS_VALUE",
    )
    out = price.join_asof(rate.sort("t"), on="t")
    return out.select("t", p_GB=pl.col("price") / pl.col("rate"))


def load(start: dt.date, weeks: int) -> dict:
    """Arrays of shape (weeks * 168,). ``start`` is a Monday; hours are UTC."""
    if start.weekday() != 0:
        raise ValueError("start must be a Monday")
    end = start + dt.timedelta(weeks=weeks)
    t0 = dt.datetime(start.year, start.month, start.day, tzinfo=dt.UTC)
    hours = [t0 + dt.timedelta(hours=i) for i in range(weeks * 168)]
    out = pl.DataFrame({"t": hours}).with_columns(pl.col("t").dt.cast_time_unit("us"))
    # Open prices first: where a zone is in both, the open one is kept
    columns = ("zone", "time_utc", "price")
    prices = (
        pl.concat(
            pl.read_parquet(folder / "*.parquet").select(columns)
            for folder in (PRICES, LOCAL_PRICES)
        )
        .unique(["zone", "time_utc"], keep="first", maintain_order=True)
        .pivot(on="zone", index="time_utc", values="price")
    )
    flows = pl.read_parquet(FLOWS / "*.parquet").pivot(on="border", index="time_utc", values="mw")
    years = range(start.year, end.year + 1)
    parts = [
        prices.rename({"time_utc": "t"}),
        flows.rename({"time_utc": "t"}),
        pl.concat(britain(y) for y in years).unique("t"),
        pl.concat(germany(y) for y in years).unique("t"),
    ]
    for zone in (*NO, *SWEDEN):
        use = pl.concat(pl.read_parquet(p) for p in sorted(CACHE.glob(f"load_{zone}_*.parquet")))
        parts.append(use.unique("t").rename({"mw": f"load_{zone}"}))
    for part in parts:
        out = out.join(part, on="t", how="left")
    out = out.sort("t")
    missing = {c: n for c, n in zip(out.columns, out.null_count().row(0), strict=True) if n > 100}
    if missing:
        print("many missing hours:", missing)
    out = out.with_columns(pl.exclude("t").interpolate().forward_fill().backward_fill())
    return {c: out[c].to_numpy().astype(float) for c in out.columns if c != "t"} | {"t": out["t"]}
