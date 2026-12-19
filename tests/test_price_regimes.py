"""Tests for the price regime models: data contract, HMM algebra and parameter recovery."""

import datetime as dt
import itertools

import jax
import jax.numpy as jnp
import numpy as np
import polars as pl
import pytest
from jax.scipy.special import logsumexp

from models.price_regimes import model_v1, model_v2
from models.price_regimes.data import (
    REPO,
    SCHEMA,
    calendar_terms,
    easter_sunday,
    load_real,
    norwegian_holidays,
    prepare,
    validate,
)
from models.price_regimes.fit import kept_chains, run_nuts, summarise
from models.price_regimes.synthetic import default_truth, simulate

# --- Data contract -------------------------------------------------------------------


def test_synthetic_data_follows_contract():
    df, truth = simulate(n_days=400)
    validate(df)
    assert dict(df.schema) == SCHEMA
    assert truth.regimes.shape == (400,)


def test_synthetic_data_is_reproducible():
    a, _ = simulate(n_days=100, seed=1)
    b, _ = simulate(n_days=100, seed=1)
    assert a.equals(b)


def test_prepare_handles_nonpositive_prices():
    df, _ = simulate(n_days=50)
    data = prepare(df.with_columns(price_no2=pl.lit(-5.0), price_de=pl.col("price_de") - 100))
    assert np.isfinite(data.y).all() and np.isfinite(data.X).all()


def test_validate_rejects_missing_values():
    df, _ = simulate(n_days=50)
    with pytest.raises(ValueError, match="Missing"):
        validate(
            df.with_columns(
                price_de=pl.when(pl.int_range(pl.len()) == 3)
                .then(None)
                .otherwise(pl.col("price_de"))
            )
        )


def test_net_export_is_optional():
    df, _ = simulate(n_days=50)
    without = df.drop("net_export_gwh")
    validate(without)
    assert "net_export_gwh" not in prepare(without).feature_names


@pytest.mark.skipif(
    not (REPO / "data/processed/nve_reservoir.parquet").exists(), reason="no processed data"
)
def test_real_data_follows_contract():
    df = load_real()
    validate(df)
    assert df["date"].min() <= dt.date(2015, 1, 31)
    assert df.height > 4000


def test_validate_rejects_missing_day():
    df, _ = simulate(n_days=50)
    with pytest.raises(ValueError, match="consecutive"):
        validate(df.filter(pl.int_range(pl.len()) != 10))


def test_prepare_standardises_covariates():
    data = prepare(simulate(n_days=400)[0])
    assert data.X.shape == (400, len(data.feature_names))
    standardised = data.X[:, :3]
    np.testing.assert_allclose(standardised.mean(axis=0), 0, atol=1e-9)
    np.testing.assert_allclose(standardised.std(axis=0, ddof=1), 1, atol=1e-9)


# --- Calendar ---------------------------------------------------------------------------


def test_easter_dates():
    assert easter_sunday(2024) == dt.date(2024, 3, 31)
    assert easter_sunday(2025) == dt.date(2025, 4, 20)
    assert easter_sunday(2026) == dt.date(2026, 4, 5)


def test_norwegian_holidays_2025():
    holidays = norwegian_holidays(2025)
    assert len(holidays) == 12
    for day in [(4, 17), (4, 18), (4, 21), (5, 17), (5, 29), (6, 9), (12, 26)]:
        assert dt.date(2025, *day) in holidays


def test_off_day_marks_weekends_and_holidays():
    dates = pl.Series(
        [
            dt.date(2025, 5, 16),
            dt.date(2025, 5, 17),
            dt.date(2025, 5, 18),
            dt.date(2025, 5, 19),
            dt.date(2025, 5, 29),
        ]
    )  # Fri Sat Sun Mon Ascension
    assert calendar_terms(dates)["off_day"].to_list() == [0.0, 1.0, 1.0, 0.0, 1.0]


# --- HMM algebra: forward-backward against brute-force enumeration --------------------


