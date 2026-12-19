"""Data, numbers and charts for the reservoir filling page (fyllingsgrad.qmd).

The leading underscore stops Quarto from treating this file as a page.
All text returned from here is Norwegian, since it ends up on the website.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "nve_reservoir.parquet"

AREAS = {
    "NO": "Hele landet",
    "NO1": "NO1 Øst-Norge",
    "NO2": "NO2 Sørvest-Norge",
    "NO3": "NO3 Midt-Norge",
    "NO4": "NO4 Nord-Norge",
    "NO5": "NO5 Vest-Norge",
}
DEFAULT_AREA = "NO"

# SSB, ssb.no/elektrisitet, table 7: gross consumption (bruttoforbruk) 2025 = 138 993 GWh.
CONSUMPTION_TWH = 139.0
CONSUMPTION_YEAR = 2025
# SSB: average household electricity use 2024, excluding cabins, incl. home EV charging.
HOUSEHOLD_KWH = 14_700
HOUSEHOLD_YEAR = 2024

MONTHS = [
    "januar", "februar", "mars", "april", "mai", "juni",
    "juli", "august", "september", "oktober", "november", "desember",
]  # fmt: skip


# --- Loading and formatting -----------------------------------------------------------


def load() -> pl.DataFrame:
    return pl.read_parquet(DATA_PATH).filter(pl.col("area").is_in(list(AREAS)))


def number(x: float, decimals: int = 1) -> str:
    """Norwegian number formatting: decimal comma, minus sign, space as thousands separator."""
    text = f"{x:,.{decimals}f}".replace(",", " ").replace(".", ",")
    return text.replace("-", "−")


def percent(ratio: float) -> str:
    return f"{number(100 * ratio)}&nbsp;%"  # HTML non-breaking space: keeps "%" on the line


def points(deviation: float) -> str:
    """A difference in filling ratio, in percentage points, with an explicit sign."""
    sign = "+" if deviation > 0 else ""
    return f"{sign}{number(100 * deviation)} prosentpoeng"


def date(d: dt.date) -> str:
    return f"{d.day}. {MONTHS[d.month - 1]} {d.year}"


# --- Numbers for the text ------------------------------------------------------------


def latest(df: pl.DataFrame) -> pl.DataFrame:
    """The most recent week, one row per area, in the order of AREAS."""
    last_week = df["week_end"].max()
    order = pl.DataFrame({"area": list(AREAS), "order": range(len(AREAS))})
    return df.filter(pl.col("week_end") == last_week).join(order, on="area").sort("order")


def latest_row(df: pl.DataFrame, area: str) -> dict:
    """The most recent week for one area, as a dict of column -> value."""
    return latest(df).filter(pl.col("area") == area).row(0, named=True)


def status_table(df: pl.DataFrame) -> str:
    """Markdown table: filling now, normal for the week, and deviation, per area."""
    lines = [
        "| Område | Fyllingsgrad | Normalt for uka | Avvik | Mot de siste 20 årene |",
        "|:--|--:|--:|--:|:--|",
    ]
    for row in latest(df).iter_rows(named=True):
        if row["filling_ratio"] < row["min_ratio_20y"]:
            context = "Under laveste"
        elif row["filling_ratio"] > row["max_ratio_20y"]:
            context = "Over høyeste"
        else:
            context = "Innenfor"
        lines.append(
            f"| {AREAS[row['area']]} | {percent(row['filling_ratio'])} "
            f"| {percent(row['median_ratio_20y'])} | {points(row['deviation_from_median'])} "
            f"| {context} |"
        )
    return "\n".join(lines)


def one_point_table(df: pl.DataFrame) -> str:
    """Markdown table: how much energy 1 percentage point is in each area."""
    lines = [
        "| Område | Magasinkapasitet | 1 prosentpoeng | 10 prosentpoeng |",
        "|:--|--:|--:|--:|",
    ]
    for row in latest(df).iter_rows(named=True):
        capacity = row["capacity_twh"]
        lines.append(
            f"| {AREAS[row['area']]} | {number(capacity)} TWh "
            f"| {number(capacity / 100, 2)} TWh | {number(capacity / 10)} TWh |"
        )
    return "\n".join(lines)


def national_point_twh(df: pl.DataFrame) -> float:
    return latest(df).filter(pl.col("area") == "NO")["capacity_twh"].item() / 100


def point_in_days(df: pl.DataFrame) -> float:
    """1 percentage point nationally, in days of Norway's average consumption."""
    return national_point_twh(df) / (CONSUMPTION_TWH / 365)


