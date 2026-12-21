"""Figures and numbers for the page Hvem bruker strømmen: use by group (SSB), data centres
and Norgespris (Elhub). The Norgespris method is in analysis/norgespris.py."""

from __future__ import annotations

import sys
from pathlib import Path

import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

import _charts as charts

# Quarto runs pages from site/, so make the repo root importable to reuse the analysis.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import norgespris  # noqa: E402

PROCESSED = norgespris.ROOT / "data" / "processed"
SINCE = 2015

GROUPS = {
    "homes": "Boliger og hytter",
    "energy_intensive_industry": "Kraftkrevende industri",
    "other_services": "Butikker, kontorer og andre tjenester",
    "oil_and_gas": "Olje og gass",
    "other_industry": "Annen industri",
    "other": "Landbruk, bygg, kraftforsyning og annet",
    "it_and_communication": "IT og datasentre",
}
AREAS = {
    "NO1": "Øst-Norge (NO1)",
    "NO3": "Midt-Norge (NO3)",
    "NO4": "Nord-Norge (NO4)",
    "NO2": "Sør-Norge (NO2)",
    "NO5": "Vest-Norge (NO5)",
}
AREA_COLOURS = {
    "NO1": "#257de0", "NO3": "#c98500", "NO4": "#7a4fb5", "NO2": "#f47230", "NO5": "#00a383",
}  # fmt: skip
LEVEL, UP, DOWN = "#a991d4", "#257de0", "#f47230"
PLACEBO, AFTER = "#8a8a8a", "#257de0"


def number(x: float, decimals: int = 1) -> str:
    return f"{x:.{decimals}f}".replace(".", ",").replace("-", "−")


# Use by group ---------------------------------------------------------------------------


def load_groups() -> pl.DataFrame:
    return pl.read_parquet(PROCESSED / "consumption.parquet")


def change(groups: pl.DataFrame, since: int = SINCE) -> pl.DataFrame:
    """Latest use, change since ``since`` and share of the total, largest group first."""
    last = groups["year"].max()
    then = groups.filter(year=since).select("group", then="twh")
    return (
        groups.filter(year=last)
        .join(then, on="group")
        .with_columns(change=pl.col("twh") - pl.col("then"), share=pl.col("twh") / pl.sum("twh"))
        .sort("twh", descending=True)
    )


def groups_chart(groups: pl.DataFrame) -> go.Figure:
    rows = change(groups).sort("twh")
    last = groups["year"].max()
    labels = [GROUPS[g] for g in rows["group"]]
    signed = [("+" if x > 0 else "") + number(x) for x in rows["change"]]
    fig = make_subplots(
        cols=2, shared_yaxes=True, horizontal_spacing=0.04, column_widths=[0.55, 0.45],
        subplot_titles=(f"<b>Forbruk i {last}</b>, TWh", f"<b>Endring siden {SINCE}</b>, TWh"),
    )  # fmt: skip
    fig.add_trace(
        go.Bar(
            x=rows["twh"], y=labels, orientation="h", marker={"color": LEVEL},
            text=[number(x) for x in rows["twh"]], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %{x:.1f} TWh<extra></extra>",
        ),
        row=1, col=1,
    )  # fmt: skip
    fig.add_trace(
        go.Bar(
            x=rows["change"], y=labels, orientation="h", text=signed, textposition="outside",
            marker={"color": [UP if x > 0 else DOWN for x in rows["change"]]}, cliponaxis=False,
            hovertemplate="%{y}: %{x:+.1f} TWh<extra></extra>",
        ),
        row=1, col=2,
    )  # fmt: skip
    fig.update_layout(margin={"l": 270, "t": 40})
    charts.style(fig, yaxis={"showgrid": False, "ticks": ""}, xaxis={}, legend=False)
    fig.update_xaxes(visible=False, showgrid=False)
    fig.update_xaxes(range=[0, rows["twh"].max() * 1.12], col=1)
    low, high = rows["change"].min(), rows["change"].max()
    fig.update_xaxes(range=[min(low * 2.2, -0.8), high * 1.25], col=2)
    fig.update_yaxes(showline=False, ticks="")
    fig.add_vline(x=0, line={"color": "#888888", "width": 1}, col=2)
    # Titles left-aligned with their bars.
    for title, axis in zip(fig.layout.annotations, ("xaxis", "xaxis2"), strict=True):
        title.update(x=fig.layout[axis].domain[0], xanchor="left", font={"size": 15})
    fig.update_layout(height=400, hovermode="closest", bargap=0.35)
    return fig


# Data centres ---------------------------------------------------------------------------


def load_datacentres() -> pl.DataFrame:
    return pl.read_parquet(PROCESSED / "elhub" / "datacentres.parquet")


def datacentre_months(daily: pl.DataFrame) -> pl.DataFrame:
    """GWh per month and area. A last month that is not finished is left out."""
    last = daily["date"].max()
    month = pl.col("date").dt.truncate("1mo")
    return (
        daily.filter((month < last.replace(day=1)) | (pl.lit(last) == pl.lit(last).dt.month_end()))
        .group_by("area", month=month)
        .agg(gwh=pl.col("kwh").sum() / 1e6)
        .sort("month", "area")
    )


