"""Tests for the scenario model (scenarios/). They need no local data and no network."""

import json

import jax.numpy as jnp
import numpy as np
import pytest

from scenarios import data, grid
from scenarios.fetch import parse_load
from scenarios.model import N, Scenario, excess, flows_of, solve_hour

LOAD_XML = """<GL_MarketDocument xmlns="urn:x"><TimeSeries><Period>
<timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T02:00Z</end></timeInterval>
<resolution>PT15M</resolution>
<Point><position>1</position><quantity>100</quantity></Point>
<Point><position>3</position><quantity>200</quantity></Point>
<Point><position>5</position><quantity>300</quantity></Point>
</Period></TimeSeries></GL_MarketDocument>"""


def test_load_is_averaged_to_hours_and_left_out_points_repeat():
    out = parse_load(LOAD_XML)
    assert out["mw"].to_list() == [150.0, 300.0]
    assert str(out["t"].dtype) == "Datetime(time_unit='us', time_zone='UTC')"


def _hour(cap_nordlink: float = 1e5) -> dict:
    """One hour with a single full cable: NO2 (50 EUR/MWh) sends 1 000 MW to Germany (100)."""
    n = len(data.BORDERS)
    cable = data.BORDERS.index("NO2-DE")
    x0 = np.zeros(n)
    x0[cable] = 1000.0
    pa, pb = np.full(n, 50.0), np.full(n, 50.0)
    pb[cable] = 100.0
    cap = np.full(n, 1e5)
    cap[cable] = cap_nordlink
    index = {z: i for i, z in enumerate(data.NODES)}
    ends = [name.split("-") for name in data.BORDERS]
    values = {
        "pa": pa,
        "pb": pb,
        "x0": x0,
        "top": x0,
        "bottom": x0,
        "ref": np.where(x0 > 0, 1.0, 0.0),
        "slope": np.full(N, 0.01),
        "a": np.array([index[a] for a, _ in ends]),
        "b": np.array([index.get(data.NODE_OF.get(b), N) for _, b in ends]),
        "loss": np.zeros(n),
        "kappa": np.full(n, 100.0),
        "cap": cap,
    }
    return {k: jnp.asarray(v) for k, v in values.items()}


def _solve(h: dict):
    zeros = (jnp.zeros(len(data.BORDERS)), jnp.zeros(N), jnp.zeros(7), 0.0)
    d, _, error, _ = solve_hour(jnp.zeros(N), h, *zeros)
    return np.asarray(d), float(error), zeros


def test_no_change_gives_the_observed_hour():
    d, error, _ = _solve(_hour())
    np.testing.assert_allclose(d, 0, atol=1e-6)
    assert error < 1e-3


def test_closing_the_cable_moves_both_ends_and_every_area_balances():
    h = _hour(cap_nordlink=0.0)
    d, error, zeros = _solve(h)
    index = {z: i for i, z in enumerate(data.NODES)}
    assert d[index["NO2"]] == pytest.approx(-10, abs=1e-3)  # 1 000 MW at 0.01 EUR/MWh per MW
    assert d[index["DE"]] == pytest.approx(10, abs=1e-3)
    assert d[index["NO4"]] == pytest.approx(0, abs=1e-6)
    assert error < 1e-3
    left, _ = excess(jnp.asarray(d), h, *zeros)
    np.testing.assert_allclose(np.asarray(left), 0, atol=1e-3)
    flow = flows_of(jnp.asarray(d), zeros[0], h)
    assert float(flow[data.BORDERS.index("NO2-DE")]) == 0


@pytest.mark.parametrize("name", grid.PERIODS)
def test_files_on_the_site_match_the_switches(name):
    d = json.loads((grid.OUT / f"scenarios_{name}.json").read_text())
    assert {k: tuple(v) for k, v in d["axes"].items()} == grid.AXES
    scenarios = grid.combinations()
    assert len(d["rows"]) == len(scenarios)
    assert scenarios[0] == Scenario()  # the first row is the year as it was
    assert np.abs(grid.flat(d["rows"][0][:2])).max() == 0
    # Only Norwegian areas: Swedish prices may not be published
    assert tuple(d["zones"]) == data.NO
    assert set(d) == {
        "period", "axes", "zones", "months", "price", "price_year", "german_year", "net", "rows",
    }  # fmt: skip
    for row in d["rows"]:
        main, low, high = np.array(row[1])
        assert (low <= main).all() and (main <= high).all()