@pytest.fixture
def tiny_hmm():
    """Random 3-regime HMM over 5 days: small enough to enumerate all 3^5 regime paths."""
    rng = np.random.default_rng(0)
    T, K = 5, 3
    log_initial = jnp.log(jnp.array(rng.dirichlet(np.ones(K))))
    log_transition = jnp.log(jnp.array(rng.dirichlet(np.ones(K), size=K)))
    log_emission = jnp.array(rng.normal(size=(T, K)))
    return log_initial, log_transition, log_emission


def _path_log_probs(log_initial, log_transition, log_emission):
    """log p(y, s) for every regime path s, by direct summation."""
    T, K = log_emission.shape
    paths = list(itertools.product(range(K), repeat=T))
    log_probs = []
    for s in paths:
        lp = log_initial[s[0]] + log_emission[0, s[0]]
        for t in range(1, T):
            lp += log_transition[s[t - 1], s[t]] + log_emission[t, s[t]]
        log_probs.append(lp)
    return np.array(paths), jnp.array(log_probs)


def test_forward_gives_marginal_likelihood(tiny_hmm):
    _, path_log_probs = _path_log_probs(*tiny_hmm)
    log_alpha = model_v1.forward(*tiny_hmm)
    np.testing.assert_allclose(logsumexp(log_alpha[-1]), logsumexp(path_log_probs), rtol=1e-5)


def test_forward_backward_gives_smoothed_marginals(tiny_hmm):
    log_initial, log_transition, log_emission = tiny_hmm
    paths, path_log_probs = _path_log_probs(*tiny_hmm)
    path_probs = np.exp(path_log_probs - logsumexp(path_log_probs))

    log_alpha = model_v1.forward(log_initial, log_transition, log_emission)
    log_beta = model_v1.backward(log_transition, log_emission)
    log_gamma = log_alpha + log_beta
    smoothed = np.exp(log_gamma - logsumexp(log_gamma, axis=1, keepdims=True))

    T, K = log_emission.shape
    for t in range(T):
        for k in range(K):
            assert smoothed[t, k] == pytest.approx(path_probs[paths[:, t] == k].sum(), abs=1e-5)


@pytest.fixture
def tiny_ms_ar():
    """Random 3-regime switching AR(1) over 5 days, for brute-force checks of v2."""
    rng = np.random.default_rng(1)
    T, K, P = 5, 3, 2
    params = {
        "alpha": jnp.array(rng.normal(4, 0.5, K)),
        "beta": jnp.array(rng.normal(0, 0.5, (K, P))),
        "sigma": jnp.array(np.sort(rng.uniform(0.1, 0.6, K))),
        "phi": jnp.array(rng.uniform(-0.9, 0.9, K)),
        "transition": jnp.array(rng.dirichlet(np.ones(K), size=K)),
    }
    return params, jnp.array(rng.normal(size=(T, P))), jnp.array(rng.normal(4, 0.5, T))


def _ms_ar_path_log_probs(params, X, y):
    first, pairs = model_v2.emission_log_prob(params, X, y)
    K, T = params["alpha"].shape[0], y.shape[0]
    log_transition = jnp.log(params["transition"])
    paths = list(itertools.product(range(K), repeat=T))
    log_probs = []
    for s in paths:
        lp = jnp.log(1.0 / K) + first[s[0]]
        for t in range(1, T):
            lp += log_transition[s[t - 1], s[t]] + pairs[t - 1, s[t - 1], s[t]]
        log_probs.append(lp)
    return np.array(paths), jnp.array(log_probs)


def test_v2_emission_matches_ar_definition(tiny_ms_ar):
    params, X, y = tiny_ms_ar
    _, pairs = model_v2.emission_log_prob(params, X, y)
    mu = params["alpha"] + X @ params["beta"].T
    t, j, k = 3, 2, 0
    mean = mu[t, k] + params["phi"][k] * (y[t - 1] - mu[t - 1, j])
    expected = jax.scipy.stats.norm.logpdf(y[t], mean, params["sigma"][k])
    assert float(pairs[t - 1, j, k]) == pytest.approx(float(expected), rel=1e-5)


