"""Figures for «Hvordan henger vi sammen med Europa?» (kontinentet.qmd). Data only.

- ``production_chart`` (produksjon-naboer): what makes the power, month by month, in Germany
  (SMARD, CC BY 4.0, from 2015), with ``norway_box`` beside it (Elhub, CC BY 4.0, from 2021).
- ``coupling_chart`` (sammenkobling): net flow per neighbour per month (ENTSO-E physical flows,
  CC BY 4.0), above the share of the time NO2 had the same price as each neighbour with open
  prices (Energy-Charts, CC BY 4.0; analysis/coupling.py).
"""

from __future__ import annotations

import sys
from pathlib import Path

import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

import _charts as charts
import _events as ev

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from analysis import flows as flow_analysis  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
SOURCES = {  # name on the site -> colour; fixed across countries, not area colours
    "vann": ("Vannkraft", "#3b8bd9"), "vind": ("Vind", "#00a383"), "sol": ("Sol", "#f2a600"),
    "kjernekraft": ("Kjernekraft", "#7a4fb5"), "gass": ("Gass", "#f47230"),
    "steinkull": ("Steinkull", "#6b6b6b"), "brunkull": ("Brunkull", "#8c510a"),
    "bio": ("Bio", "#a3b86c"), "varme": ("Varmekraft", "#d6457a"),
    "pumpekraft": ("Pumpekraft", "#9fc4ee"), "annet": ("Annet", "#c8c8c8"),
}  # fmt: skip
NEIGHBOURS = {
    "Tyskland": "#257de0", "Nederland": "#7a4fb5", "Danmark": "#f47230",
    "Storbritannia": "#00a383", "Sverige": "#c98500", "Finland": "#d6457a",
}  # fmt: skip
SAME = {"DK1": "Vest-Danmark", "NL": "Nederland", "DE": "Tyskland", "SE4": "Sør-Sverige"}
SAME_COLOURS = {"DK1": "#f47230", "NL": "#7a4fb5", "DE": "#257de0", "SE4": "#c98500"}


def number(x: float, decimals: int = 0) -> str:
    return f"{x:,.{decimals}f}".replace(",", " ").replace(".", ",").replace("-", "−")


# --- what makes the power ---------------------------------------------------------------


def production() -> pl.DataFrame:
    """month, country, source, gwh."""
    de = pl.read_parquet(PROCESSED / "smard_generation_de.parquet").with_columns(
        country=pl.lit("DE")
    )
    no = (
        pl.read_parquet(PROCESSED / "elhub" / "production_sources.parquet")
        .group_by("month", "source")
        .agg(pl.col("gwh").sum())
        .with_columns(country=pl.lit("NO"))
    )
    return pl.concat([de.select(no.columns), no]).sort("country", "month", "source")


def share(df: pl.DataFrame, country: str, sources: list[str], years: tuple[int, int]) -> float:
    part = df.filter(pl.col("country") == country, pl.col("month").dt.year().is_between(*years))
    return 100 * part.filter(pl.col("source").is_in(sources))["gwh"].sum() / part["gwh"].sum()


def production_chart(df: pl.DataFrame, events: pl.DataFrame) -> go.Figure:
    """Germany: the share of each source, month by month, since 2015."""
    fig = go.Figure()
    part = df.filter(pl.col("country") == "DE")
    for source in [s for s in SOURCES if s in set(part["source"])]:
        rows = part.filter(pl.col("source") == source).sort("month")
        if rows["gwh"].sum() <= 0:
            continue
        name, colour = SOURCES[source]
        fig.add_trace(
            go.Scatter(
                x=rows["month"], y=rows["gwh"].clip(lower_bound=0), name=name,
                stackgroup="DE", groupnorm="percent", mode="lines",
                line={"width": 0.4, "color": colour}, fillcolor=colour,
                hovertemplate=f"{name}: %{{y:.0f}} %<extra></extra>",
            )
        )  # fmt: skip
    first, last = part["month"].min(), part["month"].max()
    charts.style(fig, yaxis={}, xaxis={}, legend=True)
    fig.update_layout(
        height=460, margin={"t": 30, "r": 10}, hovermode="x unified",
        yaxis={"ticksuffix": " %", "range": [0, 100], "showgrid": True, "gridcolor": charts.GRID},
        xaxis={"range": [first, last], "hoverformat": "%B %Y"},
        legend={"orientation": "h", "y": -0.1, "yanchor": "top", "x": 0, "traceorder": "normal"},
    )  # fmt: skip
    ev.add_lane(fig, events, x_range=(first, last), top=0.93)
    return fig


