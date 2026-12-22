"""Shared chart building blocks for the website, so every page reads the same way.

Conventions (see docs/portal-plan.md): this year blue, last year orange, normal grey and
dashed, the historical range a light grey band. One y-axis per chart.
"""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio
from plotly.io.base_renderers import HtmlRenderer

# Colours matched to the pulse theme, dark-mode safe:
# translucent neutrals work on both light and dark backgrounds.
THIS_YEAR = "#593196"
LAST_YEAR = "#f47230"
MEDIAN = "#8a8a8a"  # dashed normal line: visible on both
BAND = "rgba(128, 128, 128, 0.18)"  # grey band, background-agnostic
GRID = "rgba(128, 128, 128, 0.30)"  # grid as translucent grey

# Only "save as image" and "reset the axes". Zoom is done by dragging in the chart. Plotly's
# default toolbar also has a "share" button that sends the chart to Plotly's own cloud.
PLOTLY_CONFIG = {"displaylogo": False, "modeBarButtons": [["toImage", "resetScale2d"]]}


class SiteRenderer(HtmlRenderer):
    """Render ``fig.show()`` as a bare chart <div> for the Quarto pages.

    Plotly's notebook renderers put a copy of MathJax next to every chart and load plotly.js
    from a broken URL. Here plotly.js is loaded once per page by ``site/_plotly.html``
    (see ``_quarto.yml``), and MathJax is left out because the site renders maths with KaTeX.
    """

    def to_mimebundle(self, fig_dict):
        html = pio.to_html(
            fig_dict,
            config=self.config,
            include_plotlyjs=False,
            include_mathjax=False,
            full_html=False,
            default_width="100%",
            validate=False,
            auto_play=False,  # charts with frames wait for the play button
        )
        return {"text/html": html}


# Importing this module (every page does, through the page helpers) switches fig.show() over.
pio.renderers["site"] = SiteRenderer()
pio.renderers.default = "site"


def style(
    fig: go.Figure, *, yaxis: dict, xaxis: dict, compact: bool = False, legend: bool = True
) -> go.Figure:
    """Common layout. ``compact`` is for the small panels on the overview page."""
    legend_layout = {"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0, "xanchor": "left"}
    if compact:
        height, margin, font_size = 320, {"l": 45, "r": 10, "t": 70, "b": 35}, 12
        # Narrow panel: two legend entries per row instead of one long column.
        legend_layout |= {"entrywidthmode": "fraction", "entrywidth": 0.5, "font": {"size": 11}}
    else:
        height, margin, font_size = 460, {"l": 60, "r": 20, "t": 60, "b": 50}, 13
    margin |= fig.layout.margin.to_plotly_json()  # keep margins the caller already set
    fig.update_layout(
        template="simple_white",
        separators=", ",  # decimal comma, space as thousands separator
        hovermode="x unified",
        height=height,
        margin=margin,
        showlegend=legend,
        legend=legend_layout,
        font={"family": "system-ui, -apple-system, Segoe UI, sans-serif", "size": font_size},
        yaxis={"showgrid": True, "gridcolor": GRID, **yaxis},
        xaxis={"showgrid": False, **xaxis},
    )
    return fig


def option_menu(labels: list[str], n_traces_per_option: int, active: int = 0) -> list[dict]:
    """Dropdown that shows the traces of one option (e.g. one price area) at a time.

    Assumes traces were added option by option, ``n_traces_per_option`` each.
    """
    n_total = len(labels) * n_traces_per_option
    buttons = [
        {
            "label": label,
            "method": "update",
            "args": [{"visible": [j // n_traces_per_option == i for j in range(n_total)]}],
        }
        for i, label in enumerate(labels)
    ]
    return [
        {
            "buttons": buttons,
            "active": active,
            "x": 1,
            "xanchor": "right",
            "y": 1.15,
            "yanchor": "bottom",
        }
    ]


def add_season_band(
    fig: go.Figure,
    x: list,
    low: list,
    median: list,
    high: list,
    *,
    band_label: str,
    hover_format: str,
    visible: bool = True,
) -> None:
    """Grey band from ``low`` to ``high`` and a dashed median line. Adds 3 traces."""
    fig.add_trace(
        go.Scatter(
            x=x, y=high, mode="lines", line={"width": 0},
            hoverinfo="skip", showlegend=False, visible=visible,
        )
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=x, y=low, mode="lines", line={"width": 0}, fill="tonexty", fillcolor=BAND,
            name=band_label, hoverinfo="skip", visible=visible,
        )
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=x, y=median, mode="lines", line={"color": MEDIAN, "width": 2, "dash": "dash"},
            name="Normalt (median)", hovertemplate=hover_format, visible=visible,
        )
    )  # fmt: skip


def add_year_line(
    fig: go.Figure,
    x: list,
    y: list,
    *,
    year: int,
    this_year: bool,
    hover_format: str,
    visible: bool = True,
) -> None:
    """One year's values as a line: blue for this year, orange for last year. Adds 1 trace."""
    fig.add_trace(
        go.Scatter(
            x=x, y=y, mode="lines",
            line={"color": THIS_YEAR if this_year else LAST_YEAR, "width": 2},
            name=str(year), hovertemplate=hover_format, visible=visible,
        )
    )  # fmt: skip
