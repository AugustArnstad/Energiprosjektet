"""Tests for the weekly trend model (models/trends): Kalman algebra, sampling, data and recovery."""

import dataclasses
import datetime as dt

import jax
import jax.numpy as jnp
import numpy as np
import polars as pl
import pytest
from scipy.stats import multivariate_normal

from models.core import kalman
from models.trends import data as tdata
from models.trends.model import Arrays, Config, components, log_density

# --- Kalman algebra -----------------------------------------------------------------------


def _system(T: int, seed: int = 0):
    rng = np.random.default_rng(seed)
    a = jnp.asarray([1.0, 1.0, 0.7])
    q = jnp.asarray([0.02, 0.01, 0.09]) ** 1
    m0 = jnp.asarray([4.0, 0.5, 0.0])
    P0 = jnp.diag(jnp.asarray([1.0, 0.25, 0.09 / (1 - 0.49)]))
    H = jnp.asarray(np.column_stack([np.ones(T), rng.normal(size=T), np.ones(T)]))
    z = jnp.asarray(4 + rng.normal(size=T))
    return a, q, m0, P0, H, z


def _joint(a, q, m0, P0, H):
    """Mean and covariance of all states, built from the recursion."""
    a, q, m0, P0, H = (np.asarray(v) for v in (a, q, m0, P0, H))
    T, k = H.shape
    A = np.diag(a)
    covs, means = [P0], [m0]
    for _ in range(1, T):
        covs.append(A @ covs[-1] @ A.T + np.diag(q))
        means.append(A @ means[-1])
    S = np.zeros((k * T, k * T))
    for t in range(T):
        for r in range(t + 1):
            block = np.linalg.matrix_power(A, t - r) @ covs[r]
            S[k * t : k * t + k, k * r : k * r + k] = block
            S[k * r : k * r + k, k * t : k * t + k] = block.T
    Hb = np.zeros((T, k * T))
    for t in range(T):
        Hb[t, k * t : k * t + k] = H[t]
    return np.concatenate(means), S, Hb


def test_kalman_likelihood_matches_brute_force():
    a, q, m0, P0, H, z = _system(30)
    mean, S, Hb = _joint(a, q, m0, P0, H)
    exact = multivariate_normal(Hb @ mean, Hb @ S @ Hb.T).logpdf(np.asarray(z))
    got = kalman.kalman_filter(a, q, m0, P0, H, z)["log_density"].sum()
    assert float(got) == pytest.approx(exact, abs=1e-6)


def test_smoother_and_backward_sampler_match_exact_conditional():
    a, q, m0, P0, H, z = _system(15, seed=1)
    mean, S, Hb = _joint(a, q, m0, P0, H)
    gain = S @ Hb.T @ np.linalg.inv(Hb @ S @ Hb.T)
    cond_mean = mean + gain @ (np.asarray(z) - Hb @ mean)
    cond_var = np.diag(S - gain @ Hb @ S)
    filt = kalman.kalman_filter(a, q, m0, P0, H, z)
    m_s, P_s = kalman.rts_smoother(a, filt)
    np.testing.assert_allclose(np.asarray(m_s).ravel(), cond_mean, atol=1e-6)
    np.testing.assert_allclose(
        np.asarray(jnp.diagonal(P_s, axis1=1, axis2=2)).ravel(), cond_var, atol=1e-6
    )
    keys = jax.random.split(jax.random.PRNGKey(0), 4000)
    draws = jax.vmap(lambda k: kalman.backward_sample(a, filt, k))(keys)
    draws = np.asarray(draws).reshape(4000, -1)
    np.testing.assert_allclose(draws.mean(axis=0), cond_mean, atol=0.05)
    np.testing.assert_allclose(draws.var(axis=0), cond_var, rtol=0.15, atol=1e-3)


# --- Data ---------------------------------------------------------------------------------


def test_event_steps_drop_events_without_enough_data_after():
    weeks = pl.Series(pl.date_range(dt.date(2020, 1, 6), dt.date(2021, 12, 27), "1w", eager=True))
    events = [
        tdata.Event("early", dt.date(2020, 6, 1), "e"),
        tdata.Event("late", dt.date(2021, 11, 1), "l"),
    ]
    steps, kept = tdata.event_steps(weeks, events)
    assert [e.id for e in kept] == ["early"]
    first = int(np.argmax(steps[:, 0]))
    assert weeks[first] == dt.date(2020, 6, 1)  # a Monday: the step starts that week


