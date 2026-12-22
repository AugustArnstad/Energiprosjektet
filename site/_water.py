"""«Hvor betyr vannet mest for prisen?» on fyllingsgrad.qmd. Data only.

Two panels on one time axis, per month and price area: reservoir filling against the moving normal
(analysis/filling_normal.py), and the area price minus the mean of the four neighbours with open
prices (DE, NL, DK1, SE4), in øre/kWh with Norges Bank's EUR/NOK rate. NO2 from 2015, the other
areas from December 2021 (open prices from hvakosterstrommen.no).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

import _charts as charts

RATE = Path(__file__).resolve().parent.parent / "data" / "processed" / "eur_nok.parquet"
NEIGHBOURS = ["price_DE", "price_NL", "price_DK1", "price_SE4"]
MORE, LESS, GAP = "#257de0", "#f47230", "#7a4fb5"


ZONES = ["NO1", "NO2", "NO5", "NO3", "NO4"]
EFFECT_FROM = 2022  # all five areas have open prices from December 2021


def zone_monthly(weeks: pl.DataFrame, filling: pl.DataFrame, daily: pl.DataFrame) -> pl.DataFrame:
    """Per area and month: filling against the normal (pp), the area price and the neighbours'
    mean price (øre/kWh), and the gap between them.

    ``daily`` is ``_spot.daily_prices()``: NO2 from 2015, the other areas from December 2021.
    """
    rate = pl.read_parquet(RATE).rename({"date": "week"})
    neighbours = (
        weeks.sort("week")
        .join_asof(rate.sort("week"), on="week", strategy="nearest")
        .with_columns(ore=pl.mean_horizontal(NEIGHBOURS) * pl.col("eur_nok") / 10)
        .group_by(month=pl.col("week").dt.truncate("1mo"))
        .agg(neighbours=pl.col("ore").mean())
    )
    price = (
        daily.filter(pl.col("zone").is_in(ZONES))
        .group_by("zone", month=pl.col("date").dt.truncate("1mo"))
        .agg(price=pl.col("ore").mean(), days=pl.len())
        .filter(pl.col("days") >= 20)
    )
    dev = (
        filling.filter(pl.col("area").is_in(ZONES))
        .with_columns(month=pl.col("week_end").dt.truncate("1mo"))
        .group_by(zone="area", month="month")
        .agg(dev_pp=100 * pl.col("deviation").mean())
    )
    return (
        price.join(neighbours, on="month")
        .join(dev, on=["zone", "month"])
        .with_columns(gap=pl.col("price") - pl.col("neighbours"))
        .with_columns(pl.col("dev_pp", "gap", "price", "neighbours").round(1))
        .sort("zone", "month")
    )


def theil_sen(x: np.ndarray, y: np.ndarray) -> float:
    """Median of the slopes between all pairs of points with different x."""
    i, j = np.triu_indices(len(x), k=1)
    dx = x[j] - x[i]
    keep = dx != 0
    return float(np.median((y[j] - y[i])[keep] / dx[keep]))


def zone_effect(m: pl.DataFrame) -> pl.DataFrame:
    """Per area since 2022: how many øre the gap to the neighbours moved per 10 pp less water.

    The Theil-Sen slope (median of the slopes between all pairs of months), so a single month with
    extreme prices, such as August 2022, does not decide it. Descriptive only: the months are not
    independent, and other things move with the water.
    """
    rows = []
    for zone in ZONES:
        part = m.filter(pl.col("zone") == zone, pl.col("month").dt.year() >= EFFECT_FROM)
        x, y = part["dev_pp"].to_numpy(), part["gap"].to_numpy()
        slope = theil_sen(x, y)
        rows.append({"zone": zone, "per_10pp_less": round(-10 * slope, 1), "months": part.height})
    return pl.DataFrame(rows)


def zone_chart(m: pl.DataFrame) -> go.Figure:
    """Two panels, one area at a time: water against the normal, and the price gap."""
    import _zones

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.09)
    first = {}
    for zone in ZONES:
        part = m.filter(pl.col("zone") == zone)
        first[zone] = part["month"].min()
        visible = zone == "NO2"
        fig.add_trace(
            go.Bar(
                x=part["month"], y=part["dev_pp"], visible=visible, showlegend=False,
                marker={"color": [MORE if v >= 0 else LESS for v in part["dev_pp"]],
                        "line": {"width": 0}},
                hovertemplate="Vann: %{y:+.0f} prosentpoeng fra normalen<extra></extra>",
            ),
            row=1, col=1,
        )  # fmt: skip
        fig.add_trace(
            go.Scatter(
                x=part["month"], y=part["gap"], mode="lines", visible=visible, showlegend=False,
                line={"color": GAP, "width": 2}, fill="tozeroy",
                fillcolor="rgba(122, 79, 181, 0.15)", customdata=part["price"],
                hovertemplate=(f"{zone} minus nabolandene: %{{y:+.0f}} øre/kWh"
                               f"<br>Pris i {zone}: %{{customdata:.0f}} øre<extra></extra>"),
            ),
            row=2, col=1,
        )  # fmt: skip
    end = m["month"].max()
    menu = [
        {"label": f"{_zones.ZONES[z][0]} ({z})", "method": "update", "args": [
            {"visible": [zz == z for zz in ZONES for _ in range(2)]},
            {"xaxis2.range": [first[z], end], "annotations[1].text": gap_note(z)},
        ]}
        for z in ZONES
    ]  # fmt: skip
    charts.style(fig, yaxis={}, xaxis={})
    fig.update_layout(
        height=540, hovermode="x unified", bargap=0.15, margin={"t": 60, "r": 20, "l": 70},
        xaxis2={"hoverformat": "%B %Y", "range": [first["NO2"], end]},
        yaxis={"title": {"text": "Prosentpoeng"}, "zeroline": True, "zerolinecolor": "#888888",
               "showgrid": True, "gridcolor": charts.GRID},
        yaxis2={"title": {"text": "Øre/kWh"}, "zeroline": True, "zerolinecolor": "#888888",
                "showgrid": True, "gridcolor": charts.GRID},
        updatemenus=[{"buttons": menu, "active": ZONES.index("NO2"), "x": 0, "xanchor": "left",
                      "y": 1.06, "yanchor": "bottom", "showactive": True}],
    )  # fmt: skip
    notes = (
        (1.0, "<b>Vann i magasinene</b>  ·  <span style='color:#257de0'>mer</span> eller "
              "<span style='color:#f47230'>mindre</span> enn normalt"),
        (0.455, gap_note("NO2")),
    )  # fmt: skip
    for y, text in notes:
        fig.add_annotation(
            x=0, y=y, xref="paper", yref="paper", text=text, showarrow=False, xanchor="left",
            yanchor="bottom", font={"size": 13},
        )  # fmt: skip
    return fig


def effect_text(e: pl.DataFrame) -> str:
    """All areas in one line, largest first: «Vest 17, Øst 14, ...»."""
    import _zones

    rows = e.sort("per_10pp_less", descending=True).iter_rows(named=True)
    return ", ".join(f"{_zones.ZONES[r['zone']][0]} {r['per_10pp_less']:.0f}" for r in rows)


def gap_note(zone: str) -> str:
    return f"<b>Prisen i {zone} minus nabolandene</b>  ·  over null: {zone} er dyrere"
