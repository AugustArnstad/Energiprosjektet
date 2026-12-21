"""Figures and numbers for the page Er nettet flaskehalsen: surplus per area (Elhub), the
price gap between north and south (NVE), planned grid (Statnett) and the queue (NVE)."""

from __future__ import annotations

import sys
from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts

# Quarto runs pages from site/, so make the repo root importable to reuse the analysis.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import grid  # noqa: E402

AREAS = {
    "NO1": "Øst-Norge", "NO2": "Sør-Norge", "NO3": "Midt-Norge", "NO4": "Nord-Norge",
    "NO5": "Vest-Norge",
}  # fmt: skip
PLUS, MINUS, NEUTRAL = "#257de0", "#f47230", "#8a8a8a"
TODAY, PLANNED, TARGET = "#8a8a8a", "#257de0", "#00a383"
RESERVED, QUEUE = "#257de0", "#f47230"


def number(x: float, decimals: int = 0) -> str:
    return f"{x:,.{decimals}f}".replace(",", " ").replace(".", ",").replace("-", "−")


def net_export(year: int) -> float:
    """SSB's net export in TWh, to compare with the sum of the areas."""
    ssb = pl.read_parquet(grid.ROOT / "data" / "processed" / "power_balance.parquet")
    return ssb.filter(year=year)["surplus_twh"].item()


def surplus(balance: pl.DataFrame) -> pl.DataFrame:
    return grid.surplus_by_year(balance)


def surplus_chart(years: pl.DataFrame) -> go.Figure:
    """Last year as bars, the years before as dots, so one unusual year does not mislead."""
    last, first = years["year"].max(), years["year"].min()
    now = years.filter(year=last).sort("surplus")
    names = [AREAS[a] for a in now["area"]]
    fig = go.Figure(
        go.Bar(
            x=now["surplus"], y=names, orientation="h", name=str(last), width=0.5,
            marker={"color": [PLUS if v > 0 else MINUS for v in now["surplus"]]},
            hovertemplate=f"%{{y}} {last}: %{{x:.0f}} TWh<extra></extra>", showlegend=False,
        )
    )  # fmt: skip
    before = years.filter(pl.col("year") < last)
    fig.add_trace(
        go.Scatter(
            x=before["surplus"], y=[AREAS[a] for a in before["area"]], mode="markers",
            name=f"{first}–{last - 1}", customdata=before["year"],
            marker={"size": 10, "color": NEUTRAL, "line": {"color": "white", "width": 1.5}},
            hovertemplate="%{y} %{customdata}: %{x:.0f} TWh<extra></extra>",
        )
    )  # fmt: skip
    for name, value in zip(names, now["surplus"], strict=True):
        fig.add_annotation(
            x=1, xref="paper", y=name, text=f"<b>{number(value)} TWh</b>", showarrow=False,
            xanchor="left", xshift=8,
        )  # fmt: skip
    fig.add_vline(x=0, line={"color": "#888888", "width": 1})
    fig.update_layout(margin={"l": 100, "r": 80})
    charts.style(
        fig,
        yaxis={"showgrid": False, "ticks": "", "showline": False},
        xaxis={"title": {"text": f"Overskudd i {last}, TWh"}, "showgrid": True,
               "gridcolor": charts.GRID, "zeroline": False},
    )  # fmt: skip
    fig.update_layout(height=380, hovermode="closest")
    return fig


