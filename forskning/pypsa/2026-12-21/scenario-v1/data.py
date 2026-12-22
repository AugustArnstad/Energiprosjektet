"""Hourly input table for one base period, from the open data in cache/ and data/processed/."""

import io
import json
from pathlib import Path

import numpy as np
import polars as pl

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
CACHE = HERE / "cache"
LOSS = {"DE": 0.031, "DK1": 0.029, "NL": 0.032, "GB": 0.027}  # GB: ASSUMPTION, see README
CABLES = ("DE", "GB", "NL", "DK1")
EC_NAME = {"DE": "Germany", "GB": "United Kingdom", "NL": "Netherlands", "DK1": "Denmark"}


def _hourly(rows: dict) -> pl.DataFrame:
    return (
        pl.DataFrame(rows, strict=False)
        .with_columns(
            pl.from_epoch("t", time_unit="s").dt.replace_time_zone("UTC").dt.truncate("1h")
        )
        .group_by("t")
        .agg(pl.all().mean())
        .sort("t")
    )


def _power(country, year, names):
    d = json.loads((CACHE / f"public_power_{country}_{year}.json").read_text())
    series = {p["name"]: p["data"] for p in d["production_types"]}
    rows = {"t": d["unix_seconds"]}
    for out, parts in names.items():
        cols = [series[p] for p in parts if p in series]
        rows[out] = np.nansum(np.array(cols, dtype=float), axis=0)
    return _hourly(rows)


def _exchange(year):
    d = json.loads((CACHE / f"cbet_no_{year}.json").read_text())
    s = {c["name"]: np.array(c["data"], dtype=float) for c in d["countries"]}
    # source: GW, positive = import to Norway. Here: MW, positive = export
    return _hourly({"t": d["unix_seconds"]} | {f"x_{z}": -1e3 * s[EC_NAME[z]] for z in CABLES})


def _gb(year):
    rows = json.loads((CACHE / f"gb_{year}.json").read_text())
    gb = (
        pl.DataFrame(rows)
        .filter((pl.col("dataProvider") == "APXMIDP") & (pl.col("volume") > 0))
        .with_columns(t=pl.col("startTime").str.to_datetime(time_zone="UTC").dt.truncate("1h"))
        .group_by("t")
        .agg((pl.col("price") * pl.col("volume")).sum() / pl.col("volume").sum())
        .sort("t")
    )
    fx = pl.read_csv(io.StringIO((CACHE / "eurgbp.csv").read_text())).select(
        t=pl.col("TIME_PERIOD").str.to_datetime(time_zone="UTC").dt.cast_time_unit("us"),
        fx="OBS_VALUE",
    )
    return gb.join_asof(fx.sort("t"), on="t").select("t", p_GB=pl.col("price") / pl.col("fx"))


def load(start: str, end: str) -> pl.DataFrame:
    """One row per hour, [start, end) in UTC dates."""
    years = range(int(start[:4]), int(end[:4]) + 1)
    years = [y for y in years if (CACHE / f"cbet_no_{y}.json").exists()]
    prices = (
        pl.read_parquet(ROOT / "data/processed/prices/hourly/*.parquet")
        .pivot(on="zone", index="time_utc", values="price")
        .select(t="time_utc", p_NO2="NO2", p_DE="DE", p_NL="NL", p_DK1="DK1")
    )
    de = {"load_DE": ["Load"], "wind_DE": ["Wind offshore", "Wind onshore"], "solar_DE": ["Solar"]}
    parts = [
        pl.concat([_power("de", y, de) for y in years]),
        pl.concat([_power("no", y, {"load_NO": ["Load"]}) for y in years]),
        pl.concat([_exchange(y) for y in years]),
        pl.concat([_gb(y) for y in years]),
    ]
    out = prices
    for p in parts:
        out = out.join(p.unique("t"), on="t", how="left")
    lo, hi = (pl.lit(d).str.to_datetime(time_zone="UTC") for d in (start, end))
    return out.filter((pl.col("t") >= lo) & (pl.col("t") < hi)).sort("t")


def reservoir() -> pl.DataFrame:
    """Weekly content and capacity of all Norwegian reservoirs (TWh, NVE)."""
    return (
        pl.read_parquet(ROOT / "data/processed/nve_reservoir.parquet")
        .filter(pl.col("area") == "NO")
        .select("week_end", twh="filling_twh", cap="capacity_twh")
        .drop_nulls()
        .sort("week_end")
    )