def test_events_in_the_same_week_are_merged():
    weeks = pl.Series(pl.date_range(dt.date(2020, 1, 6), dt.date(2021, 12, 27), "1w", eager=True))
    events = [
        tdata.Event("a", dt.date(2020, 6, 1), "A"),
        tdata.Event("b", dt.date(2020, 6, 1), "B"),
    ]
    steps, kept = tdata.event_steps(weeks, events)
    assert steps.shape[1] == 1
    assert kept[0].id == "a+b"


def test_empirical_logit_is_finite_and_symmetric():
    out = tdata.empirical_logit(np.array([0.0, 5040.0, 10080.0]), np.full(3, 10080.0))
    assert np.isfinite(out).all()
    assert out[1] == pytest.approx(0.0)
    assert out[0] == pytest.approx(-out[2])


# --- Model --------------------------------------------------------------------------------


def _synthetic(T: int = 520, seed: int = 0, step: float = 0.6):
    """Weekly level with a slow trend, a continental driver and one real step at week 300."""
    rng = np.random.default_rng(seed)
    weeks = np.datetime64("2015-01-05") + np.arange(T) * np.timedelta64(7, "D")
    x = np.zeros(T)
    for t in range(1, T):
        x[t] = 0.97 * x[t - 1] + rng.normal(0, 0.15)
    trend = 3.5 + np.cumsum(rng.normal(0, 0.01, T))
    beta = np.where(np.arange(T) >= 300, 0.8, 0.3)
    u = np.zeros(T)
    for t in range(1, T):
        u[t] = 0.6 * u[t - 1] + rng.normal(0, 0.08)
    steps = np.column_stack([np.arange(T) >= 300, np.arange(T) >= 150]).astype(float)
    y = trend + beta * x + step * steps[:, 0] + u
    events = [tdata.Event("real", None, "r"), tdata.Event("placebo", None, "p")]
    cal = np.zeros((T, 0))
    return tdata.WeeklyData(weeks, y, x - x.mean(), None, cal, steps, events, "level syn"), beta


def test_components_sum_to_target():
    data, _ = _synthetic(T=60)
    arr = Arrays.of(data)
    cfg = Config(Config.for_target(tdata.WeeklyData(**{**data.__dict__, "target": "level"})).priors)
    samples = {
        "gamma": np.zeros((3, 0)),
        "phi": np.full(3, 0.6),
        "sigma": np.full(3, 0.1),
        "tau_level": np.full(3, 0.01),
        "tau_beta": np.full(3, 0.01),
        "delta": np.full((3, 2), 0.2),
        "kappa": np.full((3, 2), 0.1),
    }
    comp = components(samples, arr, cfg)
    total = comp["trend"] + comp["continent"] + comp["filling"] + comp["season"] + comp["noise"]
    np.testing.assert_allclose(total, np.broadcast_to(data.y, total.shape), atol=1e-6)
    params = {k: v[0] for k, v in samples.items()} | {"theta": 0.0}
    assert np.isfinite(np.asarray(log_density(params, arr, cfg))).all()


def _flat_samples(events: int = 2) -> dict:
    return {
        "gamma": np.zeros((3, 0)), "phi": np.full(3, 0.6), "sigma": np.full(3, 0.1),
        "tau_level": np.full(3, 0.01), "tau_beta": np.full(3, 0.01),
        "delta": np.full((3, events), 0.2), "kappa": np.full((3, events), 0.1),
    }  # fmt: skip


def test_flow_and_snow_are_optional_and_add_up():
    """Left out, v4 is unchanged; with coefficient 0 the density is the same; components add up."""
    data, _ = _synthetic(T=60)
    cfg = Config(Config.for_target(tdata.WeeklyData(**{**data.__dict__, "target": "level"})).priors)
    base = {k: v[0] for k, v in _flat_samples().items()} | {"theta": 0.0}
    without = np.asarray(log_density(base, Arrays.of(data), cfg))

    rng = np.random.default_rng(1)
    more = dataclasses.replace(data, flow=rng.normal(size=60), snow=rng.normal(size=60))
    arr = Arrays.of(more)
    zero = np.asarray(log_density(base | {"psi": 0.0, "zeta": 0.0}, arr, cfg))
    np.testing.assert_allclose(zero, without)
    other = np.asarray(log_density(base | {"psi": 0.1, "zeta": -0.1}, arr, cfg))
    assert not np.allclose(other, without)

    samples = _flat_samples() | {"psi": np.full(3, 0.1), "zeta": np.full(3, -0.1)}
    comp = components(samples, arr, cfg)
    np.testing.assert_allclose(comp["snow"], np.broadcast_to(-0.1 * more.snow, (3, 60)))
    names = ("trend", "continent", "filling", "season", "flow", "snow", "noise")
    total = sum(np.asarray(comp[n]) for n in names)
    np.testing.assert_allclose(total, np.broadcast_to(data.y, total.shape), atol=1e-6)


