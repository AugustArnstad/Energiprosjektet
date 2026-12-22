"""Trend figures for «Hva har endret seg?» (endret.qmd).

- ``fingerprint_chart``: when in the day power is dear, month by month (heat maps).
- ``distribution_chart``: how often the price is negative, ordinary or very high, month by month.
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
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.09)
    cap = float(fp["ore"].quantile(0.97))
    for i, zone in enumerate(ZONES):
        part = fp.filter(pl.col("zone") == zone)
        x, y, zpct = _grid(part, "pct")
        _, _, zore = _grid(part, "ore")
        fig.add_trace(
            go.Heatmap(
                x=x, y=y, z=zpct, zmin=60, zmax=140, visible=i == 0, name=zone,
                colorscale=[[0, "#1d66bd"], [0.35, "#a8ccf4"], [0.5, "#e6e6e6"],
                            [0.65, "#f8b98f"], [1, "#c2410c"]],
                colorbar={"title": {"text": "% av<br>snittet"}, "y": 0.62, "len": 0.36,
                          "ticksuffix": " %", "thickness": 12},
                hovertemplate="%{x|%b %Y}, kl. %{y}: %{z:.0f} % av snittet for måneden"
                "<extra></extra>",
            ),
            row=1, col=1,
        )  # fmt: skip
        fig.add_trace(
            go.Heatmap(
                x=x, y=y, z=zore, zmin=0, zmax=cap, visible=i == 0, name=zone,
                colorscale=[[0, "#f3f0f8"], [0.3, "#cbbfe0"], [0.6, "#8a63c6"], [1, "#2e1557"]],
                colorbar={"title": {"text": "øre/kWh"}, "y": 0.18, "len": 0.36, "thickness": 12},
                hovertemplate="%{x|%b %Y}, kl. %{y}: %{z:.0f} øre/kWh<extra></extra>",
            ),
            row=2, col=1,
        )  # fmt: skip
    first, last = fp["month"].min(), fp["month"].max() + dt.timedelta(days=31)
    charts.style(fig, yaxis={}, xaxis={}, legend=False)
    hours = {"tickvals": [0, 6, 12, 18, 23], "ticktext": ["00", "06", "12", "18", "23"]}
    fig.update_layout(
        height=640, hovermode="closest", margin={"t": 20, "r": 20, "l": 60},
        yaxis={"domain": [0.45, 0.80], "title": {"text": "Klokka"}, "showgrid": False, **hours},
        yaxis2={"domain": [0, 0.37], "title": {"text": "Klokka"}, "showgrid": False, **hours},
        xaxis2={"range": [first, last]},
        updatemenus=charts.option_menu([zone_label(zz) for zz in ZONES], 2),
    )  # fmt: skip
    fig.layout.updatemenus[0].update(y=1.0, x=0, xanchor="left", yanchor="top")
    ev.add_lane(fig, events, x_range=(first, last), top=0.80, yaxes=())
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

BANDS = [
    ("Under 0", None, 0, "#2a9d8f"),
    ("0–20", 0, 20, "#ece8f3"),
    ("20–50", 20, 50, "#cbbfe0"),
    ("50–100", 50, 100, "#a991d4"),
    ("100–200", 100, 200, "#7a4fb5"),
    ("Over 200", 200, None, "#3d1f6e"),
]


def distribution(h: pl.DataFrame) -> pl.DataFrame:
    """Share of hours per zone and month in each price band, in percent."""
    exprs = []
    for label, lo, hi, _ in BANDS:
        cond = pl.lit(True)
        if lo is not None:
            cond = cond & (pl.col("ore") >= lo)
        if hi is not None:
            cond = cond & (pl.col("ore") < hi)
        exprs.append((100 * cond.mean()).alias(label))
    return (
        h.group_by("zone", "month")
        .agg(*exprs, n=pl.len())
        .filter(pl.col("n") > 300)
        .sort("zone", "month")
    )


def distribution_chart(dist: pl.DataFrame, events: pl.DataFrame) -> go.Figure:
    fig = go.Figure()
    for i, zone in enumerate(ZONES):
        part = dist.filter(pl.col("zone") == zone)
        for label, _, _, colour in BANDS:
            fig.add_trace(
                go.Scatter(
                    x=part["month"], y=part[label], name=f"{label} øre", stackgroup="one",
                    mode="lines", line={"width": 0.3, "color": colour}, fillcolor=colour,
                    visible=i == 0, legendgroup=label, showlegend=True,
                    hovertemplate=f"{label} øre: %{{y:.0f}} %<extra></extra>",
                )
            )  # fmt: skip
    first, last = dist["month"].min(), dist["month"].max() + dt.timedelta(days=31)
    charts.style(
        fig, yaxis={"title": {"text": "Andel av timene"}, "ticksuffix": " %", "range": [0, 100]},
        xaxis={"range": [first, last], "hoverformat": "%B %Y"},
    )  # fmt: skip
    fig.update_layout(
        height=520, margin={"t": 20, "r": 20},
        legend={"orientation": "h", "y": -0.1, "yanchor": "top", "x": 0, "traceorder": "normal"},
        updatemenus=charts.option_menu([zone_label(zz) for zz in ZONES], len(BANDS)),
    )  # fmt: skip
    fig.layout.updatemenus[0].update(y=1.0, x=0, xanchor="left", yanchor="top")
    ev.add_lane(fig, events, x_range=(first, last), top=0.84)
    return fig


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


def underlying_chart(u: pl.DataFrame, events: pl.DataFrame) -> go.Figure:
    fig = go.Figure()
    for i, (zone, name) in enumerate(TREND_ZONES.items()):
        part = u.filter(pl.col("zone") == zone).sort("week")
        colour = TREND_COLOURS[zone]
        rgb = tuple(int(colour[k : k + 2], 16) for k in (1, 3, 5))
        fig.add_trace(go.Scatter(x=part["week"], y=part["price"], mode="lines", visible=i == 0,
                                 line={"color": "rgba(128,128,128,0.45)", "width": 1},
                                 name="Ukepris",
                                 hovertemplate="Ukepris: %{y:.0f}<extra></extra>"))  # fmt: skip
        fig.add_trace(go.Scatter(x=part["week"], y=part["hi"], mode="lines", line={"width": 0},
                                 visible=i == 0, hoverinfo="skip", showlegend=False))  # fmt: skip
        fig.add_trace(
            go.Scatter(
                x=part["week"], y=part["lo"], mode="lines", line={"width": 0}, fill="tonexty",
                fillcolor=f"rgba({rgb[0]},{rgb[1]},{rgb[2]},0.25)", visible=i == 0,
                name="90 % intervall", hoverinfo="skip",
            )
        )  # fmt: skip
        fig.add_trace(
            go.Scatter(
                x=part["week"], y=part["mid"], mode="lines", line={"color": colour, "width": 2.5},
                visible=i == 0, name=f"Underliggende nivå, {name}",
                customdata=np.stack([part["lo"], part["hi"]], axis=-1),
                hovertemplate="Underliggende: %{y:.0f} (%{customdata[0]:.0f}–%{customdata[1]:.0f})"
                "<extra></extra>",
            )
        )  # fmt: skip
    first, last = u["week"].min(), u["week"].max()
    charts.style(
        fig, yaxis={"title": {"text": "EUR/MWh (log)"}, "type": "log",
                    "tickvals": [10, 20, 50, 100, 200, 500],
               "range": [0.9, 2.85]},
        xaxis={"range": [first, last], "hoverformat": "Uke fra %-d. %b %Y"},
    )  # fmt: skip
    fig.update_layout(
        height=500, margin={"t": 20, "r": 20},
        legend={"orientation": "h", "y": -0.1, "yanchor": "top", "x": 0},
        updatemenus=charts.option_menu(list(TREND_ZONES.values()), 4),
    )  # fmt: skip
    fig.layout.updatemenus[0].update(y=1.0, x=0, xanchor="left", yanchor="top")
    ev.add_lane(fig, events, x_range=(first, last), top=0.84)
    return fig


def underlying_change(u: pl.DataFrame, zone: str = "NO2") -> tuple[float, float, float, float]:
    """Underlying level: mean 2015-2019, the latest week, and the latest week's interval."""
    part = u.filter(pl.col("zone") == zone).sort("week")
    early = part.filter(pl.col("week").dt.year().is_between(*BEFORE))["mid"].mean()
    last = part.row(-1, named=True)
    return early, last["mid"], last["lo"], last["hi"]
