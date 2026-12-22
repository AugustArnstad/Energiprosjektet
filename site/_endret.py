"""Trend figures for «Hva har endret seg?» (endret.qmd).

- ``fingerprint_chart``: when in the day power is dear, month by month (heat maps).
- ``underlying_chart``: Model. The underlying price level from the trend model (models/trends),
  with season, water and short-run noise taken out.

Prices: NO1–NO5 from December 2021 (hvakosterstrommen.no), NO2 before that from Energy-Charts
(CC BY 4.0) converted to øre/kWh with Norges Bank's daily rate. Descriptive only.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import _spot
import _zones as z
import numpy as np
import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

import _charts as charts
import _events as ev

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
TRENDS = ROOT / "results" / "trends"
ZONES = ["NO2", "NO1", "NO5", "NO3", "NO4"]  # NO2 first: the only one with prices since 2015
BEFORE = (2015, 2019)


def zone_label(zone: str) -> str:
    return f"{zone} {z.ZONES[zone][0]}"


def hourly() -> pl.DataFrame:
    """zone, local time, øre/kWh. NO2 from 2015, the others from December 2021."""
    no = _spot._hourly_no().select("zone", "local", ore="ore_kwh")
    ec = _spot._read_dir(PROCESSED / "prices" / "hourly").filter(pl.col("zone") == "NO2")
    rate = pl.read_parquet(PROCESSED / "eur_nok.parquet")
    local = pl.col("time_utc").dt.convert_time_zone("Europe/Oslo")
    early = (
        ec.with_columns(local=local, date=local.dt.date())
        .filter(pl.col("date") < _spot.OPEN_FROM)
        .sort("date")
        .join_asof(rate.sort("date"), on="date", strategy="nearest")
        .select("zone", "local", ore=pl.col("price") * pl.col("eur_nok") / 10)
    )
    return pl.concat([early, no]).with_columns(
        month=pl.col("local").dt.truncate("1mo").dt.date(), hour=pl.col("local").dt.hour()
    )


# --- when in the day ------------------------------------------------------------------------


def fingerprint(h: pl.DataFrame) -> pl.DataFrame:
    """Mean price per zone, month and hour, and in percent of the month's mean."""
    m = h.group_by("zone", "month", "hour").agg(ore=pl.col("ore").mean())
    pct = 100 * pl.col("ore") / pl.col("ore").mean().over("zone", "month")
    return (
        m.with_columns(pct=pct)
        .with_columns(pl.col("ore", "pct").round(1))
        .sort("zone", "month", "hour")
    )


def _grid(df: pl.DataFrame, col: str) -> tuple[list, list, list]:
    wide = df.pivot(on="month", index="hour", values=col).sort("hour")
    months = [c for c in wide.columns if c != "hour"]
    return [str(m) for m in months], wide["hour"].to_list(), wide.select(months).to_numpy().tolist()


def fingerprint_chart(fp: pl.DataFrame, events: pl.DataFrame) -> go.Figure:
    fig = go.Figure()
    for i, zone in enumerate(ZONES):
        part = fp.filter(pl.col("zone") == zone)
        x, y, zpct = _grid(part, "pct")
        fig.add_trace(
            go.Heatmap(
                x=x, y=y, z=zpct, zmin=60, zmax=140, visible=i == 0, name=zone,
                colorscale=[[0, "#1d66bd"], [0.35, "#a8ccf4"], [0.5, "#e6e6e6"],
                            [0.65, "#f8b98f"], [1, "#c2410c"]],
                colorbar={"title": {"text": "% av<br>snittet"}, "len": 0.8, "y": 0.44,
                          "ticksuffix": " %", "thickness": 12},
                hovertemplate="%{x|%b %Y}, kl. %{y}: %{z:.0f} % av snittet for måneden"
                "<extra></extra>",
            )
        )  # fmt: skip
    first, last = fp["month"].min(), fp["month"].max() + dt.timedelta(days=31)
    charts.style(fig, yaxis={}, xaxis={}, legend=False)
    fig.update_layout(
        height=420, hovermode="closest", margin={"t": 20, "r": 20, "l": 60},
        yaxis={"title": {"text": "Klokka"}, "showgrid": False,
               "tickvals": [0, 6, 12, 18, 23], "ticktext": ["00", "06", "12", "18", "23"]},
        xaxis={"range": [first, last]},
        updatemenus=charts.option_menu([zone_label(zz) for zz in ZONES], 1),
    )  # fmt: skip
    fig.layout.updatemenus[0].update(y=1.0, x=0, xanchor="left", yanchor="top")
    ev.add_lane(fig, events, x_range=(first, last), top=0.86)
    return fig


