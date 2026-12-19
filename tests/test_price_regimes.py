"""Tests for the price regime models: data contract, HMM algebra and parameter recovery."""

import itertools

import jax
import jax.numpy as jnp
import numpy as np
import polars as pl
import pytest
from jax.scipy.special import logsumexp

from models.price_regimes import model_v1
from models.price_regimes.data import SCHEMA, prepare, validate
from models.price_regimes.fit import run_nuts
from models.price_regimes.synthetic import simulate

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


def test_validate_rejects_nonpositive_prices():
    df, _ = simulate(n_days=50)
    with pytest.raises(ValueError, match="Non-positive"):
        validate(df.with_columns(price_no2=pl.lit(0.0)))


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


def test_v0_runs():
    data = prepare(simulate(n_days=200)[0])
    mcmc = run_nuts("v0", data, num_warmup=100, num_samples=100, num_chains=1)
    assert jax.tree.all(jax.tree.map(lambda x: bool(jnp.isfinite(x).all()), mcmc.get_samples()))
