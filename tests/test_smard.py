"""Tests for ingest.smard (German generation per source) and Elhub production per source."""

import datetime as dt

import polars as pl
import pytest

from ingest import elhub, smard


def test_month_start_stays_in_the_month():
    # 1 March 2025 00:00 in Berlin is 28 February 23:00 UTC
    ts = int(dt.datetime(2025, 2, 28, 23, tzinfo=dt.UTC).timestamp() * 1000)
    assert smard._month_start(ts) == dt.date(2025, 3, 1)


def test_process_groups_sources_and_drops_running_month():
    this_month = dt.date.today().replace(day=1)
    raw = pl.DataFrame(
        {"month": [dt.date(2025, 1, 1)] * 3 + [this_month], "filter": [1225, 4067, 4068, 4068],
         "mwh": [1000.0, 2000.0, 500.0, 9.0],
         "fetched_at": [dt.datetime(2026, 1, 1, tzinfo=dt.UTC)] * 4},
    )  # fmt: skip
    df = smard.process(raw)
    assert dict(df.select("source", "gwh").iter_rows()) == {"sol": 0.5, "vind": 3.0}


@pytest.mark.parametrize(
    "path, check",
    [
        (smard.PROCESSED_PATH, smard.validate),
        (elhub.PROCESSED_DIR / elhub.SOURCES_NAME, elhub.validate_sources),
    ],
)
def test_stored_data_is_valid(path, check):
    if not path.exists():
        pytest.skip("no stored data")
    check(pl.read_parquet(path))
