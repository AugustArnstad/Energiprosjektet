"""Tests for the page Hvem bruker strømmen: consumer groups, Elhub data and Norgespris."""

import datetime as dt

import numpy as np
import polars as pl
import pytest

from analysis import norgespris
from ingest import elhub, ssb

# Consumer groups (SSB) ------------------------------------------------------------------


def _group_payload(total: float = 100.0) -> dict:
    values = {"0": total, "1": 2, "2": 53, "2.11": 1, "2.12": 9, "2.2": 30, "2.3": 8, "2.4": 5,
              "3": 25, "3.04": 3, "4": 20}  # fmt: skip
    return {
        "id": ["Forbrukargruppe", "ContentsCode", "Tid"],
        "size": [len(values), 1, 1],
        "dimension": {
            "Forbrukargruppe": {"category": {"index": {c: i for i, c in enumerate(values)}}},
            "ContentsCode": {"category": {"index": {"Forbruk": 0}}},
            "Tid": {"category": {"index": {"2020": 0}}},
        },
        "value": [v * 1000 for v in values.values()],
    }


def _group_raw(**kwargs) -> pl.DataFrame:
    parsed = ssb.parse(_group_payload(**kwargs), "Forbrukargruppe")
    return parsed.with_columns(fetched_at=pl.lit(0))


def test_groups_do_not_overlap_and_add_up():
    raw = _group_raw()
    df = ssb.process_consumption(raw)
    use = dict(df.select("group", "twh").iter_rows())
    assert use["other_services"] == 22 and use["other"] == 8
    assert sum(use.values()) == 100
    ssb.validate_consumption(df, raw)


def test_groups_that_miss_the_total_are_caught():
    raw = _group_raw(total=110.0)
    with pytest.raises(ValueError, match="do not add up"):
        ssb.validate_consumption(ssb.process_consumption(raw), raw)


def test_stored_groups_are_valid():
    df = pl.read_parquet(ssb.CONSUMPTION_PATH)
    ssb.validate_consumption(df, pl.read_parquet(ssb.CONSUMPTION_RAW_PATH))
    assert df["year"].max() >= 2025


# Elhub ----------------------------------------------------------------------------------


@pytest.mark.parametrize("dataset", list(elhub.DATASETS))
def test_stored_elhub_data_are_valid(dataset):
    df = pl.read_parquet(elhub.PROCESSED_DIR / elhub.DATASETS[dataset][0])
    elhub.validate(dataset, df)


def test_newest_day_is_dropped_until_all_meters_have_reported():
    days = [dt.date(2026, 1, d) for d in range(1, 6)]
    df = pl.DataFrame({"date": days, "metering_points": [100, 101, 101, 100, 40]})
    assert elhub.drop_incomplete_days(df)["date"].max() == days[-2]


def test_parse_fails_loudly_if_a_column_is_missing():
    with pytest.raises(ValueError, match="columns missing"):
        elhub.parse("USAGE_DATE,PRICE_AREA\n2026-01-01,NO1\n", elhub.DATASETS[elhub.DATACENTRES][2])


def test_norgespris_extract_is_summed_per_home(tmp_path):
    rows = ["START_TIME,END_TIME,PRICE_AREA,ESTIMATED_ANNUAL_CONSUMPTION_GROUP,"
            "NORGESPRIS_ORDER_STATUS,CONSUMPTION,METERINGPOINT_COUNT"]  # fmt: skip
    rows += [f"2024-01-01T{h:02d}:00:00+01:00,x,NO1,Household Low,Not ordered,{h * 10},10"
             for h in range(24)]  # fmt: skip
    path = tmp_path / "extract.csv"
    path.write_text("\n".join(rows))
    daily, hourly = elhub.aggregate_norgespris(path)
    assert daily.row(0, named=True) == {
        "area": "NO1", "size": "low", "status": "none", "date": dt.date(2024, 1, 1),
        "kwh": sum(range(24)), "homes": 10,
    }  # fmt: skip
    assert hourly.height == 24 and hourly.filter(hour=5)["kwh"].item() == 5


# Norgespris analysis --------------------------------------------------------------------


def _synthetic(effect: float) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Two groups that react differently to cold, plus an effect from 1 October 2025."""
    dates = pl.date_range(dt.date(2023, 10, 1), dt.date(2026, 4, 30), eager=True)
    rng = np.random.default_rng(1)
    day = np.arange(len(dates))
    temp = 7 + 10 * np.sin(2 * np.pi * (day - 200) / 365.25) + rng.normal(0, 3, len(dates))
    heating = np.clip(17 - temp, 0, None)
    other = 20 + heating
    ratio = 1.2 * np.exp(0.01 * heating + rng.normal(0, 0.01, len(dates)))
    ratio = ratio * np.where(dates >= norgespris.START, 1 + effect, 1)
    kwh = {"none": other, "early": other * ratio, "late": other * ratio}
    daily = pl.concat(
        pl.DataFrame({"date": dates, "area": "NO1", "size": "low", "status": s, "kwh": k})
        for s, k in kwh.items()
    ).with_columns(homes=pl.lit(1000))
    return daily, pl.DataFrame({"date": dates, "area": "NO1", "temp": temp})


@pytest.mark.parametrize("effect", [0.0, 0.05])
def test_method_finds_a_known_effect_and_no_other(effect):
    gaps = norgespris.daily_gaps(*_synthetic(effect))
    assert norgespris.winter(gaps, "placebo")["gap"].item() == pytest.approx(0, abs=0.4)
    found = norgespris.winter(gaps, "norgespris")["gap"].item()
    assert found == pytest.approx(100 * effect, abs=0.5)


def test_missing_temperature_is_not_ignored():
    daily, temp = _synthetic(0.0)
    with pytest.raises(ValueError, match="temperature is missing"):
        norgespris.daily_gaps(daily, temp.head(100))


def test_page_text_still_matches_the_numbers():
    """The text says no gap the winter before, about 3 % after, smallest at night."""
    gaps, hours = norgespris.load()
    assert abs(norgespris.winter(gaps, "placebo")["gap"].item()) < 0.5
    assert 2.5 < norgespris.winter(gaps, "norgespris")["gap"].item() < 3.5
    after = hours.filter(winter="norgespris").sort("gap")["hour"].to_list()
    assert after[0] in range(2, 6) and after[-1] in range(18, 24)