def norway_box(df: pl.DataFrame, years: tuple[int, int]) -> str:
    """HTML box beside the German chart: Norway's mix in one bar, and both countries' totals."""
    no = df.filter(pl.col("country") == "NO", pl.col("month").dt.year().is_between(*years))
    de = df.filter(pl.col("country") == "DE", pl.col("month").dt.year() == years[1])
    total = no["gwh"].sum()
    mix = (
        no.group_by("source").agg(pl.col("gwh").sum()).with_columns(pct=100 * pl.col("gwh") / total)
    )
    order = [s for s in SOURCES if s in set(mix["source"])]
    pct = {r["source"]: r["pct"] for r in mix.iter_rows(named=True)}
    bar = "".join(
        f'<i style="width:{pct[s]:.2f}%;background:{SOURCES[s][1]}" title="{SOURCES[s][0]}"></i>'
        for s in order
    )
    big = [s for s in order if pct[s] >= 1]
    small = 100 - sum(pct[s] for s in big)
    rows = "".join(
        f'<li><span style="background:{SOURCES[s][1]}"></span>{SOURCES[s][0]}'
        f"<b>{number(pct[s])} %</b></li>"
        for s in big
    )
    if small >= 0.5:
        rows += f'<li><span style="background:#c8c8c8"></span>Resten<b>{number(small)} %</b></li>'
    no_last = df.filter(pl.col("country") == "NO", pl.col("month").dt.year() == years[1])
    return (
        '<div class="norway-box">'
        f"<h4>Norge</h4><p class='sub'>Snitt {years[0]}–{years[1]}, fra Elhub</p>"
        f'<div class="mix">{bar}</div><ul>{rows}</ul>'
        f"<p class='sub'>Produksjon i {years[1]}: Norge {number(no_last['gwh'].sum() / 1000)} TWh, "
        f"Tyskland {number(de['gwh'].sum() / 1000)} TWh.</p></div>"
    )


# --- how we are connected ---------------------------------------------------------------


def monthly_flows() -> pl.DataFrame:
    """Net export in TWh per neighbour and month (negative: more came in than went out)."""
    flows = pl.concat([pl.read_parquet(p) for p in sorted((PROCESSED / "flows").glob("*.parquet"))])
    return (
        flow_analysis.abroad(flows)
        .group_by(
            "neighbour",
            month=pl.col("time_utc")
            .dt.convert_time_zone("Europe/Oslo")
            .dt.truncate("1mo")
            .dt.date(),
        )
        .agg(twh=pl.col("mw").sum() / 1e6, hours=pl.len())
        .sort("month", "neighbour")
    )


def monthly_same_price() -> pl.DataFrame:
    """Share of the time (percent) NO2 had the same price as each neighbour, per month.

    «Same» is less than 0.5 EUR/MWh apart (analysis/coupling.py). Also ``gap_X``: the
    neighbour's price minus NO2's, in øre/kWh with Norges Bank's EUR/NOK rate (positive: the
    neighbour was dearer).
    """
    w = pl.read_parquet(ROOT / "results" / "coupling" / "weekly.parquet")
    rate = pl.read_parquet(PROCESSED / "eur_nok.parquet").rename({"date": "week"})
    w = w.sort("week").join_asof(rate.sort("week"), on="week", strategy="nearest")
    cols = [pl.col(f"share_{z}_0_5").mean().alias(f"share_{z}") for z in SAME] + [
        ((pl.col(f"price_{z}") - pl.col("price_NO2")) * pl.col("eur_nok") / 10)
        .mean()
        .round(1)
        .alias(f"gap_{z}")
        for z in SAME
    ]
    return w.group_by(month=pl.col("week").dt.truncate("1mo")).agg(*cols).sort("month")


GAP_NOTE = "over null: naboen er dyrere enn NO2"


