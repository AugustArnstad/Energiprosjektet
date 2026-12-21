"""What are the cables used for? Yearly trade per neighbour, the daily rhythm and prices.

Everything is descriptive. Flows are physical (ENTSO-E 12.1.G), so they show where power
actually went, not who sold it to whom: power can pass through Norway on its way.
Positive MW means out of Norway. Prices are day-ahead prices for the zones with an open
licence (NO2, DE, NL, DK1), so NO2 is the Norwegian side in every price comparison.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

from ingest.entsoe import ABROAD

ROOT = Path(__file__).resolve().parent.parent
FLOWS_DIR = ROOT / "data" / "processed" / "flows"
PRICES_DIR = ROOT / "data" / "processed" / "prices" / "hourly"
NEIGHBOURS = {
    "NO1-SE3": "Sverige", "NO3-SE2": "Sverige", "NO4-SE1": "Sverige", "NO4-SE2": "Sverige",
    "NO4-FI": "Finland", "NO2-DK1": "Danmark", "NO2-NL": "Nederland", "NO2-DE": "Tyskland",
    "NO2-GB": "Storbritannia",
}  # fmt: skip
WITH_PRICES = {"NO2-DE": "DE", "NO2-NL": "NL", "NO2-DK1": "DK1"}
CONTINENT = ["NO2-DE", "NO2-NL", "NO2-DK1"]
SUMMER = (4, 9)  # first and last month
OSLO = "Europe/Oslo"


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    """Flows on every border, and hourly prices."""
    flows, prices = (
        pl.concat(pl.read_parquet(p) for p in sorted(folder.glob("*.parquet")))
        for folder in (FLOWS_DIR, PRICES_DIR)
    )
    return flows, prices.select("zone", "time_utc", "price")


def abroad(flows: pl.DataFrame) -> pl.DataFrame:
    """Only borders to other countries, with the neighbour's name."""
    return flows.filter(pl.col("border").is_in(list(ABROAD))).with_columns(
        neighbour=pl.col("border").replace_strict(NEIGHBOURS)
    )


def _year() -> pl.Expr:
    return pl.col("time_utc").dt.convert_time_zone(OSLO).dt.year()


def by_neighbour(flows: pl.DataFrame) -> pl.DataFrame:
    """Net export in TWh per neighbour and year. Negative: more came in than went out."""
    return (
        abroad(flows)
        .group_by("neighbour", year=_year())
        .agg(twh=pl.col("mw").sum() / 1e6, hours=pl.len())
        .sort("year", "neighbour")
    )


def by_border(flows: pl.DataFrame) -> pl.DataFrame:
    """Net flow in TWh per border and year, also between Norwegian areas."""
    return (
        flows.group_by("border", year=_year())
        .agg(twh=pl.col("mw").sum() / 1e6, hours=pl.len())
        .sort("year", "border")
    )


def by_hour(
    flows: pl.DataFrame, borders: list[str], year: int, months: tuple[int, int] = SUMMER
) -> pl.DataFrame:
    """Mean net export in MW per hour of the day (Oslo time), summed over the borders."""
    local = pl.col("time_utc").dt.convert_time_zone(OSLO)
    return (
        flows.filter(pl.col("border").is_in(borders), _year() == year)
        .filter(local.dt.month().is_between(*months))
        # A cable that is not built yet or out of use carries nothing, so it adds zero.
        .group_by("time_utc")
        .agg(pl.col("mw").sum())
        .group_by(hour=local.dt.hour())
        .agg(pl.col("mw").mean())
        .sort("hour")
    )


def latest_year(flows: pl.DataFrame, share: float = 0.9) -> int:
    """The newest year with data for at least ``share`` of the hours."""
    hours = flows.group_by(year=_year()).agg(pl.col("time_utc").n_unique())
    return hours.filter(pl.col("time_utc") > share * 8760)["year"].max()


def trade_prices(flows: pl.DataFrame, prices: pl.DataFrame) -> pl.DataFrame:
    """Per cable and year: the neighbour's price when power went out, and when it came in.

    Weighted by MW. ``uphill`` is the share of the power that went towards the higher price,
    among hours where the prices differ by more than 1 €/MWh.
    """
    parts = []
    norway = prices.filter(zone="NO2").select("time_utc", no2="price")
    for border, zone in WITH_PRICES.items():
        there = prices.filter(zone=zone).select("time_utc", there="price")
        parts.append(
            flows.filter(border=border).join(there, on="time_utc").join(norway, on="time_utc")
        )
    df = pl.concat(parts).with_columns(
        year=_year(), out=pl.col("mw").clip(lower_bound=0), back=-pl.col("mw").clip(upper_bound=0),
        gap=pl.col("there") - pl.col("no2"),
    )  # fmt: skip
    differs, right = pl.col("gap").abs() > 1, pl.col("gap") * pl.col("mw") > 0
    return (
        df.group_by("border", "year")
        .agg(
            out_price=(pl.col("there") * pl.col("out")).sum() / pl.col("out").sum(),
            in_price=(pl.col("there") * pl.col("back")).sum() / pl.col("back").sum(),
            out_twh=pl.col("out").sum() / 1e6,
            in_twh=pl.col("back").sum() / 1e6,
            uphill=pl.col("mw").abs().filter(differs & right).sum()
            / pl.col("mw").abs().filter(differs).sum(),
            hours=pl.len(),
        )
        .sort("border", "year")
    )
