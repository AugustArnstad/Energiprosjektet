"""Tests for the power balance: SSB ingest, the forecast table and the deficit count."""

import polars as pl
import pytest

from analysis import power_balance
from ingest import ssb

PROJECTIONS = ssb.DATA_DIR / "projections" / "power_balance.csv"


def _payload() -> dict:
    series = list(ssb.SERIES)
    values = {
        "ProdTotal": [150000, 140000], "VannKraft": [140000, 128000],
        "VindKraft": [8000, 10000], "Solkraft": [None, 100], "VarmeKraft": [2000, 1900],
        "Import": [5000, 9000], "Eksport": [20000, 8000], "Bruttoforbruk": [135000, 141000],
    }  # fmt: skip
    return {
        "id": ["ContentsCode", "Tid"],
        "dimension": {
            "ContentsCode": {"category": {"index": {s: i for i, s in enumerate(series)}}},
            "Tid": {"category": {"index": {"2020": 0, "2021": 1}}},
        },
        "value": [v for s in series for v in values[s]],
    }


def _raw(payload: dict) -> pl.DataFrame:
    return ssb.parse(payload).with_columns(fetched_at=pl.lit(0))


def test_process_gives_twh_and_surplus():
    df = ssb.process(_raw(_payload()))
    assert df["year"].to_list() == [2020, 2021]
    assert df["surplus_twh"].to_list() == [15.0, -1.0]
    assert df["solar_twh"].to_list() == [None, 0.1]
    ssb.validate(df)


def test_validate_catches_numbers_that_do_not_add_up():
    payload = _payload()
    payload["value"][list(ssb.SERIES).index("Eksport") * 2] = 30000
    with pytest.raises(ValueError, match="differs from export - import"):
        ssb.validate(ssb.process(_raw(payload)))


def test_parse_fails_loudly_if_the_layout_changes():
    with pytest.raises(ValueError, match="unexpected dimensions"):
        ssb.parse(_payload() | {"id": ["Tid", "ContentsCode"]})


def test_stored_balance_is_valid():
    df = pl.read_parquet(ssb.PROCESSED_PATH)
    ssb.validate(df)
    assert df["year"].min() == ssb.FIRST_YEAR and df["year"].max() >= 2025


def test_deviation_leaves_out_the_year_itself():
    df = pl.DataFrame({"year": range(2000, 2009), "surplus_twh": [10.0] * 4 + [30.0] + [10.0] * 4})
    dev = power_balance.deviations(df)
    assert dev.filter(year=2004)["deviation_twh"].item() == 20
    assert dev.filter(year=2000)["n_years"].item() == 4


def test_deficit_count_falls_as_the_surplus_grows():
    _, dev = power_balance.load()
    counts = [power_balance.deficit_years(dev, x) for x in (-20, 0, 4, 8, 15, 40)]
    assert counts == sorted(counts, reverse=True) and counts[-1] == 0


def test_forecasts_have_sources_and_agree_with_each_other():
    proj = pl.read_csv(PROJECTIONS)
    assert proj.select("kilde", "side", "avlest_fra").null_count().row(0) == (0, 0, 0)
    assert not proj.select("aktør", "scenario", "størrelse", "år").is_duplicated().any()
    summaries = ssb.DATA_DIR.parent / "library" / "summaries"
    assert all((summaries / f"{s}.md").exists() for s in proj["kilde"].unique())
    # Production minus consumption must match the stated balance (rounded numbers).
    wide = proj.pivot(on="størrelse", index=["aktør", "scenario", "år"], values="verdi")
    both = wide.drop_nulls(["produksjon", "forbruk", "kraftbalanse"])
    gap = both["produksjon"] - both["forbruk"] - both["kraftbalanse"]
    assert both.height >= 5 and gap.abs().max() <= 1