def coupling_chart(flows: pl.DataFrame, same: pl.DataFrame, events: pl.DataFrame) -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08)
    last_full = flows.filter(pl.col("hours") >= 24 * 27)["month"].max()
    flows = flows.filter(pl.col("month") <= last_full)
    for name, colour in NEIGHBOURS.items():
        part = flows.filter(pl.col("neighbour") == name)
        if part.is_empty():
            continue
        fig.add_trace(
            go.Bar(
                x=part["month"], y=part["twh"], name=name,
                marker={"color": colour, "line": {"width": 0}},
                hovertemplate=f"{name}: %{{y:+.2f}} TWh<extra></extra>",
            ),
            row=1, col=1,
        )  # fmt: skip
    n_flow = len(fig.data)
    for measure in ("gap", "share"):
        for z, label in SAME.items():
            fig.add_trace(
                go.Scatter(
                    x=same["month"],
                    y=same[f"{measure}_{z}"] * (100 if measure == "share" else 1),
                    name=f"{label}", mode="lines", visible=measure == "gap",
                    line={"color": SAME_COLOURS[z], "width": 2},
                    showlegend=False,
                    hovertemplate=(f"{label}: %{{y:.0f}} % av tiden samme pris"
                                   if measure == "share"
                                   else f"{label}: %{{y:+.0f}} øre/kWh mot NO2")
                    + "<extra></extra>",
                ),
                row=2, col=1,
            )  # fmt: skip
    first, last = same["month"].min(), last_full
    n_same = len(SAME)
    menu = [
        {"label": label, "method": "update", "args": [
            {"visible": [True] * n_flow
             + [m == measure for m in ("gap", "share") for _ in range(n_same)]},
            {"yaxis2.title.text": title, "yaxis2.ticksuffix": suffix,
             "yaxis2.range": rng, "yaxis2.autorange": rng is None,
             "annotations[1].text": GAP_NOTE if measure == "gap" else ""},
        ]}
        for measure, label, title, suffix, rng in (
            ("gap", "Prisforskjell", "Naboen minus NO2, øre/kWh", "", None),
            ("share", "Andel av tiden med samme pris", "Samme pris som NO2", " %", [0, 100]),
        )
    ]  # fmt: skip
    charts.style(fig, yaxis={}, xaxis={}, legend=True)
    fig.update_layout(
        height=680, barmode="relative", bargap=0.1, margin={"t": 20, "r": 20},
        yaxis={"domain": [0.47, 0.93], "title": {"text": "Netto ut av Norge, TWh"},
               "showgrid": True, "gridcolor": charts.GRID, "zeroline": True,
               "zerolinecolor": "#888888"},
        yaxis2={"domain": [0, 0.37], "title": {"text": "Naboen minus NO2, øre/kWh"},
                "showgrid": True, "gridcolor": charts.GRID, "zeroline": True,
                "zerolinecolor": "#888888"},
        xaxis2={"range": [first, last], "hoverformat": "%B %Y"},
        legend={"orientation": "h", "y": -0.08, "yanchor": "top", "x": 0, "traceorder": "normal"},
        updatemenus=[{"buttons": menu, "x": 0, "xanchor": "left", "y": 0.395, "yanchor": "bottom",
                      "showactive": True}],
    )  # fmt: skip
    fig.add_annotation(
        x=0, y=0.93, xref="paper", yref="paper", text="▲ ut av Norge   ▼ inn til Norge",
        showarrow=False, xanchor="left", yanchor="top", font={"size": 11.5, "color": "#777777"},
    )  # fmt: skip
    fig.add_annotation(
        x=1, y=0.395, xref="paper", yref="paper", text=GAP_NOTE, showarrow=False,
        xanchor="right", yanchor="bottom", font={"size": 11.5, "color": "#777777"},
    )  # fmt: skip
    ev.add_lane(fig, events, x_range=(first, last), top=0.93, yaxes=())
    return fig


FLOW_NAME = {"DE": "Tyskland", "NL": "Nederland", "DK1": "Danmark", "SE4": "Sverige"}


def direction_agreement(flows: pl.DataFrame, same: pl.DataFrame) -> dict[str, float]:
    """Per neighbour: the share of months (percent) where the net flow went the way the price gap
    pointed (out of Norway when the neighbour was dearer, in when it was cheaper).

    For Sweden the flow covers all Swedish borders, the price only SE4.
    """
    out = {}
    for zone, name in FLOW_NAME.items():
        j = flows.filter(pl.col("neighbour") == name).join(
            same.select("month", gap=pl.col(f"gap_{zone}")), on="month"
        )
        out[zone] = 100 * ((j["twh"] > 0) == (j["gap"] > 0)).mean()
    return out


def same_share(same: pl.DataFrame, zone: str, years: tuple[int, int]) -> float:
    part = same.filter(pl.col("month").dt.year().is_between(*years))
    return 100 * part[f"share_{zone}"].mean()


def net_export(flows: pl.DataFrame, year: int) -> float:
    return flows.filter(pl.col("month").dt.year() == year)["twh"].sum()
