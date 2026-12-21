"""The five Norwegian price areas side by side (section on pris.qmd).

Data from ingest/hvakosterstrommen.py: hourly day-ahead prices since December 2021, in
øre/kWh without VAT. Descriptive only: nothing here says why the areas differ.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts
import _filling as fmt

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed" / "prices_no"

# The three southern areas are shades of blue, since they mostly move together; the middle and
# the north have their own colours. NO2 keeps the blue it has on the rest of the page.
ZONES = {
    "NO1": ("Øst", "#86b8f2"),
    "NO5": ("Vest", "#1f9bb5"),
    "NO2": ("Sørvest", "#257de0"),
    "NO3": ("Midt", "#c98500"),
    "NO4": ("Nord", "#d6457a"),
}
# Small differences are common in every hour after flow-based market coupling (October 2024),
# so "about the same price" means less than this.
SAME_ORE = 5


def load() -> pl.DataFrame:
    """Hourly prices with the Norwegian date. One row per zone and hour."""
    df = pl.concat([pl.read_parquet(p) for p in sorted(DATA_DIR.glob("*.parquet"))])
    local = pl.col("time_utc").dt.convert_time_zone("Europe/Oslo")
    return df.with_columns(date=local.dt.date(), year=local.dt.year()).sort("zone", "time_utc")


def last_day(df: pl.DataFrame) -> dt.date:
    """The last day with prices in all five areas."""
    days = df.group_by("date").agg(pl.col("zone").n_unique())
    return days.filter(pl.col("zone") == len(ZONES))["date"].max()


def mean(df: pl.DataFrame, zone: str, first: dt.date, last: dt.date) -> float:
    rows = df.filter(pl.col("zone") == zone, pl.col("date").is_between(first, last))
    return rows["ore_kwh"].mean()


def year_mean(df: pl.DataFrame, zone: str, year: int) -> float:
    return mean(df, zone, dt.date(year, 1, 1), dt.date(year, 12, 31))


def same_price_share(df: pl.DataFrame, zones: list[str], year: int) -> float:
    """Share of hours in ``year`` where ``zones`` are less than SAME_ORE apart, in percent."""
    wide = (
        df.filter(pl.col("zone").is_in(zones), pl.col("year") == year)
        .pivot(on="zone", index="time_utc", values="ore_kwh")
        .drop_nulls()
    )
    return 100 * (wide[zones].max_horizontal() - wide[zones].min_horizontal() < SAME_ORE).mean()


def table(df: pl.DataFrame, day_label: str) -> str:
    """Markdown table: the last day, the last 30 days, and this year against last year."""
    last = last_day(df)
    year_start = dt.date(last.year, 1, 1)
    day_last_year = last.replace(
        year=last.year - 1, day=min(last.day, 28 if last.month == 2 else 31)
    )
    n = fmt.number
    lines = [
        f"| Område | {day_label.capitalize()} | Siste 30 dager | Hittil i {last.year} "
        f"| Samme tid i {last.year - 1} |",
        "|:--|--:|--:|--:|--:|",
    ]
    for zone in sorted(ZONES):
        values = [
            mean(df, zone, last, last),
            mean(df, zone, last - dt.timedelta(days=29), last),
            mean(df, zone, year_start, last),
            mean(df, zone, year_start.replace(year=last.year - 1), day_last_year),
        ]
        cells = " | ".join(f"{n(v, 0)} øre" for v in values)
        lines.append(f"| {fmt.AREAS[zone]} | {cells} |")
    return "\n".join(lines)


def _spread_labels(values: dict[str, float], gap: float) -> dict[str, float]:
    """Move labels apart so that none are closer than ``gap``, keeping their order."""
    order = sorted(values, key=values.get)
    placed = [values[z] for z in order]
    for _ in range(200):
        moved = False
        for i in range(len(placed) - 1):
            overlap = gap - (placed[i + 1] - placed[i])
            if overlap > 1e-9:
                placed[i] -= overlap / 2
                placed[i + 1] += overlap / 2
                moved = True
        if not moved:
            break
    return dict(zip(order, placed, strict=True))


def monthly(df: pl.DataFrame) -> pl.DataFrame:
    return (
        df.group_by("zone", month=pl.col("date").dt.truncate("1mo"))
        .agg(price=pl.col("ore_kwh").mean())
        .sort("zone", "month")
    )


def monthly_chart(df: pl.DataFrame) -> go.Figure:
    """Monthly mean price in the five areas, named at the end of the lines."""
    m = monthly(df)
    fig = go.Figure()
    ends = {}
    for zone, (name, colour) in ZONES.items():
        rows = m.filter(pl.col("zone") == zone)
        ends[zone] = rows["price"][-1]
        fig.add_trace(
            go.Scatter(
                x=rows["month"].to_list(), y=rows["price"].to_list(), mode="lines",
                line={"color": colour, "width": 2.5}, name=f"{zone} {name}",
                hovertemplate="%{y:.0f} øre",
            )
        )  # fmt: skip
    top = m["price"].max()
    for zone, y in _spread_labels(ends, gap=0.055 * top).items():
        name, colour = ZONES[zone]
        fig.add_annotation(
            x=1, xref="paper", y=y, text=f"<b>{zone} {name}</b>", showarrow=False,
            xanchor="left", xshift=6, font={"color": colour},
        )  # fmt: skip
    charts.style(
        fig,
        yaxis={"title": "Månedssnitt (øre/kWh)", "rangemode": "tozero"},
        xaxis={
            "hoverformat": "%m.%Y",
            "range": [m["month"].min(), m["month"].max()],
            "dtick": "M12", "tick0": "2022-01-01", "tickformat": "%Y",
        },
        legend=False,
    )  # fmt: skip
    return fig.update_layout(height=500, margin={"r": 105, "t": 20})
