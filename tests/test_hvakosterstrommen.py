"""Tests for ingest.hvakosterstrommen and the five-zone section on the price page."""

import datetime as dt
import sys
from pathlib import Path

import polars as pl
import pytest

from ingest import hvakosterstrommen as hks

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))

import _zones as z  # noqa: E402


def _rows(start: str, n: int, minutes: int = 60, eur: float = 0.1) -> list[dict]:
    t0 = dt.datetime.fromisoformat(start)
    return [
        {
            "NOK_per_kWh": eur * 11, "EUR_per_kWh": eur, "EXR": 11.0,
            "time_start": (t0 + dt.timedelta(minutes=minutes * i)).isoformat(),
        }
        for i in range(n)
    ]  # fmt: skip


def _raw(n: int = 48, minutes: int = 60) -> pl.DataFrame:
    parts = [hks.parse(zone, _rows("2025-10-01T00:00:00+02:00", n, minutes)) for zone in hks.ZONES]
    return pl.concat(parts).with_columns(fetched_at=pl.lit(dt.datetime(2025, 10, 3, tzinfo=dt.UTC)))


class FakeClient:
    def __init__(self, status: int, rows: list[dict] | None = None):
        self.status, self.rows = status, rows

    def get(self, url: str):
        self.url = url
        response = type("Response", (), {})()
        response.status_code = self.status
        response.json = lambda: self.rows
        return response


def test_url_and_missing_day():
    client = FakeClient(404)
    assert hks.fetch_day(client, "NO1", dt.date(2026, 1, 5)).is_empty()
    assert client.url.endswith("/prices/2026/01-05_NO1.json")


def test_process_converts_units_and_time():
    df = hks.process(_raw())
    hks.validate(df)
    first = df.row(0, named=True)
    assert first["time_utc"] == dt.datetime(2025, 9, 30, 22, tzinfo=dt.UTC)
    assert first["eur_mwh"] == pytest.approx(100)
    assert first["ore_kwh"] == pytest.approx(110)


def test_quarter_hours_become_hours():
    assert hks.process(_raw(n=48 * 4, minutes=15)).height == 48 * 5


def test_validate_catches_gaps_and_missing_zones():
    df = hks.process(_raw())
    with pytest.raises(ValueError, match="missing zones"):
        hks.validate(df.filter(pl.col("zone") != "NO3"))
    with pytest.raises(ValueError, match="hours are missing"):
        hks.validate(df.filter(pl.col("time_utc").dt.hour() != 5))


def test_stored_prices_agree_with_smard_in_no2():
    """Same auction, two sources: the hourly NO2 price must be the same."""
    ours = pl.concat([pl.read_parquet(p) for p in sorted(hks.PROCESSED_DIR.glob("*.parquet"))])
    hks.validate(ours)
    files = sorted((ROOT / "data" / "processed" / "prices" / "hourly").glob("*.parquet"))
    smard = pl.concat([pl.read_parquet(p) for p in files]).filter(pl.col("zone") == "NO2")
    both = ours.filter(pl.col("zone") == "NO2").join(smard, on="time_utc")
    assert both.height > 40_000
    apart = (both["eur_mwh"] - both["price"]).abs()
    assert (apart > 0.1).mean() < 0.001


def test_same_price_share():
    hours = [dt.datetime(2026, 1, 1, h, tzinfo=dt.UTC) for h in range(4)]
    df = pl.concat(
        [
            pl.DataFrame({"zone": "NO1", "time_utc": hours, "ore_kwh": [10.0, 10, 10, 10]}),
            pl.DataFrame({"zone": "NO5", "time_utc": hours, "ore_kwh": [10.0, 14, 16, 5]}),
        ]
    ).with_columns(year=2026)
    assert z.same_price_share(df, ["NO1", "NO5"], 2026) == 50  # exactly 5 øre apart is not equal


def test_labels_are_spread_and_keep_their_order():
    placed = z._spread_labels({"a": 100.0, "b": 101.0, "c": 102.0, "d": 10.0}, gap=8)
    assert placed["d"] == 10
    assert placed["b"] - placed["a"] >= 8 - 1e-6
    assert placed["c"] - placed["b"] >= 8 - 1e-6


def test_table_and_chart():
    df = z.load()
    assert len(z.monthly_chart(df).data) == 5
    lines = z.table(df, "i morgen").splitlines()
    assert len(lines) == 7
    assert lines[0].startswith("| Område | I morgen |")
