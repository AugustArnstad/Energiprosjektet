"""Weather series for the website: wind on the continent and temperature in Norway.

Daily values are noisy, so charts show a trailing 7-day mean against the WMO climate
normal 1991-2020 (median and range of the same 7-day mean on the same day of the year).
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import plotly.graph_objects as go
import polars as pl
from IPython.display import Markdown

import _charts as charts
import _filling as fmt  # Norwegian number formatting

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed" / "weather"

NORMAL_YEARS = (1991, 2020)
WINDOW_DAYS = 7

SERIES = {
    "wind_de_north": "Nord-Tyskland og Nordsjøen",
    "temp_NO1": "NO1 Oslo",
    "temp_NO2": "NO2 Stavanger",
    "temp_NO3": "NO3 Trondheim",
    "temp_NO4": "NO4 Tromsø",
    "temp_NO5": "NO5 Bergen",
}
TEMPERATURE_SERIES = [s for s in SERIES if s.startswith("temp_")]

MONTH_TICKS = ["jan", "feb", "mar", "apr", "mai", "jun", "jul", "aug", "sep", "okt", "nov", "des"]
# Every year is drawn on the same (non-leap) dummy year, so the x-axis reads as months.
DUMMY_YEAR = 2001


def load() -> pl.DataFrame:
    """Daily values with a trailing 7-day mean and a leap-year-free day of year."""
    df = pl.concat([pl.read_parquet(p) for p in sorted(DATA_DIR.glob("*.parquet"))])
    doy = pl.col("date").dt.ordinal_day()
    after_feb = pl.col("date").dt.is_leap_year() & (doy > 59)
    return (
        df.sort("series", "date")
        .with_columns(
            mean_7d=pl.col("value").rolling_mean(WINDOW_DAYS).over("series"),
            year=pl.col("date").dt.year(),
            # 29 February shares a day with 28 February; later days shift back by one.
            day=pl.when(after_feb).then(doy - 1).otherwise(doy),
        )
        .drop_nulls("mean_7d")
    )


def normal(df: pl.DataFrame) -> pl.DataFrame:
    """Min, median and max of the 7-day mean per series and day of year, 1991-2020."""
    first, last = NORMAL_YEARS
    return (
        df.filter(pl.col("year").is_between(first, last))
        .group_by("series", "day")
        .agg(
            low=pl.col("mean_7d").min(),
            median=pl.col("mean_7d").median(),
            high=pl.col("mean_7d").max(),
        )
        .sort("series", "day")
    )


def _dummy_dates(days: pl.Series) -> list[dt.date]:
    start = dt.date(DUMMY_YEAR, 1, 1)
    return [start + dt.timedelta(days=d - 1) for d in days.to_list()]


def latest_status(df: pl.DataFrame, series: str) -> dict:
    """Latest 7-day mean, the normal for that day, and the date."""
    row = df.filter(pl.col("series") == series).sort("date").row(-1, named=True)
    norm = normal(df).filter((pl.col("series") == series) & (pl.col("day") == row["day"]))
    return {"date": row["date"], "mean_7d": row["mean_7d"], "normal": norm["median"].item()}


def season_chart(
    df: pl.DataFrame,
    series: list[str],
    *,
    y_title: str,
    unit: str,
    compact: bool = False,
) -> go.Figure:
    """This year and last year against the 1991-2020 normal; a dropdown if several series."""
    norm = normal(df)
    this_year = df["year"].max()
    hover = f"%{{y:.1f}} {unit}"
    fig = go.Figure()
    for i, s in enumerate(series):
        n = norm.filter(pl.col("series") == s)
        charts.add_season_band(
            fig,
            x=_dummy_dates(n["day"]),
            low=n["low"].to_list(),
            median=n["median"].to_list(),
            high=n["high"].to_list(),
            band_label="Spenn 1991–2020" if compact else "Laveste–høyeste, 1991–2020",
            hover_format=hover,
            visible=i == 0,
        )
        for year in (this_year - 1, this_year):
            y = df.filter((pl.col("series") == s) & (pl.col("year") == year)).sort("day")
            charts.add_year_line(
                fig,
                x=_dummy_dates(y["day"]),
                y=y["mean_7d"].to_list(),
                year=year,
                this_year=year == this_year,
                hover_format=hover,
                visible=i == 0,
            )
    if len(series) > 1:
        menu = charts.option_menu([SERIES[s] for s in series], 5)
        if compact:
            # Lift the menu above the two-row legend of the small panels.
            menu[0]["y"] = 1.3
            fig.update_layout(margin={"t": 110})
        fig.update_layout(updatemenus=menu)
    ticks = [dt.date(DUMMY_YEAR, m, 1) for m in range(1, 13)]
    return charts.style(
        fig,
        yaxis={"title": None if compact else y_title},
        xaxis={
            "tickvals": ticks,
            "ticktext": MONTH_TICKS,
            "hoverformat": "%d.%m",
            "range": [dt.date(DUMMY_YEAR, 1, 1), dt.date(DUMMY_YEAR, 12, 31)],
        },
        compact=compact,
    )


def status_line(df: pl.DataFrame, series: str, unit: str, prefix: str = "") -> Markdown:
    """E.g. "**8,1 m/s** siste 7 dager til 17. desember 2026, normalt 8,2 m/s".

    Returned as Markdown: Quarto shows plain strings from inline code literally.
    """
    s = latest_status(df, series)
    return Markdown(
        f"{prefix}**{fmt.number(s['mean_7d'])}&nbsp;{unit}** siste 7 dager til "
        f"{fmt.date(s['date'])}, normalt {fmt.number(s['normal'])}&nbsp;{unit}"
    )
