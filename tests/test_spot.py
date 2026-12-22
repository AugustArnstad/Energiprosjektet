"""Tests for the data behind the spot price chart on the landing page (site/_spot.py)."""

import sys
from pathlib import Path

import polars as pl
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))

pytest.importorskip("plotly")
import _spot  # noqa: E402

pytestmark = pytest.mark.skipif(
    not (ROOT / "data" / "processed" / "prices_no").exists(), reason="no stored prices"
)


def test_weights_sum_to_one_each_month():
    w = _spot._weights().group_by("month").agg(pl.col("w").sum())
    assert (w["w"] - 1).abs().max() < 1e-9


def test_daily_prices_have_all_zones_and_no_gaps():
    daily = _spot.daily_prices()
    assert set(daily["zone"].unique()) == {*_spot.ORDER, _spot.NORGE}
    for (zone,), part in daily.group_by("zone"):
        days = (part["date"].max() - part["date"].min()).days + 1
        assert part.height == days, zone
    no2 = daily.filter(pl.col("zone") == "NO2")
    assert no2["date"].min().year == 2015
    assert no2["ore"].null_count() == 0
    assert daily.filter(pl.col("zone") == "NO1")["date"].min() == _spot.OPEN_FROM


def test_norway_lies_between_the_cheapest_and_dearest_area():
    daily = _spot.daily_prices().filter(pl.col("date") >= _spot.OPEN_FROM)
    wide = daily.pivot(on="zone", index="date", values="ore").drop_nulls()
    lo = wide.select(pl.min_horizontal(_spot.ORDER)).to_series()
    hi = wide.select(pl.max_horizontal(_spot.ORDER)).to_series()
    assert ((wide[_spot.NORGE] >= lo - 1e-6) & (wide[_spot.NORGE] <= hi + 1e-6)).all()


def test_payload_is_small_and_aligned():
    p = _spot.payload()
    for key in ("hourly", "daily", "weekly"):
        axis = p[key]["t"]
        for s in p[key]["series"].values():
            assert s["i0"] + len(s["ore"]) == len(axis)
    assert len(_spot.script_tag()) < 1_000_000
