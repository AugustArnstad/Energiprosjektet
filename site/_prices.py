"""Day-ahead prices on the website: NO2 and the openly licensed neighbouring zones.

Data from ingest/energycharts.py (Energy-Charts, CC BY 4.0 from Bundesnetzagentur |
SMARD.de). Prices are in EUR/MWh as published; no currency conversion.
All charts here are descriptive: they show the data, not a model.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import plotly.graph_objects as go
import polars as pl

import _charts as charts
import _filling as fmt  # Norwegian number and date formatting

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed" / "prices"
UNIT = "EUR/MWh"

# Fixed categorical order from the shared palette: colour follows the zone, never the rank.
ZONES = {
    "NO2": ("NO2 Sørvest-Norge", "#257de0"),
    "DE": ("Tyskland", "#f47230"),
    "NL": ("Nederland", "#00b894"),
    "DK1": ("Vest-Danmark (DK1)", "#f2a600"),
    "SE4": ("Sør-Sverige (SE4)", "#ee7fac"),
}
SHOWN_BY_DEFAULT = ("NO2", "DE")  # the others start hidden; click the legend to show them

WEEKDAYS = ["mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag", "søndag"]


def label(zone: str) -> str:
    return ZONES[zone][0]


def colour(zone: str) -> str:
    return ZONES[zone][1]


# --- Loading --------------------------------------------------------------------------


def load_daily() -> pl.DataFrame:
    """Complete days only: a Norwegian day has 23, 24 or 25 hours (summer time changes)."""
    df = pl.concat([pl.read_parquet(p) for p in sorted((DATA_DIR / "daily").glob("*.parquet"))])
    return df.filter(pl.col("n_hours") >= 23).sort("zone", "date")


def load_hourly(since: dt.date) -> pl.DataFrame:
    """Hourly prices from ``since`` with the hour in Norwegian time."""
    first = f"{since.year:04d}-{since.month:02d}.parquet"
    files = [p for p in sorted((DATA_DIR / "hourly").glob("*.parquet")) if p.name >= first]
    df = pl.concat([pl.read_parquet(p) for p in files])
    local = pl.col("time_utc").dt.convert_time_zone("Europe/Oslo")
    return df.with_columns(time_local=local, date=local.dt.date(), hour=local.dt.hour()).filter(
        pl.col("date") >= since
    )


def last_date(daily: pl.DataFrame, zone: str = "NO2") -> dt.date:
    return daily.filter(pl.col("zone") == zone)["date"].max()


# --- Numbers for the text ------------------------------------------------------------


def day_price(daily: pl.DataFrame, zone: str, day: dt.date) -> float:
    return daily.filter((pl.col("zone") == zone) & (pl.col("date") == day))["price_mean"].item()


def mean_price(daily: pl.DataFrame, zone: str, first: dt.date, last: dt.date) -> float:
    rows = daily.filter((pl.col("zone") == zone) & pl.col("date").is_between(first, last))
    return rows["price_mean"].mean()


def price(x: float) -> str:
    """E.g. '172,3&nbsp;EUR/MWh'."""
    return f"{fmt.number(x)}&nbsp;{UNIT}"


def day_name(day: dt.date, today: dt.date | None = None) -> str:
    """'i dag', 'i morgen' or 'fredag 18. desember 2026'."""
    today = today or dt.date.today()
    if day == today:
        return "i dag"
    if day == today + dt.timedelta(days=1):
        return "i morgen"
    return f"{WEEKDAYS[day.weekday()]} {fmt.date(day)}"


def spread_share(daily: pl.DataFrame, first: dt.date, last: dt.date) -> float:
    """Share of days in [first, last] where NO2 was above Germany."""
    wide = _wide(daily).filter(pl.col("date").is_between(first, last)).drop_nulls(["NO2", "DE"])
    return (wide["NO2"] > wide["DE"]).mean()


def _wide(daily: pl.DataFrame) -> pl.DataFrame:
    return daily.pivot(on="zone", index="date", values="price_mean").sort("date")


# --- Charts --------------------------------------------------------------------------


def recent_chart(daily: pl.DataFrame, days: int = 30, compact: bool = False) -> go.Figure:
    """Daily mean price per zone over the last ``days`` days."""
    end = last_date(daily)
    start = end - dt.timedelta(days=days - 1)
    fig = go.Figure()
    zones = SHOWN_BY_DEFAULT if compact else ZONES
    for zone in zones:
        z = daily.filter((pl.col("zone") == zone) & pl.col("date").is_between(start, end))
        fig.add_trace(
            go.Scatter(
                x=z["date"].to_list(), y=z["price_mean"].to_list(), mode="lines+markers",
                line={"color": colour(zone), "width": 2}, marker={"size": 5},
                name=label(zone), hovertemplate=f"%{{y:.1f}} {UNIT}",
                visible=True if zone in SHOWN_BY_DEFAULT else "legendonly",
            )
        )  # fmt: skip
    return charts.style(
        fig,
        yaxis={"title": None if compact else f"Dagssnitt ({UNIT})", "rangemode": "tozero"},
        xaxis={"hoverformat": "%a %d.%m.%Y", "tickformat": "%d.%m"},
        compact=compact,
    )


def profile_chart(hourly: pl.DataFrame) -> go.Figure:
    """Mean price by hour of the day (Norwegian time) per zone."""
    profile = hourly.group_by("zone", "hour").agg(price=pl.col("price").mean()).sort("zone", "hour")
    fig = go.Figure()
    for zone in ZONES:
        z = profile.filter(pl.col("zone") == zone)
        fig.add_trace(
            go.Scatter(
                x=z["hour"].to_list(), y=z["price"].to_list(), mode="lines",
                line={"color": colour(zone), "width": 2}, name=label(zone),
                hovertemplate=f"%{{y:.1f}} {UNIT}",
                visible=True if zone in SHOWN_BY_DEFAULT else "legendonly",
            )
        )  # fmt: skip
    return charts.style(
        fig,
        yaxis={"title": f"Snittpris ({UNIT})"},
        xaxis={
            "title": "Time på døgnet (norsk tid)",
            "tickvals": list(range(0, 24, 3)),
            "ticktext": [f"{h:02d}" for h in range(0, 24, 3)],
            "hoverformat": "02d",
            "range": [0, 23],
        },
    )


def season_chart(daily: pl.DataFrame) -> go.Figure:
    """Trailing 7-day mean this year and last year, against the range of earlier years."""
    from _weather import DUMMY_YEAR, MONTH_TICKS, _dummy_dates

    df = (
        daily.sort("zone", "date")
        .with_columns(
            mean_7d=pl.col("price_mean").rolling_mean(7).over("zone"),
            year=pl.col("date").dt.year(),
            doy=pl.col("date").dt.ordinal_day(),
        )
        .with_columns(
            day=pl.when(pl.col("date").dt.is_leap_year() & (pl.col("doy") > 59))
            .then(pl.col("doy") - 1)
            .otherwise(pl.col("doy"))
        )
        .drop_nulls("mean_7d")
    )
    this_year = df["year"].max()
    first_year = df["year"].min() + 1  # the first year starts mid-January after the 7-day mean
    hist = df.filter(pl.col("year").is_between(first_year, this_year - 2))
    band = hist.group_by("zone", "day").agg(
        low=pl.col("mean_7d").min(), median=pl.col("mean_7d").median(), high=pl.col("mean_7d").max()
    )
    hover = f"%{{y:.1f}} {UNIT}"
    zones = ["NO2", "DE"]
    fig = go.Figure()
    for i, zone in enumerate(zones):
        b = band.filter(pl.col("zone") == zone).sort("day")
        charts.add_season_band(
            fig, x=_dummy_dates(b["day"]), low=b["low"].to_list(), median=b["median"].to_list(),
            high=b["high"].to_list(), band_label=f"Laveste–høyeste, {first_year}–{this_year - 2}",
            hover_format=hover, visible=i == 0,
        )  # fmt: skip
        for year in (this_year - 1, this_year):
            y = df.filter((pl.col("zone") == zone) & (pl.col("year") == year)).sort("day")
            charts.add_year_line(
                fig, x=_dummy_dates(y["day"]), y=y["mean_7d"].to_list(), year=year,
                this_year=year == this_year, hover_format=hover, visible=i == 0,
            )  # fmt: skip
    fig.update_layout(updatemenus=charts.option_menu([label(z) for z in zones], 5))
    ticks = [dt.date(DUMMY_YEAR, m, 1) for m in range(1, 13)]
    return charts.style(
        fig,
        yaxis={"title": f"7-dagerssnitt ({UNIT})"},
        xaxis={
            "tickvals": ticks,
            "ticktext": MONTH_TICKS,
            "hoverformat": "%d.%m",
            "range": [dt.date(DUMMY_YEAR, 1, 1), dt.date(DUMMY_YEAR, 12, 31)],
        },
    )


def monthly(daily: pl.DataFrame) -> pl.DataFrame:
    """Monthly mean of daily means per zone (complete months only, plus the current one)."""
    return (
        daily.with_columns(month=pl.col("date").dt.truncate("1mo"))
        .group_by("zone", "month")
        .agg(price=pl.col("price_mean").mean(), n_days=pl.len())
        .sort("zone", "month")
    )


def monthly_chart(daily: pl.DataFrame) -> go.Figure:
    """Monthly mean price, NO2 and Germany, since 2015."""
    m = monthly(daily)
    fig = go.Figure()
    for zone in ZONES:
        z = m.filter(pl.col("zone") == zone)
        fig.add_trace(
            go.Scatter(
                x=z["month"].to_list(), y=z["price"].to_list(), mode="lines",
                line={"color": colour(zone), "width": 2}, name=label(zone),
                hovertemplate=f"%{{y:.1f}} {UNIT}",
                visible=True if zone in SHOWN_BY_DEFAULT else "legendonly",
            )
        )  # fmt: skip
    return charts.style(
        fig,
        yaxis={"title": f"Månedssnitt ({UNIT})", "rangemode": "tozero"},
        xaxis={"hoverformat": "%m.%Y"},
    )


def spread_chart(daily: pl.DataFrame) -> go.Figure:
    """Monthly mean of the daily difference NO2 minus Germany."""
    wide = _wide(daily).drop_nulls(["NO2", "DE"])
    m = (
        wide.with_columns(
            month=pl.col("date").dt.truncate("1mo"), spread=pl.col("NO2") - pl.col("DE")
        )
        .group_by("month")
        .agg(spread=pl.col("spread").mean())
        .sort("month")
    )
    fig = go.Figure(
        go.Bar(
            x=m["month"].to_list(), y=m["spread"].to_list(), marker={"color": charts.THIS_YEAR},
            name="NO2 minus Tyskland", hovertemplate=f"%{{y:+.1f}} {UNIT}<extra></extra>",
        )
    )  # fmt: skip
    fig.add_hline(y=0, line={"color": charts.MEDIAN, "width": 1})
    fig = charts.style(
        fig,
        yaxis={"title": f"NO2 minus Tyskland ({UNIT})", "zeroline": False},
        xaxis={"hoverformat": "%m.%Y"},
        legend=False,
    )
    fig.update_layout(bargap=0.15)
    return fig


def weekly_with_filling(daily: pl.DataFrame, reservoir: pl.DataFrame) -> pl.DataFrame:
    """Weekly mean price NO2 and Germany next to NVE's filling deviation in NO2.

    NVE's weeks end on Sunday; prices are averaged over the same Monday-Sunday week.
    """
    wide = _wide(daily).drop_nulls(["NO2", "DE"])
    weeks = (
        wide.with_columns(
            week_end=pl.col("date") + pl.duration(days=6 - pl.col("date").dt.weekday() + 1)
        )
        .group_by("week_end")
        .agg(no2=pl.col("NO2").mean(), de=pl.col("DE").mean(), n_days=pl.len())
        .filter(pl.col("n_days") == 7)
    )
    filling = reservoir.filter(pl.col("area") == "NO2").select("week_end", "deviation_from_median")
    return (
        weeks.join(filling, on="week_end")
        .with_columns(spread=pl.col("no2") - pl.col("de"), year=pl.col("week_end").dt.year())
        .sort("week_end")
    )


PERIODS = {
    "Før kablene, 2015–2020": (2015, 2020),
    "Etter kablene, 2021–": (2021, 9999),
}


def filling_scatter(weekly: pl.DataFrame) -> go.Figure:
    """Weekly NO2-minus-Germany difference against the NO2 filling deviation."""
    fig = go.Figure()
    for (name, (first, last)), col in zip(
        PERIODS.items(), [charts.MEDIAN, charts.THIS_YEAR], strict=True
    ):
        part = weekly.filter(pl.col("year").is_between(first, last))
        fig.add_trace(
            go.Scatter(
                x=(100 * part["deviation_from_median"]).to_list(), y=part["spread"].to_list(),
                mode="markers", name=name,
                marker={"color": col, "size": 8, "opacity": 0.6,
                        "line": {"width": 1, "color": "white"}},
                customdata=part["week_end"].to_list(),
                hovertemplate=(
                    "Uke til %{customdata|%d.%m.%Y}<br>Fyllingsgrad %{x:+.1f} prosentpoeng"
                    f"<br>NO2 minus Tyskland %{{y:+.1f}} {UNIT}<extra></extra>"
                ),
            )
        )  # fmt: skip
    fig.add_hline(y=0, line={"color": charts.MEDIAN, "width": 1})
    fig.add_vline(x=0, line={"color": charts.MEDIAN, "width": 1})
    fig = charts.style(
        fig,
        yaxis={"title": f"NO2 minus Tyskland, ukesnitt ({UNIT})", "zeroline": False},
        xaxis={"title": "Fyllingsgrad i NO2, prosentpoeng fra normalen", "zeroline": False},
    )
    fig.update_layout(hovermode="closest")
    return fig


def correlation(weekly: pl.DataFrame, first: int, last: int) -> float:
    part = weekly.filter(pl.col("year").is_between(first, last))
    return part.select(pl.corr("deviation_from_median", "spread")).item()


def wind_scatter(daily: pl.DataFrame, weather: pl.DataFrame, days: int = 365) -> go.Figure:
    """Daily German price against daily wind speed in northern Germany, last ``days`` days."""
    data = wind_vs_price(daily, weather, days)
    fig = go.Figure()
    winter = pl.col("date").dt.month().is_in([10, 11, 12, 1, 2, 3])
    for name, cond, col in [
        ("Vinterhalvåret (okt–mar)", winter, charts.THIS_YEAR),
        ("Sommerhalvåret (apr–sep)", ~winter, charts.LAST_YEAR),
    ]:
        part = data.filter(cond)
        fig.add_trace(
            go.Scatter(
                x=part["wind"].to_list(), y=part["price"].to_list(), mode="markers", name=name,
                marker={"color": col, "size": 8, "opacity": 0.7,
                        "line": {"width": 1, "color": "white"}},
                customdata=part["date"].to_list(),
                hovertemplate=(
                    "%{customdata|%d.%m.%Y}<br>Vind %{x:.1f} m/s"
                    f"<br>Pris %{{y:.1f}} {UNIT}<extra></extra>"
                ),
            )
        )  # fmt: skip
    fig = charts.style(
        fig,
        yaxis={"title": f"Tysk dagspris ({UNIT})"},
        xaxis={"title": "Vindstyrke i 100 m høyde, Nord-Tyskland (m/s)"},
    )
    fig.update_layout(hovermode="closest")
    return fig


def wind_vs_price(daily: pl.DataFrame, weather: pl.DataFrame, days: int = 365) -> pl.DataFrame:
    wind = weather.filter(pl.col("series") == "wind_de_north").select("date", wind="value")
    de = daily.filter(pl.col("zone") == "DE").select("date", price="price_mean")
    data = de.join(wind, on="date").sort("date")
    return data.filter(pl.col("date") > data["date"].max() - dt.timedelta(days=days))


def wind_correlation(daily: pl.DataFrame, weather: pl.DataFrame, days: int = 365) -> float:
    return wind_vs_price(daily, weather, days).select(pl.corr("wind", "price")).item()
