"""Figures for the trend model (not on the website yet): results/trends/figures/*.html.

    uv run --group site python -m models.trends.plot

1. underlying.html   Underlying price level per zone (trend + continent, without season,
                     water and short-run noise), back-transformed to EUR/MWh, 90 % bands.
2. decomposition.html NO2: weekly price and its components (asinh scale).
3. coupling.html     Share of the week with the same price as NO2, observed and modelled.
4. events.html       Event steps with 90 % intervals for every target.
"""

from __future__ import annotations

import glob

import numpy as np
import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

from models.trends.data import load_events
from models.trends.fit import RESULTS

OUT = RESULTS / "figures"
COLOURS = {"NO2": "#257de0", "DE": "#f47230", "NL": "#00b894", "DK1": "#f2a600", "SE4": "#ee7fac"}
GREY = "#8c8c8c"
LAYOUT = {
    "template": "simple_white",
    "width": 1300,
    "hovermode": "x unified",
    "font": {"family": "system-ui, sans-serif", "size": 13},
}


def _rgba(hex_colour: str, alpha: float) -> str:
    r, g, b = (int(hex_colour[i : i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{alpha})"


def _band(fig, x, lo, mid, hi, colour, name, row=None, col=None, legend=True):
    kw = {} if row is None else {"row": row, "col": col}
    fig.add_trace(
        go.Scatter(
            x=x, y=hi, line={"width": 0}, showlegend=False, hoverinfo="skip", legendgroup=name
        ),
        **kw,
    )
    fig.add_trace(
        go.Scatter(
            x=x,
            y=lo,
            fill="tonexty",
            fillcolor=_rgba(colour, 0.18),
            line={"width": 0},
            showlegend=False,
            hoverinfo="skip",
            legendgroup=name,
        ),
        **kw,
    )
    fig.add_trace(
        go.Scatter(
            x=x,
            y=mid,
            line={"color": colour, "width": 2},
            name=name,
            legendgroup=name,
            showlegend=legend,
            hovertemplate="%{y:.0f}",
        ),
        **kw,
    )


X_RANGE = ["2015-01-01", "2027-01-15"]


def _events(fig):
    fig.update_xaxes(range=X_RANGE)
    for i, e in enumerate(load_events()):
        fig.add_vline(x=str(e.date), line={"color": "#bbbbbb", "width": 1, "dash": "dot"})
        fig.add_annotation(
            x=str(e.date),
            y=1.02 + 0.05 * (i % 3),
            yref="paper",
            text=e.title[:30],
            showarrow=False,
            xanchor="right",
            yanchor="bottom",
            font={"size": 10, "color": "#777"},
        )


def underlying() -> go.Figure:
    fig = go.Figure()
    for zone in ("DE", "NL", "DK1", "SE4", "NO2"):
        c = pl.read_parquet(RESULTS / f"level_{zone}" / "components.parquet")
        lo, mid, hi = (np.sinh(c[f"underlying_q{q}"].to_numpy()) for q in ("05", "50", "95"))
        _band(fig, c["week"], lo, mid, hi, COLOURS[zone], zone)
    _events(fig)
    fig.update_layout(
        **LAYOUT,
        height=560,
        margin={"t": 140},
        title="Underliggende prisnivå (uten sesong, vann og kortsiktig støy), "
        "EUR/MWh, 90 % intervall",
        yaxis={"type": "log", "title": "EUR/MWh"},
    )
    return fig


def decomposition() -> go.Figure:
    c = pl.read_parquet(RESULTS / "level_NO2" / "components.parquet")
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=c["week"], y=c["y"], line={"color": "#cfcfcf", "width": 1}, name="asinh(ukepris NO2)"
        )
    )
    parts = [
        ("underlying", "Underliggende (trend + kontinent)", COLOURS["NO2"]),
        ("trend", "Trend alene (tysk pris på snittnivå)", "#0f4a96"),
        ("filling", "Vann: bidrag fra fylling mot normal", "#00b894"),
        ("snow", "Snø: bidrag fra snø, mark- og grunnvann mot normal", "#a991d4"),
    ]
    for key, name, colour in parts:
        _band(fig, c["week"], c[f"{key}_q05"], c[f"{key}_q50"], c[f"{key}_q95"], colour, name)
    _events(fig)
    fig.update_layout(
        **LAYOUT,
        height=560,
        margin={"t": 140},
        title="NO2: ukepris delt i komponenter (asinh-skala, 1 enhet ≈ faktor 2,7)",
    )
    return fig


