"""Tests for the World Bank Pink Sheet ingest: parsing the monthly sheet layout."""

import datetime as dt

import polars as pl
import pytest

from ingest import worldbank


def _sheet() -> pl.DataFrame:
    rows = [
        ["World Bank Commodity Price Data (The Pink Sheet)", None, None],
        ["monthly prices in nominal US dollars", None, None],
        ["(monthly series are available only in nominal US dollar terms)", None, None],
        ["Updated on December 02, 2026", None, None],
        [None, "Natural gas, US", "Natural gas, Europe"],
        [None, "($/mmbtu)", "($/mmbtu)"],
        ["2015M01", "2.99", "9.39"],
        ["2015M02", "2.87", "..."],
        ["2015M03", "2.83", "8.17"],
    ]
    return pl.DataFrame(rows, schema=["column_0", "column_1", "column_2"], orient="row")


def test_parse_reads_european_gas_and_skips_missing_values():
    out = worldbank.parse(_sheet())
    assert out.columns == ["month", "series", "value", "unit"]
    assert out["series"].unique().to_list() == ["gas_europe"]
    assert out["month"].to_list() == [dt.date(2015, 1, 1), dt.date(2015, 3, 1)]
    assert out["value"].to_list() == [9.39, 8.17]
    assert out["unit"][0] == "$/mmbtu"


def test_parse_fails_loudly_if_the_layout_changes():
    sheet = _sheet().with_columns(pl.col("column_2").replace("Natural gas, Europe", "Gas EU"))
    with pytest.raises(ValueError, match="expected series"):
        worldbank.parse(sheet)


@pytest.mark.skipif(not worldbank.RAW_PATH.exists(), reason="local data only (licence)")
def test_stored_gas_prices_are_plausible():
    gas = worldbank.load().filter(pl.col("month") >= dt.date(2015, 1, 1))
    months = gas["month"].sort()
    assert (months.diff().drop_nulls().dt.total_days() <= 31).all()  # no missing months
    assert gas["value"].min() > 1 and gas["value"].max() < 100  # $/mmbtu