def evening_vs_midday(fp: pl.DataFrame, zone: str = "NO2") -> tuple[float, float]:
    """How much dearer 19 is than 13 (percent of monthly mean): 2015-2019 and the last 12 months."""
    part = fp.filter(pl.col("zone") == zone)
    gap = (
        part.filter(pl.col("hour").is_in([13, 19]))
        .pivot(on="hour", index="month", values="pct")
        .with_columns(gap=pl.col("19") - pl.col("13"))
    )
    early = gap.filter(pl.col("month").dt.year().is_between(*BEFORE))["gap"].mean()
    recent = gap.sort("month").tail(12)["gap"].mean()
    return early, recent


# --- how often ------------------------------------------------------------------------------


def share_above(h: pl.DataFrame, limit: float, years: tuple[int, int], zone: str = "NO2") -> float:
    part = h.filter(pl.col("zone") == zone, pl.col("local").dt.year().is_between(*years))
    return 100 * (part["ore"] >= limit).mean()


# --- Model: underlying level ---------------------------------------------------------------

TREND_ZONES = {"NO2": "NO2 Sørvest", "DE": "Tyskland", "NL": "Nederland", "DK1": "Vest-Danmark",
               "SE4": "Sør-Sverige"}  # fmt: skip
TREND_COLOURS = {"NO2": "#257de0", "DE": "#f47230", "NL": "#00a383", "DK1": "#c98500",
                 "SE4": "#7a4fb5"}  # fmt: skip


def underlying() -> pl.DataFrame:
    """Weekly underlying level and observed price per zone, back on the EUR/MWh scale."""
    parts = []
    for zone in TREND_ZONES:
        c = pl.read_parquet(TRENDS / f"level_{zone}" / "components.parquet")
        parts.append(
            c.select(
                "week", zone=pl.lit(zone), price=pl.col("y").sinh(),
                lo=pl.col("underlying_q05").sinh(), mid=pl.col("underlying_q50").sinh(),
                hi=pl.col("underlying_q95").sinh(),
            ).with_columns(pl.col("price", "lo", "mid", "hi").round(1))
        )  # fmt: skip
    return pl.concat(parts)


DRIVERS = {
    "water": ("Vann og snø", "#0f9d8a", ("filling", "snow")),
    "continent": ("Kontinentet (tysk pris)", "#f47230", ("continent",)),
    "season": ("Årstiden", "#8a8f98", ("season",)),
}


def drivers(zone: str = "NO2") -> pl.DataFrame:
    """Per week: how much each part of the trend model moves the price, in percent.

    The model works on the asinh scale, where asinh(p) is close to ln(2p) for prices above about
    10 EUR/MWh. A part c then multiplies the price by e^c, so 100 (e^c - 1) is its effect in
    percent. Medians of the parts; for water, filling and snow are added. Shown as a 4-week
    moving mean, since the continental part moves a lot from week to week.
    """
    c = pl.read_parquet(TRENDS / f"level_{zone}" / "components.parquet")
    return c.select(
        "week",
        *[
            (100 * (pl.sum_horizontal([pl.col(f"{p}_q50") for p in parts]).exp() - 1))
            .rolling_mean(4, min_samples=1)
            .round(1)
            .alias(key)
            for key, (_, _, parts) in DRIVERS.items()
        ],
    ).sort("week")