def gap_chart(gap: dict[str, float]) -> go.Figure:
    steps = [
        ("Nord-Norge", gap["low"], "absolute"),
        ("Flaskehalser<br>i Sverige", gap["sweden"], "relative"),
        ("Flaskehalser<br>i Norge", gap["norway"], "relative"),
        ("Mellom landene<br>og andre", gap["between"] + gap["other"], "relative"),
        ("Sør-Norge", gap["high"], "total"),
    ]
    text = [("+" if kind == "relative" else "") + number(v) for _, v, kind in steps]
    fig = go.Figure(
        go.Waterfall(
            x=[s[0] for s in steps], y=[s[1] for s in steps], measure=[s[2] for s in steps],
            text=text, textposition="outside", textfont={"size": 15}, cliponaxis=False,
            increasing={"marker": {"color": MINUS}}, totals={"marker": {"color": "#a991d4"}},
            connector={"line": {"color": "#888888", "width": 1}}, width=0.6,
            hovertemplate="%{x}: %{text} øre/kWh<extra></extra>",
        )
    )  # fmt: skip
    # Waterfall draws an absolute first step in the "increasing" colour, so cover it.
    fig.add_shape(
        type="rect", x0=-0.3, x1=0.3, y0=0, y1=gap["low"], fillcolor="#a991d4", line_width=0,
    )  # fmt: skip
    charts.style(
        fig, yaxis={"title": {"text": "Øre/kWh, snitt i 2025"}, "range": [0, 88]},
        xaxis={"tickfont": {"size": 14}}, legend=False,
    )  # fmt: skip
    fig.update_layout(height=430, hovermode="closest", margin={"t": 20})
    return fig


def _borders(proj: pl.DataFrame, assumption: str, year: int) -> dict[str, float]:
    rows = proj.filter(størrelse="prisforskjell", forutsetning=assumption, år=year)
    return dict(rows.select("område", "verdi").iter_rows())


def planned_chart(proj: pl.DataFrame) -> go.Figure:
    today, planned, target = (
        _borders(proj, a, 2031) for a in ("dagens nett", "planlagt nett", "målnett")
    )
    order = sorted(today, key=today.get)
    names = [" – ".join(AREAS[a] for a in border.split("-")) for border in order]
    fig = go.Figure()
    for border, name in zip(order, names, strict=True):
        ends = [target[border], today[border]]
        fig.add_trace(
            go.Scatter(
                x=ends, y=[name, name], mode="lines", showlegend=False, hoverinfo="skip",
                line={"color": "rgba(128, 128, 128, 0.45)", "width": 3},
            )
        )  # fmt: skip
    # Planned is drawn last and smaller, so it shows where it equals today's grid.
    for label, values, colour, symbol, size in (
        ("Dagens nett", today, TODAY, "square", 18),
        ("Hele målnettet", target, TARGET, "diamond", 15),
        ("Nettet som er planlagt til 2031", planned, PLANNED, "circle", 12),
    ):
        fig.add_trace(
            go.Scatter(
                x=[values[b] for b in order], y=names, mode="markers", name=label,
                marker={"color": colour, "size": size, "symbol": symbol,
                        "line": {"color": "white", "width": 1.5}},
                hovertemplate=f"%{{y}}<br>{label}: %{{x}} €/MWh<extra></extra>",
            )
        )  # fmt: skip
    fig.update_layout(margin={"l": 180})
    charts.style(
        fig,
        yaxis={"showgrid": False, "ticks": "", "showline": False},
        xaxis={"title": {"text": "Prisforskjell i 2031, €/MWh"}, "range": [0, 14],
               "showgrid": True, "gridcolor": charts.GRID},
    )  # fmt: skip
    fig.update_layout(height=430, hovermode="closest")
    return fig


def queue(proj: pl.DataFrame, area: str = "Norge", purpose: str = "forbruk") -> dict[str, float]:
    rows = proj.filter(område=area, forutsetning=purpose, enhet="MW")
    return dict(rows.select("størrelse", "verdi").iter_rows())


def queue_chart(proj: pl.DataFrame) -> go.Figure:
    order = ["NO2", "NO4", "NO1", "NO3", "NO5"]
    fig = go.Figure()
    for key, label, colour in (
        ("reservert nettkapasitet", "Har fått plass, ikke koblet til", RESERVED),
        ("kapasitetskø", "Står i kø", QUEUE),
    ):
        values = [queue(proj, a)[key] for a in order]
        fig.add_trace(
            go.Bar(
                x=[AREAS[a] for a in order], y=values, name=label, marker={"color": colour},
                text=[number(v) for v in values], textposition="outside", cliponaxis=False,
                hovertemplate=f"{label}: %{{y:,.0f}} MW<extra></extra>",
            )
        )  # fmt: skip
    charts.style(fig, yaxis={"title": {"text": "MW"}, "range": [0, 5300]}, xaxis={})
    fig.update_layout(height=430, barmode="group", bargap=0.3, bargroupgap=0.06)
    return fig
