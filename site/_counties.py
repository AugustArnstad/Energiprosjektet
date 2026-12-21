"""Figures and numbers for the page Strømprisen der du bor: what households pay per county
(SSB table 11011), in the money of the last year."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts

PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "county_prices.parquet"

# One county per part of the country gets a colour and a label; the rest are grey.
HIGHLIGHT = {
    "Rogaland": "#f47230", "Oslo": "#257de0", "Vestland": "#00a383", "Trøndelag": "#c98500",
    "Nordland": "#7a4fb5",
}  # fmt: skip
OTHER = "rgba(128, 128, 128, 0.40)"
POWER, GRID, TAXES = "#a991d4", "#257de0", "#9aa3ad"
UP, DOWN = "#f47230", "#257de0"
BEFORE = (2015, 2019)


def number(x: float, decimals: int = 0) -> str:
    return f"{x:.{decimals}f}".replace(".", ",").replace("-", "−")


def load() -> pl.DataFrame:
    """Prices as SSB reports them, and ``*_real`` in the money of the last year."""
    parts = ["power", "grid", "taxes", "support", "total"]
    return pl.read_parquet(PATH).with_columns((pl.col(parts) / pl.col("cpi")).name.suffix("_real"))


def spread(df: pl.DataFrame) -> pl.DataFrame:
    """Difference between the dearest and the cheapest county per year, power price only."""
    return (
        df.filter(pl.col("county") != "Norge")
        .group_by("year")
        .agg(spread=pl.col("power").max() - pl.col("power").min())
        .sort("year")
    )


def change(df: pl.DataFrame) -> pl.DataFrame:
    """Total price now against the average of 2015-2019, real, in percent."""
    before = (
        df.filter(pl.col("year").is_between(*BEFORE))
        .group_by("county")
        .agg(before=pl.col("total_real").mean())
    )
    return (
        df.filter(pl.col("year") == df["year"].max(), pl.col("county") != "Norge")
        .join(before, on="county")
        .with_columns(change=100 * (pl.col("total_real") / pl.col("before") - 1))
        .sort("change")
    )


def value(df: pl.DataFrame, county: str, column: str, year: int | None = None) -> float:
    year = year or df["year"].max()
    return df.filter(county=county, year=year)[column].item()


def power_chart(df: pl.DataFrame) -> go.Figure:
    last = df["year"].max()
    fig = go.Figure()
    grey = [c for c in df["county"].unique().sort() if c not in {*HIGHLIGHT, "Norge"}]
    for county in [*grey, *HIGHLIGHT]:
        rows = df.filter(county=county).sort("year")
        colour = HIGHLIGHT.get(county)
        fig.add_trace(
            go.Scatter(
                x=rows["year"], y=rows["power_real"], mode="lines", name=county,
                line={"color": colour or OTHER, "width": 3 if colour else 1.2},
                hovertemplate=f"{county}, %{{x}}: %{{y:.0f}} øre/kWh<extra></extra>",
            )
        )  # fmt: skip
        if colour:
            # Oslo and Rogaland end 1 øre apart, so move their labels away from each other.
            shift = {"Rogaland": 8, "Oslo": -8}.get(county, 0)
            fig.add_annotation(
                x=last, y=rows["power_real"][-1], text=f"<b>{county}</b>", showarrow=False,
                xanchor="left", xshift=8, yshift=shift, font={"color": colour},
            )  # fmt: skip
    charts.style(
        fig,
        yaxis={"title": {"text": f"Øre/kWh, {last}-kroner"}, "rangemode": "tozero"},
        xaxis={"dtick": 2, "tick0": 2009, "range": [df["year"].min() - 0.3, last + 0.3]},
        legend=False,
    )
    fig.update_layout(height=500, hovermode="closest", margin={"r": 100, "t": 20})
    return fig


def parts_chart(df: pl.DataFrame) -> go.Figure:
    last = df["year"].max()
    rows = df.filter(pl.col("year") == last, pl.col("county") != "Norge").sort("total")
    fig = go.Figure()
    for column, label, colour in (
        ("power", "Strømmen", POWER), ("grid", "Nettleie", GRID), ("taxes", "Avgifter", TAXES),
    ):  # fmt: skip
        fig.add_trace(
            go.Bar(
                x=rows[column], y=rows["county"], orientation="h", name=label,
                marker={"color": colour, "line": {"color": "white", "width": 1}},
                hovertemplate=f"{label}: %{{x:.0f}} øre<extra>%{{y}}</extra>",
            )
        )  # fmt: skip
    for county, total in rows.select("county", "total").iter_rows():
        fig.add_annotation(
            x=total, y=county, text=f"<b>{number(total)}</b>", showarrow=False,
            xanchor="left", xshift=6,
        )  # fmt: skip
    fig.update_layout(margin={"l": 130, "r": 40})
    charts.style(
        fig, xaxis={"title": {"text": f"Øre/kWh i {last}"}, "range": [0, 205]},
        yaxis={"showgrid": False, "ticks": "", "showline": False},
    )  # fmt: skip
    fig.update_layout(
        barmode="stack", height=560, hovermode="closest", bargap=0.3,
        legend={"traceorder": "normal"},
    )  # fmt: skip
    return fig


def change_chart(df: pl.DataFrame) -> go.Figure:
    rows = change(df)
    fig = go.Figure(
        go.Bar(
            x=rows["change"], y=rows["county"], orientation="h",
            marker={"color": [UP if v > 0 else DOWN for v in rows["change"]]},
            text=[("+" if v > 0 else "") + number(v) + " %" for v in rows["change"]],
            textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %{x:+.0f} %<extra></extra>",
        )
    )  # fmt: skip
    fig.add_vline(x=0, line={"color": "#888888", "width": 1})
    fig.update_layout(margin={"l": 130, "t": 20})
    charts.style(
        fig, xaxis={"visible": False, "range": [-45, 58]},
        yaxis={"showgrid": False, "ticks": "", "showline": False}, legend=False,
    )  # fmt: skip
    fig.update_layout(height=500, hovermode="closest", bargap=0.3)
    return fig
