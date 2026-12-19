"""Tests for ingest.openmeteo, with a fake API response (no network)."""

import datetime as dt

import polars as pl
import pytest

from ingest import openmeteo

DATES = ["2026-01-01", "2026-01-02", "2026-01-03"]


def _fake_response(params: dict) -> list[dict]:
    """Mimics the API: one entry per requested point, daily values per variable."""
    n_points = len(params["latitude"].split(","))
    return [
        {
            "daily": {
                "time": DATES,
                "wind_speed_100m_mean": [5.0 + i, 6.0 + i, 7.0 + i],
                "temperature_2m_mean": [-2.0, -1.0, 0.0],
            }
        }
        for i in range(n_points)
    ]


@pytest.fixture
def raw(monkeypatch) -> pl.DataFrame:
    monkeypatch.setattr(openmeteo, "_get_json", _fake_response)
    df = openmeteo.fetch(dt.date(2026, 1, 1), dt.date(2026, 1, 3))
    return df.with_columns(fetched_at=pl.lit(dt.datetime(2026, 1, 5)).dt.replace_time_zone("UTC"))


def test_fetch_returns_one_row_per_point_and_day(raw):
    assert raw.height == len(openmeteo.POINTS) * len(DATES)
    assert raw.schema["date"] == pl.Date
    assert set(openmeteo.VARIABLES) <= set(raw.columns)


def test_process_averages_wind_over_german_points(raw):
    processed = openmeteo.process(raw)
    wind = processed.filter(pl.col("series") == "wind_de_north").sort("date")
    # The five German points are the first five in POINTS: offsets 0..4, mean offset 2.
    assert wind["value"].to_list() == [7.0, 8.0, 9.0]
    assert wind["n_points"].to_list() == [5, 5, 5]
    assert set(processed["series"].unique()) == {"wind_de_north"} | {
        f"temp_NO{i}" for i in range(1, 6)
    }


def test_fixture_passes_validation(raw):
    openmeteo.validate(openmeteo.process(raw))


def test_validate_catches_gap(raw):
    processed = openmeteo.process(raw).filter(pl.col("date") != dt.date(2026, 1, 2))
    with pytest.raises(ValueError, match="gaps"):
        openmeteo.validate(processed)


def test_validate_catches_implausible_temperature(raw):
    processed = openmeteo.process(raw).with_columns(
        value=pl.when(pl.col("series") == "temp_NO1").then(60.0).otherwise(pl.col("value"))
    )
    with pytest.raises(ValueError, match="temp"):
        openmeteo.validate(processed)


def test_validate_catches_missing_point(raw):
    processed = openmeteo.process(raw.filter(pl.col("point") != "de_brandenburg"))
    with pytest.raises(ValueError, match="missing a point"):
        openmeteo.validate(processed)
