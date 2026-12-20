"""Figures for model v3 (not on the website yet): HTML files in results/price_regimes/v3_real/.

    uv run --group site python -m models.price_regimes.plot_v3

1. beta_de_t with its 90 % band, with a rolling 365-day OLS of daily changes
   (d asinh NO2 on d asinh DE) and the events in data/events.yaml.
2. beta_f_t as "% higher price per 10 percentage points less water": 100 (exp(-beta_f) - 1).

The rolling OLS is computed here: site/_regimes.pass_through_data, named in the spec,
does not exist on main.
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import polars as pl
import yaml

from models.price_regimes.data import REPO, load, prepare
from models.price_regimes.fit import RESULTS_DIR

OUT = RESULTS_DIR / "v3_real"
WINDOW = 365
GREY = {"band": "rgba(140,140,140,0.25)", "line": "#3a3a3a"}


def rolling_ols() -> pl.DataFrame:
    data = prepare(load("real"))
    de = np.arcsinh(load("real")["price_de"].to_numpy())
    dy, dx = np.diff(data.y), np.diff(de)
    slope = np.full(len(dy), np.nan)
    for i in range(WINDOW, len(dy) + 1):
        x, y = dx[i - WINDOW : i], dy[i - WINDOW : i]
        slope[i - 1] = np.cov(x, y)[0, 1] / np.var(x, ddof=1)
    return pl.DataFrame({"date": data.dates[1:], "ols": slope})


def _band(fig, dates, lo, mid, hi, name, kind):
    fig.add_trace(go.Scatter(x=dates, y=hi, line={"width": 0}, showlegend=False, hoverinfo="skip"))
    fig.add_trace(
        go.Scatter(
            x=dates, y=lo, fill="tonexty", fillcolor=GREY["band"], line={"width": 0},
            name=f"90 % intervall ({kind})", hoverinfo="skip",
        )
    )  # fmt: skip
    fig.add_trace(go.Scatter(x=dates, y=mid, line={"color": GREY["line"], "width": 1}, name=name))


def _events(fig):
    events = yaml.safe_load((REPO / "data" / "events.yaml").read_text())
    for e in events:
        fig.add_vline(x=str(e["dato"]), line={"color": "#bbbbbb", "width": 1, "dash": "dot"})
        fig.add_annotation(
            x=str(e["dato"]), y=1.0, yref="paper", text=e["tittel"][:28], textangle=-90,
            showarrow=False, xanchor="right", yanchor="top", font={"size": 10, "color": "#777"},
        )  # fmt: skip


def main() -> None:
    s = pl.read_parquet(OUT / "states.parquet")
    dates = s["date"]
    layout = {"template": "simple_white", "height": 520, "width": 1300, "hovermode": "x unified"}

    fig = go.Figure()
    _band(fig, dates, s["smoothed_beta_de_q05"], s["smoothed_beta_de_q50"],
          s["smoothed_beta_de_q95"], "β_DE (glattet median)", "glattet")  # fmt: skip
    yearly = s.group_by_dynamic("date", every="1y").agg(pl.col("smoothed_beta_de_q50").median())
    fig.add_trace(
        go.Scatter(
            x=yearly["date"], y=yearly["smoothed_beta_de_q50"], line={"shape": "hv", "width": 3,
            "color": "#0f4a96"}, name="Årsmedian av β_DE",
        )
    )  # fmt: skip
    ols = rolling_ols()
    fig.add_trace(
        go.Scatter(
            x=ols["date"],
            y=ols["ols"],
            line={"color": "#f47230", "width": 2},
            name="Glidende OLS, 365 d (endringer)",
        )  # fmt: skip
    )
    _events(fig)
    fig.update_layout(
        **layout, title="Modell v3: effekt av tysk pris (β_DE, elastisitet) per dag",
        yaxis={"range": [-1, 2], "title": "β_DE"},
    )  # fmt: skip
    fig.write_html(OUT / "beta_de.html", include_plotlyjs="cdn")

    fig = go.Figure()
    pct = {q: 100 * (np.exp(-s[f"smoothed_beta_fill_{q}"].to_numpy()) - 1) for q in
           ("q05", "q50", "q95")}  # fmt: skip
    # exp(-b) is decreasing in b, so q95 of b gives the low end of the percentage.
    _band(fig, dates, pct["q95"], pct["q50"], pct["q05"], "Effekt av fylling (glattet median)",
          "glattet")  # fmt: skip
    _events(fig)
    fig.update_layout(
        **layout,
        title="Modell v3: % høyere NO2-pris per 10 prosentpoeng mindre vann enn normalt",
        yaxis={"title": "%", "rangemode": "tozero"},
    )
    fig.write_html(OUT / "beta_fill.html", include_plotlyjs="cdn")
    print(f"Written to {OUT}")


if __name__ == "__main__":
    main()
