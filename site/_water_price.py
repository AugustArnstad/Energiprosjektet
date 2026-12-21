"""Draft page utkast/sno-og-pris.qmd: how much the water and the snow go with the price in NO2.

Everything here comes from the weekly trend model (models/trends, results/trends/level_NO2). Its
target is asinh(price), which is a logarithm for all but the lowest prices, so a contribution c
is shown as 100 (exp(c) - 1) percent.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import polars as pl

import _charts as charts
import _events as ev
import _filling as fmt

RESULTS = Path(__file__).resolve().parent.parent / "results" / "trends" / "level_NO2"
WATER, SNOW = "#00957a", "#8a5fd0"  # checked for colour blindness, light and dark
PRICE = "#8a8a8a"
SHORT_EVENT_LABELS = {
    "nordlink-provedrift": "NordLink",
    "nsl-provedrift": "NSL",
    "russland-invaderer-ukraina": "Ukraina",
    "flytbasert-norden": "Flytbasert",
    "norgespris-innfort": "Norgespris",
}


def percent(contribution: pl.Expr) -> pl.Expr:
    return 100 * (contribution.exp() - 1)


def load() -> pl.DataFrame:
    """One row per week: price, price without the water and snow terms, and both terms in %."""
    c = pl.read_parquet(RESULTS / "components.parquet").sort("week")
    terms = {"water": "filling", "snow": "snow"}
    return c.select(
        "week",
        price=pl.col("y").sinh(),
        price_normal=(pl.col("y") - pl.col("filling_q50") - pl.col("snow_q50")).sinh(),
        **{
            f"{name}_{q}": percent(pl.col(f"{column}_{q}"))
            for name, column in terms.items()
            for q in ("q05", "q50", "q95")
        },
    )


def coefficients() -> dict:
    """Percent change in price per 10 percentage points more water or snow, and their ratio."""
    s = pl.read_csv(RESULTS / "summary.csv")
    mean = dict(zip(s["parameter"], s["mean"], strict=True))
    return {
        "water": 100 * (np.exp(mean["theta"]) - 1),
        "snow": 100 * (np.exp(mean["zeta"]) - 1),
        "ratio": 100 * mean["zeta"] / mean["theta"],
    }


def fitted_until() -> dt.date:
    """The last day the model has seen (the results are refitted by hand)."""
    last = json.loads((RESULTS / "meta.json").read_text())["last_week"]
    return dt.date.fromisoformat(last) + dt.timedelta(days=6)


def change(row: dict, name: str) -> str:
    """'omtrent 58 prosent høyere (45–72)' for one term in one week."""
    lo, mid, hi = (row[f"{name}_{q}"] for q in ("q05", "q50", "q95"))
    if lo < 0 < hi:
        return "omtrent som normalt"
    word = "høyere" if mid > 0 else "lavere"
    lo, hi = sorted((abs(lo), abs(hi)))
    return f"{abs(mid):.0f}&nbsp;prosent {word} ({lo:.0f}–{hi:.0f})"


def by_year(df: pl.DataFrame) -> dict:
    """Mean contribution of the two terms per year, in percent."""
    years = df.group_by(year=pl.col("week").dt.year()).agg(pl.col("water_q50", "snow_q50").mean())
    return {r["year"]: r for r in years.iter_rows(named=True)}


def _band(fig: go.Figure, df: pl.DataFrame, name: str, label: str, colour: str) -> None:
    r, g, b = (int(colour[i : i + 2], 16) for i in (1, 3, 5))
    weeks = df["week"].to_list()
    fig.add_scatter(
        x=weeks, y=df[f"{name}_q95"].to_list(), line={"width": 0}, mode="lines",
        hoverinfo="skip", showlegend=False, yaxis="y2",
    )  # fmt: skip
    fig.add_scatter(
        x=weeks, y=df[f"{name}_q05"].to_list(), line={"width": 0}, mode="lines", fill="tonexty",
        fillcolor=f"rgba({r},{g},{b},0.2)", hoverinfo="skip", showlegend=False, yaxis="y2",
    )  # fmt: skip
    fig.add_scatter(
        x=weeks, y=df[f"{name}_q50"].to_list(), mode="lines", line={"color": colour, "width": 2},
        name=label, yaxis="y2", hovertemplate="%{y:+.0f} %",
    )  # fmt: skip


def chart(df: pl.DataFrame) -> go.Figure:
    """Top: the price and the price without the two terms. Bottom: the two terms in percent."""
    fig = go.Figure()
    weeks = df["week"].to_list()
    fig.add_scatter(
        x=weeks, y=df["price"].to_list(), mode="lines", line={"color": PRICE, "width": 1.5},
        name="Ukepris", hovertemplate="%{y:.0f} EUR/MWh",
    )  # fmt: skip
    fig.add_scatter(
        x=weeks, y=df["price_normal"].to_list(), mode="lines",
        line={"color": charts.THIS_YEAR, "width": 2, "dash": "dot"},
        name="Modell: med normalt vann og normal snø", hovertemplate="%{y:.0f} EUR/MWh",
    )  # fmt: skip
    _band(fig, df, "water", "Modell: vannet i magasinene", WATER)
    _band(fig, df, "snow", "Modell: snø og grunnvann", SNOW)

    events = {e["id"]: e["dato"] for e in ev.load().iter_rows(named=True)}
    for i, (key, label) in enumerate(SHORT_EVENT_LABELS.items()):
        fig.add_vline(x=events[key], line={"color": PRICE, "width": 1, "dash": "dot"})
        fig.add_annotation(
            x=events[key], y=1 + 0.03 * (i % 3), yref="paper", yanchor="bottom", text=label,
            showarrow=False, font={"size": 11},
        )  # fmt: skip

    first, last = weeks[0], weeks[-1] + dt.timedelta(days=21)

    def view(start: dt.date) -> dict:
        """The price axis follows the period: 2022 would otherwise flatten every other year."""
        top = df.filter(pl.col("week") >= start).select(pl.max_horizontal("price", "price_normal"))
        return {
            "xaxis.range": [str(start), str(last)],
            "yaxis.range": [min(0, df["price"].min()), 1.05 * top.to_series().max()],
        }

    buttons = [
        {"label": label, "method": "relayout", "args": [view(start)]}
        for label, start in (
            ("Alle år", first),
            ("Siste 5 år", last - dt.timedelta(days=5 * 365)),
            ("Siste 2 år", last - dt.timedelta(days=2 * 365)),
        )
    ]
    charts.style(
        fig,
        yaxis={"title": "EUR/MWh", "domain": [0.47, 1], "rangemode": "tozero"},
        xaxis={"range": [str(first), str(last)], "anchor": "y2", "hoverformat": "Uka fra %d.%m.%Y"},
    )
    return fig.update_layout(
        height=720,
        margin={"t": 130, "b": 130},
        hoversubplots="axis",
        # Below the chart: above it, the legend and the buttons collide on a phone
        legend={"y": -0.09, "yanchor": "top", "traceorder": "normal"},
        yaxis2={
            "title": "Bidrag til prisen", "domain": [0, 0.41], "ticksuffix": " %",
            "showgrid": True, "gridcolor": charts.GRID, "zeroline": True, "zerolinecolor": PRICE,
        },
        updatemenus=[
            {"type": "buttons", "direction": "right", "buttons": buttons, "x": 1,
             "xanchor": "right", "y": 1.13, "yanchor": "bottom", "showactive": True}
        ],
    )  # fmt: skip


def updated() -> str:
    return fmt.date(fitted_until())
