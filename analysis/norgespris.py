"""Do homes with Norgespris use more electricity than before, compared with homes without it?

Question: did electricity use in homes that ordered Norgespris (from 1 October 2025) change
in a different way from use in similar homes that did not?

Method, for each price area (NO1, NO2, NO5) and size group on its own:
1. Take the daily ratio of use per home, "ordered" divided by "not ordered". Everything the
   groups share (calendar, most of the weather, general trends) drops out.
2. Fit log(ratio) on the first year (October 2023 to September 2024) with a level per
   calendar month, heating degrees, heating degrees squared and weekend. This captures that
   the groups react differently to cold and season.
3. Predict the ratio for every later day. The gap is how far the actual ratio is above it.

The second winter (2024/25) came before the scheme and is not used in the fit. It is a
placebo: a gap there would mean that the method finds differences that Norgespris cannot
explain.

Limits: people chose Norgespris themselves, and those without it still had the spot price
with support. The gap is a difference between groups, not proof of cause. The data cover
southern Norway and homes where the customer did not change (see ``ingest/elhub.py``).
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed" / "elhub"
WEATHER = ROOT / "data" / "processed" / "weather"

BASE_END = dt.date(2024, 9, 30)
START = dt.date(2025, 10, 1)  # Norgespris takes effect
HEATING_BASE = 17.0  # degrees C; below this, homes are assumed to need heating
WINTERS = {
    "placebo": (dt.date(2024, 10, 1), dt.date(2025, 4, 30)),
    "norgespris": (START, dt.date(2026, 4, 30)),
}
WINTER_MONTHS = [11, 12, 1, 2, 3]  # for the pattern over the day


def _design(dates: pl.Series, temp: np.ndarray) -> np.ndarray:
    month = dates.dt.month().to_numpy()
    heating = np.clip(HEATING_BASE - temp, 0, None)
    weekend = (dates.dt.weekday() >= 6).to_numpy().astype(float)
    levels = [(month == m).astype(float) for m in range(1, 13)]
    return np.column_stack([*levels, heating, heating**2, weekend])


def gap_one_cell(ordered: pl.DataFrame, other: pl.DataFrame) -> pl.DataFrame:
    """Gap in percent per day. Both tables: date, kwh (per home); ``ordered`` also has temp."""
    df = ordered.join(other.select("date", other_kwh="kwh"), on="date").sort("date")
    y = (df["kwh"] / df["other_kwh"]).log().to_numpy()
    x = _design(df["date"], df["temp"].to_numpy())
    fit = (df["date"] <= BASE_END).to_numpy()
    coef, *_ = np.linalg.lstsq(x[fit], y[fit], rcond=None)
    return df.with_columns(gap=pl.Series(100 * np.expm1(y - x @ coef)))


def daily_gaps(daily: pl.DataFrame, temperature: pl.DataFrame) -> pl.DataFrame:
    """The gap for every area, size, order status and day."""
    df = daily.join(temperature, on=["area", "date"])
    if df.height != daily.height:
        raise ValueError("temperature is missing for some days")
    parts = []
    for _, cell in df.group_by("area", "size", maintain_order=True):
        other = cell.filter(status="none")
        for status in ("early", "late"):
            gaps = gap_one_cell(cell.filter(status=status), other)
            parts.append(gaps.select("date", "area", "size", "status", "homes", "kwh", "gap"))
    return pl.concat(parts)


def weighted(gaps: pl.DataFrame, by: list[str]) -> pl.DataFrame:
    """Average gap, where each home counts by how much it uses."""
    use = pl.col("kwh") * pl.col("homes")
    return gaps.group_by(by).agg(gap=(pl.col("gap") * use).sum() / use.sum()).sort(by)


def monthly(gaps: pl.DataFrame) -> pl.DataFrame:
    """Gap per area and month, after the year used in the fit."""
    later = gaps.filter(pl.col("date") > BASE_END)
    return weighted(later.with_columns(month=pl.col("date").dt.truncate("1mo")), ["area", "month"])


def winter(gaps: pl.DataFrame, name: str, by: list[str] | None = None) -> pl.DataFrame:
    rows = gaps.filter(pl.col("date").is_between(*WINTERS[name]))
    return weighted(rows.with_columns(winter=pl.lit(name)), ["winter", *(by or [])])


def extra_twh(gaps: pl.DataFrame) -> float:
    """The gap in the Norgespris winter as TWh, for the homes in the data."""
    rows = gaps.filter(pl.col("date").is_between(*WINTERS["norgespris"]))
    use = pl.col("kwh") * pl.col("homes")
    return rows.select((use * (1 - 1 / (1 + pl.col("gap") / 100))).sum()).item() / 1e9


def by_hour(hourly: pl.DataFrame) -> pl.DataFrame:
    """Change in the ratio per hour of the day, November-March, against winter 2023/24.

    Not adjusted for temperature; ``placebo`` shows how much that matters.
    """
    month = pl.col("month")
    season = (month.dt.offset_by("-9mo").dt.year()).alias("winter")
    cell = ["area", "size", "hour", "winter"]
    df = (
        hourly.filter(month.dt.month().is_in(WINTER_MONTHS))
        .with_columns(season)
        .group_by(*cell, "status")
        .agg(pl.col("kwh").mean(), pl.col("homes").max())
    )
    other = df.filter(status="none").select(*cell, other_kwh="kwh")
    df = (
        df.filter(pl.col("status") != "none")
        .join(other, on=cell)
        .with_columns(ratio=pl.col("kwh") / pl.col("other_kwh"))
    )
    key = ["area", "size", "hour", "status"]
    base = df.filter(winter=2023).select(*key, base="ratio")
    names = {2024: "placebo", 2025: "norgespris"}
    later = df.filter(pl.col("winter") > 2023).join(base, on=key)
    later = later.with_columns(
        gap=100 * (pl.col("ratio") / pl.col("base") - 1),
        winter=pl.col("winter").replace_strict(names, return_dtype=pl.String),
    )
    return weighted(later, ["winter", "hour"])


def temperature() -> pl.DataFrame:
    weather = pl.read_parquet(WEATHER / "*.parquet")
    return weather.filter(pl.col("series").str.starts_with("temp_NO")).select(
        "date", area=pl.col("series").str.strip_prefix("temp_"), temp="value"
    )


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    """Daily gaps, and the pattern over the day."""
    gaps = daily_gaps(pl.read_parquet(DATA / "norgespris_daily.parquet"), temperature())
    return gaps, by_hour(pl.read_parquet(DATA / "norgespris_hourly.parquet"))
