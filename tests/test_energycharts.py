"""Tests for ingest.energycharts, with fake API responses (no network)."""

import datetime as dt

import polars as pl
import pytest

from ingest import energycharts as ec

OPEN = "CC BY 4.0 (creativecommons.org/licenses/by/4.0) from Bundesnetzagentur | SMARD.de"
FETCHED = dt.datetime(2026, 12, 19, 13, tzinfo=dt.UTC)


class FakeResponse:
    def __init__(self, status_code: int, body: dict | None = None):
        self.status_code = status_code
        self._body = body or {}

    def json(self) -> dict:
        return self._body

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


def _epoch(t: dt.datetime) -> int:
    return int(t.timestamp())


def _body(times: list[dt.datetime], prices: list, licence: str = OPEN) -> dict:
    return {"license_info": licence, "unix_seconds": [_epoch(t) for t in times], "price": prices}


def _hours(start: dt.datetime, n: int, step_min: int = 60) -> list[dt.datetime]:
    return [start + dt.timedelta(minutes=step_min * i) for i in range(n)]


def _raw(rows: list[tuple[str, dt.datetime, float]]) -> pl.DataFrame:
    bzn, times, prices = zip(*rows, strict=True)
    return pl.DataFrame(
        {"bzn": bzn, "time_utc": times, "price": prices, "fetched_at": FETCHED},
        schema={**ec.RAW_SCHEMA, "fetched_at": pl.Datetime("us", "UTC")},
    )


def test_fetch_parses_times_as_utc_and_drops_nulls(monkeypatch):
    times = _hours(dt.datetime(2026, 12, 18, 23, tzinfo=dt.UTC), 4, step_min=15)
    monkeypatch.setattr(ec, "_get", lambda params: FakeResponse(200, _body(times, [1, 2, None, 4])))
    df = ec.fetch("NO2", dt.date(2026, 12, 19), dt.date(2026, 12, 19))
    assert df.schema == pl.Schema(ec.RAW_SCHEMA)
    assert df["time_utc"].to_list() == [times[0], times[1], times[3]]
    assert df["price"].to_list() == [1.0, 2.0, 4.0]


def test_fetch_refuses_zones_without_open_licence(monkeypatch):
    times = _hours(dt.datetime(2026, 12, 18, 23, tzinfo=dt.UTC), 1)
    body = _body(times, [1.0], licence="Private and internal use only")
    monkeypatch.setattr(ec, "_get", lambda params: FakeResponse(200, body))
    with pytest.raises(ValueError, match="not openly licensed"):
        ec.fetch("NO1", dt.date(2026, 12, 19), dt.date(2026, 12, 19))


def test_fetch_returns_empty_frame_on_404(monkeypatch):
    monkeypatch.setattr(ec, "_get", lambda params: FakeResponse(404))
    df = ec.fetch("NL", dt.date(2015, 1, 1), dt.date(2015, 12, 31))
    assert df.is_empty()
    assert df.schema == pl.Schema(ec.RAW_SCHEMA)


def test_to_hourly_averages_quarters():
    quarters = _hours(dt.datetime(2026, 12, 18, 23, tzinfo=dt.UTC), 8, step_min=15)
    prices = [1, 2, 3, 6, 10, 10, 10, 10]
    raw = _raw([("NO2", t, p) for t, p in zip(quarters, prices, strict=True)])
    hourly = ec.to_hourly(raw)
    assert hourly["price"].to_list() == [3.0, 10.0]
    assert hourly["n_values"].to_list() == [4, 4]


def test_to_hourly_joins_german_zones_at_the_split():
    hours = _hours(ec.DE_SPLIT - dt.timedelta(hours=2), 4)
    # Both codes are returned around the split; each counts only on its own side.
    rows = [("DE-AT-LU", t, 1.0) for t in hours] + [("DE-LU", t, 2.0) for t in hours]
    hourly = ec.to_hourly(_raw(rows)).filter(pl.col("zone") == "DE")
    assert hourly["time_utc"].to_list() == hours
    assert hourly["price"].to_list() == [1.0, 1.0, 2.0, 2.0]


def test_to_daily_uses_norwegian_calendar_days():
    # 23:00 UTC on 18 December is midnight on 19 December in Oslo (CET).
    hours = _hours(dt.datetime(2026, 12, 18, 22, tzinfo=dt.UTC), 3)
    raw = _raw([("NO2", t, p) for t, p in zip(hours, [5, 1, 3], strict=True)])
    daily = ec.to_daily(ec.to_hourly(raw))
    assert daily["date"].to_list() == [dt.date(2026, 12, 18), dt.date(2026, 12, 19)]
    assert daily["price_mean"].to_list() == [5.0, 2.0]
    assert daily["price_max"].to_list() == [5.0, 3.0]


def _complete_hourly(n: int = 48) -> pl.DataFrame:
    start = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
    codes = [s.bzn for s in ec.SOURCES if s.valid_to is None]  # zones still in use
    return _raw([(b, t, 100.0) for b in codes for t in _hours(start, n)])


def test_complete_data_passes_validation():
    ec.validate(ec.to_hourly(_complete_hourly()))


def test_validate_catches_gap():
    hourly = ec.to_hourly(_complete_hourly())
    with pytest.raises(ValueError, match="gaps"):
        ec.validate(hourly.filter(pl.col("time_utc") != hourly["time_utc"][10]))


def test_validate_catches_incomplete_quarters():
    hourly = ec.to_hourly(_complete_hourly()).with_columns(n_values=pl.lit(3, dtype=pl.UInt32))
    with pytest.raises(ValueError, match="incomplete"):
        ec.validate(hourly)


def test_validate_catches_missing_zone_and_implausible_price():
    hourly = ec.to_hourly(_complete_hourly()).filter(pl.col("zone") != "NL")
    hourly = hourly.with_columns(price=pl.when(pl.col("zone") == "NO2").then(9999.0).otherwise(1.0))
    with pytest.raises(ValueError, match="missing zones") as error:
        ec.validate(hourly)
    assert "outside" in str(error.value)


def test_gap_in_a_neighbour_zone_is_only_a_warning():
    hourly = ec.to_hourly(_complete_hourly())
    gap = (pl.col("zone") == "NL") & (pl.col("time_utc") == hourly["time_utc"][10])
    warnings = ec.validate(hourly.filter(~gap))
    assert len(warnings) == 1
    assert warnings[0].startswith("NL: 1 gaps")
