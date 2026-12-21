"""Tests for the numbers on the draft page about snow and price (site/_water_price.py)."""

import re
import sys
from pathlib import Path

import numpy as np
import polars as pl
import pytest

SITE = Path(__file__).resolve().parents[1] / "site"
sys.path.insert(0, str(SITE))

import _water_price as w  # noqa: E402


def test_price_without_water_and_snow_matches_the_two_terms():
    """Above a few EUR/MWh the gap between the two price lines is the product of the two terms."""
    df = w.load().filter(pl.col("price") > 10, pl.col("price_normal") > 10)
    ratio = df["price"] / df["price_normal"]
    terms = (1 + df["water_q50"] / 100) * (1 + df["snow_q50"] / 100)
    np.testing.assert_allclose(ratio.to_numpy(), terms.to_numpy(), rtol=0.01)


def test_weeks_are_complete_and_intervals_are_ordered():
    df = w.load()
    assert set(df["week"].diff().drop_nulls().dt.total_days()) == {7}
    assert df.null_count().sum_horizontal().item() == 0
    for name in ("water", "snow"):
        assert (df[f"{name}_q05"] <= df[f"{name}_q50"]).all()
        assert (df[f"{name}_q50"] <= df[f"{name}_q95"]).all()


def test_less_snow_goes_with_a_higher_price():
    effect = w.coefficients()
    assert effect["water"] < 0 and effect["snow"] < 0
    assert 0 < effect["ratio"] < 100  # the text says that snow counts for less than water


@pytest.mark.parametrize(
    ("low", "mid", "high", "text"),
    [
        (45, 58, 72, "58&nbsp;prosent høyere (45–72)"),
        (-40, -30, -20, "30&nbsp;prosent lavere (20–40)"),
        (-3, 1, 4, "omtrent som normalt"),
    ],
)
def test_change_in_words(low, mid, high, text):
    assert w.change({"x_q05": low, "x_q50": mid, "x_q95": high}, "x") == text


def test_sentence_about_2022_and_2026_still_holds():
    years = w.by_year(w.load())
    assert years[2022]["water_q50"] > 20 and years[2026]["water_q50"] > 20
    assert years[2026]["snow_q50"] > 5


def test_scores_in_the_text_match_the_check_file():
    page = (SITE / "utkast" / "sno-og-pris.qmd").read_text()
    checks = pl.read_json(w.RESULTS.parent / "checks_level_NO2.json")
    score = checks["variants"][0]["asinh(p), robust"]["test_log_score"]
    assert re.search(r"log score −(\d+,\d)", page).group(1) == f"{-score:.1f}".replace(".", ",")
