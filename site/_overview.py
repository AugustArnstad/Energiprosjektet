"""The front page, "Hva har endret seg?": insight cards and the main figure.

Reads the descriptive analyses in results/coupling and results/filling_normal (run
``uv run python -m analysis``; done automatically here if they are missing) and the
regime probabilities from Augusts price model in results/price_regimes.

Everything from the model is labelled "Modell" on the page; everything else is data.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import _prices as p
import plotly.graph_objects as go
import polars as pl

import _charts as charts
import _events as ev
import _filling as fmt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # Quarto runs pages from site/

RESULTS = ROOT / "results"
REGIME_PATH = RESULTS / "price_regimes" / "v2_k3_real" / "regime_probs.parquet"
EARLY = (2015, 2019)  # "before": the years before NordLink, NSL and the energy crisis

# Ordered by volatility in the model (sigma_0 < sigma_1 < sigma_2): light to dark grey,
# so the model reads as a different kind of layer from the coloured data.
REGIMES = {
    0: ("Rolig, følger ikke Tyskland", "#cfcfcf"),
    1: ("Følger tyske prisendringer", "#8c8c8c"),
    2: ("Sjokk", "#3a3a3a"),
}
SHORT_EVENT_LABELS = {
    "nordlink-provedrift": "NordLink",
    "nsl-provedrift": "NSL",
    "russland-invaderer-ukraina": "Ukraina",
    "nord-stream-stans": "Nord Stream",
    "tysk-kjernekraft-slutt": "Kjernekraft DE",
    "flytbasert-norden": "Flytbasert",
    "norgespris-innfort": "Norgespris",
    "nsl-eksport-1100mw": "NSL 1 100 MW",
}


# --- Loading --------------------------------------------------------------------------


def _ensure_results() -> None:
    needed = [
        RESULTS / "coupling" / "weekly.parquet",
        RESULTS / "filling_normal" / "weekly.parquet",
    ]
    if not all(path.exists() for path in needed):
        from analysis import coupling, filling_normal

        filling_normal.main()
        coupling.main()


def load() -> dict:
    _ensure_results()
    weeks = pl.read_parquet(RESULTS / "coupling" / "weekly.parquet").filter(pl.col("complete"))
    years = pl.read_parquet(RESULTS / "coupling" / "yearly.parquet")
    meta = json.loads((RESULTS / "coupling" / "meta.json").read_text())
    filling = pl.read_parquet(RESULTS / "filling_normal" / "weekly.parquet").filter(
        pl.col("area") == "NO2"
    )
    regimes = (
        pl.read_parquet(REGIME_PATH)
        .group_by(week=pl.col("date").dt.truncate("1w"))
        .agg(*[pl.col(f"p_regime_{k}_smoothed").mean().alias(f"regime_{k}") for k in REGIMES])
        .sort("week")
    )
    daily_regime = pl.read_parquet(REGIME_PATH).select(
        "date",
        regime=pl.concat_list([f"p_regime_{k}_smoothed" for k in REGIMES]).list.arg_max(),
    )
    return {
        "weeks": weeks,
        "years": years,
        "meta": meta,
        "filling": filling,
        "regimes": regimes,
        "daily_regime": daily_regime,
        "events": ev.load(),
    }


# --- Numbers for the cards -------------------------------------------------------------


def _pct(x: float) -> str:
    return f"{round(100 * x)}&nbsp;%"


def _factor(x: float) -> str:
    return fmt.number(x, 1)


def card(number: str, text: str, link: str, *, model: bool = False) -> str:
    """One insight card: a number, one sentence about it, and a link to the figure behind it."""
    kind = "Modell" if model else "Data"
    return (
        f'<a class="insight-card{" model" if model else ""}" href="{link}">'
        f'<span class="number">{number}</span><span class="text">{text}</span>'
        f'<span class="kind">{kind}</span></a>'
    )


def card_price(d: dict) -> str:
    """The yearly identity for the latest year, against 2015-2020."""
    y = d["years"].sort("year").row(-1, named=True)
    first, last = d["meta"]["reference_years"]
    so_far = " så langt" if y["year"] == dt.date.today().year else ""
    return card(
        f"{_factor(y['factor_total'])}&nbsp;×",
        f"Strømprisen i Sørvest-Norge (NO2){so_far} i {y['year']}, mot snittet for {first}–{last}. "
        f"Den tyske prisen er {_factor(y['factor_de'])} ganger så høy.",
        "#figur-1",
    )


def card_filling(d: dict) -> str:
    f = d["filling"].sort("week_end")
    last = f.row(-1, named=True)
    same_week = f.filter(pl.col("iso_week") == last["iso_week"]).sort("filling_ratio")
    rank = same_week["iso_year"].to_list().index(last["iso_year"]) + 1
    first_year = same_week["iso_year"].min()
    lowest = (
        f"det laveste for uke {last['iso_week']} siden tallene starter i {first_year}"
        if rank == 1
        else f"nummer {rank} lavest for uke {last['iso_week']} siden {first_year}"
    )
    side = "under" if last["deviation"] < 0 else "over"
    return card(
        f"{fmt.number(100 * last['filling_ratio'], 0)}&nbsp;%",
        f"Så fulle er vannmagasinene i Sørvest-Norge. Det er "
        f"{fmt.number(abs(100 * last['deviation']), 0)} prosentpoeng {side} normalen, og {lowest}.",
        "fyllingsgrad.html",
    )


def card_model(d: dict) -> str:
    daily = d["daily_regime"].with_columns(year=pl.col("date").dt.year())
    share = lambda a, b: (  # noqa: E731
        daily.filter(pl.col("year").is_between(a, b))["regime"].eq(1).mean()
    )
    last_year = daily["year"].max()
    return card(
        _pct(share(2021, last_year)),
        f"Så stor del av dagene siden 2021 følger prisen i NO2 tyske prisendringer, ifølge "
        f"regimemodellen. I {EARLY[0]}–{EARLY[1]} var det {_pct(share(*EARLY))}.",
        "#figur-1",
        model=True,
    )


# --- The main figure ---------------------------------------------------------------------

# Panel layout from the top, as fractions of the figure height: (bottom, top) of each y-axis.
PANELS = {
    "price": (0.62, 1.00),
    "ratio": (0.35, 0.55),
    "filling": (0.14, 0.28),
    "regime": (0.00, 0.07),
}
AXES = {"price": "y", "ratio": "y2", "filling": "y3", "regime": "y4"}
TITLES = {
    "price": "Ukesnitt, EUR/MWh",
    "ratio": "NO2 i prosent av tysk pris, rullerende 52 uker, med 90 % usikkerhetsbånd",
    "filling": "Fyllingsgrad i NO2, prosentpoeng fra glidende normal",
    "regime": "Modell: regime i NO2-prisen (andel av uken)",
}


def _layout_name(axis: str) -> str:
    return "yaxis" if axis == "y" else f"yaxis{axis[1:]}"


def main_chart(d: dict) -> go.Figure:
    weeks, filling, regimes = d["weeks"], d["filling"], d["regimes"]
    meta = d["meta"]
    fig = go.Figure()

    # a) prices
    for zone in p.ZONES:
        fig.add_trace(
            go.Scatter(
                x=weeks["week"], y=weeks[f"price_{zone}"], name=p.label(zone), yaxis="y",
                line={"color": p.colour(zone), "width": 1.6}, legend="legend",
                visible=True if zone in p.SHOWN_BY_DEFAULT else "legendonly",
                hovertemplate=f"{p.label(zone)}: %{{y:.0f}} EUR/MWh<extra></extra>",
            )
        )  # fmt: skip

    # b) ratio with band
    blue = p.colour("NO2")
    fig.add_trace(
        go.Scatter(
            x=weeks["week"], y=100 * weeks["ratio_hi"], yaxis="y2", line={"width": 0},
            hoverinfo="skip", showlegend=False,
        )
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=weeks["week"], y=100 * weeks["ratio_lo"], yaxis="y2", line={"width": 0},
            fill="tonexty", fillcolor="rgba(37, 125, 224, 0.18)", hoverinfo="skip",
            showlegend=False,
        )
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=weeks["week"], y=100 * weeks["ratio"], yaxis="y2", showlegend=False,
            line={"color": blue, "width": 2},
            hovertemplate="NO2 i % av tysk pris: %{y:.0f} %<extra></extra>",
        )
    )  # fmt: skip
    ref = d["years"].row(0, named=True)
    ref_ratio = 100 * ref["ref_price_NO2"] / ref["ref_price_DE"]
    r0, r1 = meta["reference_years"]

    # c) filling deviation
    fig.add_trace(
        go.Scatter(
            x=filling["week_end"], y=100 * filling["deviation"], yaxis="y3", showlegend=False,
            line={"color": blue, "width": 1.4}, fill="tozeroy",
            fillcolor="rgba(37, 125, 224, 0.15)",
            customdata=100 * filling["filling_ratio"],
            hovertemplate=(
                "Fylling NO2: %{customdata:.0f} %, %{y:+.0f} pp fra normalen<extra></extra>"
            ),
        )
    )  # fmt: skip

    # d) model regimes
    for k, (label, colour) in REGIMES.items():
        in_text = label[0].lower() + label[1:]
        fig.add_trace(
            go.Scatter(
                x=regimes["week"], y=100 * regimes[f"regime_{k}"], yaxis="y4", name=label,
                stackgroup="regime", line={"width": 0, "color": colour}, fillcolor=colour,
                legend="legend2",
                hovertemplate=f"Modell, {in_text}: %{{y:.0f}} %<extra></extra>",
            )
        )  # fmt: skip

    # Axes, panel titles and legends.
    first, last = weeks["week"].min(), weeks["week"].max()
    layout = {
        "xaxis": {
            "type": "date", "range": [first, last], "showgrid": False, "anchor": "y4",
            "tickformat": "%Y", "dtick": "M12", "ticks": "outside",
            "hoverformat": "Uka som starter %d.%m.%Y",
            "rangeselector": {
                "buttons": [
                    {"step": "all", "label": "Alle år"},
                    {"count": 5, "step": "year", "stepmode": "backward", "label": "Siste 5 år"},
                    {"count": 2, "step": "year", "stepmode": "backward", "label": "Siste 2 år"},
                ],
                "x": 0, "xanchor": "left", "y": 1.075, "yanchor": "bottom",
            },
        },
    }  # fmt: skip
    axis_extra = {
        "price": {"rangemode": "tozero"},
        "ratio": {"ticksuffix": " %", "rangemode": "tozero"},
        "filling": {"ticksuffix": " pp", "zeroline": True, "zerolinecolor": "#999999"},
        "regime": {"range": [0, 100], "showticklabels": False, "showgrid": False},
    }
    for panel, (bottom, top) in PANELS.items():
        layout[_layout_name(AXES[panel])] = {
            "domain": [bottom, top], "anchor": "x", "showgrid": panel != "regime",
            "gridcolor": charts.GRID, **axis_extra[panel],
        }  # fmt: skip
        fig.add_annotation(
            text=f"<b>{TITLES[panel]}</b>", x=0, xref="paper", xanchor="left",
            y=top, yref="paper", yanchor="bottom", showarrow=False, font={"size": 13},
        )  # fmt: skip
    legend_common = {"orientation": "h", "xanchor": "right", "x": 1, "yanchor": "bottom",
                     "bgcolor": "rgba(255,255,255,0)", "font": {"size": 12},
                     "traceorder": "normal"}  # fmt: skip
    fig.update_layout(
        **layout,
        legend={**legend_common, "y": PANELS["price"][1]},
        legend2={**legend_common, "y": PANELS["regime"][1]},
        template="simple_white",
        separators=", ",
        height=900,
        margin={"l": 60, "r": 20, "t": 120, "b": 40},
        font={"family": "system-ui, -apple-system, Segoe UI, sans-serif", "size": 13},
        hovermode="x unified",
        hoversubplots="axis",
        hoverlabel={"namelength": -1},
    )

    # Reference lines.
    fig.add_shape(
        type="line", xref="x", yref="y2", x0=first, x1=last, y0=100, y1=100,
        line={"color": "#999999", "width": 1},
    )  # fmt: skip
    fig.add_shape(
        type="line", xref="x", yref="y2", x0=first, x1=last, y0=ref_ratio, y1=ref_ratio,
        line={"color": "#666666", "width": 1, "dash": "dash"},
    )  # fmt: skip
    fig.add_annotation(
        x=first, xref="x", xanchor="left", y=ref_ratio, yref="y2", yanchor="bottom",
        text=f"snitt {r0}–{r1}: {ref_ratio:.0f} %", showarrow=False,
        font={"size": 11, "color": "#555555"},
    )  # fmt: skip

    # Events: one dotted line through every panel, a short label on top. Labels alternate
    # between two rows so neighbours a few months apart do not overlap.
    near_end = last - dt.timedelta(days=240)
    events = d["events"].filter((pl.col("dato") >= first) & pl.col("vis")).sort("dato")
    for i, e in enumerate(events.iter_rows(named=True)):
        fig.add_shape(
            type="line", xref="x", yref="paper", x0=e["dato"], x1=e["dato"], y0=0, y1=1,
            line={"color": "#888888", "width": 1, "dash": "dot"}, layer="below",
        )  # fmt: skip
        fig.add_annotation(
            x=e["dato"], xref="x", y=1, yref="paper", yanchor="bottom", showarrow=False,
            yshift=22 + 15 * (i % 2), xanchor="right" if e["dato"] > near_end else "center",
            text=SHORT_EVENT_LABELS.get(e["id"], e["tittel"]),
            font={"size": 11, "color": "#555555"},
            hovertext=f"{fmt.date(e['dato'])}: {e['tittel']}",
        )  # fmt: skip
    return fig