def test_v2_forward_backward_against_enumeration(tiny_ms_ar):
    params, X, y = tiny_ms_ar
    paths, path_log_probs = _ms_ar_path_log_probs(params, X, y)
    path_probs = np.exp(path_log_probs - logsumexp(path_log_probs))
    filtered, smoothed = model_v2.regime_probabilities(params, X, y)
    T, K = smoothed.shape
    for t in range(T):
        for k in range(K):
            assert float(smoothed[t, k]) == pytest.approx(
                float(path_probs[paths[:, t] == k].sum()), abs=1e-5
            )
    # One-step densities add up to the marginal likelihood.
    one_step = model_v2.one_step_log_density(params, X, y)
    assert float(one_step.sum()) == pytest.approx(float(logsumexp(path_log_probs)), rel=1e-5)


def test_v2_with_zero_phi_equals_v1(tiny_ms_ar):
    params, X, y = tiny_ms_ar
    params = params | {"phi": jnp.zeros(3)}
    K = 3
    log_initial = jnp.log(jnp.full(K, 1.0 / K))
    v1 = model_v1.forward(
        log_initial,
        jnp.log(params["transition"]),
        model_v1.emission_log_prob(params, X, y),
    )
    first, pairs = model_v2.emission_log_prob(params, X, y)
    v2 = model_v2.forward(log_initial, jnp.log(params["transition"]), first, pairs)
    np.testing.assert_allclose(v1, v2, rtol=1e-5)


# --- Inference: does the model recover what we simulated? -----------------------------


@pytest.fixture(scope="module")
def v1_fit():
    df, truth = simulate(n_days=730, seed=3)
    data = prepare(df)
    mcmc = run_nuts("v1", data, num_warmup=300, num_samples=300, num_chains=1, seed=0)
    return data, truth, {k: np.asarray(v) for k, v in mcmc.get_samples().items()}


def test_v1_recovers_regime_parameters(v1_fit):
    _, truth, samples = v1_fit
    for name in ("alpha", "sigma"):
        lo, hi = np.quantile(samples[name], [0.01, 0.99], axis=0)
        assert np.all((lo <= getattr(truth, name)) & (getattr(truth, name) <= hi)), name


def test_v1_recovers_regime_path(v1_fit):
    data, truth, samples = v1_fit
    _, smoothed = model_v1.posterior_regime_probabilities(samples, data.X, data.y)
    accuracy = np.mean((np.asarray(smoothed[:, 1]) > 0.5) == (truth.regimes == 1))
    assert accuracy > 0.9


def test_v0_runs_and_summarises():
    data = prepare(simulate(n_days=200)[0])
    mcmc = run_nuts("v0", data, num_warmup=100, num_samples=100, num_chains=2)
    assert jax.tree.all(jax.tree.map(lambda x: bool(jnp.isfinite(x).all()), mcmc.get_samples()))
    keep = kept_chains(mcmc)
    assert keep == [0, 1]  # a convex problem: no chain should be stuck
    summary, diagnostics = summarise(mcmc, data.feature_names, keep)
    assert summary.height == 2 + len(data.feature_names)  # alpha, sigma, beta[...]
    assert diagnostics["kept_chains"] == keep


def test_v2_recovers_ar_coefficients():
    truth = default_truth()
    truth.phi = np.array([0.7, 0.3])
    df, truth = simulate(n_days=730, seed=4, truth=truth)
    data = prepare(df)
    mcmc = run_nuts("v2", data, num_warmup=300, num_samples=300, num_chains=1, seed=0)
    samples = {k: np.asarray(v) for k, v in mcmc.get_samples().items()}
    for name in ("phi", "sigma"):
        lo, hi = np.quantile(samples[name], [0.01, 0.99], axis=0)
        assert np.all((lo <= getattr(truth, name)) & (getattr(truth, name) <= hi)), name


def test_v2_without_regimes_runs():
    data = prepare(simulate(n_days=200)[0])
    mcmc = run_nuts("v2", data, num_warmup=100, num_samples=100, num_chains=1, n_regimes=1)
    assert np.isfinite(np.asarray(mcmc.get_samples()["phi"])).all()
