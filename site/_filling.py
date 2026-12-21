"""Data, numbers and charts for the reservoir filling page (fyllingsgrad.qmd).

The leading underscore stops Quarto from treating this file as a page.
All text returned from here is Norwegian, since it ends up on the website.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts

PROCESSED = Path(__file__).resolve().parent.parent / "data" / "processed"
DATA_PATH = PROCESSED / "nve_reservoir.parquet"
HYDROLOGY_PATH = PROCESSED / "nve_hydrology.parquet"

AREAS = {
    "NO": "Hele landet",
    "NO1": "NO1 Øst-Norge",
    "NO2": "NO2 Sørvest-Norge",
    "NO3": "NO3 Midt-Norge",
    "NO4": "NO4 Nord-Norge",
    "NO5": "NO5 Vest-Norge",
}
DEFAULT_AREA = "NO"

# SSB, ssb.no/elektrisitet, table 7: gross consumption (bruttoforbruk) 2025 = 138 993 GWh.
CONSUMPTION_TWH = 139.0
CONSUMPTION_YEAR = 2025
# SSB: average household electricity use 2024, excluding cabins, incl. home EV charging.
HOUSEHOLD_KWH = 14_700
HOUSEHOLD_YEAR = 2024

MONTHS = [
    "januar", "februar", "mars", "april", "mai", "juni",
    "juli", "august", "september", "oktober", "november", "desember",
]  # fmt: skip


# --- Loading and formatting -----------------------------------------------------------


def load() -> pl.DataFrame:
    return pl.read_parquet(DATA_PATH).filter(pl.col("area").is_in(list(AREAS)))


def load_snow(filling: pl.DataFrame) -> pl.DataFrame:
    """NVE's weekly snow and hydrological balance, up to the newest week in ``filling``.

    NVE also publishes a forecast for the current week, which is left out here.
    """
    return pl.read_parquet(HYDROLOGY_PATH).filter(pl.col("week_end") <= filling["week_end"].max())


def number(x: float, decimals: int = 1) -> str:
    """Norwegian number formatting: decimal comma, minus sign, space as thousands separator."""
    text = f"{x:,.{decimals}f}".replace(",", " ").replace(".", ",")
    return text.replace("-", "−")


def percent(ratio: float) -> str:
    return f"{number(100 * ratio)}&nbsp;%"  # HTML non-breaking space: keeps "%" on the line


def points(deviation: float) -> str:
    """A difference in filling ratio, in percentage points, with an explicit sign."""
    sign = "+" if deviation > 0 else ""
    return f"{sign}{number(100 * deviation)} prosentpoeng"


def date(d: dt.date) -> str:
    return f"{d.day}. {MONTHS[d.month - 1]} {d.year}"


# --- Numbers for the text ------------------------------------------------------------


def latest(df: pl.DataFrame) -> pl.DataFrame:
    """The most recent week, one row per area, in the order of AREAS."""
    last_week = df["week_end"].max()
    order = pl.DataFrame({"area": list(AREAS), "order": range(len(AREAS))})
    return df.filter(pl.col("week_end") == last_week).join(order, on="area").sort("order")


def latest_row(df: pl.DataFrame, area: str) -> dict:
    """The most recent week for one area, as a dict of column -> value."""
    return latest(df).filter(pl.col("area") == area).row(0, named=True)


def status_table(df: pl.DataFrame) -> str:
    """Markdown table: filling now, normal for the week, and deviation, per area."""
    lines = [
        "| Område | Fyllingsgrad | Normalt for uka | Avvik | Mot de siste 20 årene |",
        "|:--|--:|--:|--:|:--|",
    ]
    for row in latest(df).iter_rows(named=True):
        if row["filling_ratio"] < row["min_ratio_20y"]:
            context = "Under laveste"
        elif row["filling_ratio"] > row["max_ratio_20y"]:
            context = "Over høyeste"
        else:
            context = "Innenfor"
        lines.append(
            f"| {AREAS[row['area']]} | {percent(row['filling_ratio'])} "
            f"| {percent(row['median_ratio_20y'])} | {points(row['deviation_from_median'])} "
            f"| {context} |"
        )
    return "\n".join(lines)


def one_point_table(df: pl.DataFrame) -> str:
    """Markdown table: how much energy 1 percentage point is in each area."""
    lines = [
        "| Område | Magasinkapasitet | 1 prosentpoeng | 10 prosentpoeng |",
        "|:--|--:|--:|--:|",
    ]
    for row in latest(df).iter_rows(named=True):
        capacity = row["capacity_twh"]
        lines.append(
            f"| {AREAS[row['area']]} | {number(capacity)} TWh "
            f"| {number(capacity / 100, 2)} TWh | {number(capacity / 10)} TWh |"
        )
    return "\n".join(lines)


def national_point_twh(df: pl.DataFrame) -> float:
    return latest(df).filter(pl.col("area") == "NO")["capacity_twh"].item() / 100


def point_in_days(df: pl.DataFrame) -> float:
    """1 percentage point nationally, in days of Norway's average consumption."""
    return national_point_twh(df) / (CONSUMPTION_TWH / 365)


