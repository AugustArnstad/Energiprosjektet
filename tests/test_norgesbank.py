"""Tests for ingest.norgesbank (EUR/NOK used to convert NO2 prices before December 2021)."""

import datetime as dt

import polars as pl
import pytest

from ingest import norgesbank as nb

CSV = (
    "FREQ;Frequency;BASE_CUR;Base Currency;QUOTE_CUR;Quote Currency;TENOR;Tenor;DECIMALS;"
    "CALCULATED;UNIT_MULT;Unit Multiplier;COLLECTION;Collection Indicator;TIME_PERIOD;OBS_VALUE\n"
    "B;Business;EUR;Euro;NOK;Norwegian krone;SP;Spot;4;false;0;Units;C;ECB;2015-01-02;9.042\n"
    "B;Business;EUR;Euro;NOK;Norwegian krone;SP;Spot;4;false;0;Units;C;ECB;2015-01-05;9.1075\n"
)


def _raw() -> pl.DataFrame:
    return nb.parse(CSV).with_columns(fetched_at=pl.lit(dt.datetime(2026, 12, 22)))


def test_parse_reads_date_and_rate():
    df = nb.parse(CSV)
    assert df.columns == ["date", "eur_nok"]
    assert df["date"].to_list() == [dt.date(2015, 1, 2), dt.date(2015, 1, 5)]
    assert df["eur_nok"].to_list() == [9.042, 9.1075]


def test_process_fills_every_calendar_day_with_last_rate():
    df = nb.process(_raw())
    assert df.height == 4  # 2, 3, 4 and 5 January
    assert df["eur_nok"].to_list() == [9.042, 9.042, 9.042, 9.1075]
    nb.validate(df)


def test_validate_rejects_implausible_rates():
    df = nb.process(_raw()).with_columns(eur_nok=pl.lit(1.0))
    with pytest.raises(ValueError, match="outside"):
        nb.validate(df)


def test_stored_rates_are_complete_and_plausible():
    if not nb.PROCESSED_PATH.exists():
        pytest.skip("no stored rates")
    df = pl.read_parquet(nb.PROCESSED_PATH)
    nb.validate(df)
    assert df["date"].min() <= dt.date(2015, 1, 2)
    assert df["date"].max() >= dt.date(2021, 12, 1)
    assert (df["date"].diff().drop_nulls() == dt.timedelta(days=1)).all()