def datacentre_years(daily: pl.DataFrame) -> dict[int, float]:
    """TWh per calendar year; the current year is only the days so far."""
    years = daily.group_by(year=pl.col("date").dt.year()).agg(twh=pl.col("kwh").sum() / 1e9)
    return dict(years.sort("year").iter_rows())


def datacentre_same_period(daily: pl.DataFrame, year: int) -> tuple[float, float]:
    """TWh in ``year`` as far as the data go, and in the same days the year before."""
    in_year, day = pl.col("date").dt.year(), pl.col("date").dt.ordinal_day()
    last_day = daily.filter(in_year == year).select(day.max()).item()
    rows = daily.filter(day <= last_day)
    return tuple(rows.filter(in_year == y)["kwh"].sum() / 1e9 for y in (year, year - 1))


def datacentre_chart(daily: pl.DataFrame) -> go.Figure:
    months = datacentre_months(daily)
    fig = go.Figure()
    for area, label in AREAS.items():
        rows = months.filter(area=area)
        fig.add_trace(
            go.Bar(
                x=rows["month"], y=rows["gwh"], name=label, marker={"color": AREA_COLOURS[area]},
                hovertemplate=f"{label}: %{{y:.0f}} GWh<extra></extra>",
            )
        )  # fmt: skip
    charts.style(
        fig,
        yaxis={"title": {"text": "GWh per måned"}},
        xaxis={"dtick": "M12", "tickformat": "%Y", "hoverformat": "%m.%Y"},
    )
    fig.update_layout(barmode="stack", bargap=0.15)
    return fig


# Norgespris -----------------------------------------------------------------------------


def norgespris_share(group: str) -> float:
    """Share of all metering points with Norgespris now, in percent."""
    counts = pl.read_parquet(PROCESSED / "elhub" / "norgespris_counts.parquet")
    rows = counts.filter(pl.col("date") == counts["date"].max(), group=group)
    return 100 * rows["with_norgespris"].sum() / rows["metering_points"].sum()


def gap_chart(gaps: pl.DataFrame) -> go.Figure:
    monthly = norgespris.monthly(gaps)
    fig = go.Figure()
    for area in ("NO1", "NO2", "NO5"):
        rows = monthly.filter(area=area)
        fig.add_trace(
            go.Scatter(
                x=rows["month"], y=rows["gap"], name=AREAS[area], mode="lines+markers",
                line={"color": AREA_COLOURS[area], "width": 3}, marker={"size": 6},
                hovertemplate=f"{AREAS[area]}: %{{y:+.1f}} %<extra></extra>",
            )
        )  # fmt: skip
    # Each point is a whole month drawn at its first day, so the line sits before October.
    start = norgespris.START.replace(month=9, day=16)
    fig.add_vline(x=start, line={"color": "#888888", "width": 1.5, "dash": "dash"})
    fig.add_annotation(
        x=start, y=1, yref="paper", text="Norgespris innføres", showarrow=False,
        xanchor="right", xshift=-6, yanchor="top",
    )  # fmt: skip
    fig.add_hline(y=0, line={"color": "#888888", "width": 1})
    charts.style(
        fig,
        yaxis={"title": {"text": "Forskjell, prosent"}, "range": [-2, 5.5], "zeroline": False},
        xaxis={"dtick": "M3", "tickformat": "%m.%Y", "hoverformat": "%m.%Y"},
    )
    return fig


def hour_chart(hours: pl.DataFrame) -> go.Figure:
    fig = go.Figure()
    for winter, label, colour, width in (
        ("placebo", "Vinteren før Norgespris (2024/25)", PLACEBO, 2),
        ("norgespris", "Vinteren med Norgespris (2025/26)", AFTER, 3.5),
    ):
        rows = hours.filter(winter=winter)
        fig.add_trace(
            go.Scatter(
                x=rows["hour"], y=rows["gap"], name=label, mode="lines",
                line={"color": colour, "width": width, "dash": "dash" if width == 2 else "solid"},
                hovertemplate="%{y:+.1f} %<extra>" + label + "</extra>",
            )
        )  # fmt: skip
    fig.add_hline(y=0, line={"color": "#888888", "width": 1})
    ticks = list(range(0, 24, 3))
    charts.style(
        fig,
        yaxis={"title": {"text": "Forskjell, prosent"}, "range": [-2, 5.5], "zeroline": False},
        xaxis={"tickvals": ticks, "ticktext": [f"kl. {h:02d}" for h in ticks]},
    )
    fig.update_layout(height=400)
    return fig


def size_table(gaps: pl.DataFrame) -> str:
    """The gap in the Norgespris winter per area and yearly use, as a Markdown table."""
    rows = norgespris.winter(gaps, "norgespris", ["area", "size"])
    cells = {(r["area"], r["size"]): number(r["gap"]) for r in rows.iter_rows(named=True)}
    lines = ["| Strømbruk per år | " + " | ".join(AREAS[a] for a in ("NO1", "NO2", "NO5")) + " |"]
    lines.append("|---|---:|---:|---:|")
    for size, label in (
        ("low", "1 000–8 000 kWh"), ("medium", "8 000–16 000 kWh"), ("high", "16 000–50 000 kWh"),
    ):  # fmt: skip
        values = " | ".join(f"+{cells[a, size]} %" for a in ("NO1", "NO2", "NO5"))
        lines.append(f"| {label} | {values} |")
    return "\n".join(lines).replace(" %", "&nbsp;%")