def point_in_households(df: pl.DataFrame) -> float:
    """1 percentage point nationally, in households' annual consumption."""
    return national_point_twh(df) * 1e9 / HOUSEHOLD_KWH


def snow_stats(snow: pl.DataFrame) -> pl.DataFrame:
    """Lowest, median and highest snow per area and week over the last 20 complete years."""
    this_year = snow["iso_year"].max()
    return (
        snow.filter(pl.col("iso_year").is_between(this_year - 20, this_year - 1))
        .group_by("area", "iso_week")
        .agg(
            low=pl.col("snow_twh").min(),
            median=pl.col("snow_twh").median(),
            high=pl.col("snow_twh").max(),
        )
        .sort("area", "iso_week")
    )


def snow_now(snow: pl.DataFrame, area: str = DEFAULT_AREA) -> dict:
    """The newest week for one area: snow, the median for the week, and NVE's balance."""
    row = snow.filter(pl.col("area") == area).sort("week_end").row(-1, named=True)
    median = snow_stats(snow).filter(area=area, iso_week=row["iso_week"])["median"].item()
    return row | {"median_twh": median}


def snow_peaks(snow: pl.DataFrame, area: str = DEFAULT_AREA) -> pl.DataFrame:
    """The most snow there was in each year, lowest year first.

    The first year of the series and the current year before June are left out, since
    their peak may be missing.
    """
    return (
        snow.filter(pl.col("area") == area)
        .group_by("iso_year")
        .agg(
            pl.col("snow_twh").max(), first=pl.col("iso_week").min(), last=pl.col("iso_week").max()
        )
        .filter((pl.col("first") == 1) & (pl.col("last") >= 23))
        .select("iso_year", "snow_twh")
        .sort("snow_twh")
    )


def snow_peak_text(peaks: pl.DataFrame) -> str:
    """How much snow there was at the most in the newest year, against all other years."""
    newest = peaks.sort("iso_year").row(-1, named=True)
    others = peaks.filter(pl.col("iso_year") < newest["iso_year"])
    normal = others.filter(pl.col("iso_year") >= newest["iso_year"] - 20)["snow_twh"].median()
    text = (
        f"I {newest['iso_year']} lå det på det meste snø tilsvarende "
        f"{number(newest['snow_twh'])} TWh i fjellet. Normalt er toppen "
        f"{number(normal, 0)} TWh."
    )
    # Differences below 0.1 TWh are far smaller than the uncertainty in the snow model.
    lower = others.filter(pl.col("snow_twh") < newest["snow_twh"] - 0.1)
    equal = others.filter((pl.col("snow_twh") - newest["snow_twh"]).abs() <= 0.1)
    if lower.is_empty():
        text += f" Ingen år siden {others['iso_year'].min()} har hatt en lavere topp"
        years = " og ".join(str(y) for y in equal["iso_year"].sort())
        text += f", men {years} var på samme nivå." if years else "."
    return text


def under_or_over(twh: float) -> str:
    """'11 TWh under' or '3 TWh over'."""
    return f"{number(abs(twh), 0)} TWh {'under' if twh < 0 else 'over'}"


# --- Charts --------------------------------------------------------------------------

PLOTLY_CONFIG = charts.PLOTLY_CONFIG


