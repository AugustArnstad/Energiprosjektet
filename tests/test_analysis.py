"""Tests for analysis/: the moving filling normal, the coupling measures and the daily profile."""

import datetime as dt

import numpy as np
import polars as pl
import pytest

from analysis import coupling, daily_profile, filling_normal


def _nve(years: range, ratio_of_year) -> pl.DataFrame:
    rows = []
    for year in years:
        for week in range(1, 53):
            rows.append(
                {
                    "area": "NO2",
                    "iso_year": year,
                    "iso_week": week,
                    "week_end": dt.date.fromisocalendar(year, week, 7),
                    "filling_ratio": ratio_of_year(year),
                }
            )
    return pl.DataFrame(rows)


def test_moving_normal_uses_neighbouring_years_but_not_the_year_itself() -> None:
    nve = _nve(range(2000, 2011), lambda y: (y - 2000) / 10)
    out = filling_normal.moving_normal(nve, half_window=4)
    row = out.filter((pl.col("iso_year") == 2005) & (pl.col("iso_week") == 10)).row(0, named=True)
    # 2001-2004 and 2006-2009 -> ratios 0.1..0.4, 0.6..0.9 -> median 0.5
    assert row["normal_ratio"] == pytest.approx(0.5)
    assert row["n_years"] == 8
    assert (row["first_year"], row["last_year"]) == (2001, 2009)
    assert row["deviation"] == pytest.approx(0.0)


def test_moving_normal_window_shrinks_at_the_ends() -> None:
    nve = _nve(range(2000, 2011), lambda y: 0.5)
    out = filling_normal.moving_normal(nve, half_window=4)
    first = out.filter(pl.col("iso_year") == 2000)["n_years"].unique().to_list()
    last = out.filter(pl.col("iso_year") == 2010)["n_years"].unique().to_list()
    assert first == [4] and last == [4]


def test_moving_normal_week_53_borrows_week_52() -> None:
    nve = pl.concat(
        [
            _nve(range(2010, 2016), lambda y: 0.5),
            pl.DataFrame(
                {
                    "area": ["NO2"],
                    "iso_year": [2015],
                    "iso_week": [53],
                    "week_end": [dt.date(2016, 1, 3)],
                    "filling_ratio": [0.4],
                }
            ),
        ]
    )
    out = filling_normal.moving_normal(nve).filter(pl.col("iso_week") == 53).row(0, named=True)
    assert out["normal_ratio"] == pytest.approx(0.5)
    assert out["deviation"] == pytest.approx(-0.1)


def _native() -> pl.DataFrame:
    """Two weeks: hourly in the first, quarter-hourly in the second.

    NO2 equals DK1 all the time and DE half the time; DE is always twice NO2's level when apart.
    """
    start = dt.datetime(2025, 9, 22, tzinfo=dt.UTC)  # a Monday, 00:00 UTC = 02:00 Oslo
    hourly = [start + dt.timedelta(hours=h) for h in range(7 * 24)]
    switch = hourly[-1] + dt.timedelta(hours=1)
    quarter = [switch + dt.timedelta(minutes=15 * q) for q in range(7 * 24 * 4)]
    rows = []
    for i, t in enumerate(hourly + quarter):
        no2 = 50.0
        de = 50.0 if i % 2 == 0 else 100.0
        for zone, price in [("NO2", no2), ("DK1", no2), ("DE", de), ("NL", 80.0), ("SE4", 10.0)]:
            rows.append({"zone": zone, "time_utc": t, "price": price})
    return pl.DataFrame(rows).with_columns(pl.col("time_utc").dt.cast_time_unit("us"))


def test_to_wide_gives_period_length_in_minutes() -> None:
    wide = coupling.to_wide(_native())
    assert set(wide["minutes"].unique().to_list()) == {15, 60}
    assert wide.filter(pl.col("time_utc") < dt.datetime(2025, 9, 29, tzinfo=dt.UTC))[
        "minutes"
    ].unique().to_list() == [60]


def test_same_price_share_is_time_weighted_at_native_resolution() -> None:
    years = coupling.yearly(coupling.to_wide(_native()))
    row = years.row(0, named=True)
    assert row["share_DK1"] == pytest.approx(1.0)
    assert row["share_DE"] == pytest.approx(0.5)
    assert row["share_SE4"] == pytest.approx(0.0)


def _one_hour(no2: float, dk1: float, day: dt.date) -> dict:
    row = {"NO2": no2, "DE": None, "NL": None, "DK1": dk1, "SE4": dk1}
    wide = pl.DataFrame(
        {
            "time_utc": [dt.datetime(day.year, day.month, day.day, 12, tzinfo=dt.UTC)],
            "minutes": [60],
        }
        | {k: pl.Series([v], dtype=pl.Float64) for k, v in row.items()}
    )
    return wide.select(coupling._same_price(wide)).row(0, named=True)