def coupling() -> go.Figure:
    zones = ("DE", "NL", "DK1", "SE4")
    fig = make_subplots(
        rows=2,
        cols=2,
        shared_xaxes=True,
        shared_yaxes=True,
        subplot_titles=[f"NO2 og {z}" for z in zones],
        vertical_spacing=0.1,
    )
    for i, z in enumerate(zones):
        c = pl.read_parquet(RESULTS / f"coupling_NO2-{z}" / "components.parquet")
        share = 100 / (1 + np.exp(-c["y"].to_numpy()))
        row, col = 1 + i // 2, 1 + i % 2
        fig.add_trace(
            go.Scatter(
                x=c["week"],
                y=share,
                mode="markers",
                showlegend=False,
                marker={"size": 3, "color": "#cfcfcf"},
                hovertemplate="%{y:.0f} %",
            ),
            row=row,
            col=col,
        )
        lo, mid, hi = (
            100 / (1 + np.exp(-c[f"underlying_q{q}"].to_numpy())) for q in ("05", "50", "95")
        )
        _band(fig, c["week"], lo, mid, hi, COLOURS[z], z, row, col)
    _events(fig)
    fig.update_layout(
        **LAYOUT,
        height=760,
        margin={"t": 140},
        title="Andel av uka med lik pris som NO2: uker (grå) og modellens trend",
    )
    fig.update_yaxes(ticksuffix=" %", range=[0, 100])
    return fig


def events() -> go.Figure:
    e = pl.concat([pl.read_csv(p) for p in sorted(glob.glob(str(RESULTS / "*" / "events.csv")))])
    e = e.with_columns(
        label=pl.col("target")
        + pl.when(pl.col("effect_on") == "beta").then(pl.lit(" (β)")).otherwise(pl.lit(""))
    )
    ids = [ev.id for ev in load_events() if ev.id in e["event"].unique().to_list()]
    fig = make_subplots(
        rows=1, cols=len(ids), shared_yaxes=True, subplot_titles=ids, horizontal_spacing=0.02
    )
    for j, ev in enumerate(ids, start=1):
        d = e.filter(pl.col("event") == ev)
        colour = [
            "#ec4647" if lo > 0 or hi < 0 else GREY
            for lo, hi in zip(d["q05"], d["q95"], strict=True)
        ]
        fig.add_trace(
            go.Scatter(
                x=d["q50"],
                y=d["label"],
                mode="markers",
                marker={"color": colour, "size": 8},
                error_x={
                    "type": "data",
                    "symmetric": False,
                    "array": d["q95"] - d["q50"],
                    "arrayminus": d["q50"] - d["q05"],
                    "color": GREY,
                },
                showlegend=False,
                hovertemplate="%{y}: %{x:.2f}<extra></extra>",
            ),
            row=1,
            col=j,
        )
        fig.add_vline(x=0, line={"color": "#999", "width": 1}, row=1, col=j)
    fig.update_layout(
        **{**LAYOUT, "hovermode": "closest"},
        height=620,
        title="Skift ved hendelser, median og 90 % intervall (rødt: utelukker 0). "
        "Nivå: asinh-enheter; kobling: logit; β: elastisitet",
    )
    return fig


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [
        ("underlying", underlying),
        ("decomposition", decomposition),
        ("coupling", coupling),
        ("events", events),
    ]:
        fn().write_html(OUT / f"{name}.html", include_plotlyjs="cdn")
    print(f"Written to {OUT}")


if __name__ == "__main__":
    main()