def season_chart(df: pl.DataFrame, snow: pl.DataFrame) -> go.Figure:
    """Reservoir filling and the snow above it, by ISO week, on a shared week axis.

    Both panels show this year and last year against the last 20 years. The dropdown
    switches the area in both panels.
    """
    this_year = latest(df)["iso_year"].max()
    all_snow_stats = snow_stats(snow)
    fig = go.Figure()
    for area in AREAS:
        visible = area == DEFAULT_AREA
        a = df.filter(pl.col("area") == area)
        stats = a.unique("iso_week").sort("iso_week")
        charts.add_season_band(
            fig,
            x=stats["iso_week"].to_list(),
            low=stats["min_ratio_20y"].to_list(),
            median=stats["median_ratio_20y"].to_list(),
            high=stats["max_ratio_20y"].to_list(),
            band_label="Laveste–høyeste, siste 20 år",
            hover_format="%{y:.1%}",
            visible=visible,
        )
        for year in (this_year - 1, this_year):
            y = a.filter(pl.col("iso_year") == year).sort("iso_week")
            charts.add_year_line(
                fig,
                x=y["iso_week"].to_list(),
                y=y["filling_ratio"].to_list(),
                year=year,
                this_year=year == this_year,
                hover_format="%{y:.1%}",
                visible=visible,
            )

        first_snow_trace = len(fig.data)
        a = snow.filter(pl.col("area") == area)
        stats = all_snow_stats.filter(pl.col("area") == area)
        charts.add_season_band(
            fig,
            x=stats["iso_week"].to_list(),
            low=stats["low"].to_list(),
            median=stats["median"].to_list(),
            high=stats["high"].to_list(),
            band_label="Laveste–høyeste, siste 20 år",
            hover_format="%{y:.1f} TWh",
            visible=visible,
        )
        for year in (this_year - 1, this_year):
            y = a.filter(pl.col("iso_year") == year).sort("iso_week")
            charts.add_year_line(
                fig,
                x=y["iso_week"].to_list(),
                y=y["snow_twh"].to_list(),
                year=year,
                this_year=year == this_year,
                hover_format="%{y:.1f} TWh",
                visible=visible,
            )
        for trace in fig.data[first_snow_trace:]:
            trace.update(yaxis="y2", showlegend=False, name=f"Snø, {trace.name}")

    fig.update_layout(
        updatemenus=charts.option_menu(
            list(AREAS.values()), 10, active=list(AREAS).index(DEFAULT_AREA)
        )
    )
    charts.style(
        fig,
        yaxis={"title": "Fyllingsgrad", "tickformat": ".0%", "range": [0, 1.02],
               "domain": [0.45, 1]},
        xaxis={"title": "Uke", "range": [1, 53], "dtick": 4, "anchor": "y2"},
    )  # fmt: skip
    return fig.update_layout(
        height=640,
        hoversubplots="axis",
        yaxis2={"title": "Snø (TWh)", "domain": [0, 0.38], "rangemode": "tozero",
                "showgrid": True, "gridcolor": charts.GRID},
    )  # fmt: skip


def deviation_chart(df: pl.DataFrame) -> go.Figure:
    """Deviation from the 20-year median over time, in percentage points."""
    fig = go.Figure()
    for area in AREAS:
        a = df.filter(pl.col("area") == area).sort("week_end")
        fig.add_trace(
            go.Scatter(
                x=a["week_end"].to_list(), y=(100 * a["deviation_from_median"]).to_list(),
                mode="lines", line={"color": charts.THIS_YEAR, "width": 1.5},
                name="Avvik fra normalen", showlegend=False,
                hovertemplate="%{y:+.1f} prosentpoeng<extra></extra>",
                visible=area == DEFAULT_AREA,
            )
        )  # fmt: skip
    fig.add_hline(y=0, line={"color": charts.MEDIAN, "width": 1})
    labels = list(AREAS.values())
    fig.update_layout(
        updatemenus=charts.option_menu(labels, 1, active=list(AREAS).index(DEFAULT_AREA))
    )
    return charts.style(
        fig,
        yaxis={"title": "Prosentpoeng fra normalen", "zeroline": False},
        xaxis={
            "title": None,
            "hoverformat": "%d.%m.%Y",
            "rangeselector": {
                "buttons": [
                    {"count": 5, "label": "5 år", "step": "year", "stepmode": "backward"},
                    {"count": 10, "label": "10 år", "step": "year", "stepmode": "backward"},
                    {"label": "Alt", "step": "all"},
                ],
                "x": 0,
                "y": 1.15,
                "yanchor": "bottom",
            },
        },
    )
