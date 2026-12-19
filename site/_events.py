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
