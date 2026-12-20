"""Figure 3 on the front page: "Har døgnet endret seg?". Data only.

Reads results/daily_profile (analysis/daily_profile.py): for NO2 and Germany, a heatmap of the
price in each hour relative to the month's average, and below it, on the same monthly time
axis, how much cheaper the four cheapest hours were and how often the price was negative.
"""

from __future__ import annotations

import _prices as p
import numpy as np
import plotly.graph_objects as go
import polars as pl

import _charts as charts

RESULTS = p.DATA_DIR.parent.parent.parent / "results" / "daily_profile"
ZONES = ("NO2", "DE")
EARLY, LATE = (2016, 2019), (2023, 2026)

# Diverging: blue = cheaper than the month's average, red = dearer, grey = average.
DIVERGING = [
    [0.0, "#1757ac"], [0.25, "#6aabf1"], [0.5, "#efefef"], [0.75, "#f08a8a"], [1.0, "#c42f30"],
]  # fmt: skip
RATIO_RANGE = (50, 150)  # percent of the month's average

PANELS = {  # (bottom, top) of each y-axis as a fraction of the plot height
    "NO2": (0.62, 1.00),
    "DE": (0.20, 0.55),
    "saving": (0.00, 0.13),
}
TITLES = {
    "NO2": "NO2 Sørvest-Norge: pris time for time, i prosent av månedens snitt",
    "DE": "Tyskland: pris time for time, i prosent av månedens snitt",
    "saving": "De fire billigste timene i døgnet, prosent under døgnsnittet",
}


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    if not (RESULTS / "profile.parquet").exists():
        from analysis import daily_profile

        daily_profile.main()
    return pl.read_parquet(RESULTS / "profile.parquet"), pl.read_parquet(
        RESULTS / "monthly.parquet"
    )


def _saving(monthly: pl.DataFrame, zone: str, years: tuple[int, int]) -> float:
    rows = monthly.filter(
        (pl.col("zone") == zone) & pl.col("month").dt.year().is_between(*years)
    ).drop_nulls("saving")
    return rows["saving"].mean()


def summary(monthly: pl.DataFrame) -> str:
    no2_early, no2_late = _saving(monthly, "NO2", EARLY), _saving(monthly, "NO2", LATE)
    de_early, de_late = _saving(monthly, "DE", EARLY), _saving(monthly, "DE", LATE)
    return (
        f"I {EARLY[0]}–{EARLY[1]} var de fire billigste timene i døgnet i snitt "
        f"**{round(100 * no2_early)}&nbsp;%** billigere enn døgnsnittet i NO2. "
        f"I {LATE[0]}–{LATE[1]} var de **{round(100 * no2_late)}&nbsp;%** billigere. "
        f"I Tyskland var tallene {round(100 * de_early)}&nbsp;% og "
        f"{round(100 * de_late)}&nbsp;%."
    )


def _grid(profile: pl.DataFrame, zone: str) -> tuple[list, np.ndarray, np.ndarray]:
    wide = (
        profile.filter(pl.col("zone") == zone)
        .with_columns(pct=100 * pl.col("ratio"))
        .sort("month", "hour")
    )
    months = wide["month"].unique().sort().to_list()
    pct = wide.pivot(on="month", index="hour", values="pct").sort("hour")
    price = wide.pivot(on="month", index="hour", values="price").sort("hour")
    cols = [str(m) for m in months]
    return months, pct.select(cols).to_numpy(), price.select(cols).to_numpy()


def chart(profile: pl.DataFrame, monthly: pl.DataFrame) -> go.Figure:
    fig = go.Figure()
    axes = {"NO2": "y", "DE": "y2", "saving": "y3"}
    for zone in ZONES:
        months, pct, price = _grid(profile, zone)
        fig.add_trace(
            go.Heatmap(
                x=months, y=list(range(24)), z=pct, customdata=price, yaxis=axes[zone],
                coloraxis="coloraxis", name=p.label(zone),
                hovertemplate=(
                    f"{p.label(zone)}<br>%{{x|%m.%Y}}, kl. %{{y:02d}}: "
                    "%{z:.0f} % av månedssnittet (%{customdata:.0f} EUR/MWh)<extra></extra>"
                ),
            )
        )  # fmt: skip
    for zone in ZONES:
        rows = monthly.filter(pl.col("zone") == zone)
        fig.add_trace(
            go.Scatter(
                x=rows["month"], y=100 * rows["saving"], yaxis="y3", name=p.label(zone),
                line={"color": p.colour(zone), "width": 2},
                customdata=np.column_stack([rows["saving_eur"], 100 * rows["negative_share"]]),
                hovertemplate=(
                    f"{p.label(zone)}, %{{x|%m.%Y}}: %{{y:.0f}} % under døgnsnittet "
                    "(%{customdata[0]:.0f} EUR/MWh). Negative timer: %{customdata[1]:.1f} %"
                    "<extra></extra>"
                ),
            )
        )  # fmt: skip

    hour_axis = {"tickvals": [0, 6, 12, 18, 23], "ticktext": ["00", "06", "12", "18", "23"],
                 "title": {"text": "Time"}, "showgrid": False}  # fmt: skip
    layout = {
        "xaxis": {"type": "date", "anchor": "y3", "tickformat": "%Y", "dtick": "M12",
                  "ticks": "outside", "showgrid": False},
        "yaxis": {**hour_axis, "domain": PANELS["NO2"], "anchor": "x"},
        "yaxis2": {**hour_axis, "domain": PANELS["DE"], "anchor": "x"},
        "yaxis3": {"domain": PANELS["saving"], "anchor": "x", "ticksuffix": " %",
                   "rangemode": "tozero", "showgrid": True, "gridcolor": charts.GRID},
    }  # fmt: skip
    fig.update_layout(
        **layout,
        coloraxis={
            "colorscale": DIVERGING, "cmin": RATIO_RANGE[0], "cmax": RATIO_RANGE[1], "cmid": 100,
            "colorbar": {"title": {"text": "% av<br>snittet"}, "ticksuffix": " %",
                         "len": 0.75, "y": 0.6, "yanchor": "middle", "thickness": 14},
        },
        template="simple_white",
        separators=", ",
        height=900,
        margin={"l": 60, "r": 20, "t": 40, "b": 40},
        font={"family": "system-ui, -apple-system, Segoe UI, sans-serif", "size": 13},
        hovermode="closest",
        legend={"orientation": "h", "x": 1, "xanchor": "right", "y": PANELS["saving"][1],
                "yanchor": "bottom"},
        plot_bgcolor="#ffffff",
    )  # fmt: skip
    for panel, (_, top) in PANELS.items():
        fig.add_annotation(
            text=f"<b>{TITLES[panel]}</b>", x=0, xref="paper", xanchor="left", y=top,
            yref="paper", yanchor="bottom", showarrow=False, font={"size": 13},
        )  # fmt: skip
    return fig
