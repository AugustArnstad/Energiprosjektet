"""Tests for ingest.nve_hydrology and the snow part of the reservoir page."""

import datetime as dt
import html
import json
import sys
from pathlib import Path

import polars as pl
import pytest

from ingest import nve_hydrology as hyd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))

import _filling as f  # noqa: E402


def _raw(weeks: int = 3) -> pl.DataFrame:
    """The newest weeks of 2026: the last one has no reservoir statistics yet."""
    rows = []
    for area in hyd.AREAS:
        share = 5 if area == "NO" else 1
        for i in range(weeks):
            newest = i == weeks - 1
            rows.append(
                {
                    "Omraade": area, "Iso-year": 2026, "Iso-uke": 51 - weeks + 1 + i,
                    "Nedborsenergi": 100 * share, "Nyttbart tilsig, HBV": 50 * share,
                    "Nyttbart tilsig, avlest": None if newest else 40 * share,
                    "Hydrologisk balanse": None if newest else -300 * share,
                    "Magasinavvik": None if newest else -200 * share,
                    "Mark-og grunnvann": 500 * share, "Snow": 1000 * share,
                    "Avvik snow, mark og grunnvann": -100 * share,
                    "fetched_at": dt.datetime(2026, 12, 21, tzinfo=dt.UTC),
                }
            )  # fmt: skip
    return pl.DataFrame(rows)


def test_parse_reads_the_exported_workbook():
    """A small part of NVE's real export: the last three weeks of 2026 in all areas."""
    table = hyd.parse((ROOT / "tests" / "fixtures" / "nve_hydrology.xlsx").read_bytes())
    assert table.columns == hyd.COLUMNS
    assert table.height == 18
    fetched_at = pl.lit(dt.datetime(2026, 12, 21)).alias("fetched_at")
    hyd.validate(hyd.process(table.with_columns(fetched_at)))


def test_process_units_dates_and_forecast():
    df = hyd.process(_raw())
    hyd.validate(df)
    newest = df.filter(area="NO").row(-1, named=True)
    assert newest["week_end"] == dt.date(2026, 12, 20)  # Sunday of week 51
    assert newest["snow_twh"] == 5.0
    assert newest["is_forecast"]
    before = df.filter(area="NO").row(-2, named=True)
    assert not before["is_forecast"]
    assert before["inflow_twh"] == pytest.approx(0.2)  # observed, not the model's 0.25
    assert before["balance_twh"] == pytest.approx(-1.5)


def test_newest_version_of_a_week_wins():
    raw = _raw()
    revised = raw.filter((pl.col("Omraade") == "NO1") & (pl.col("Iso-uke") == 50)).with_columns(
        pl.lit(999).cast(pl.Int64).alias("Snow"),
        fetched_at=pl.lit(dt.datetime(2026, 12, 28, tzinfo=dt.UTC)).cast(raw["fetched_at"].dtype),
    )
    df = hyd.process(pl.concat([raw, revised]))
    assert df.filter(area="NO1", iso_week=50)["snow_twh"].item() == pytest.approx(0.999)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (pl.when(pl.col("area") == "NO1").then(3.0).otherwise("snow_twh").alias("snow_twh"),
         "add up to the country"),
        ((pl.col("balance_twh") + 1).alias("balance_twh"), "balance does not add up"),
        ((pl.col("snow_twh") * 100).alias("snow_twh"), "outside 0-130"),
    ],
)  # fmt: skip
def test_validate_catches_errors(change, message):
    with pytest.raises(ValueError, match=message):
        hyd.validate(hyd.process(_raw()).with_columns(change))


def test_token_is_read_from_the_page():
    settings = html.escape(json.dumps({"EmbedTokenString": "abc", "EmbedUrl": "x(y)"}))
    page = f'<div ng-init="vm.initializeController({settings})"></div>'
    assert hyd._token(page) == "abc"
    with pytest.raises(ValueError, match="report settings"):
        hyd._token("<html></html>")


def test_stored_table_is_valid():
    df = pl.read_parquet(hyd.PROCESSED_PATH)
    hyd.validate(df)
    # NVE's published balance for week 50 of 2026: 20.3 TWh below normal.
    week = df.filter(area="NO", iso_year=2026, iso_week=50)
    assert week["balance_twh"].item() == pytest.approx(-20.3, abs=1.0)


def test_season_chart_switches_both_panels():
    filling = f.load()
    snow = f.load_snow(filling)
    assert snow["week_end"].max() <= filling["week_end"].max()
    fig = f.season_chart(filling, snow)
    buttons = fig.layout.updatemenus[0].buttons
    assert len(fig.data) == 10 * len(buttons)
    shown = [t for t, v in zip(fig.data, buttons[2].args[0]["visible"], strict=True) if v]
    assert [t.yaxis for t in shown] == [None] * 5 + ["y2"] * 5


def test_snow_peak_text():
    years = {y: 50.0 for y in range(2000, 2026)}
    newest_is_lowest = pl.DataFrame({"iso_year": [*years, 2026], "snow_twh": [*years.values(), 30]},
                                    strict=False)  # fmt: skip
    assert "Ingen år siden 2000 har hatt en lavere topp." in f.snow_peak_text(newest_is_lowest)
    lower_before = newest_is_lowest.with_columns(
        pl.when(pl.col("iso_year") == 2010).then(20.0).otherwise("snow_twh").alias("snow_twh")
    )
    assert "Ingen år" not in f.snow_peak_text(lower_before)