def test_snow_is_on_for_norwegian_price_levels_only():
    from models.trends.fit import TARGETS

    for target, build in TARGETS.items():
        norwegian_level = build["kind"] == "level" and build["zone"] in tdata.NORWAY
        assert build.get("snow", False) == norwegian_level, target


def test_net_export_has_opposite_sign_on_the_two_sides():
    hours = pl.datetime_range(
        dt.datetime(2025, 1, 6), dt.datetime(2025, 1, 12, 22), "1h", time_zone="UTC", eager=True
    )
    flows = pl.concat(
        [
            pl.DataFrame({"time_utc": hours}).with_columns(border=pl.lit("NO1-NO2"), mw=500.0),
            pl.DataFrame({"time_utc": hours}).with_columns(border=pl.lit("NO2-DE"), mw=1000.0),
        ]
    )
    out = tdata.net_export(flows).row(0, named=True)
    assert out["export_NO1"] == pytest.approx(0.5)
    assert out["export_NO2"] == pytest.approx(0.5)  # 1.0 out to Germany, 0.5 in from NO1
    assert "export_DE" not in out


def test_lagged_flow_uses_only_earlier_weeks():
    export = pl.Series([1.0, 2.0, 3.0, 4.0, 5.0, 100.0])
    lagged = tdata._flow(export, "lagged")
    # The last week (100) must not be visible anywhere: only differences matter after centring.
    changed = tdata._flow(pl.Series([1.0, 2.0, 3.0, 4.0, 5.0, -100.0]), "lagged")
    np.testing.assert_allclose(lagged, changed)
    assert lagged[5] - lagged[4] == pytest.approx(np.mean([2, 3, 4, 5]) - np.mean([1, 2, 3, 4]))


def test_placebo_dates_are_far_from_real_events():
    from models.trends.check import PLACEBO_DATES

    real = [e.date for e in tdata.load_events()]
    for d in PLACEBO_DATES:
        assert min(abs((d - e).days) for e in real) >= 140, d


@pytest.mark.slow
def test_nuts_recovers_real_step_and_shrinks_placebo():
    from models.trends.fit import run_nuts

    data, beta = _synthetic()
    arr = Arrays.of(data)
    cfg = Config(Config.for_target(tdata.WeeklyData(**{**data.__dict__, "target": "level"})).priors)
    samples, diag = run_nuts(arr, cfg, warmup=500, samples=500, chains=2)
    assert diag["divergences"] == 0
    real = samples["delta"][:, 0]
    placebo_lo, placebo_hi = np.quantile(samples["delta"][:, 1], [0.05, 0.95])
    assert abs(np.median(real) - 0.6) < 0.25 and np.quantile(real, 0.05) > 0
    assert placebo_lo <= 0 <= placebo_hi


def test_asinh_jacobian_matches_finite_difference():
    from models.core.scoring import asinh_jacobian

    p = np.array([-50.0, -1.0, 0.0, 3.0, 120.0])
    for scale in (1.0, 20.0):
        y = np.arcsinh(p / scale)
        h = 1e-6
        dy_dp = (np.arcsinh((p + h) / scale) - np.arcsinh((p - h) / scale)) / (2 * h)
        np.testing.assert_allclose(asinh_jacobian(y, scale), np.log(dy_dp), atol=1e-8)


def test_random_walk_log_density_uses_training_sd():
    from scipy.stats import norm

    from models.core.scoring import random_walk_log_density

    y = np.array([0.0, 1.0, 3.0, 2.0, 10.0])
    train = np.array([True, True, True, True, False])
    lpd = random_walk_log_density(y, train)
    sd = np.std([1.0, 2.0, -1.0])
    assert np.isnan(lpd[0])
    np.testing.assert_allclose(lpd[1:], norm.logpdf(y[1:], y[:-1], sd))
