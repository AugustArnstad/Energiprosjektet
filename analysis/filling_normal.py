"""Reservoir filling against a normal that moves with time.

NVE's own normal is the median of the last 20 years. Over a long history that drifts: the
reservoirs are run differently now than in the 1990s. Here the normal for a week in year t is
the median filling for the same ISO week in the years t-4 ... t+4, leaving out year t itself
(so a dry year does not pull its own normal down). Near the ends of the data the window is
shorter; ``n_years`` says how many years went in.

Week 53 only exists in some years, so it borrows the normal of week 52.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
NVE_PATH = ROOT / "data" / "processed" / "nve_reservoir.parquet"
OUT_DIR = ROOT / "results" / "filling_normal"

HALF_WINDOW = 4  # years on each side
AREAS = ("NO", "NO1", "NO2", "NO3", "NO4", "NO5")


def moving_normal(nve: pl.DataFrame, half_window: int = HALF_WINDOW) -> pl.DataFrame:
    """One row per area and week with ``normal_ratio`` and ``deviation`` (both as ratios)."""
    weeks = nve.select("area", "iso_year", "iso_week", "week_end", "filling_ratio").with_columns(
        normal_week=pl.min_horizontal("iso_week", pl.lit(52))
    )
    others = weeks.filter(pl.col("iso_week") <= 52).select(
        "area",
        pl.col("iso_week").alias("normal_week"),
        pl.col("iso_year").alias("other_year"),
        pl.col("filling_ratio").alias("other_ratio"),
    )
    distance = (pl.col("other_year") - pl.col("iso_year")).abs()
    normal = (
        weeks.join(others, on=["area", "normal_week"])
        .filter(distance.is_between(1, half_window))
        .group_by("area", "iso_year", "iso_week")
        .agg(
            normal_ratio=pl.col("other_ratio").median(),
            n_years=pl.len(),
            first_year=pl.col("other_year").min(),
            last_year=pl.col("other_year").max(),
        )
    )
    return (
        weeks.drop("normal_week")
        .join(normal, on=["area", "iso_year", "iso_week"], how="left")
        .with_columns(deviation=pl.col("filling_ratio") - pl.col("normal_ratio"))
        .sort("area", "week_end")
    )


def main() -> pl.DataFrame:
    nve = pl.read_parquet(NVE_PATH).filter(pl.col("area").is_in(AREAS))
    result = moving_normal(nve)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    result.write_parquet(OUT_DIR / "weekly.parquet")
    print(f"filling_normal: {result.height} rows to {OUT_DIR}")
    return result


if __name__ == "__main__":
    main()
