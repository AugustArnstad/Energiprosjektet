"""Tests for the cable flows: parsing ENTSO-E documents, stored data and the analysis."""

import datetime as dt

import polars as pl
import pytest

from analysis import flows
from ingest import entsoe

START = dt.datetime(2025, 7, 1, tzinfo=dt.UTC)


def _document(points: dict[int, float], minutes: int = 15, hours: int = 1) -> str:
    end = START + dt.timedelta(hours=hours)
    body = "".join(
        f"<Point><position>{i}</position><quantity>{q}</quantity></Point>"
        for i, q in points.items()
    )
    return (
        '<Publication_MarketDocument xmlns="urn:x"><TimeSeries><Period><timeInterval>'
        f"<start>{START:%Y-%m-%dT%H:%MZ}</start><end>{end:%Y-%m-%dT%H:%MZ}</end></timeInterval>"
        f"<resolution>PT{minutes}M</resolution>{body}</Period></TimeSeries>"
        "</Publication_MarketDocument>"
    )


def _flows(rows: list[tuple[str, int, float]]) -> pl.DataFrame:
    data = [(b, START + dt.timedelta(hours=h), mw) for b, h, mw in rows]
    return pl.DataFrame(data, schema=entsoe.SCHEMA, orient="row")


def test_left_out_points_repeat_the_value_before():
    df = entsoe.parse(_document({1: 100, 3: 200}))
    assert df["mw"].to_list() == [100, 100, 200, 200]
    assert entsoe.to_hours(df)["mw"].to_list() == [150]


def test_hours_without_all_quarters_are_dropped():
    df = entsoe.parse(_document({1: 100})).head(3)
    assert entsoe.to_hours(df).is_empty()


def test_no_data_is_empty_and_other_answers_raise():
    text = "<Acknowledgement_MarketDocument><Reason><text>{}</text></Reason></Acknowledgement_MarketDocument>"  # noqa: E501
    assert entsoe.parse(text.format("No matching data found")).is_empty()
    with pytest.raises(RuntimeError, match="Too many"):
        entsoe.parse(text.format("Too many requests"))


def test_net_flow_is_out_minus_in(monkeypatch):
    def fake(params):
        out = params["out_Domain"] == entsoe.AREAS["NO2"]
        return _document({1: 300 if out else 100}, minutes=60)

    monkeypatch.setattr(entsoe, "_get", fake)
    df = entsoe.fetch("NO2-DE", START.date(), START.date() + dt.timedelta(days=1))
    assert df["mw"].to_list() == [200]


def test_impossible_single_hours_are_left_out():
    rows = [("NO1-NO2", h, 1000 + h % 7) for h in range(5000)] + [("NO1-NO2", 5000, 7315)]
    raw = _flows(rows).with_columns(fetched_at=pl.lit(0))
    assert entsoe.process(raw)["mw"].max() < 1010


def test_errors_never_show_the_key(monkeypatch):
    monkeypatch.setenv("ENTSOE_API_KEY", "very-secret")

    def refuse(*args, **kwargs):
        raise entsoe.httpx.ConnectError("failed for https://x?securityToken=very-secret")

    monkeypatch.setattr(entsoe.httpx, "get", refuse)
    with pytest.raises(RuntimeError) as error:
        entsoe._get({}, attempts=1)
    assert "very-secret" not in str(error.value)


def test_prices_are_weighted_by_the_flow():
    df = _flows([("NO2-DE", 0, 100), ("NO2-DE", 1, 300), ("NO2-DE", 2, -50)])
    prices = pl.DataFrame(
        [
            (zone, START + dt.timedelta(hours=h), p)
            for zone, values in (("DE", (40, 80, 10)), ("NO2", (50, 50, 50)))
            for h, p in enumerate(values)
        ],
        schema={"zone": pl.String, "time_utc": pl.Datetime("us", "UTC"), "price": pl.Float64},
        orient="row",
    )
    prices = pl.concat([prices, prices.filter(zone="DE").with_columns(zone=pl.lit("NL"))])
    prices = pl.concat([prices, prices.filter(zone="DE").with_columns(zone=pl.lit("DK1"))])
    row = flows.trade_prices(df, prices).row(0, named=True)
    assert row["out_price"] == 70 and row["in_price"] == 10
    assert row["uphill"] == pytest.approx(350 / 450)


@pytest.fixture(scope="module")
def stored() -> pl.DataFrame:
    return flows.load()[0]


def test_stored_flows_are_valid(stored):
    entsoe.validate(stored)
    assert stored["time_utc"].max() > dt.datetime(2026, 12, 1, tzinfo=dt.UTC)


def test_net_export_matches_ssb(stored):
    """Two independent sources: ENTSO-E's hourly flows and SSB's yearly statistics."""
    ssb = pl.read_parquet(flows.ROOT / "data" / "processed" / "power_balance.parquet")
    ours = flows.by_neighbour(stored).group_by("year").agg(pl.col("twh").sum())
    both = ours.join(ssb.select("year", "surplus_twh"), on="year").filter(pl.col("year") >= 2015)
    assert both.height >= 11
    assert (both["twh"] - both["surplus_twh"]).abs().max() < 1.5
