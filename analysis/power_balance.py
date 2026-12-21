"""How often would Norway run a yearly deficit, for a given surplus in a normal year?

A forecast such as "4 TWh in 2030" is for a year with normal weather. Real years differ. Here
the spread is taken from SSB's own numbers: each year's surplus minus the median surplus of
the four years before and after (leaving out the year itself, same idea as filling_normal).
Adding those deviations to a normal-year surplus gives one outcome per historical year, and
the share below zero is the share of years with net import.

No model is fitted. Assumptions, stated on the page: future years vary as much as 1990-2025
did, and the deviation does not depend on the level. The deviations are not only weather
(prices and use of the reservoirs matter too). As a check, NVE's figure 42 (report 17/2026,
p. 44) shows 6 deficits in 30 weather years at a surplus of 8 TWh.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
BALANCE_PATH = ROOT / "data" / "processed" / "power_balance.parquet"
HALF_WINDOW = 4  # years on each side


def deviations(balance: pl.DataFrame, half_window: int = HALF_WINDOW) -> pl.DataFrame:
    """One row per year: ``deviation_twh`` from the median of the neighbouring years."""
    years = balance.select("year", "surplus_twh")
    others = years.rename({"year": "other_year", "surplus_twh": "other"})
    normal = (
        years.join(others, how="cross")
        .filter((pl.col("other_year") - pl.col("year")).abs().is_between(1, half_window))
        .group_by("year")
        .agg(typical_twh=pl.col("other").median(), n_years=pl.len())
    )
    return (
        years.join(normal, on="year")
        .with_columns(deviation_twh=pl.col("surplus_twh") - pl.col("typical_twh"))
        .sort("year")
    )


def deficit_years(dev: pl.DataFrame, normal_surplus: float) -> int:
    """Number of historical years that would give a deficit around ``normal_surplus``."""
    return int((dev["deviation_twh"] + normal_surplus < 0).sum())


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    balance = pl.read_parquet(BALANCE_PATH)
    return balance, deviations(balance)
