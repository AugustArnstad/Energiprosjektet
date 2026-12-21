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
FLOW_BASED = dt.date(2024, 10, 30)
EARLY = (2015, 2019)  # "before": the years before NordLink, NSL and the energy crisis

PARTNERS = ("DE", "DK1", "NL", "SE4")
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


def card_price(d: dict) -> str:
    """The yearly identity for the latest year, against 2015-2020."""
    y = d["years"].sort("year").row(-1, named=True)
    ref = d["meta"]["reference_years"]
    ref_ratio = y["ref_price_NO2"] / y["ref_price_DE"]
    so_far = " så langt" if y["year"] == dt.date.today().year else ""
    return (
        f"Strømmen i NO2 har i {y['year']}{so_far} kostet **{_factor(y['factor_total'])} ganger** "
        f"snittet for {ref[0]}–{ref[1]}. Det er det samme som at tysk pris er "
        f"{_factor(y['factor_de'])} ganger så høy, og at NO2 ligger på {_pct(y['ratio'])} av tysk "
        f"pris, mot {_pct(ref_ratio)} i {ref[0]}–{ref[1]}."
    )


def _share(weeks: pl.DataFrame, partner: str, first: dt.date, last: dt.date) -> float:
    rows = weeks.filter(pl.col("week").is_between(first, last))
    tol = "0_5"
    return rows[f"same_{partner}_{tol}"].sum() / rows[f"minutes_{partner}"].sum()


def card_coupling(d: dict) -> str:
    weeks = d["weeks"]
    early = _share(weeks, "DK1", dt.date(EARLY[0], 1, 1), dt.date(EARLY[1], 12, 31))
    early_se = _share(weeks, "SE4", dt.date(EARLY[0], 1, 1), dt.date(EARLY[1], 12, 31))
    mid = _share(weeks, "DK1", dt.date(2021, 1, 1), FLOW_BASED - dt.timedelta(days=1))
    now = _share(weeks, "DK1", FLOW_BASED, dt.date.today())
    mid_se = _share(weeks, "SE4", dt.date(2021, 1, 1), FLOW_BASED - dt.timedelta(days=1))
    now_se = _share(weeks, "SE4", FLOW_BASED, dt.date.today())
    return (
        f"I {EARLY[0]}–{EARLY[1]} hadde NO2 samme pris som Vest-Danmark {_pct(early)} av tiden "
        f"og som Sør-Sverige {_pct(early_se)}. Fra 2021 til flytbasert kapasitetsberegning ble "
        f"innført 30. oktober 2024, var andelene {_pct(mid)} og {_pct(mid_se)}. Etterpå er de "
        f"**{_pct(now)} og {_pct(now_se)}**."
    )


def card_filling(d: dict) -> str:
    f = d["filling"].sort("week_end")
    last = f.row(-1, named=True)
    same_week = f.filter(pl.col("iso_week") == last["iso_week"]).sort("filling_ratio")
    rank = same_week["iso_year"].to_list().index(last["iso_year"]) + 1
    first_year = same_week["iso_year"].min()
    lowest = (
        f"det laveste for uke {last['iso_week']} siden NVEs tall starter i {first_year}"
        if rank == 1
        else f"nummer {rank} lavest for uke {last['iso_week']} siden {first_year}"
    )
    return (
        f"Magasinene i NO2 er {fmt.percent(last['filling_ratio'])} fulle, "
        f"**{fmt.number(abs(100 * last['deviation']), 0)} prosentpoeng under** normalen for "
        f"årstiden ({last['first_year']}–{last['last_year']}). Det er {lowest}."
    )


def card_model(d: dict) -> str:
    daily = d["daily_regime"].with_columns(year=pl.col("date").dt.year())
    share = lambda a, b: (  # noqa: E731
        daily.filter(pl.col("year").is_between(a, b))["regime"].eq(1).mean()
    )
    last_year = daily["year"].max()
    return (
        f"Regimemodellen plasserer NO2 i regimet som følger tyske prisendringer "
        f"**{_pct(share(2021, last_year))}** av dagene siden 2021, mot "
        f"{_pct(share(*EARLY))} i {EARLY[0]}–{EARLY[1]}. Modellen finner skiftet ut fra pris og "
        f"fyllingsgrad alene, og kan ikke si hva som forklarer det."
    )


# --- The main figure ---------------------------------------------------------------------

# Panel layout from the top, as fractions of the figure height: (bottom, top) of each y-axis.
PANELS = {
    "price": (0.70, 1.00),
    "ratio": (0.50, 0.65),
    "same": (0.27, 0.45),
    "filling": (0.11, 0.22),
    "regime": (0.00, 0.06),
}
AXES = {"price": "y", "ratio": "y2", "same": "y3", "filling": "y4", "regime": "y5"}
TITLES = {
    "price": "Ukesnitt, EUR/MWh",
    "ratio": "NO2 i prosent av tysk pris, rullerende 52 uker, med 90 % usikkerhetsbånd",
    "same": "Andel av tiden med samme pris som NO2, rullerende 13 uker",
    "filling": "Fyllingsgrad i NO2, prosentpoeng fra glidende normal",
    "regime": "Modell: regime i NO2-prisen (andel av uken)",
}


def _layout_name(axis: str) -> str:
    return "yaxis" if axis == "y" else f"yaxis{axis[1:]}"


def main_chart(d: dict) -> go.Figure:
    weeks, filling, regimes = d["weeks"], d["filling"], d["regimes"]
    meta = d["meta"]
    tol = "0_5"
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

    # c) same price
    for partner in PARTNERS:
        fig.add_trace(
            go.Scatter(
                x=weeks["week"], y=100 * weeks[f"share_{partner}_{tol}"], yaxis="y3",
                name=p.label(partner), legend="legend2",
                line={"color": p.colour(partner), "width": 1.6},
                customdata=weeks[f"gap_{partner}"],
                hovertemplate=(
                    f"Lik pris som {partner}: %{{y:.0f}} % "
                    "(typisk forskjell %{customdata:.1f} EUR/MWh)<extra></extra>"
                ),
            )
        )  # fmt: skip

    # d) filling deviation
    fig.add_trace(
        go.Scatter(
            x=filling["week_end"], y=100 * filling["deviation"], yaxis="y4", showlegend=False,
            line={"color": blue, "width": 1.4}, fill="tozeroy",
            fillcolor="rgba(37, 125, 224, 0.15)",
            customdata=100 * filling["filling_ratio"],
            hovertemplate=(
                "Fylling NO2: %{customdata:.0f} %, %{y:+.0f} pp fra normalen<extra></extra>"
            ),
        )
    )  # fmt: skip

    # e) model regimes
    for k, (label, colour) in REGIMES.items():
        in_text = label[0].lower() + label[1:]
        fig.add_trace(
            go.Scatter(
                x=regimes["week"], y=100 * regimes[f"regime_{k}"], yaxis="y5", name=label,
                stackgroup="regime", line={"width": 0, "color": colour}, fillcolor=colour,
                legend="legend3",
                hovertemplate=f"Modell, {in_text}: %{{y:.0f}} %<extra></extra>",
            )
        )  # fmt: skip

    # Axes, panel titles and legends.
    first, last = weeks["week"].min(), weeks["week"].max()
    layout = {
        "xaxis": {
            "type": "date", "range": [first, last], "showgrid": False, "anchor": "y5",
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
        "same": {"ticksuffix": " %", "range": [0, 100]},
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
        legend2={**legend_common, "y": PANELS["same"][1]},
        legend3={**legend_common, "y": PANELS["regime"][1]},
        template="simple_white",
        separators=", ",
        height=1100,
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
