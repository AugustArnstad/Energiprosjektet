"""Figures, table and numbers for the page Kraftbalansen. Yearly data from SSB, forecasts
from NVE and Statnett (data/projections/power_balance.csv, each value with source and page)."""

from __future__ import annotations

import sys
from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts

# Quarto runs pages from site/, so make the repo root importable to reuse the analysis.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import power_balance  # noqa: E402

ROOT = power_balance.ROOT
PROJECTIONS = ROOT / "data" / "projections" / "power_balance.csv"
URLS = {
    "NVE": "https://publikasjoner.nve.no/rapport/2026/rapport2026_17.pdf",
    "Statnett": "https://www.statnett.no/globalassets/for-aktorer-i-kraftsystemet/"
    "planer-og-analyser/lma/langsiktig-markedsanalyse_2026-2060.pdf",
}

ACTUAL = "#a991d4"
NVE = "#f47230"
STATNETT = "#257de0"
HYDRO, WIND, OTHER, USE = "#257de0", "#00b894", "#9aa3ad", "#f47230"
LAST_X = 2040  # the scenarios run to 2060 but change little after this

# Statnett scenario -> (short label at the line end, dash, width)
SCENARIOS = {
    "Lav vekst": ("Lav vekst", "dash", 2),
    "Høy vekst overskudd": ("Høy vekst, overskudd", "dot", 2),
    "Medium": ("Medium", "solid", 3.5),
    "Høy vekst underskudd": ("Høy vekst, underskudd", "dash", 2),
}


def load() -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    balance, dev = power_balance.load()
    return balance, dev, pl.read_csv(PROJECTIONS)


def value(proj: pl.DataFrame, actor: str, scenario: str, quantity: str, year: int) -> float:
    """One forecast value. Fails if it is missing or not unique."""
    return proj.filter(
        aktør=actor, scenario=scenario, størrelse=quantity, år=year
    )["verdi"].item()  # fmt: skip


def _signed(x: float) -> str:
    return f"{x:.0f}".replace("-", "−")


def surplus_chart(balance: pl.DataFrame, proj: pl.DataFrame) -> go.Figure:
    surplus = proj.filter(pl.col("størrelse") == "kraftbalanse", pl.col("år") <= LAST_X)
    fig = go.Figure(
        go.Bar(
            x=balance["year"], y=balance["surplus_twh"], name="Faktisk overskudd",
            marker={"color": ACTUAL}, hovertemplate="Faktisk: %{y:.0f} TWh<extra></extra>",
        )
    )  # fmt: skip
    nve = surplus.filter(pl.col("aktør") == "NVE").sort("år")
    fig.add_trace(
        go.Scatter(
            x=nve["år"], y=nve["verdi"], name="NVE, normalt vær", mode="lines+markers",
            line={"color": NVE, "width": 3}, marker={"size": 7},
            hovertemplate="NVE: %{y:.0f} TWh<extra></extra>",
        )
    )  # fmt: skip
    for scenario, (label, dash, width) in SCENARIOS.items():
        rows = surplus.filter(aktør="Statnett", scenario=scenario).sort("år")
        medium = scenario == "Medium"
        fig.add_trace(
            go.Scatter(
                x=rows["år"], y=rows["verdi"], mode="lines+markers", legendgroup="statnett",
                name="Statnetts scenarioer, normalt vær", showlegend=medium,
                line={"color": STATNETT, "width": width, "dash": dash},
                marker={"size": 7 if medium else 5},
                hovertemplate=f"Statnett, {label.lower()}: %{{y:.0f}} TWh<extra></extra>",
            )
        )  # fmt: skip
        # The two middle scenarios end 1 TWh apart, so move their labels away from each other.
        shift = {"Høy vekst overskudd": 9, "Medium": -9}.get(scenario, 0)
        fig.add_annotation(
            x=LAST_X, y=rows["verdi"][-1], text=f"<b>{label}</b>" if medium else label,
            xanchor="left", xshift=8, yshift=shift, showarrow=False,
        )  # fmt: skip
    fig.add_hline(y=0, line={"color": "#888888", "width": 1})
    charts.style(
        fig,
        yaxis={"title": {"text": "Overskudd, TWh"}, "zeroline": False},
        xaxis={"range": [1989.3, LAST_X + 0.5], "dtick": 5, "tick0": 1990},
    )
    fig.update_layout(height=500, margin={"r": 170}, bargap=0.25)
    return fig


def production_chart(balance: pl.DataFrame) -> go.Figure:
    other = balance.select(pl.sum_horizontal("solar_twh", "thermal_twh")).to_series()
    fig = go.Figure()
    for name, y, colour in (
        ("Vannkraft", balance["hydro_twh"], HYDRO),
        ("Vindkraft", balance["wind_twh"].fill_null(0), WIND),
        ("Sol og varmekraft", other, OTHER),
    ):
        fig.add_trace(
            go.Bar(
                x=balance["year"], y=y, name=name, marker={"color": colour},
                hovertemplate=f"{name}: %{{y:.1f}} TWh<extra></extra>",
            )
        )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=balance["year"], y=balance["consumption_twh"], name="Forbruk", mode="lines",
            line={"color": USE, "width": 3.5},
            hovertemplate="Forbruk: %{y:.1f} TWh<extra></extra>",
        )
    )  # fmt: skip
    charts.style(fig, yaxis={"title": {"text": "TWh"}}, xaxis={"dtick": 5, "tick0": 1990})
    fig.update_layout(barmode="stack", bargap=0.25)
    return fig


