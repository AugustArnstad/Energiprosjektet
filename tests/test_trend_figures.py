"""Tests for the trend figures on «Hva har endret seg?» and «Hvor mye vann har vi?»."""

import sys
from pathlib import Path

import polars as pl
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
pytest.importorskip("plotly")

import _endret as e  # noqa: E402
import _vann as v  # noqa: E402

pytestmark = pytest.mark.skipif(
    not (ROOT / "data" / "processed" / "prices_no").exists(), reason="no stored prices"
)


@pytest.fixture(scope="module")
def hourly():
    return e.hourly()


def test_hourly_has_no2_from_2015_and_others_from_december_2021(hourly):
    first = hourly.group_by("zone").agg(pl.col("local").min().dt.date())
    first = dict(first.iter_rows())
    assert first["NO2"].year == 2015
    assert all(first[z] >= e._spot.OPEN_FROM for z in ("NO1", "NO3", "NO4", "NO5"))


def test_fingerprint_averages_one_hundred_percent_each_month(hourly):
    fp = e.fingerprint(hourly)
    mean = fp.group_by("zone", "month").agg(pl.col("pct").mean())
    assert (mean["pct"] - 100).abs().max() < 0.5


def test_underlying_has_all_zones_and_a_proper_interval():
    u = e.underlying()
    assert set(u["zone"].unique()) == set(e.TREND_ZONES)
    assert (u["lo"] <= u["mid"]).all() and (u["mid"] <= u["hi"]).all()


@pytest.mark.skipif(
    not (ROOT / "results" / "filling_normal" / "weekly.parquet").exists(),
    reason="filling normal is built by the site job, not stored in git",
)
def test_water_year_chart_has_one_heatmap_per_area():
    filling, hydro = v.load()
    m = v.monthly(filling, hydro)
    assert m["month"].is_between(1, 12).all()
    fig = v.year_chart(m)
    assert len(fig.data) == len(v.AREAS)
    assert all(len(row) == 12 for row in fig.data[0].z)
    week, deviation, drier = v.driest(filling)
    assert 1 <= week <= 53 and all(1995 <= y < 2100 for y in drier)


def test_theil_sen_ignores_one_outlier():
    import _water
    import numpy as np

    x = np.arange(10.0)
    y = 2 * x
    y[3] = 500.0
    assert _water.theil_sen(x, y) == 2.0
