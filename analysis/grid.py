"""Is the grid the bottleneck? Surplus per price area, and what made up the price gap in 2025.

- ``surplus_by_year``: production minus use minus grid losses per area (Elhub).
- ``price_gap``: why power cost more in Southern Norway (NO2) than in Northern Norway (NO4)
  in 2025. NVE has split both prices into the same reference price (Eastern Denmark) plus
  one contribution per group of bottlenecks (figure 38 in "Status og utvikling i
  kraftsystemet 2025-2030"). The reference is the same, so the difference between the two
  areas is the sum of the differences between the contributions.

NVE warns that a bottleneck can consist of several lines in several areas, so the split by
country is only an indication of where it is.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
BALANCE = ROOT / "data" / "processed" / "elhub" / "balance.parquet"
PROJECTIONS = ROOT / "data" / "projections" / "grid.csv"

# NVE names each group of bottlenecks by its areas, e.g. "SE2-SE3". See ``part``.
PARTS = ["sweden", "norway", "between", "other"]


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    return pl.read_parquet(BALANCE), pl.read_csv(PROJECTIONS)


def surplus_by_year(balance: pl.DataFrame) -> pl.DataFrame:
    """TWh per area and year, only whole years."""
    return (
        balance.group_by("area", year=pl.col("month").dt.year())
        .agg(pl.len(), pl.col("production", "consumption", "loss", "surplus").sum() / 1000)
        .filter(pl.col("len") == 12)
        .drop("len")
        .sort("year", "area")
    )


def part(pair: str) -> str:
    """Which part of the grid a group of bottlenecks belongs to."""
    countries = {area[:2] for area in pair.split("-")}
    if countries == {"SE"}:
        return "sweden"
    if countries == {"NO"}:
        return "norway"
    if countries == {"SE", "NO"}:
        return "between"
    return "other"


def price_gap(proj: pl.DataFrame, low: str = "NO4", high: str = "NO2") -> dict[str, float]:
    """The two prices in øre/kWh, and how much each part of the grid adds to the gap."""
    price = dict(proj.filter(størrelse="kraftpris").select("område", "verdi").iter_rows())
    rows = proj.filter(størrelse="flaskehalskomponent")
    out = dict.fromkeys(PARTS, 0.0)
    for area, pair, value in rows.select("område", "forutsetning", "verdi").iter_rows():
        out[part(pair)] += {high: value, low: -value}[area]
    return {"low": price[low], **out, "high": price[high]}