def _weather_title(count: int, total: int, normal: int) -> str:
    return (
        f"Med {_signed(normal)} TWh i et normalår: <b>{count} av {total} værår</b> gir underskudd"
    )


def weather_chart(dev: pl.DataFrame, start: int = 15) -> go.Figure:
    """Each historical year's deviation, added to a surplus the reader picks with the slider."""
    rows = dev.sort("deviation_twh")
    levels = list(range(-20, 21))

    def state(normal: int) -> tuple[list[float], list[str], str]:
        y = [round(d + normal, 1) for d in rows["deviation_twh"]]
        count = power_balance.deficit_years(dev, normal)
        colours = [NVE if v < 0 else ACTUAL for v in y]
        return y, colours, _weather_title(count, rows.height, normal)

    y, colours, title = state(start)
    fig = go.Figure(
        go.Bar(
            x=[str(year) for year in rows["year"]], y=y, marker={"color": colours},
            hovertemplate="Vær som i %{x}: %{y:.0f} TWh<extra></extra>",
        )
    )  # fmt: skip
    fig.add_hline(y=0, line={"color": "#888888", "width": 1})
    charts.style(
        fig,
        yaxis={"title": {"text": "Overskudd, TWh"}, "range": [-45, 45], "zeroline": False},
        xaxis={"type": "category", "tickangle": -90, "title": None},
        legend=False,
    )
    steps = []
    for normal in levels:
        y, colours, text = state(normal)
        steps.append(
            {
                "label": _signed(normal), "method": "update",
                "args": [{"y": [y], "marker.color": [colours]}, {"title.text": text}],
            }
        )  # fmt: skip
    fig.update_layout(
        height=560, hovermode="closest", bargap=0.25,
        title={"text": title, "x": 0, "xref": "paper", "font": {"size": 17}},
        margin={"b": 100},
        sliders=[
            {
                "active": levels.index(start), "steps": steps, "pad": {"t": 55},
                "currentvalue": {"prefix": "Overskudd i et normalår: ", "suffix": " TWh"},
            }
        ],
    )  # fmt: skip
    return fig


def _link(actor: str, page: int) -> str:
    return f"[s. {page}]({URLS[actor]}#page={page})"


def parties_table(proj: pl.DataFrame) -> str:
    """What NVE and Statnett say, in their own numbers, with a page link for every cell."""

    def nve(quantity: str, year: int) -> str:
        return _signed(value(proj, "NVE", "Framskriving 2026", quantity, year))

    def st(quantity: str, year: int, scenario: str = "Medium") -> str:
        return _signed(value(proj, "Statnett", scenario, quantity, year))

    low, high = "Høy vekst underskudd", "Lav vekst"
    bal = "kraftbalanse"
    rows = [
        (
            "Overskudd i dag, normalt vær",
            f"{nve(bal, 2025)} TWh (2025), {_link('NVE', 14)}",
            f"{st(bal, 2026)} TWh (2026), {_link('Statnett', 78)}",
        ),
        (
            "Overskudd i 2030",
            f"**{nve(bal, 2030)} TWh**, {_link('NVE', 14)}",
            f"**{st(bal, 2030)} TWh** i Medium, {st(bal, 2030, low)}–{st(bal, 2030, high)} TWh i "
            f"de andre, {_link('Statnett', 78)}",
        ),
        (
            "Overskudd i 2035",
            f"Ikke tallfestet i denne rapporten. Venter at kraftbalansen styrkes, særlig av "
            f"havvind, {_link('NVE', 14)}",
            f"**{st(bal, 2035)} TWh** i Medium, fra {st(bal, 2035, low)} til "
            f"{st(bal, 2035, high)} TWh i de andre, {_link('Statnett', 74)}",
        ),
        (
            "Forbruk",
            f"{nve('forbruk', 2030)} TWh i 2030, {_link('NVE', 21)}",
            f"{st('forbruk', 2031)} TWh i 2031 (Medium), {_link('Statnett', 63)}",
        ),
        (
            "Produksjon",
            f"{nve('produksjon', 2030)} TWh i 2030, {_link('NVE', 27)}",
            f"{st('produksjon', 2031)} TWh i 2031 (Medium), {_link('Statnett', 63)}",
        ),
        (
            "Datasentre",
            f"Fra {nve('forbruk datasentre', 2025)} TWh i 2025 til "
            f"{nve('forbruk datasentre', 2030)} TWh i 2030, {_link('NVE', 23)}",
            f"Fra {st('forbruk datasentre', 2026)} TWh i 2026 til "
            f"{st('forbruk datasentre', 2031)} TWh i 2031 (Medium), {_link('Statnett', 63)}",
        ),
        (
            "Hva som må til for et varig overskudd",
            f"At det bygges ny vindkraft til lands og til havs, {_link('NVE', 6)}",
            f"Trolig mer aksept for landvind, støtte til havvind eller kjernekraft, og sterkere "
            f"styring av forbruket, {_link('Statnett', 5)}",
        ),
    ]
    head = "| | NVE (mai 2026) | Statnett (oktober 2026) |\n|---|---|---|\n"
    body = "\n".join(f"| **{a}** | {b} | {c} |" for a, b, c in rows)
    return head + body.replace(" TWh", "&nbsp;TWh") + '\n\n: {tbl-colwidths="[22,36,42]"}'