def point_in_households(df: pl.DataFrame) -> float:
    """1 percentage point nationally, in households' annual consumption."""
    return national_point_twh(df) * 1e9 / HOUSEHOLD_KWH


# --- Charts --------------------------------------------------------------------------

PLOTLY_CONFIG = charts.PLOTLY_CONFIG


def season_chart(
    df: pl.DataFrame, areas: list[str] | None = None, compact: bool = False
) -> go.Figure:
    """Filling this year and last year by ISO week, against the 20-year min/median/max.

    With several areas, a dropdown picks which one is shown.
    """
    areas = areas or list(AREAS)
    this_year = latest(df)["iso_year"].max()
    fig = go.Figure()
    for area in areas:
        a = df.filter(pl.col("area") == area)
        stats = a.unique("iso_week").sort("iso_week")
        visible = area == (DEFAULT_AREA if DEFAULT_AREA in areas else areas[0])
        charts.add_season_band(
            fig,
            x=stats["iso_week"].to_list(),
            low=stats["min_ratio_20y"].to_list(),
            median=stats["median_ratio_20y"].to_list(),
            high=stats["max_ratio_20y"].to_list(),
            band_label="Spenn, 20 år" if compact else "Laveste–høyeste, siste 20 år",
            hover_format="%{y:.1%}",
            visible=visible,
        )
        for year in (this_year - 1, this_year):
            y = a.filter(pl.col("iso_year") == year).sort("iso_week")
            charts.add_year_line(
                fig,
                x=y["iso_week"].to_list(),
                y=y["filling_ratio"].to_list(),
                year=year,
                this_year=year == this_year,
                hover_format="%{y:.1%}",
                visible=visible,
            )

    if len(areas) > 1:
        labels = [AREAS[a] for a in areas]
        fig.update_layout(
            updatemenus=charts.option_menu(labels, 5, active=areas.index(DEFAULT_AREA))
        )
    return charts.style(
        fig,
        yaxis={
            "title": None if compact else "Fyllingsgrad",
            "tickformat": ".0%",
            "range": [0, 1.02],
        },
        xaxis={"title": "Uke", "range": [1, 53], "dtick": 4},
        compact=compact,
    )


def deviation_chart(df: pl.DataFrame) -> go.Figure:
    """Deviation from the 20-year median over time, in percentage points."""
    fig = go.Figure()
    for area in AREAS:
        a = df.filter(pl.col("area") == area).sort("week_end")
        fig.add_trace(
            go.Scatter(
                x=a["week_end"].to_list(), y=(100 * a["deviation_from_median"]).to_list(),
                mode="lines", line={"color": charts.THIS_YEAR, "width": 1.5},
                name="Avvik fra normalen", showlegend=False,
                hovertemplate="%{y:+.1f} prosentpoeng<extra></extra>",
                visible=area == DEFAULT_AREA,
            )
        )  # fmt: skip
    fig.add_hline(y=0, line={"color": charts.MEDIAN, "width": 1})
    labels = list(AREAS.values())
    fig.update_layout(
        updatemenus=charts.option_menu(labels, 1, active=list(AREAS).index(DEFAULT_AREA))
    )
    return charts.style(
        fig,
        yaxis={"title": "Prosentpoeng fra normalen", "zeroline": False},
        xaxis={
            "title": None,
            "hoverformat": "%d.%m.%Y",
            "rangeselector": {
                "buttons": [
                    {"count": 5, "label": "5 år", "step": "year", "stepmode": "backward"},
                    {"count": 10, "label": "10 år", "step": "year", "stepmode": "backward"},
                    {"label": "Alt", "step": "all"},
                ],
                "x": 0,
                "y": 1.15,
                "yanchor": "bottom",
            },
        },
    )
