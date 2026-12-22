"""Figures and numbers for the page Strømprisen der du bor: what households pay per county
(SSB table 11011), in the money of the last year."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts

PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "county_prices.parquet"

# One county per part of the country gets a colour and a label; the rest are grey.
# One county per price area gets the colour of its area and a label; the rest are grey.
HIGHLIGHT = {
    "Rogaland": "#257de0", "Oslo": "#86b8f2", "Vestland": "#1f9bb5", "Trøndelag": "#c98500",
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
            fig, events, x_range=(first - 0.3, last + 0.3), top=0.85,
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


def bill_chart(df: pl.DataFrame) -> go.Figure:
    """The bill per county: power, grid and taxes, a tick for 2015-2019 and the change, by year.

    Rows are grouped by price area and stay in place while the year slider moves.
    """
    import _zones

    last = df["year"].max()
    years = list(range(df["year"].min(), last + 1))
    counties = df.filter(pl.col("county") != "Norge")
    before = (
        counties.filter(pl.col("year").is_between(*BEFORE))
        .group_by("county")
        .agg(before=pl.col("total_real").mean())
    )
    order, labels = [], []
    for i, zone in enumerate(ZONE_ORDER):
        group = (
            counties.filter(pl.col("year") == last, pl.col("county").is_in(
                [c for c, z in COUNTY_ZONE.items() if z == zone]))
            .sort("total_real", descending=True)["county"].to_list()
        )  # fmt: skip
        if i:
            order.append(" " * i)  # empty row between the areas
            labels.append("")
        colour = _zones.ZONES[zone][1]
        for county in group:
            order.append(county)
            labels.append(f"<span style='color:{colour}'>■</span> {county}")
    xmax = counties["total_real"].max() * 1.02
    text_x = xmax * 1.03

    def year_rows(year: int) -> pl.DataFrame:
        rows = counties.filter(pl.col("year") == year).join(before, on="county")
        rows = rows.with_columns(change=100 * (pl.col("total_real") / pl.col("before") - 1))
        return pl.DataFrame({"county": [c for c in order if c.strip()]}).join(
            rows, on="county", how="left"
        )

    def year_traces(year: int) -> list:
        rows = year_rows(year)
        out = [
            go.Bar(x=rows[f"{col}_real"], y=rows["county"],
                   hovertemplate=f"{label}: %{{x:.0f}} øre<extra>%{{y}}, {year}</extra>")
            for col, label, _ in BILL_PARTS
        ]  # fmt: skip
        text = [
            f"<b>{number(t)}</b>  <span style='color:{UP if c > 0 else DOWN}'>"
            f"{'+' if c > 0 else ''}{number(c)} %</span>"
            for t, c in zip(rows["total_real"], rows["change"], strict=True)
        ]
        out.append(go.Scatter(x=[text_x] * rows.height, y=rows["county"], text=text))
        return out

    fig = go.Figure()
    for (_, label, colour), trace in zip(BILL_PARTS, year_traces(last)[:3], strict=True):
        trace.update(orientation="h", name=label, marker={"color": colour, "line": {"width": 0}})
        fig.add_trace(trace)
    base = year_rows(last)
    fig.add_trace(
        go.Scatter(
            x=base["before"], y=base["county"], mode="markers", name="Snitt 2015–2019",
            marker={"symbol": "line-ns", "size": 16, "line": {"width": 2.5, "color": "#222222"}},
            hovertemplate="Hele regningen i snitt 2015–2019: %{x:.0f} øre<extra>%{y}</extra>",
        )
    )  # fmt: skip
    label = year_traces(last)[3]
    label.update(mode="text", textposition="middle right", hoverinfo="skip", showlegend=False)
    fig.add_trace(label)

    fig.frames = [
        go.Frame(name=str(y), data=[*year_traces(y)[:3], year_traces(y)[3]], traces=[0, 1, 2, 4])
        for y in years
    ]
    steps = [
        {"method": "animate", "label": str(y),
         "args": [[str(y)], {"mode": "immediate", "frame": {"duration": 350, "redraw": False},
                             "transition": {"duration": 300}}]}
        for y in years
    ]  # fmt: skip
    charts.style(
        fig,
        xaxis={"title": {"text": f"Øre/kWh, {last}-kroner"}, "range": [0, text_x * 1.17],
               "tickvals": list(range(0, int(xmax) + 1, 50))},
        yaxis={"categoryorder": "array", "categoryarray": order[::-1], "tickvals": order,
               "ticktext": labels, "showgrid": False, "ticks": "", "showline": False},
    )  # fmt: skip
    fig.update_layout(
        barmode="stack", height=470, hovermode="closest", bargap=0.25,
        margin={"l": 150, "r": 20, "t": 30, "b": 95},
        legend={"orientation": "h", "y": 1.0, "yanchor": "bottom", "x": 0, "traceorder": "normal"},
        sliders=[{
            "active": len(years) - 1, "steps": steps, "x": 0.08, "len": 0.92, "y": -0.12,
            "currentvalue": {"prefix": "År: ", "font": {"size": 14}}, "pad": {"t": 30},
        }],
        updatemenus=[{
            "type": "buttons", "showactive": False, "x": 0, "y": -0.12, "xanchor": "left",
            "yanchor": "top", "pad": {"t": 42},
            "buttons": [{"label": "▶", "method": "animate", "args": [
                [str(y) for y in years],
                {"mode": "immediate", "fromcurrent": False,
                 "frame": {"duration": 700, "redraw": False}, "transition": {"duration": 400}},
            ]}],
        }],
    )  # fmt: skip
    return fig
