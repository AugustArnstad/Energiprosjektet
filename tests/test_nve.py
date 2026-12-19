"""Tests for ingest.nve, using a small saved snapshot of real API responses."""

import datetime as dt
import json
from pathlib import Path

import polars as pl
import pytest

from ingest import nve

FIXTURES = Path(__file__).parent / "fixtures"
T0 = dt.datetime(2026, 12, 19, 12, 0)
T1 = dt.datetime(2026, 12, 26, 12, 0)


def _load(name: str) -> pl.DataFrame:
    return pl.DataFrame(json.loads((FIXTURES / name).read_text()))


@pytest.fixture
def filling() -> pl.DataFrame:
    return _load("nve_filling.json")


@pytest.fixture
def stats() -> pl.DataFrame:
    return _load("nve_filling_stats.json")


@pytest.fixture
def processed(tmp_path, filling, stats) -> pl.DataFrame:
    nve.append_raw(filling, tmp_path / "f.parquet", nve.FILLING_KEY, T0)
    nve.append_raw(stats, tmp_path / "s.parquet", nve.STATS_KEY, T0)
    return nve.process(
        pl.read_parquet(tmp_path / "f.parquet"), pl.read_parquet(tmp_path / "s.parquet")
    )


def test_raw_schema_matches_api(filling, stats):
    """Fails if NVE renames or drops a column we rely on."""
    assert {"dato_Id", "omrType", "omrnr", "iso_aar", "iso_uke", "fyllingsgrad",
            "kapasitet_TWh", "fylling_TWh"} <= set(filling.columns)  # fmt: skip
    assert {"omrType", "omrnr", "iso_uke", "minFyllingsgrad", "medianFyllingsGrad",
            "maxFyllingsgrad"} <= set(stats.columns)  # fmt: skip


def test_processed_schema(processed):
    assert processed.schema["week_end"] == pl.Date
    assert processed.schema["filling_ratio"] == pl.Float64
    assert set(processed["area"].unique()) >= {"NO", "NO1", "NO2", "NO3", "NO4", "NO5"}
    assert processed.height == 90  # 9 areas x 10 weeks


def test_fixture_passes_validation(processed):
    nve.validate(processed)


def test_deviation_from_median(processed):
    row = processed.filter(pl.col("area") == "NO2").row(0, named=True)
    assert row["deviation_from_median"] == pytest.approx(
        row["filling_ratio"] - row["median_ratio_20y"]
    )


def test_validate_catches_missing_week(processed):
    second_week = processed["week_end"].unique().sort()[1]
    holed = processed.filter(~((pl.col("area") == "NO2") & (pl.col("week_end") == second_week)))
    with pytest.raises(ValueError, match="gaps"):
        nve.validate(holed)


def test_validate_catches_implausible_values(processed):
    bad = processed.with_columns(
        filling_ratio=pl.when(pl.col("area") == "NO5").then(1.5).otherwise(pl.col("filling_ratio"))
    )
    with pytest.raises(ValueError, match="filling_ratio"):
        nve.validate(bad)


def test_append_raw_is_idempotent(tmp_path, filling):
    path = tmp_path / "f.parquet"
    assert nve.append_raw(filling, path, nve.FILLING_KEY, T0) == filling.height
    assert nve.append_raw(filling, path, nve.FILLING_KEY, T1) == 0
    assert pl.read_parquet(path).height == filling.height


def test_append_raw_keeps_revisions(tmp_path, filling):
    """A revised value is appended, the old one kept, and processing uses the newest."""
    path = tmp_path / "f.parquet"
    nve.append_raw(filling, path, nve.FILLING_KEY, T0)
    first = filling.row(0, named=True)
    revised = filling.with_columns(
        fyllingsgrad=pl.when(
            (pl.col("omrType") == first["omrType"])
            & (pl.col("omrnr") == first["omrnr"])
            & (pl.col("dato_Id") == first["dato_Id"])
        )
        .then(0.5)
        .otherwise(pl.col("fyllingsgrad"))
    )
    assert nve.append_raw(revised, path, nve.FILLING_KEY, T1) == 1

    raw = pl.read_parquet(path)
    assert raw.height == filling.height + 1
    latest = nve._latest(raw, nve.FILLING_KEY).filter(
        (pl.col("omrType") == first["omrType"])
        & (pl.col("omrnr") == first["omrnr"])
        & (pl.col("dato_Id") == first["dato_Id"])
    )
    assert latest["fyllingsgrad"].item() == 0.5