def test_a_gap_of_one_cable_loss_counts_as_the_same_price() -> None:
    before, after = dt.date(2021, 2, 17), dt.date(2021, 2, 18)
    # NO2 exports: DK1 pays 100, NO2 gets 97.1.
    hour = _one_hour(97.1, 100.0, after)
    assert hour["same_DK1_0_1"] == 60 and hour["equal_DK1"] == 0
    assert _one_hour(100.0, 97.1, after)["same_DK1_0_1"] == 60  # and the other way
    assert _one_hour(97.1, 100.0, before)["same_DK1_0_1"] == 0  # not before the rule
    assert _one_hour(95.0, 100.0, after)["same_DK1_0_5"] == 0  # more than the loss
    assert _one_hour(98.5, 100.0, after)["same_DK1_0_5"] == 0  # close, but not at the loss
    assert _one_hour(97.1, 100.0, after)["same_SE4_0_5"] == 0  # no cable, no loss
    assert _one_hour(-100.0, -98.0, after)["same_DK1_0_5"] == 0  # negative prices


def test_yearly_factors_multiply_to_the_total_change() -> None:
    years = coupling.yearly(coupling.to_wide(_native()), reference=(2025, 2025))
    assert years["factor_total"].is_not_nan().all()
    product = years["factor_de"] * years["factor_ratio"]
    assert np.allclose(product.to_numpy(), years["factor_total"].to_numpy())


def test_ratio_band_brackets_the_point_estimate() -> None:
    rng = np.random.default_rng(1)
    de = 50 + rng.normal(0, 5, 120)
    no2 = 0.8 * de + rng.normal(0, 3, 120)
    lo, hi = coupling.ratio_band(no2, de, window=52, block=4, n_boot=300)
    assert np.isnan(lo[:51]).all()
    point = np.array([no2[e - 52 : e].mean() / de[e - 52 : e].mean() for e in range(52, 121)])
    assert (lo[51:] <= point).all() and (point <= hi[51:]).all()
    assert np.nanmedian(hi - lo) < 0.1


def test_real_coupling_results_are_plausible() -> None:
    """Runs on the committed data: complete weeks since 2015 and sensible shares."""
    weeks = coupling.weekly(coupling.to_wide(coupling.load_native()))
    assert weeks["week"].min() <= dt.date(2015, 1, 5)
    gaps = weeks["week"].diff().drop_nulls().dt.total_days().unique().to_list()
    assert gaps == [7], "missing weeks"
    for partner in coupling.PARTNERS:
        share = weeks[f"share_{partner}_0_5"].drop_nulls()
        assert share.min() >= 0 and share.max() <= 1
    assert weeks["ratio"].drop_nulls().is_between(0.1, 2.0).all()


def _hourly(days: int, price_of_hour, zone: str = "NO2") -> pl.DataFrame:
    start = dt.datetime(2020, 1, 1, tzinfo=dt.UTC) - dt.timedelta(hours=1)  # 00 Oslo time
    times = [start + dt.timedelta(hours=h) for h in range(24 * days)]
    df = pl.DataFrame(
        {
            "zone": zone,
            "time_utc": times,
            "price": [float(price_of_hour(h % 24)) for h in range(24 * days)],
        }
    ).with_columns(pl.col("time_utc").dt.cast_time_unit("us"))
    return daily_profile.with_local_time(df)


def test_profile_ratio_is_hour_price_over_month_mean() -> None:
    hourly = _hourly(31, lambda h: 100.0 if h < 12 else 50.0)  # month mean 75
    out = daily_profile.profile(hourly)
    assert out.height == 24
    assert out.filter(pl.col("hour") == 0)["ratio"][0] == pytest.approx(100 / 75)
    assert out.filter(pl.col("hour") == 23)["ratio"][0] == pytest.approx(50 / 75)


def test_profile_ratio_is_null_for_months_near_zero() -> None:
    out = daily_profile.profile(_hourly(31, lambda h: 5.0))
    assert out["ratio"].null_count() == 24


def test_monthly_saving_and_negative_share() -> None:
    # Four hours at -10, the rest at 50: day mean 40, cheapest four -10, saving 50/40.
    hourly = _hourly(31, lambda h: -10.0 if h < 4 else 50.0)
    out = daily_profile.monthly(hourly)
    assert out.height == 1
    row = out.row(0, named=True)
    assert row["saving_eur"] == pytest.approx(50.0)
    assert row["saving"] == pytest.approx(50 / 40)
    assert row["negative_share"] == pytest.approx(4 / 24)
    assert row["days"] == 31
    assert row["swing_eur"] == pytest.approx(60.0)


def test_comovement_is_the_within_day_correlation_with_germany() -> None:
    no2 = _hourly(31, lambda h: 50 + h)
    together = daily_profile.comovement(
        pl.concat([no2, _hourly(31, lambda h: 200 + 3 * h, zone="DE")])
    )
    against = daily_profile.comovement(pl.concat([no2, _hourly(31, lambda h: 50 - h, zone="DE")]))
    assert together["corr_DE"].to_list() == pytest.approx([1.0])
    assert against["corr_DE"].to_list() == pytest.approx([-1.0])
