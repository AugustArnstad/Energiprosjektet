"""The front page figure "Når på døgnet er strømmen dyr?". Data only.

NO2 is compared with itself: the price in each hour of the day relative to NO2's own average,
one line per period. Reads results/daily_profile (analysis/daily_profile.py).
"""

from __future__ import annotations

import _prices as p
import plotly.graph_objects as go
import polars as pl

import _charts as charts

RESULTS = p.DATA_DIR.parent.parent.parent / "results" / "daily_profile"
ZONE = "NO2"

# Time is ordinal, so the periods run from light (old) to dark (new) in one hue.
PERIODS = {
    "2015–2019": ((2015, 2019), "#a9cdf5"),
    "2020–2022": ((2020, 2022), "#5c9fea"),
    "2023–2025": ((2023, 2025), "#1f68bf"),
    "2026": ((2026, 2026), "#0a2f63"),
}
FIRST, LAST = "2015–2019", "2026"
MIDDAY, EVENING = 13, 19  # local hour the price period starts
MEASURES = {
    "pct": ("Prosent av snittet for perioden", " %"),
    "price": ("EUR/MWh", " EUR/MWh"),
}


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    if not (RESULTS / "profile.parquet").exists():
        from analysis import daily_profile

        daily_profile.main()
    return pl.read_parquet(RESULTS / "profile.parquet"), pl.read_parquet(
        RESULTS / "monthly.parquet"
    )


def by_period(profile: pl.DataFrame) -> pl.DataFrame:
    """Mean price per hour in each period, and as a percentage of the period's mean.

    The percentage is a ratio of means, so months with prices near zero do not dominate.
    """
    parts = []
    for name, ((first, last), _) in PERIODS.items():
        rows = profile.filter(
            (pl.col("zone") == ZONE) & pl.col("month").dt.year().is_between(first, last)
        )
        parts.append(
            rows.group_by("hour")
            .agg(price=pl.col("price").mean())
            .with_columns(pct=100 * pl.col("price") / pl.col("price").mean(), period=pl.lit(name))
            .sort("hour")
        )
    return pl.concat(parts)


def _at(periods: pl.DataFrame, name: str, hour: int) -> int:
    row = periods.filter((pl.col("period") == name) & (pl.col("hour") == hour))
    return round(row["pct"].item())


def _against_mean(pct: int) -> str:
    if abs(pct - 100) <= 5:
        return "omtrent som snittet"
    return f"{abs(pct - 100)}&nbsp;% {'over' if pct > 100 else 'under'} snittet"


def card_facts(profile: pl.DataFrame) -> tuple[str, str]:
    """Number and text for the front page card: midday against the average of the day."""
    periods = by_period(profile)
    spread = (periods.filter(pl.col("period") == FIRST)["pct"] - 100).abs().max()
    midday = _at(periods, LAST, MIDDAY)
    number = f"{'+' if midday > 100 else '−'}{abs(midday - 100)}&nbsp;%"
    text = (
        f"Prisen klokka {MIDDAY} mot snittet for døgnet i {LAST}. Klokka {EVENING} er den "
        f"{_against_mean(_at(periods, LAST, EVENING))}. I {FIRST} lå ingen time mer "
        f"enn {round(spread)}&nbsp;% unna."
    )
    return number, text


def _mean(monthly: pl.DataFrame, column: str, name: str) -> float:
    (first, last), _ = PERIODS[name]
    return monthly.filter(
        (pl.col("zone") == ZONE) & pl.col("month").dt.year().is_between(first, last)
    )[column].mean()


def summary(monthly: pl.DataFrame) -> str:
    swing = [_mean(monthly, "swing_eur", n) for n in (FIRST, LAST)]
    corr = [f"{_mean(monthly, 'corr_DE', n):.2f}".replace(".", ",") for n in (FIRST, LAST)]
    return (
        f"- **Større forskjell gjennom døgnet:** Mellom den dyreste og den billigste timen skilte "
        f"det i snitt {round(swing[0])} EUR/MWh i {FIRST}. I {LAST} har det vært "
        f"**{round(swing[1])}&nbsp;EUR/MWh**.\n"
        f"- **Mer i takt med Tyskland:** Den tyske prisen er også lavest midt på dagen og høyest "
        f"om kvelden. Samvariasjonen time for time gjennom døgnet har gått fra {corr[0]} til "
        f"**{corr[1]}**, der 1 er helt i takt. Prisene er sjelden helt like, men de går opp og "
        f"ned samtidig."
    )


def chart(profile: pl.DataFrame) -> go.Figure:
    periods = by_period(profile)
    fig = go.Figure()
    for measure, (_, suffix) in MEASURES.items():
        for name, (_, colour) in PERIODS.items():
            rows = periods.filter(pl.col("period") == name)
            newest = name == LAST
            fig.add_trace(
                go.Scatter(
                    x=rows["hour"], y=rows[measure], name=name, legendgroup=name,
                    visible=measure == "pct", mode="lines",
                    line={"color": colour, "width": 3.5 if newest else 2.2, "shape": "spline",
                          "smoothing": 0.5},
                    hovertemplate=f"{name}: %{{y:.0f}}{suffix}<extra></extra>",
                )
            )  # fmt: skip

    def view(measure: str) -> list[dict]:
        label, suffix = MEASURES[measure]
        shown = [m == measure for m in MEASURES for _ in PERIODS]
        relative = measure == "pct"
        return [
            {"visible": shown},
            {
                "yaxis.title.text": label,
                "yaxis.ticksuffix": " %" if relative else "",
                "yaxis.rangemode": "normal" if relative else "tozero",
                "yaxis.autorange": True,
                "shapes[0].visible": relative,
            },
        ]

    fig.add_shape(
        type="line", xref="paper", x0=0, x1=1, y0=100, y1=100,
        line={"color": "#888888", "width": 1, "dash": "dash"}, layer="below",
    )  # fmt: skip
    fig.update_layout(
        template="simple_white",
        separators=", ",
        height=480,
        margin={"l": 70, "r": 20, "t": 60, "b": 50},
        font={"family": "system-ui, -apple-system, Segoe UI, sans-serif", "size": 13},
        hovermode="x unified",
        legend={"orientation": "h", "x": 1, "xanchor": "right", "y": 1.02, "yanchor": "bottom"},
        xaxis={
            "title": {"text": "Klokkeslett (norsk tid)"}, "range": [-0.3, 23.3],
            "tickvals": list(range(0, 24, 3)), "ticktext": [f"{h:02d}" for h in range(0, 24, 3)],
            "hoverformat": "02d", "unifiedhovertitle": {"text": "Timen fra kl. %{x:02d}"},
            "showgrid": False,
        },
        yaxis={
            "title": {"text": MEASURES["pct"][0]}, "ticksuffix": " %",
            "gridcolor": charts.GRID, "showgrid": True,
        },
        updatemenus=[
            {
                "type": "buttons", "direction": "right", "showactive": True,
                "x": 0, "xanchor": "left", "y": 1.02, "yanchor": "bottom",
                "buttons": [
                    {"label": "Prosent av snittet", "method": "update", "args": view("pct")},
                    {"label": "EUR/MWh", "method": "update", "args": view("price")},
                ],
            }
        ],
    )  # fmt: skip
    return fig
