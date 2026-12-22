"""Data for the spot price chart on the landing page (site/spot/spot.js draws it).

One JSON object embedded in the page: hourly prices for the last weeks, daily prices since 2015
and weekly prices since 2015, for NO1–NO5 and «Norge» (weighted by consumption), plus the events.

Sources and licences:
- NO1–NO5 from December 2021: hvakosterstrommen.no (any use, credited). øre/kWh as they give it.
- NO2 before December 2021: Energy-Charts / SMARD (CC BY 4.0), in EUR/MWh, converted to øre/kWh
  with the daily EUR/NOK rate from Norges Bank (``data/processed/eur_nok.parquet``).
- Weights for «Norge»: monthly consumption per area from Elhub (CC BY 4.0). Months Elhub does
  not have yet use the latest year with the same calendar month.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import _zones as z
import polars as pl

import _events as ev

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
OPEN_FROM = dt.date(2021, 12, 1)  # first day with open prices for all five areas
HOURLY_DAYS = 35
NORGE = "NORGE"
ORDER = ["NO1", "NO2", "NO3", "NO4", "NO5"]


def _read_dir(directory: Path) -> pl.DataFrame:
    return pl.concat([pl.read_parquet(p) for p in sorted(directory.glob("*.parquet"))])


def _hourly_no() -> pl.DataFrame:
    df = pl.concat(
        [pl.read_parquet(p) for p in sorted((PROCESSED / "prices_no").glob("*.parquet"))]
    )
    local = pl.col("time_utc").dt.convert_time_zone("Europe/Oslo")
    return df.with_columns(
        local=local, date=local.dt.date(), month=local.dt.truncate("1mo").dt.date()
    )


def _weights() -> pl.DataFrame:
    """Share of Norwegian consumption per area and month (sums to 1 each month)."""
    b = pl.read_parquet(PROCESSED / "elhub" / "balance.parquet").filter(pl.col("area").is_in(ORDER))
    return b.with_columns(
        w=pl.col("consumption") / pl.col("consumption").sum().over("month")
    ).select(month="month", zone="area", w="w")


def _with_weights(df: pl.DataFrame) -> pl.DataFrame:
    """Join weights on month; months without Elhub data use the latest same calendar month."""
    w = _weights()
    exact = df.join(w, on=["month", "zone"], how="left")
    latest = (
        w.with_columns(cal=pl.col("month").dt.month())
        .sort("month")
        .group_by("cal", "zone")
        .agg(w_fallback=pl.col("w").last())
    )
    return (
        exact.with_columns(cal=pl.col("month").dt.month())
        .join(latest, on=["cal", "zone"], how="left")
        .with_columns(w=pl.coalesce("w", "w_fallback"))
        .drop("cal", "w_fallback")
    )


def norway_hourly(hourly: pl.DataFrame) -> pl.DataFrame:
    """Consumption-weighted mean of the five areas, hour by hour."""
    return (
        _with_weights(hourly)
        .group_by("time_utc", "local", "date", "month")
        .agg(
            eur_mwh=(pl.col("eur_mwh") * pl.col("w")).sum() / pl.col("w").sum(),
            ore_kwh=(pl.col("ore_kwh") * pl.col("w")).sum() / pl.col("w").sum(),
            n=pl.len(),
        )
        .filter(pl.col("n") == len(ORDER))
        .drop("n")
        .with_columns(zone=pl.lit(NORGE))
    )


def daily_prices() -> pl.DataFrame:
    """zone, date, eur, ore, and the lowest and highest hour of the day in both units."""
    hourly = _hourly_no()
    hourly = pl.concat([hourly, norway_hourly(hourly).select(hourly.columns)])
    recent = hourly.group_by("zone", "date").agg(
        eur=pl.col("eur_mwh").mean(), ore=pl.col("ore_kwh").mean(),
        eur_lo=pl.col("eur_mwh").min(), eur_hi=pl.col("eur_mwh").max(),
        ore_lo=pl.col("ore_kwh").min(), ore_hi=pl.col("ore_kwh").max(),
    )  # fmt: skip
    # NO2 before December 2021 from Energy-Charts, converted with Norges Bank's rate.
    ec = pl.concat(
        [pl.read_parquet(p) for p in sorted((PROCESSED / "prices" / "daily").glob("*.parquet"))]
    )
    rate = pl.read_parquet(PROCESSED / "eur_nok.parquet")
    early = (
        ec.filter(pl.col("zone") == "NO2", pl.col("date") < OPEN_FROM)
        .sort("date")
        .join_asof(rate.sort("date"), on="date", strategy="nearest")
        .select(
            "zone", "date", eur="price_mean", eur_lo="price_min", eur_hi="price_max",
            ore=pl.col("price_mean") * pl.col("eur_nok") / 10,
            ore_lo=pl.col("price_min") * pl.col("eur_nok") / 10,
            ore_hi=pl.col("price_max") * pl.col("eur_nok") / 10,
        )
    )  # fmt: skip
    return pl.concat([early, recent.select(early.columns)]).sort("zone", "date")


def weekly_prices(daily: pl.DataFrame) -> pl.DataFrame:
    return (
        daily.with_columns(date=pl.col("date").dt.truncate("1w"))
        .group_by("zone", "date")
        .agg(
            pl.col("eur", "ore").mean(),
            pl.col("eur_lo", "ore_lo").min(),
            pl.col("eur_hi", "ore_hi").max(),
            n=pl.len(),
        )  # fmt: skip
        .filter(pl.col("n") >= 4)
        .drop("n")
        .sort("zone", "date")
    )


def _r(values: list) -> list:
    return [None if v is None else round(v, 1) for v in values]


def _series(df: pl.DataFrame, axis: list[str], key: str) -> dict:
    """Per zone: index of its first point on the shared axis, and value arrays from there."""
    pos = {t: i for i, t in enumerate(axis)}
    out = {}
    for zone in [*ORDER, NORGE]:
        part = df.filter(pl.col("zone") == zone).sort(key)
        if part.is_empty():
            continue
        full = pl.DataFrame({key: axis[pos[part[key][0]] :]}).join(part, on=key, how="left")
        cols = [
            c for c in ("eur", "ore", "eur_lo", "eur_hi", "ore_lo", "ore_hi") if c in full.columns
        ]
        out[zone] = {"i0": pos[part[key][0]]} | {c: _r(full[c].to_list()) for c in cols}
    return out


def payload() -> dict:
    hourly = _hourly_no()
    hourly = pl.concat([hourly, norway_hourly(hourly).select(hourly.columns)])
    last_hour = hourly["time_utc"].max()
    recent = hourly.filter(pl.col("time_utc") > last_hour - dt.timedelta(days=HOURLY_DAYS))
    recent = recent.with_columns(
        t=pl.col("local").dt.strftime("%Y-%m-%d %H:%M"),
        eur=pl.col("eur_mwh"),
        ore=pl.col("ore_kwh"),
    )
    t_axis = recent.sort("time_utc")["t"].unique(maintain_order=True).to_list()

    daily = daily_prices().with_columns(d=pl.col("date").cast(pl.String))
    d_axis = daily["d"].unique().sort().to_list()
    weekly = weekly_prices(daily.drop("d")).with_columns(d=pl.col("date").cast(pl.String))
    w_axis = weekly["d"].unique().sort().to_list()

    events = [
        {
            "dato": str(e["dato"]), "kort": e["kort"] or e["tittel"], "tittel": e["tittel"],
            "beskrivelse": e["beskrivelse"], "kategori": e["kategori"],
            "områder": e["prisområder"], "kilde": e["kilde"], "url": e["url"],
        }
        for e in ev.load().filter(pl.col("vis")).iter_rows(named=True)
    ]  # fmt: skip
    zones = {k: {"navn": f"{k} {name}", "farge": colour} for k, (name, colour) in z.ZONES.items()}
    zones[NORGE] = {"navn": "Norge", "farge": "#555555"}
    return {
        "zones": {k: zones[k] for k in [*ORDER, NORGE]},
        "hourly": {"t": t_axis, "series": _series(recent, t_axis, "t")},
        "daily": {"t": d_axis, "series": _series(daily, d_axis, "d")},
        "weekly": {"t": w_axis, "series": _series(weekly, w_axis, "d")},
        "events": events,
        "openFrom": str(OPEN_FROM),
        "lastHour": recent["t"].max(),
    }


def script_tag() -> str:
    """The data as a <script> that sets window.SPOT, for an ``output: asis`` cell."""
    data = json.dumps(payload(), ensure_ascii=False, separators=(",", ":"))
    return f"```{{=html}}\n<script>window.SPOT = {data};</script>\n```"
