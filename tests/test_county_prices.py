"""Tests for household prices per county (SSB tables 11011 and 14701)."""

import polars as pl
import pytest

from ingest import ssb_prices as sp


def _raw(year: int, prices: dict[str, float]) -> pl.DataFrame:
    """Every region gets the same prices unless listed; the parts add up to the total."""
    codes = {code for before, mid, now in sp.COUNTIES.values() for code in [*before, mid, now]}
    data = []
    for code in sorted(codes):
        power = prices.get(code, 50.0)
        parts = {"Kraftpris": power, "Nettleige": 30.0, "Avgifter": 20.0, "StroemStoette": 0.0}
        parts["SamlaKraftNettlAvg"] = power + 50.0
        data += [(year, code, s, v, 0) for s, v in parts.items()]
    return pl.DataFrame(
        data, schema=["year", "region", "series", "ore", "fetched_at"], orient="row"
    )


CPI = pl.DataFrame({"year": [2019, 2020, 2024], "index": [80.0, 90.0, 100.0], "fetched_at": 0})


def test_counties_are_followed_through_mergers():
    raw = pl.concat(
        [_raw(2019, {"12": 40.0, "14": 60.0}), _raw(2020, {"30": 70.0}), _raw(2024, {"31": 90.0})]
    )
    df = sp.process(raw, CPI)

    def power(county, year):
        return df.filter(county=county, year=year)["power"].item()

    assert power("Vestland", 2019) == 50.0  # Hordaland and Sogn og Fjordane
    assert power("Østfold", 2020) == power("Akershus", 2020) == 70.0  # Viken
    assert power("Østfold", 2024) == 90.0 and power("Akershus", 2024) == 50.0
    assert df.filter(year=2019)["cpi"].unique().to_list() == [0.8]


def test_validate_catches_parts_that_do_not_add_up():
    df = sp.process(_raw(2024, {}), CPI)
    sp.validate(df)
    with pytest.raises(ValueError, match="do not add up"):
        sp.validate(df.with_columns(pl.col("grid") + 5))


def test_cells_keep_their_place_when_the_index_is_unsorted():
    payload = {
        "id": ["A", "Tid"],
        "dimension": {
            "A": {"category": {"index": {"b": 1, "a": 0}}},
            "Tid": {"category": {"index": {"2020": 0, "2021": 1}}},
        },
        "value": [1, 2, None, 4],
    }
    assert sp.rows(payload).rows() == [("a", "2020", 1.0), ("a", "2021", 2.0), ("b", "2021", 4.0)]


def test_stored_prices_match_the_text_on_the_page():
    df = pl.read_parquet(sp.PROCESSED_PATH)
    sp.validate(df)
    counties = df.filter(pl.col("county") != "Norge")
    spread = counties.group_by("year").agg(s=pl.col("power").max() - pl.col("power").min())
    assert spread.filter(pl.col("year") <= 2020)["s"].max() < 10
    assert spread.filter(pl.col("year") >= 2021)["s"].min() > 30
