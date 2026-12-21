"""How prices move through the day, month by month since 2015. Data only, no model.

From the hourly prices in data/processed/prices/hourly (quarter-hours averaged to hours from
October 2025), in Norwegian local time:

- **Profile:** for each zone, month and hour of the day, the mean price in that hour divided by
  the month's mean price. 1.2 means the hour was 20 % dearer than the month's average. Months
  with a mean below ``MIN_LEVEL`` are left out: the ratio is meaningless near zero.
- **Flexibility:** for each day, the mean price minus the mean of its four cheapest hours;
  per month, the sum of that over the month's sum of daily means. "Moving use to the four
  cheapest hours was X % cheaper than the day's average." Also in EUR/MWh.
- **Swing:** the dearest minus the cheapest hour of the day, mean over the month's days.
- **Co-movement:** correlation between NO2 and DE over the hours of a day, median over the
  month's days. It says how alike the daily patterns are, not how alike the prices are.
- **Negative hours:** share of hours with a price below zero.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
HOURLY_DIR = ROOT / "data" / "processed" / "prices" / "hourly"
OUT_DIR = ROOT / "results" / "daily_profile"

ZONES = ("NO2", "DE")
MIN_LEVEL = 10.0  # EUR/MWh: below this the profile ratio is left out
CHEAP_HOURS = 4


def with_local_time(df: pl.DataFrame) -> pl.DataFrame:
    """Add the Oslo date, hour of day and month to rows with a UTC ``time_utc``."""
    local = pl.col("time_utc").dt.convert_time_zone("Europe/Oslo")
    return df.with_columns(
        date=local.dt.date(), hour=local.dt.hour(), month=local.dt.date().dt.truncate("1mo")
    )


def load_hourly() -> pl.DataFrame:
    df = pl.concat([pl.read_parquet(p) for p in sorted(HOURLY_DIR.glob("*.parquet"))])
    return with_local_time(df.filter(pl.col("zone").is_in(ZONES)))


def profile(hourly: pl.DataFrame) -> pl.DataFrame:
    """Mean price per zone, month and hour, and its ratio to the month's mean."""
    month_mean = hourly.group_by("zone", "month").agg(month_mean=pl.col("price").mean())
    return (
        hourly.group_by("zone", "month", "hour")
        .agg(price=pl.col("price").mean())
        .join(month_mean, on=["zone", "month"])
        .with_columns(
            ratio=pl.when(pl.col("month_mean") >= MIN_LEVEL).then(
                pl.col("price") / pl.col("month_mean")
            )
        )
        .sort("zone", "month", "hour")
    )


def monthly(hourly: pl.DataFrame) -> pl.DataFrame:
    """Per zone and month: flexibility gain and share of negative hours."""
    days = hourly.group_by("zone", "month", "date").agg(
        day_mean=pl.col("price").mean(),
        cheap_mean=pl.col("price").sort().head(CHEAP_HOURS).mean(),
        swing=pl.col("price").max() - pl.col("price").min(),
        negative=(pl.col("price") < 0).sum(),
        hours=pl.len(),
    )
    return (
        days.group_by("zone", "month")
        .agg(
            month_mean=pl.col("day_mean").mean(),
            saving_eur=(pl.col("day_mean") - pl.col("cheap_mean")).mean(),
            saving=(pl.col("day_mean") - pl.col("cheap_mean")).sum() / pl.col("day_mean").sum(),
            swing_eur=pl.col("swing").mean(),
            negative_share=pl.col("negative").sum() / pl.col("hours").sum(),
            days=pl.len(),
        )
        .with_columns(saving=pl.when(pl.col("month_mean") >= MIN_LEVEL).then(pl.col("saving")))
        .sort("zone", "month")
    )


def comovement(hourly: pl.DataFrame) -> pl.DataFrame:
    """Median over the month's days of the within-day correlation between NO2 and DE."""
    wide = hourly.pivot(on="zone", index=["time_utc", "date", "month"], values="price")
    return (
        wide.drop_nulls(["NO2", "DE"])
        .group_by("month", "date")
        .agg(corr=pl.corr("NO2", "DE"))
        .with_columns(corr=pl.col("corr").fill_nan(None))  # a day with a constant price
        .group_by("month")
        .agg(corr_DE=pl.col("corr").median())
        .sort("month")
    )


def main() -> tuple[pl.DataFrame, pl.DataFrame]:
    hourly = load_hourly()
    prof = profile(hourly)
    months = monthly(hourly).join(comovement(hourly), on="month", how="left")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prof.write_parquet(OUT_DIR / "profile.parquet")
    months.write_parquet(OUT_DIR / "monthly.parquet")
    print(f"daily_profile: {months.height} zone-months to {OUT_DIR}")
    return prof, months


if __name__ == "__main__":
    main()
