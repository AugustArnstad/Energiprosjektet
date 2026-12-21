"""Figures and numbers for the page Hva bruker vi kablene til: a map of the net flows, the
rhythm over the day and the price when power goes out and in. Method: analysis/flows.py."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

import _charts as charts

# Quarto runs pages from site/, so make the repo root importable to reuse the analysis.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import flows as analysis  # noqa: E402

OUT, IN, NEUTRAL = "#257de0", "#f47230", "#8a8a8a"
NEIGHBOURS = {
    "Sverige": "#c98500", "Danmark": "#f47230", "Nederland": "#7a4fb5", "Tyskland": "#257de0",
    "Storbritannia": "#00a383",
}  # fmt: skip
CABLES = {"NO2-DE": "Tyskland", "NO2-NL": "Nederland", "NO2-DK1": "Danmark"}
MONTHS = ["januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september",
          "oktober", "november", "desember"]  # fmt: skip

# The map is a drawing, not geography: name -> (x, y).
PLACES = {
    "NO1": (1.45, 1.55), "NO2": (-0.5, 0.0), "NO3": (0.95, 3.6), "NO4": (1.6, 5.2),
    "NO5": (-1.35, 2.3), "SE-south": (3.3, 1.55), "SE-mid": (3.3, 3.6), "SE-north": (3.3, 5.2),
    "DE": (-0.15, -2.1), "NL": (-1.9, -1.9), "DK1": (1.4, -1.6), "GB": (-2.95, 0.0),
}  # fmt: skip
NAMES = {
    "NO1": "Øst-Norge", "NO2": "Sør-Norge", "NO3": "Midt-Norge", "NO4": "Nord-Norge",
    "NO5": "Vest-Norge", "DE": "Tyskland", "NL": "Nederland", "DK1": "Danmark",
    "GB": "Storbritannia",
}  # fmt: skip
# Borders on the map; the two between Nord-Norge and Sweden are one arrow.
ARROWS = {
    "NO1-NO2": ("NO1", "NO2"), "NO1-NO3": ("NO1", "NO3"), "NO1-NO5": ("NO1", "NO5"),
    "NO2-NO5": ("NO2", "NO5"), "NO3-NO4": ("NO3", "NO4"), "NO3-NO5": ("NO3", "NO5"),
    "NO1-SE3": ("NO1", "SE-south"), "NO3-SE2": ("NO3", "SE-mid"), "NO4-SE1": ("NO4", "SE-north"),
    "NO4-SE2": ("NO4", "SE-north"), "NO2-DE": ("NO2", "DE"), "NO2-NL": ("NO2", "NL"),
    "NO2-DK1": ("NO2", "DK1"), "NO2-GB": ("NO2", "GB"),
}  # fmt: skip


def number(x: float, decimals: int = 0) -> str:
    text = f"{x:,.{decimals}f}".replace(",", " ").replace(".", ",").replace("-", "−")
    return "0" if text in ("−0", "−0,0") else text


def last_day(flows: pl.DataFrame) -> str:
    """The last whole day (UTC) with data, as text."""
    day = (flows["time_utc"].max() - dt.timedelta(hours=23)).date()
    return f"{day.day}. {MONTHS[day.month - 1]} {day.year}"


def at_hour(flows: pl.DataFrame, borders: list[str], year: int, hour: int) -> float:
    """Mean net export in MW in one hour of the day, April to September."""
    return analysis.by_hour(flows, borders, year).filter(hour=hour)["mw"].item()


def borders(flows: pl.DataFrame, year: int) -> dict[str, float]:
    rows = analysis.by_border(flows).filter(year=year)
    return dict(rows.select("border", "twh").iter_rows())


def neighbours(flows: pl.DataFrame, year: int) -> dict[str, float]:
    rows = analysis.by_neighbour(flows).filter(year=year)
    return dict(rows.select("neighbour", "twh").iter_rows())


def flow_map(flows: pl.DataFrame, years: tuple[int, int]) -> go.Figure:
    """Net flow over the year as arrows, one panel per year."""
    fig = make_subplots(
        cols=2, horizontal_spacing=0.03, subplot_titles=[f"<b>{y}</b>" for y in years]
    )
    for col, year in enumerate(years, start=1):
        net: dict[tuple[str, str], float] = {}
        for border, twh in borders(flows, year).items():
            if border in ARROWS:
                net[ARROWS[border]] = net.get(ARROWS[border], 0) + twh
        axes = {"xref": f"x{col}", "yref": f"y{col}"}
        # Sweden is one long country beside three Norwegian areas.
        fig.add_shape(
            type="rect", x0=3.35, x1=4.25, y0=1.0, y1=5.7, fillcolor="rgba(128, 128, 128, 0.14)",
            line_width=0, layer="below", **axes,
        )  # fmt: skip
        fig.add_annotation(x=3.8, y=4.4, text="Sverige", showarrow=False, font={"size": 13}, **axes)
        labels, colours = [], {}
        for (a, b), twh in net.items():
            if abs(twh) < 0.05:
                continue
            start, end = (a, b) if twh > 0 else (b, a)
            (x0, y0), (x1, y1) = PLACES[start], PLACES[end]
            length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
            # Names are wide and low, so a horizontal arrow needs more room than a vertical one.
            room = 0.27 + 0.45 * abs(x1 - x0) / length
            gap0, gap1 = (0 if start.startswith("SE") else room / length), 1 - room / length
            if end.startswith("SE"):
                gap1 = 1
            inside = a.startswith("NO") and b.startswith("NO")
            colour = NEUTRAL if inside else (OUT if twh > 0 else IN)
            colours[start, end] = "#555555" if inside else colour
            width = 1.2 + 0.6 * abs(twh)
            fig.add_annotation(
                x=x0 + gap1 * (x1 - x0), y=y0 + gap1 * (y1 - y0),
                ax=x0 + gap0 * (x1 - x0), ay=y0 + gap0 * (y1 - y0),
                axref=f"x{col}", ayref=f"y{col}", showarrow=True, text="", arrowhead=2,
                arrowwidth=width, arrowsize=max(0.4, 1.3 - 0.09 * width), arrowcolor=colour,
                **axes,
            )  # fmt: skip
            middle = (gap0 + gap1) / 2
            # The number sits beside the arrow, so a short arrow is not hidden.
            aside = 0.24 + 0.012 * width
            side = (aside + 0.12) * (y1 - y0) / length, -aside * (x1 - x0) / length
            if side[1] < 0 or (side[1] == 0 and side[0] < 0):
                side = -side[0], -side[1]
            labels.append(
                (x0 + middle * (x1 - x0) + side[0], y0 + middle * (y1 - y0) + side[1],
                 twh, start, end)
            )  # fmt: skip
        for x, y, twh, start, end in labels:
            fig.add_annotation(
                x=x, y=y, text=f"<b>{number(abs(twh), 1)}</b>", showarrow=False,
                font={"size": 13, "color": colours[start, end]}, **axes,
            )  # fmt: skip
        name = {**NAMES, "SE-south": "Sverige", "SE-mid": "Sverige", "SE-north": "Sverige"}
        fig.add_trace(
            go.Scatter(
                x=[v[0] for v in labels], y=[v[1] for v in labels], mode="markers",
                marker={"size": 34, "color": "rgba(0, 0, 0, 0)"}, showlegend=False,
                customdata=[(name[s], name[e], number(abs(t), 1)) for _, _, t, s, e in labels],
                hovertemplate=f"{year}: %{{customdata[2]}} TWh netto<br>"
                "fra %{customdata[0]} til %{customdata[1]}<extra></extra>",
            ),
            row=1, col=col,
        )  # fmt: skip
        for place, label in NAMES.items():
            x, y = PLACES[place]
            fig.add_annotation(
                x=x, y=y, text=f"<b>{label}</b>" if place.startswith("NO") else label,
                showarrow=False, font={"size": 13}, **axes,
            )  # fmt: skip
    charts.style(fig, yaxis={}, xaxis={}, legend=False)
    hidden = {"visible": False, "showgrid": False, "fixedrange": True}
    fig.update_xaxes(range=[-3.6, 4.3], **hidden)
    fig.update_yaxes(range=[-2.4, 5.8], **hidden)
    fig.update_layout(height=700, hovermode="closest", margin={"l": 5, "r": 5, "t": 40, "b": 5})
    return fig


def neighbour_chart(flows: pl.DataFrame) -> go.Figure:
    """Net export per neighbour and year, stacked around zero, with the sum as dots."""
    last = analysis.latest_year(flows)
    df = analysis.by_neighbour(flows).filter(pl.col("year") <= last, pl.col("year") >= 2015)
    fig = go.Figure()
    for name, colour in NEIGHBOURS.items():
        part = df.filter(neighbour=name)
        fig.add_trace(
            go.Bar(
                x=part["year"], y=part["twh"], name=name,
                marker={"color": colour, "line": {"color": "white", "width": 1}},
                hovertemplate=f"{name}: %{{y:.1f}} TWh<extra></extra>",
            )
        )  # fmt: skip
    total = df.group_by("year").agg(pl.col("twh").sum()).sort("year")
    fig.add_trace(
        go.Scatter(
            x=total["year"], y=total["twh"], mode="markers", name="Netto for hele landet",
            marker={"size": 11, "color": "white", "line": {"color": "#222222", "width": 2.5}},
            hovertemplate="Netto: %{y:.1f} TWh<extra></extra>",
        )
    )  # fmt: skip
    fig.add_hline(y=0, line={"color": "#888888", "width": 1})
    charts.style(
        fig, yaxis={"title": {"text": "Ut minus inn, TWh"}},
        xaxis={"dtick": 1, "tickformat": "d", "ticks": ""},
    )  # fmt: skip
    fig.update_layout(barmode="relative", bargap=0.35)
    return fig


def rhythm_chart(flows: pl.DataFrame, years: list[int]) -> go.Figure:
    """Net export to the continent hour by hour, April to September."""
    colours = ["rgba(128, 128, 128, 0.75)", "#00a383", "#257de0", "#f47230"]
    fig = go.Figure()
    for year, colour in zip(years, colours, strict=True):
        df = analysis.by_hour(flows, analysis.CONTINENT, year)
        fig.add_trace(
            go.Scatter(
                x=df["hour"], y=df["mw"], mode="lines", name=str(year),
                line={"color": colour, "width": 3.5 if year == years[-1] else 2.5},
                hovertemplate=f"{year}: %{{y:,.0f}} MW<extra></extra>",
            )
        )  # fmt: skip
    fig.add_hline(y=0, line={"color": "#888888", "width": 1})
    for x, y, text in ((0.4, 0.97, "Strøm ut av Norge ↑"), (0.01, 0.03, "Strøm inn til Norge ↓")):
        fig.add_annotation(
            x=x, xref="paper", y=y, yref="paper", text=text, showarrow=False, xanchor="left",
            font={"color": "#777777"},
        )  # fmt: skip
    charts.style(
        fig, yaxis={"title": {"text": "MW i snitt, april–september"}},
        xaxis={"dtick": 3, "tickprefix": "kl. "},
    )  # fmt: skip
    return fig


def price_chart(trade: pl.DataFrame, year: int) -> go.Figure:
    """What power cost at the neighbour when it went out and when it came in."""
    df = trade.filter(pl.col("year") == year, pl.col("in_twh") > 0.05).sort("out_price")
    names = [CABLES[b] for b in df["border"]]
    fig = go.Figure()
    for low, high, name in zip(df["in_price"], df["out_price"], names, strict=True):
        fig.add_trace(
            go.Scatter(
                x=[low, high], y=[name, name], mode="lines", showlegend=False, hoverinfo="skip",
                line={"color": "rgba(128, 128, 128, 0.45)", "width": 4},
            )
        )  # fmt: skip
    for column, label, colour, side in (
        ("in_price", "Da strømmen gikk inn til Norge", IN, "middle left"),
        ("out_price", "Da strømmen gikk ut av Norge", OUT, "middle right"),
    ):
        fig.add_trace(
            go.Scatter(
                x=df[column], y=names, mode="markers+text", name=label, textposition=side,
                text=[f"  {number(v)}  " for v in df[column]], textfont={"size": 14},
                marker={"size": 16, "color": colour, "line": {"color": "white", "width": 1.5}},
                hovertemplate=f"%{{y}}<br>{label}: %{{x:.0f}} €/MWh<extra></extra>",
            )
        )  # fmt: skip
    fig.update_layout(margin={"l": 90, "r": 30})
    charts.style(
        fig, yaxis={"showgrid": False, "ticks": "", "showline": False},
        xaxis={"title": {"text": f"Pris hos naboen i {year}, €/MWh"}, "showgrid": True,
               "gridcolor": charts.GRID, "rangemode": "tozero"},
    )  # fmt: skip
    fig.update_layout(height=300, hovermode="closest")
    return fig
