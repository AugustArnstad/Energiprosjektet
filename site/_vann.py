"""Figures for «Hvor mye vann har vi?» (fyllingsgrad.qmd).

``year_chart`` (vannaar): one row per year, one column per week, coloured by how far the water
was from normal. Left: reservoirs against the moving normal (analysis/filling_normal.py). Right:
water, snow and ground water together against NVE's normal (nve_hydrology, balance_twh).
Data only.
"""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

import _charts as charts
import _filling as f

ROOT = Path(__file__).resolve().parent.parent
AREAS = ["NO2", "NO", "NO1", "NO5", "NO3", "NO4"]  # NO2 first, as on the rest of the site
DRY_WET = [[0, "#8c510a"], [0.25, "#d8b365"], [0.5, "#e8e8e8"], [0.75, "#7fb2e5"], [1, "#1d66bd"]]


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    filling = pl.read_parquet(ROOT / "results" / "filling_normal" / "weekly.parquet")
    hydro = pl.read_parquet(ROOT / "data" / "processed" / "nve_hydrology.parquet").filter(
        ~pl.col("is_forecast"), pl.col("iso_year") >= 1995
    )
    return filling, hydro


def _grid(df: pl.DataFrame, value: str) -> tuple[list, list, list]:
    df = df.filter(pl.col("iso_week") <= 52)
    wide = df.pivot(on="iso_week", index="iso_year", values=value, sort_columns=True).sort(
        "iso_year"
    )
    weeks = [c for c in wide.columns if c != "iso_year"]
    return (
        [int(w) for w in weeks],
        wide["iso_year"].to_list(),
        wide.select(weeks).to_numpy().round(2).tolist(),
    )


def year_chart(filling: pl.DataFrame, hydro: pl.DataFrame) -> go.Figure:
    fig = make_subplots(
        rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.08,
        subplot_titles=["Magasinene, prosentpoeng fra normalen",
                        "Vann, snø og grunnvann samlet, TWh fra normalen"],
    )  # fmt: skip
    for i, area in enumerate(AREAS):
        part = filling.filter(pl.col("area") == area).with_columns(pp=100 * pl.col("deviation"))
        x, y, z = _grid(part, "pp")
        fig.add_trace(
            go.Heatmap(
                x=x, y=y, z=z, zmin=-30, zmax=30, zmid=0, colorscale=DRY_WET, visible=i == 0,
                colorbar={"x": 0.44, "len": 0.8, "thickness": 10, "ticksuffix": " pp"},
                hovertemplate="%{y}, uke %{x}: %{z:+.0f} prosentpoeng fra normalen<extra></extra>",
                xgap=0.5, ygap=0.5,
            ),
            row=1, col=1,
        )  # fmt: skip
        h = hydro.filter(pl.col("area") == area)
        x, y, z = _grid(h, "balance_twh")
        lim = float(h["balance_twh"].abs().quantile(0.98))
        fig.add_trace(
            go.Heatmap(
                x=x, y=y, z=z, zmin=-lim, zmax=lim, zmid=0, colorscale=DRY_WET, visible=i == 0,
                colorbar={"x": 1.0, "len": 0.8, "thickness": 10, "ticksuffix": " TWh"},
                hovertemplate="%{y}, uke %{x}: %{z:+.1f} TWh fra normalen<extra></extra>",
                xgap=0.5, ygap=0.5,
            ),
            row=1, col=2,
        )  # fmt: skip
    labels = [f.AREAS[a] for a in AREAS]
    charts.style(fig, yaxis={}, xaxis={}, legend=False)
    weeks = {"tickvals": [1, 9, 18, 27, 36, 45], "showgrid": False,
             "ticktext": ["jan", "mar", "mai", "jul", "sep", "nov"]}  # fmt: skip
    fig.update_layout(
        height=620, hovermode="closest", margin={"t": 90, "l": 50, "r": 40},
        xaxis=weeks, xaxis2=weeks,
        yaxis={"autorange": "reversed", "dtick": 5, "showgrid": False},
        updatemenus=charts.option_menu(labels, 2),
    )  # fmt: skip
    fig.layout.updatemenus[0].update(x=0, xanchor="left", y=1.16, yanchor="bottom")
    return fig


def driest(filling: pl.DataFrame, area: str = "NO2") -> tuple[int, float, list[int]]:
    """The latest week: its deviation, and the years that were drier in the same week."""
    part = filling.filter(pl.col("area") == area).sort("week_end")
    last = part.row(-1, named=True)
    same = part.filter(
        pl.col("iso_week") == last["iso_week"], pl.col("iso_year") != last["iso_year"]
    )
    drier = same.filter(pl.col("deviation") < last["deviation"])["iso_year"].to_list()
    return last["iso_week"], 100 * last["deviation"], drier
