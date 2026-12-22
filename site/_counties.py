"""Figures and numbers for the page Strømprisen der du bor: what households pay per county
(SSB table 11011), in the money of the last year."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts

PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "county_prices.parquet"

# One county per price area gets a colour and a label; the rest are grey. The colours follow the
# areas, except Oslo: NO1's light blue is too close to Rogaland's, so Oslo is purple here.
HIGHLIGHT = {
    "Rogaland": "#257de0", "Oslo": "#7a4fb5", "Vestland": "#1f9bb5", "Trøndelag": "#c98500",
    "Nordland": "#d6457a",
}  # fmt: skip
OTHER = "rgba(128, 128, 128, 0.40)"
POWER, GRID, TAXES = "#a991d4", "#257de0", "#9aa3ad"
UP, DOWN = "#f47230", "#257de0"
BEFORE = (2015, 2019)


def number(x: float, decimals: int = 0) -> str:
    return f"{x:.{decimals}f}".replace(".", ",").replace("-", "−")


def load() -> pl.DataFrame:
    """Prices as SSB reports them, and ``*_real`` in the money of the last year."""
    parts = ["power", "grid", "taxes", "support", "total"]
    return pl.read_parquet(PATH).with_columns((pl.col(parts) / pl.col("cpi")).name.suffix("_real"))


def spread(df: pl.DataFrame) -> pl.DataFrame:
    """Difference between the dearest and the cheapest county per year, power price only."""
    return (
        df.filter(pl.col("county") != "Norge")
        .group_by("year")
        .agg(spread=pl.col("power").max() - pl.col("power").min())
        .sort("year")
    )


def change(df: pl.DataFrame) -> pl.DataFrame:
    """Total price now against the average of 2015-2019, real, in percent."""
    before = (
        df.filter(pl.col("year").is_between(*BEFORE))
        .group_by("county")
        .agg(before=pl.col("total_real").mean())
    )
    return (
        df.filter(pl.col("year") == df["year"].max(), pl.col("county") != "Norge")
        .join(before, on="county")
        .with_columns(change=100 * (pl.col("total_real") / pl.col("before") - 1))
        .sort("change")
    )


def value(df: pl.DataFrame, county: str, column: str, year: int | None = None) -> float:
    year = year or df["year"].max()
    return df.filter(county=county, year=year)[column].item()


def power_chart(df: pl.DataFrame, events: pl.DataFrame | None = None) -> go.Figure:
    last = df["year"].max()
    fig = go.Figure()
    grey = [c for c in df["county"].unique().sort() if c not in {*HIGHLIGHT, "Norge"}]
    for county in [*grey, *HIGHLIGHT]:
        rows = df.filter(county=county).sort("year")
        colour = HIGHLIGHT.get(county)
        fig.add_trace(
            go.Scatter(
                x=rows["year"], y=rows["power_real"], mode="lines", name=county,
                line={"color": colour or OTHER, "width": 3 if colour else 1.2},
                hovertemplate=f"{county}, %{{x}}: %{{y:.0f}} øre/kWh<extra></extra>",
            )
        )  # fmt: skip
        if colour:
            # Oslo and Rogaland end 1 øre apart, so move their labels away from each other.
            shift = {"Rogaland": 8, "Oslo": -8}.get(county, 0)
            fig.add_annotation(
                x=last, y=rows["power_real"][-1], text=f"<b>{county}</b>", showarrow=False,
                xanchor="left", xshift=8, yshift=shift, font={"color": colour},
            )  # fmt: skip
    charts.style(
        fig,
        yaxis={"title": {"text": f"Øre/kWh, {last}-kroner"}, "rangemode": "tozero"},
        xaxis={"dtick": 2, "tick0": 2009, "range": [df["year"].min() - 0.3, last + 0.3]},
        legend=False,
    )
    fig.update_layout(height=520, hovermode="closest", margin={"r": 100, "t": 20})
    if events is not None:
        import _events

        first = df["year"].min()
        _events.add_lane(
            fig, events, x_range=(first - 0.3, last + 0.3), top=0.94,
            to_x=lambda d: d.year + (d.timetuple().tm_yday - 0.5) / 365,
        )  # fmt: skip
    return fig


def parts_chart(df: pl.DataFrame) -> go.Figure:
    last = df["year"].max()
    rows = df.filter(pl.col("year") == last, pl.col("county") != "Norge").sort("total")
    fig = go.Figure()
    for column, label, colour in (
        ("power", "Strømmen", POWER), ("grid", "Nettleie", GRID), ("taxes", "Avgifter", TAXES),
    ):  # fmt: skip
        fig.add_trace(
            go.Bar(
                x=rows[column], y=rows["county"], orientation="h", name=label,
                marker={"color": colour, "line": {"color": "white", "width": 1}},
                hovertemplate=f"{label}: %{{x:.0f}} øre<extra>%{{y}}</extra>",
            )
        )  # fmt: skip
    for county, total in rows.select("county", "total").iter_rows():
        fig.add_annotation(
            x=total, y=county, text=f"<b>{number(total)}</b>", showarrow=False,
            xanchor="left", xshift=6,
        )  # fmt: skip
    fig.update_layout(margin={"l": 130, "r": 40})
    charts.style(
        fig, xaxis={"title": {"text": f"Øre/kWh i {last}"}, "range": [0, 205]},
        yaxis={"showgrid": False, "ticks": "", "showline": False},
    )  # fmt: skip
    fig.update_layout(
        barmode="stack", height=560, hovermode="closest", bargap=0.3,
        legend={"traceorder": "normal"},
    )  # fmt: skip
    return fig


def change_chart(df: pl.DataFrame) -> go.Figure:
    rows = change(df)
    fig = go.Figure(
        go.Bar(
            x=rows["change"], y=rows["county"], orientation="h",
            marker={"color": [UP if v > 0 else DOWN for v in rows["change"]]},
            text=[("+" if v > 0 else "") + number(v) + " %" for v in rows["change"]],
            textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %{x:+.0f} %<extra></extra>",
        )
    )  # fmt: skip
    fig.add_vline(x=0, line={"color": "#888888", "width": 1})
    fig.update_layout(margin={"l": 130, "t": 20})
    charts.style(
        fig, xaxis={"visible": False, "range": [-45, 58]},
        yaxis={"showgrid": False, "ticks": "", "showline": False}, legend=False,
    )  # fmt: skip
    fig.update_layout(height=500, hovermode="closest", bargap=0.3)
    return fig


# The price area each county mostly lies in (Vestland and Innlandet straddle two).
COUNTY_ZONE = {
    "Oslo": "NO1", "Akershus": "NO1", "Østfold": "NO1", "Buskerud": "NO1", "Vestfold": "NO1",
    "Innlandet": "NO1", "Telemark": "NO2", "Agder": "NO2", "Rogaland": "NO2", "Vestland": "NO5",
    "Møre og Romsdal": "NO3", "Trøndelag": "NO3", "Nordland": "NO4", "Troms": "NO4",
    "Finnmark": "NO4",
}  # fmt: skip
ZONE_ORDER = ["NO1", "NO2", "NO5", "NO3", "NO4"]
BILL_PARTS = (
    ("power", "Strøm", "#7a4fb5"),
    ("grid", "Nettleie", "#8f96a0"),
    ("taxes", "Avgifter", "#c3c8ce"),
)


BILL_MEASURES = (
    ("total", "Hele regningen"),
    ("power", "Strøm"),
    ("grid", "Nettleie"),
    ("taxes", "Avgifter"),
)


def bill_chart(df: pl.DataFrame) -> go.Figure:
    """What households pay per county: 2015-2019 on average against the last year.

    One row per county, sorted by the whole bill in the last year. A hollow dot for 2015-2019, a
    dot in the colour of the price area for the last year. A menu picks the part of the bill.
    """
    import _zones

    last = df["year"].max()
    counties = df.filter(pl.col("county") != "Norge")
    cols = [f"{m}_real" for m, _ in BILL_MEASURES]
    before = (
        counties.filter(pl.col("year").is_between(*BEFORE))
        .group_by("county")
        .agg(pl.col(cols).mean().name.suffix("_before"))
    )
    rows = (
        counties.filter(pl.col("year") == last)
        .join(before, on="county")
        .with_columns(zone=pl.col("county").replace_strict(COUNTY_ZONE, default="NO1"))
        .sort("total_real")
    )
    names = rows["county"].to_list()
    colours = [_zones.ZONES[z][1] for z in rows["zone"]]
    hover = [
        f"<b>{r['county']}</b> ({_zones.ZONES[r['zone']][0]}, {r['zone']})<br>"
        f"{last}: {number(r['total_real'])} øre<br>"
        f"Strøm {number(r['power_real'])}, nettleie {number(r['grid_real'])}, "
        f"avgifter {number(r['taxes_real'])}<br>"
        f"2015–2019: {number(r['total_real_before'])} øre"
        for r in rows.iter_rows(named=True)
    ]

    def traces(measure: str) -> tuple[list, list, list, list]:
        now, then = rows[f"{measure}_real"], rows[f"{measure}_real_before"]
        line_x, line_y = [], []
        for a, b, name in zip(then, now, names, strict=True):
            line_x += [a, b, None]
            line_y += [name, name, None]
        change = [
            f"   {'+' if b > a else ''}{number(100 * (b / a - 1))} %"
            for a, b in zip(then, now, strict=True)
        ]
        right = [max(a, b) for a, b in zip(then, now, strict=True)]
        return line_x, line_y, list(then), list(now), change, right

    top = max(rows["total_real"].max(), rows["total_real_before"].max())
    fig = go.Figure()
    first = BILL_MEASURES[0][0]
    lx, ly, then, now, change, right = traces(first)
    fig.add_trace(
        go.Scatter(x=lx, y=ly, mode="lines", line={"color": "rgba(128,128,128,0.45)", "width": 2},
                   hoverinfo="skip", showlegend=False)
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=then, y=names, mode="markers", name="2015–2019",
            marker={"size": 10, "color": "rgba(0,0,0,0)", "line": {"width": 2, "color": "#8a8f98"}},
            hovertemplate="2015–2019: %{x:.0f} øre<extra>%{y}</extra>",
        )
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=now, y=names, mode="markers", showlegend=False,
            marker={"size": 12, "color": colours, "line": {"width": 0}},
            customdata=hover, hovertemplate="%{customdata}<extra></extra>",
        )
    )  # fmt: skip
    fig.add_trace(
        go.Scatter(
            x=right, y=names, mode="text", text=change, textposition="middle right",
            textfont={"size": 12, "color": "#8a8f98"}, hoverinfo="skip", showlegend=False,
        )
    )  # fmt: skip
    for zone in ZONE_ORDER:
        name, colour = _zones.ZONES[zone]
        fig.add_trace(
            go.Scatter(x=[None], y=[None], mode="markers", name=name,
                       marker={"size": 11, "color": colour})
        )  # fmt: skip
    menu = []
    for measure, label in BILL_MEASURES:
        lx, ly, then, now, change, right = traces(measure)
        hi = max(max(then), max(now))
        menu.append(
            {"label": label, "method": "update",
             "args": [{"x": [lx, then, now, right], "text": [None, None, None, change]},
                      {"xaxis.range": [0, hi * 1.15]}, [0, 1, 2, 3]]}
        )  # fmt: skip
    charts.style(
        fig,
        xaxis={"title": {"text": f"Øre/kWh, {last}-kroner"}, "range": [0, top * 1.15],
               "showgrid": True, "gridcolor": charts.GRID, "zeroline": False},
        yaxis={"showgrid": False, "ticks": "", "showline": False},
    )  # fmt: skip
    fig.update_layout(
        height=560, hovermode="closest", margin={"l": 120, "r": 20, "t": 50, "b": 50},
        legend={"orientation": "h", "y": 1.0, "yanchor": "bottom", "x": 0.2},
        updatemenus=[{"buttons": menu, "x": 0, "xanchor": "left", "y": 1.0, "yanchor": "bottom",
                      "showactive": True, "pad": {"b": 4}}],
    )  # fmt: skip
    return fig
