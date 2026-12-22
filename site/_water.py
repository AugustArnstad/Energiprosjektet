"""«Betyr vannet mindre enn før?» on fyllingsgrad.qmd. Data only.

One dot per week: NO2 reservoir filling against the moving normal (analysis/filling_normal.py)
on the x-axis, and NO2's price against the mean of the four neighbours with open prices (DE, NL,
DK1, SE4) on the y-axis (analysis/coupling.py).
Winter and summer side by side, coloured by period, with binned medians per period.
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import polars as pl

import _charts as charts

# Time is ordinal, so the periods use one hue from light (old) to dark (new) rather than the
# zone colours from the other figures.
PERIODS = {
    "2015–2020": ((2015, 2020), "#84b9f3"),
    "2021–2022": ((2021, 2022), "#257de0"),
    "2023 →": ((2023, 2100), "#0f4a96"),
}
LATEST_WEEKS = 8
WINTER_MONTHS = (10, 11, 12, 1, 2, 3)
SEASONS = {"vinter": "Vinter (oktober–mars)", "sommer": "Sommer (april–september)"}
BIN_PP = 5  # width of the filling bins for the median lines, in percentage points
MIN_PER_BIN = 4
WET = 0.10  # "much more water than normal": more than 10 pp above the moving normal
NEIGHBOURS = ["price_DE", "price_NL", "price_DK1", "price_SE4"]
MEASURES = {
    "ratio": ("NO2 i prosent av nabolandene", " %", [0, 160]),
    "diff": ("NO2 minus nabolandene, EUR/MWh", "", None),
}


def weekly(weeks: pl.DataFrame, filling: pl.DataFrame) -> pl.DataFrame:
    """Join weekly prices to the NO2 filling of the same ISO week; add period and season."""
    period = pl.lit(None, dtype=pl.String)
    for name, ((first, last), _) in reversed(PERIODS.items()):
        period = (
            pl.when(pl.col("iso_year").is_between(first, last)).then(pl.lit(name)).otherwise(period)
        )
    out = (
        weeks.with_columns(iso_year=pl.col("week").dt.iso_year(), iso_week=pl.col("week").dt.week())
        .join(
            filling.select("iso_year", "iso_week", "deviation", "filling_ratio"),
            on=["iso_year", "iso_week"],
        )
        .with_columns(
            neighbours=pl.mean_horizontal(NEIGHBOURS),
        )
        .with_columns(
            ratio=100 * pl.col("price_NO2") / pl.col("neighbours"),
            diff=pl.col("price_NO2") - pl.col("neighbours"),
            dev_pp=100 * pl.col("deviation"),
            period=period,
            season=pl.when(pl.col("week").dt.month().is_in(WINTER_MONTHS))
            .then(pl.lit("vinter"))
            .otherwise(pl.lit("sommer")),
        )
        .sort("week")
    )
    latest = out["week"].sort().tail(LATEST_WEEKS).min()
    return out.with_columns(latest=pl.col("week") >= latest)


def binned_medians(df: pl.DataFrame, measure: str) -> pl.DataFrame:
    """Median of ``measure`` per period, season and 5-pp filling bin (bins with >= 4 weeks)."""
    return (
        df.with_columns(bin=(pl.col("dev_pp") / BIN_PP).floor() * BIN_PP + BIN_PP / 2)
        .group_by("period", "season", "bin")
        .agg(value=pl.col(measure).median(), n=pl.len())
        .filter(pl.col("n") >= MIN_PER_BIN)
        .sort("period", "season", "bin")
    )


def summary(df: pl.DataFrame) -> str:
    """Generated text: median ratio in wet weeks against all other weeks, per period."""
    rows = []
    for name in PERIODS:
        part = df.filter(pl.col("period") == name)
        wet = part.filter(pl.col("deviation") > WET)["ratio"]
        rest = part.filter(pl.col("deviation") <= WET)["ratio"]
        rows.append(
            f"- **{name}:** {round(rest.median())}&nbsp;% i uker med normalt eller lite vann, "
            f"{round(wet.median())}&nbsp;% i uker med mye vann ({wet.len()} uker)"
        )
    return (
        "Median for NO2 i prosent av snittet for Tyskland, Nederland, Vest-Danmark og Sør-Sverige. "
        "«Mye vann» er mer enn "
        f"{round(100 * WET)} prosentpoeng over den glidende normalen.\n\n" + "\n".join(rows)
    )


def chart(df: pl.DataFrame) -> go.Figure:
    fig = go.Figure()
    groups = []  # measure of each trace, for the dropdown
    for measure, (label, suffix, _) in MEASURES.items():
        visible = measure == "ratio"
        medians = binned_medians(df, measure)
        for col, season in enumerate(SEASONS, start=1):
            xaxis = "x" if col == 1 else "x2"
            for name, (_, colour) in PERIODS.items():
                rows = df.filter((pl.col("period") == name) & (pl.col("season") == season))
                fig.add_trace(
                    go.Scatter(
                        x=rows["dev_pp"], y=rows[measure], xaxis=xaxis, yaxis="y", mode="markers",
                        name=name, legendgroup=name, showlegend=col == 1 and visible,
                        visible=visible,
                        marker={"size": 8, "color": colour, "opacity": 0.75,
                                "line": {"width": 1, "color": "white"}},
                        customdata=np.column_stack([
                            rows["week"].dt.strftime("%d.%m.%Y").to_numpy(),
                            rows["price_NO2"].to_numpy(), rows["neighbours"].to_numpy(),
                            (100 * rows["filling_ratio"]).to_numpy(),
                        ]),
                        hovertemplate=(
                            "Uka fra %{customdata[0]}<br>Fylling %{customdata[3]:.0f} %, "
                            "%{x:+.0f} pp fra normalen<br>NO2 %{customdata[1]:.0f}, "
                            "nabolandene %{customdata[2]:.0f} EUR/MWh<br>"
                            f"{label}: %{{y:.0f}}{suffix}<extra>{name}</extra>"
                        ),
                    )
                )  # fmt: skip
                groups.append(measure)
                line = medians.filter((pl.col("period") == name) & (pl.col("season") == season))
                fig.add_trace(
                    go.Scatter(
                        x=line["bin"], y=line["value"], xaxis=xaxis, yaxis="y", mode="lines",
                        legendgroup=name, showlegend=False, visible=visible,
                        line={"color": colour, "width": 3},
                        customdata=line["n"],
                        hovertemplate=(
                            f"Median {name}: %{{y:.0f}}{suffix} (%{{customdata}} uker)"
                            "<extra></extra>"
                        ),
                    )
                )  # fmt: skip
                groups.append(measure)
            latest = df.filter(pl.col("latest") & (pl.col("season") == season))
            fig.add_trace(
                go.Scatter(
                    x=latest["dev_pp"], y=latest[measure], xaxis=xaxis, yaxis="y",
                    mode="markers", name=f"Siste {LATEST_WEEKS} uker", legendgroup="latest",
                    showlegend=visible and not latest.is_empty(), visible=visible,
                    marker={"size": 11, "color": "#222222", "symbol": "diamond",
                            "line": {"width": 1.5, "color": "white"}},
                    hovertemplate=f"Siste {LATEST_WEEKS} uker: %{{x:+.0f}} pp, %{{y:.0f}}{suffix}"
                    "<extra></extra>",
                )
            )  # fmt: skip
            groups.append(measure)

    def reference(y: float) -> list[dict]:
        line = {"color": "#999999", "width": 1, "dash": "dot"}
        return [
            {"type": "line", "xref": f"{x} domain", "yref": "y", "x0": 0, "x1": 1, "y0": y,
             "y1": y, "line": line}
            for x in ("x", "x2")
        ]  # fmt: skip

    buttons = []
    for measure, (label, suffix, yrange) in MEASURES.items():
        visible = [g == measure for g in groups]
        axis = {"yaxis.title.text": label, "yaxis.ticksuffix": suffix,
                "shapes": reference(100 if measure == "ratio" else 0)}  # fmt: skip
        axis["yaxis.range" if yrange else "yaxis.autorange"] = yrange or True
        buttons.append({"label": label, "method": "update", "args": [{"visible": visible}, axis]})

    x_common = {"title": {"text": "Fyllingsgrad i NO2, prosentpoeng fra glidende normal"},
                "ticksuffix": " pp", "zeroline": True, "zerolinecolor": "#999999",
                "range": [-35, 35], "dtick": 10, "showgrid": True,
                "gridcolor": charts.GRID}  # fmt: skip
    fig.update_layout(
        template="simple_white",
        separators=", ",
        height=560,
        margin={"l": 70, "r": 20, "t": 110, "b": 60},
        font={"family": "system-ui, -apple-system, Segoe UI, sans-serif", "size": 13},
        hovermode="closest",
        xaxis={**x_common, "domain": [0, 0.46]},
        xaxis2={**x_common, "domain": [0.54, 1], "anchor": "y"},
        yaxis={"title": {"text": MEASURES["ratio"][0]}, "ticksuffix": " %", "range": [0, 160],
               "showgrid": True, "gridcolor": charts.GRID},
        legend={"orientation": "h", "x": 1, "xanchor": "right", "y": 1.13, "yanchor": "bottom"},
        updatemenus=[{"buttons": buttons, "x": 0, "xanchor": "left", "y": 1.13,
                      "yanchor": "bottom", "showactive": True}],
    )  # fmt: skip
    for col, label in enumerate(SEASONS.values()):
        fig.add_annotation(
            text=f"<b>{label}</b>", x=0.0 if col == 0 else 0.54, xref="paper", xanchor="left",
            y=1.0, yref="paper", yanchor="bottom", showarrow=False, font={"size": 13},
        )  # fmt: skip
    fig.update_layout(shapes=reference(100))
    return fig
