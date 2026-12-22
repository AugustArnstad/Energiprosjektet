"""The event log on the website: list, timeline and markers for other charts."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts
import _filling as fmt  # Norwegian date formatting

# Quarto runs pages from site/, so make the repo root importable to reuse the validator.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ingest.events import load  # noqa: E402

CATEGORY_LABELS = {"kabel": "Kabler", "politikk": "Politikk", "marked": "Marked", "annet": "Annet"}
# Fixed categorical order from the shared palette: colour follows the category, not rank.
CATEGORY_COLOURS = {
    "kabel": "#257de0",
    "politikk": "#f47230",
    "marked": "#00b894",
    "annet": "#f2a600",
}

__all__ = ["load", "event_list", "timeline_chart", "add_markers"]


def _keep_numbers_together(text: str) -> str:
    """'1 400 MW' must not wrap between '1' and '400', or before the unit."""
    text = re.sub(r"(\d) (\d{3})", r"\1&nbsp;\2", text)
    return re.sub(r"(\d) (MW|GW|TWh|kWh|øre|%)", r"\1&nbsp;\2", text)


def event_list(df: pl.DataFrame) -> str:
    """Markdown list of events, newest first, each with its source."""
    blocks = []
    for e in df.sort("dato", descending=True).iter_rows(named=True):
        meta = (
            f"Områder: {', '.join(e['prisområder'])} · {CATEGORY_LABELS[e['kategori']]} · "
            f"Kilde: [{e['kilde']}]({e['url']})"
        )
        title, text = _keep_numbers_together(e["tittel"]), _keep_numbers_together(e["beskrivelse"])
        block = f"### {fmt.date(e['dato'])}: {title}\n\n{text}\n\n*{meta}*"
        if e["merknad"]:
            block += f'\n\n::: {{.callout-warning appearance="simple"}}\n{e["merknad"]}\n:::'
        blocks.append(block)
    return "\n\n".join(blocks)


def timeline_chart(df: pl.DataFrame) -> go.Figure:
    """One row per category, one dot per event; hover shows the title."""
    fig = go.Figure()
    for category, label in CATEGORY_LABELS.items():
        part = df.filter(pl.col("kategori") == category)
        if part.is_empty():
            continue
        fig.add_trace(
            go.Scatter(
                x=part["dato"].to_list(), y=[label] * part.height, mode="markers",
                marker={"size": 12, "color": CATEGORY_COLOURS[category],
                        "line": {"width": 2, "color": "white"}},
                name=label, text=part["tittel"].to_list(),
                hovertemplate="%{x|%d.%m.%Y}: %{text}<extra></extra>",
            )
        )  # fmt: skip
    fig = charts.style(fig, yaxis={"title": None, "showgrid": False}, xaxis={"title": None})
    fig.update_layout(height=220, hovermode="closest", showlegend=False)
    return fig


def add_markers(fig: go.Figure, df: pl.DataFrame) -> go.Figure:
    """Dotted vertical line per event, with a small marker on top that shows the title on hover.

    Uses shapes and annotations rather than traces, so dropdown menus that toggle trace
    visibility leave the markers alone.
    """
    for e in df.iter_rows(named=True):
        fig.add_vline(x=e["dato"], line={"color": "#888888", "width": 1, "dash": "dot"})
        fig.add_annotation(
            x=e["dato"], y=1, yref="paper", yanchor="bottom", text="▾", showarrow=False,
            font={"size": 18, "color": "#555555"},
            hovertext=f"{fmt.date(e['dato'])}: {e['tittel']}",
        )  # fmt: skip
    return fig


SYMBOLS = {"kabel": "◆", "politikk": "●", "marked": "■", "annet": "▲"}


def shown(df: pl.DataFrame, zones: list[str] | None = None) -> pl.DataFrame:
    """Events with ``vis: true``; with ``zones``, events for other Norwegian areas are left out.

    Events for all of Norway ("NO") and for other countries are always kept.
    """
    df = df.filter(pl.col("vis"))
    if zones is None:
        return df
    keep = [
        not (local := [a for a in areas if re.fullmatch(r"NO[1-5]", a)])
        or bool(set(local) & set(zones))
        for areas in df["prisområder"]
    ]
    return df.filter(pl.Series(keep))


def add_lane(
    fig: go.Figure,
    df: pl.DataFrame,
    *,
    x_range: tuple,
    to_x=lambda d: d,
    top: float = 0.82,
    yaxes: tuple[str, ...] = ("yaxis",),
    width_px: int = 1000,
) -> go.Figure:
    """Events in their own lane above the plot: symbol per category and a short label.

    Labels go in up to two rows so they do not overlap; when there is no room the label is
    dropped and only the symbol is shown (the title is always on hover). A faint dotted line
    runs from the label down through the plot. ``to_x`` maps a date to the x axis (for example
    to a decimal year). ``yaxes`` are squeezed below ``top`` to make room for the lane.
    ``width_px`` is the assumed plot width used to place the labels.
    """
    x0, x1 = (float(_num(v)) for v in x_range)
    rows, base_y, row_y = [-1e9, -1e9], top + 0.018, [top + 0.065, top + 0.12]
    for e in df.sort("dato").iter_rows(named=True):
        x = to_x(e["dato"])
        frac = (float(_num(x)) - x0) / (x1 - x0)
        if not 0 <= frac <= 1:
            continue
        px = frac * width_px
        label = e["kort"] or e["tittel"]
        hover = f"<b>{e['tittel']}</b><br>{fmt.date(e['dato'])} · {e['kilde']}"
        w = 6.3 * len(label) + 4
        right = px + w > width_px
        left = px - w if right else px
        r = next((i for i, end in enumerate(rows) if left > end + 10), None)
        y_top = base_y
        if r is not None:
            rows[r], y_top = left + w, row_y[r]
            fig.add_annotation(
                x=x, y=row_y[r], xref="x", yref="paper", text=label, showarrow=False,
                xanchor="right" if right else "left", xshift=-3 if right else 3,
                font={"size": 11.5, "color": "#666666"}, hovertext=hover,
            )  # fmt: skip
        fig.add_annotation(
            x=x, y=base_y, xref="x", yref="paper", text=SYMBOLS[e["kategori"]], showarrow=False,
            font={"size": 11, "color": "#666666"}, hovertext=hover,
        )  # fmt: skip
        fig.add_shape(
            type="line", xref="x", yref="paper", x0=x, x1=x, y0=0, y1=y_top + 0.02, layer="below",
            line={"color": "rgba(128,128,128,0.45)", "width": 1, "dash": "dot"},
        )  # fmt: skip
    for axis in yaxes:
        fig.layout[axis].domain = [0, top]
    return fig


def _num(v) -> float:
    """Dates to days since 1970, numbers as they are, so positions can be compared."""
    import datetime as dt

    if isinstance(v, dt.datetime):
        return v.timestamp() / 86400
    if isinstance(v, dt.date):
        return (v - dt.date(1970, 1, 1)).days
    return v
