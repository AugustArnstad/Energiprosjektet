"""Tests for ingest.storage: the append-only raw log."""

import datetime as dt

import polars as pl

from ingest import storage

T0 = dt.datetime(2026, 12, 19, 12, 0)
T1 = dt.datetime(2026, 12, 26, 12, 0)


def _frame(values: list[float]) -> pl.DataFrame:
    dates = [dt.date(2025, 12, 31), dt.date(2026, 1, 1), dt.date(2026, 1, 2)]
    return pl.DataFrame({"point": "a", "date": dates, "value": values})


def test_append_raw_by_year_splits_files(tmp_path):
    n = storage.append_raw_by_year(_frame([1.0, 2.0, 3.0]), tmp_path, ["point", "date"], T0)
    assert n == 3
    assert sorted(p.name for p in tmp_path.glob("*.parquet")) == ["2025.parquet", "2026.parquet"]
    assert storage.read_years(tmp_path).height == 3


def test_append_raw_by_year_is_idempotent_and_keeps_revisions(tmp_path):
    key = ["point", "date"]
    storage.append_raw_by_year(_frame([1.0, 2.0, 3.0]), tmp_path, key, T0)
    assert storage.append_raw_by_year(_frame([1.0, 2.0, 3.0]), tmp_path, key, T1) == 0
    # A revised value for 2 January is appended; the original stays in the log.
    assert storage.append_raw_by_year(_frame([1.0, 2.0, 3.5]), tmp_path, key, T1) == 1
    raw = storage.read_years(tmp_path)
    assert raw.height == 4
    assert storage.latest(raw, key).sort("date")["value"].to_list() == [1.0, 2.0, 3.5]
