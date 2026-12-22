"""Figures for «Hvor mye vann har vi?» (fyllingsgrad.qmd).

``year_chart`` (vannaar): one row per year, one column per month, coloured by how far the water
was from normal: reservoirs against the moving normal (analysis/filling_normal.py), or water,
snow and ground water together against NVE's normal (nve_hydrology, balance_twh).
Data only.
"""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import polars as pl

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


MONTHS = ["jan", "feb", "mar", "apr", "mai", "jun", "jul", "aug", "sep", "okt", "nov", "des"]
MEASURES = {
    "reservoir": ("Magasinene", "prosentpoeng fra normalen", " pp", 30.0, 0),
    "balance": ("Vann, snø og grunnvann samlet", "TWh fra normalen", " TWh", None, 1),
}


def monthly(filling: pl.DataFrame, hydro: pl.DataFrame) -> pl.DataFrame:
    """Per area, year and month: reservoirs in pp from the normal, and the balance in TWh."""
    res = (
        filling.with_columns(year=pl.col("week_end").dt.year(), month=pl.col("week_end").dt.month())
        .group_by("area", "year", "month")
        .agg(reservoir=100 * pl.col("deviation").mean())
    )
    bal = (
        hydro.with_columns(year=pl.col("week_end").dt.year(), month=pl.col("week_end").dt.month())
        .group_by("area", "year", "month")
        .agg(balance=pl.col("balance_twh").mean())
    )
    return (
        res.join(bal, on=["area", "year", "month"], how="full", coalesce=True)
        .filter(pl.col("year") >= 1995)
        .with_columns(pl.col("reservoir").round(1), pl.col("balance").round(2))
        .sort("area", "year", "month")
    )


def _grid(df: pl.DataFrame, value: str) -> tuple[list, list]:
    """Rows of years, 12 columns of months (None where there is no data)."""
    years = list(range(int(df["year"].min()), int(df["year"].max()) + 1))
    cells = {(r["year"], r["month"]): r[value] for r in df.iter_rows(named=True)}
    return years, [[cells.get((y, m)) for m in range(1, 13)] for y in years]


def year_chart(m: pl.DataFrame) -> go.Figure:
    """One heat map, years down and months across. Menus: area, and reservoirs or all water."""
    fig = go.Figure()
    grids = {}
    for i, area in enumerate(AREAS):
        part = m.filter(pl.col("area") == area)
        for key in MEASURES:
            grids[area, key] = _grid(part.drop_nulls(key), key)
        years, z = grids[area, "reservoir"]
        fig.add_trace(
            go.Heatmap(
                x=MONTHS, y=years, z=z, zmin=-30, zmax=30, zmid=0, colorscale=DRY_WET,
                visible=i == 0, xgap=2, ygap=2,
                colorbar={"len": 0.85, "thickness": 12, "ticksuffix": " pp"},
                hovertemplate="%{x} %{y}: %{z:+.0f} prosentpoeng fra normalen<extra></extra>",
            )
        )  # fmt: skip
    # The balance in TWh differs a lot in size between the areas, so each gets its own scale.
    lim = {a: float(m.filter(pl.col("area") == a)["balance"].abs().quantile(0.98)) for a in AREAS}
    measure_buttons = []
    for key, (label, unit, suffix, cap, dec) in MEASURES.items():
        c = [cap or lim[a] for a in AREAS]
        measure_buttons.append(
            {"label": label, "method": "restyle", "args": [{
                "y": [grids[a, key][0] for a in AREAS], "z": [grids[a, key][1] for a in AREAS],
                "zmin": [-v for v in c], "zmax": c, "colorbar.ticksuffix": suffix,
                "hovertemplate": f"%{{x}} %{{y}}: %{{z:+.{dec}f}} {unit}<extra></extra>",
            }]}
        )  # fmt: skip
    labels = [f.AREAS[a] for a in AREAS]
    charts.style(fig, yaxis={}, xaxis={}, legend=False)
    fig.update_layout(
        height=640, hovermode="closest", margin={"t": 60, "l": 50, "r": 20},
        xaxis={"side": "top", "showgrid": False, "ticks": ""},
        yaxis={"autorange": "reversed", "dtick": 5, "showgrid": False, "ticks": ""},
        updatemenus=[
            {**charts.option_menu(labels, 1)[0], "x": 0, "xanchor": "left", "y": 1.08,
             "yanchor": "bottom"},
            {"type": "buttons", "direction": "right", "buttons": measure_buttons, "active": 0,
             "showactive": True, "x": 1, "xanchor": "right", "y": 1.08, "yanchor": "bottom"},
        ],
    )  # fmt: skip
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
