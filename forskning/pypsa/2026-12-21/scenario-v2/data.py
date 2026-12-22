"""Hourly table for whole weeks: prices, flows and load for Norway, Sweden and the neighbours."""

import datetime as dt
import os
from pathlib import Path

import numpy as np
import polars as pl

HERE = Path(__file__).parent
CACHE = HERE / "cache"
V1 = HERE.parent / "scenario-v1"
# Checkout with data/processed/flows, prices_no is not needed; prices for all zones in data/local
REPO = Path(os.environ.get("SCENARIO_REPO", HERE.parents[3]))

# Areas that answer to a change. SEN = SE1 + SE2, SES = SE3.
NODES = ("NO1", "NO2", "NO3", "NO4", "NO5", "SEN", "SES", "DE")
NO = NODES[:5]
NODE_OF = {"SE1": "SEN", "SE2": "SEN", "SE3": "SES"} | {n: n for n in NODES}
BORDERS = (
    "NO1-NO2", "NO1-NO3", "NO1-NO5", "NO2-NO5", "NO3-NO4", "NO3-NO5",
    "NO1-SE3", "NO3-SE2", "NO4-SE1", "NO4-SE2", "NO4-FI",
    "NO2-DE", "NO2-DK1", "NO2-NL", "NO2-GB",
)  # fmt: skip
LOSS = {"NO2-DE": 0.031, "NO2-DK1": 0.029, "NO2-NL": 0.032, "NO2-GB": 0.027}  # GB: assumption


def _v1():
    """The loader of v1, for German load, wind and sun and for British prices."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("v1_data", V1 / "data.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load(start: dt.date, weeks: int) -> dict:
    """Arrays of shape (weeks * 168,). ``start`` is a Monday; hours are UTC."""
    assert start.weekday() == 0
    end = start + dt.timedelta(weeks=weeks)
    t0 = dt.datetime(start.year, start.month, start.day, tzinfo=dt.UTC)
    t = pl.DataFrame({"t": [t0 + dt.timedelta(hours=i) for i in range(weeks * 168)]}).with_columns(
        pl.col("t").dt.cast_time_unit("us")
    )
    prices = pl.concat(
        [
            pl.read_parquet(REPO / "data/processed/prices/hourly/*.parquet").select("zone", "time_utc", "price"),
            pl.read_parquet(REPO / "data/local/prices/*.parquet").select("zone", "time_utc", "price"),
        ]
    ).unique(["zone", "time_utc"]).pivot(on="zone", index="time_utc", values="price")  # fmt: skip
    flows = pl.read_parquet(REPO / "data/processed/flows/*.parquet").pivot(
        on="border", index="time_utc", values="mw"
    )
    old = _v1().load(str(start), str(end)).select("t", "p_GB", "load_DE", "wind_DE", "solar_DE")
    out = (
        t.join(prices.rename({"time_utc": "t"}), on="t", how="left")
        .join(flows.rename({"time_utc": "t"}), on="t", how="left")
        .join(old, on="t", how="left")
    )
    for z in (*NO, "SE1", "SE2", "SE3"):
        parts = [pl.read_parquet(p) for p in sorted(CACHE.glob(f"load_{z}_*.parquet"))]
        out = out.join(pl.concat(parts).unique("t").rename({"mw": f"load_{z}"}), on="t", how="left")
    out = out.sort("t")
    missing = {c: n for c, n in zip(out.columns, out.null_count().row(0), strict=True) if n}
    if any(n > 100 for n in missing.values()):
        print("many missing hours:", {c: n for c, n in missing.items() if n > 100})
    out = out.with_columns(pl.exclude("t").interpolate().forward_fill().backward_fill())
    return {c: out[c].to_numpy().astype(float) for c in out.columns if c != "t"} | {"t": out["t"]}