def effect_words(x: float) -> str:
    """+77 -> «77 % dyrere», -12 -> «12 % billigere»."""
    return f"{abs(x):.0f}&nbsp;% {'dyrere' if x >= 0 else 'billigere'}"


def underlying_chart(u: pl.DataFrame, dr: pl.DataFrame, events: pl.DataFrame) -> go.Figure:
    """NO2: the weekly price and the underlying level (top), and what moves it (bottom)."""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1)
    part = u.filter(pl.col("zone") == "NO2").sort("week")
    colour = TREND_COLOURS["NO2"]
    fig.add_trace(
        go.Scatter(x=part["week"], y=part["price"], mode="lines", name="Ukepris",
                   line={"color": "rgba(128,128,128,0.6)", "width": 1},
                   hovertemplate="Ukepris: %{y:.0f} EUR/MWh<extra></extra>"),
        row=1, col=1,
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(x=part["week"], y=part["hi"], mode="lines", line={"width": 0},
                   hoverinfo="skip", showlegend=False),
        row=1, col=1,
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(x=part["week"], y=part["lo"], mode="lines", line={"width": 0}, fill="tonexty",
                   fillcolor="rgba(37,125,224,0.22)", name="90 % intervall", hoverinfo="skip"),
        row=1, col=1,
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=part["week"], y=part["mid"], mode="lines", line={"color": colour, "width": 2.5},
            name="Underliggende nivå", customdata=np.stack([part["lo"], part["hi"]], axis=-1),
            hovertemplate="Underliggende: %{y:.0f} (%{customdata[0]:.0f}–%{customdata[1]:.0f})"
            "<extra></extra>",
        ),
        row=1, col=1,
    )  # fmt: skip
    for key, (label, col, _) in DRIVERS.items():
        fig.add_trace(
            go.Scatter(
                x=dr["week"], y=dr[key], mode="lines", name=label,
                line={"color": col, "width": 2 if key != "season" else 1.5},
                hovertemplate=f"{label}: %{{y:+.0f}} %<extra></extra>",
            ),
            row=2, col=1,
        )  # fmt: skip
    first, last = u["week"].min(), u["week"].max()
    charts.style(fig, yaxis={}, xaxis={})
    fig.update_layout(
        height=620, margin={"t": 30, "r": 20}, hovermode="x unified",
        legend={"orientation": "h", "y": -0.08, "yanchor": "top", "x": 0, "traceorder": "normal"},
        xaxis2={"range": [first, last], "hoverformat": "Uke fra %-d. %b %Y"},
        yaxis={"domain": [0.5, 0.92], "type": "log", "tickvals": [10, 20, 50, 100, 200, 500],
               "range": [0.9, 2.85], "title": {"text": "EUR/MWh (log)"}, "showgrid": True,
               "gridcolor": charts.GRID},
        yaxis2={"domain": [0, 0.38], "title": {"text": "Prosent"}, "ticksuffix": " %",
                "range": [-60, 200], "zeroline": True, "zerolinecolor": "#888888",
                "showgrid": True, "gridcolor": charts.GRID},
    )  # fmt: skip
    for y, text in (
        (0.93, "<b>Ukeprisen og det underliggende nivået i NO2</b>"),
        (
            0.39,
            "<b>Hva trekker prisen opp eller ned?</b>  ·  over null: dyrere enn ellers, "
            "4 ukers glidende snitt",
        ),
    ):
        fig.add_annotation(x=0, y=y, xref="paper", yref="paper", text=text, showarrow=False,
                           xanchor="left", yanchor="bottom", font={"size": 13})  # fmt: skip
    ev.add_lane(fig, events, x_range=(first, last), top=0.92, yaxes=())
    return fig


def underlying_change(u: pl.DataFrame, zone: str = "NO2") -> tuple[float, float, float, float]:
    """Underlying level: mean 2015-2019, the latest week, and the latest week's interval."""
    part = u.filter(pl.col("zone") == zone).sort("week")
    early = part.filter(pl.col("week").dt.year().is_between(*BEFORE))["mid"].mean()
    last = part.row(-1, named=True)
    return early, last["mid"], last["lo"], last["hi"]
