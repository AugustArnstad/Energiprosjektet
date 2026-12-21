"""Tests for the page Er nettet flaskehalsen: balance per area and the report numbers."""

import datetime as dt

import polars as pl
import pytest

from analysis import grid
from ingest import elhub, ssb


def test_hours_are_summed_per_month_and_area():
    rows = ["START_TIME,END_TIME,PRICE_AREA,PRODUCTION_GROUP,VOLUME_KWH"]
    rows += [f"2025-03-01T0{h}:00:00+01:00,x,NO1,{g},500000"
             for h in range(3) for g in ("Hydro", "Wind")]  # fmt: skip
    df = elhub.sum_months("\n".join(rows).encode(), "production")
    assert df.row(0) == (dt.date(2025, 3, 1), "NO1", "production", 3.0, 3)


def _raw(hours: int, month: int = 3) -> pl.DataFrame:
    values = {"production": 100.0, "consumption": 80.0, "loss": 5.0}
    return pl.DataFrame(
        [{"month": dt.date(2025, month, 1), "area": "NO1", "kind": k, "gwh": v, "hours": hours,
          "fetched_at": 0} for k, v in values.items()]
    )  # fmt: skip


@pytest.mark.parametrize("hours", [743, 744])
def test_surplus_counts_grid_losses(hours):
    assert elhub.process_balance(_raw(hours))["surplus"].to_list() == [15.0]


def test_unfinished_months_are_left_out():
    df = elhub.process_balance(pl.concat([_raw(743), _raw(500, month=4)]))
    assert df["month"].to_list() == [dt.date(2025, 3, 1)]


def test_stored_balance_is_valid_and_matches_ssb():
    balance, _ = grid.load()
    elhub.validate_balance(balance)
    total = grid.surplus_by_year(balance).group_by("year").agg(pl.col("surplus").sum())
    both = total.join(pl.read_parquet(ssb.PROCESSED_PATH), on="year")
    assert both.height >= 4
    assert (both["surplus"] - both["surplus_twh"]).abs().max() < 0.5


def test_report_numbers_have_sources_and_add_up():
    _, proj = grid.load()
    assert proj.select("kilde", "side", "avlest_fra").null_count().row(0) == (0, 0, 0)
    key = ["aktør", "scenario", "størrelse", "område", "år", "forutsetning"]
    assert not proj.select(key).is_duplicated().any()
    # Read off a figure per area, and stated in the text for Norway.
    use = proj.filter(forutsetning="forbruk")
    for name in ("reservert nettkapasitet", "kapasitetskø"):
        rows = use.filter(størrelse=name)
        total = rows.filter(område="Norge")["verdi"].item()
        areas = rows.filter(pl.col("område") != "Norge")
        assert areas.height == 5 and areas["verdi"].sum() == pytest.approx(total, abs=100)


def test_price_parts_explain_the_whole_gap():
    _, proj = grid.load()
    gap = grid.price_gap(proj)
    assert gap["low"] + sum(gap[p] for p in grid.PARTS) == pytest.approx(gap["high"], abs=0.5)
    assert gap["sweden"] > gap["norway"] > 0
    # Each price on its own must also equal the reference plus its contributions.
    price = dict(proj.filter(størrelse="kraftpris").select("område", "verdi").iter_rows())
    for area in ("NO2", "NO4"):
        parts = proj.filter(størrelse="flaskehalskomponent", område=area)["verdi"].sum()
        assert price["DK2"] + parts == pytest.approx(price[area], abs=0.5)


def test_bottleneck_groups_are_sorted_by_country():
    pairs = ["SE2-SE3", "NO1-NO2", "SE3-NO1", "SE4-DK2", "Andre"]
    assert [grid.part(p) for p in pairs] == ["sweden", "norway", "between", "other", "other"]
