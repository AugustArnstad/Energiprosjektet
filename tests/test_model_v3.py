"""Tests for model v3 (time-varying regression, Kalman filter): algebra against brute force."""

import jax.numpy as jnp
import numpy as np
import pytest
from scipy.stats import multivariate_normal

from models.price_regimes import model_v2, model_v3


def _setup(T: int, seed: int = 0, tau_de: float = 0.05, tau_f: float = 0.03):
    rng = np.random.default_rng(seed)
    Z = rng.normal(size=(T, 2))
    C = rng.normal(size=(T, 3))
    y = 4 + rng.normal(size=T)
    params = {
        "alpha": jnp.asarray(4.1),
        "gamma": jnp.asarray([0.2, -0.1, 0.05]),
        "phi": jnp.asarray(0.8),
        "sigma": jnp.asarray(0.3),
        "tau_de": jnp.asarray(tau_de),
        "tau_f": jnp.asarray(tau_f),
    }
    return params, jnp.asarray(Z), jnp.asarray(C), jnp.asarray(y)


def _joint(params, Z):
    """Mean and covariance of all states (T*3) and of z_t = H_t s_t, built directly."""
    transition, noise, m0, P0 = (np.asarray(a) for a in model_v3.system(params))
    T = Z.shape[0]
    A = np.diag(transition)
    # s_t = A^t s_0 + sum_{r=1..t} A^{t-r} eta_r: covariance blocks from the recursion.
    means = [m0]
    covs = {(0, 0): P0}
    for t in range(1, T):
        means.append(A @ means[-1])
        covs[(t, t)] = A @ covs[(t - 1, t - 1)] @ A.T + noise
    S = np.zeros((3 * T, 3 * T))
    for t in range(T):
        for r in range(t + 1):
            block = np.linalg.matrix_power(A, t - r) @ covs[(r, r)]
            S[3 * t : 3 * t + 3, 3 * r : 3 * r + 3] = block
            S[3 * r : 3 * r + 3, 3 * t : 3 * t + 3] = block.T
    H = np.zeros((T, 3 * T))
    for t in range(T):
        H[t, 3 * t : 3 * t + 3] = [Z[t, 0], Z[t, 1], 1.0]
    return np.concatenate(means), S, H


def test_kalman_likelihood_matches_brute_force():
    params, Z, C, y = _setup(30)
    mean_s, S, H = _joint(params, np.asarray(Z))
    z = np.asarray(y - params["alpha"] - C @ params["gamma"])
    exact = multivariate_normal(H @ mean_s, H @ S @ H.T).logpdf(z)
    assert float(model_v3.log_likelihood(params, Z, C, y)) == pytest.approx(exact, abs=1e-6)


def test_reduces_to_v2_with_one_regime_when_coefficients_are_fixed():
    params, Z, C, y = _setup(40, tau_de=0.0, tau_f=0.0)
    params["beta0_var"] = jnp.zeros(2)  # initial coefficients known: (0.3, -0.3)
    X = jnp.concatenate([Z, C], axis=1)
    beta = jnp.concatenate([jnp.asarray(model_v3.STATE0_MEAN), params["gamma"]])
    v2 = {
        "alpha": params["alpha"][None],
        "beta": beta[None],
        "sigma": params["sigma"][None],
        "phi": params["phi"][None],
        "transition": jnp.ones((1, 1)),
    }
    expected = float(model_v2.one_step_log_density(v2, X, y).sum())
    assert float(model_v3.log_likelihood(params, Z, C, y)) == pytest.approx(expected, abs=1e-6)


def test_smoother_matches_brute_force_conditional():
    params, Z, C, y = _setup(20, seed=1)
    mean_s, S, H = _joint(params, np.asarray(Z))
    z = np.asarray(y - params["alpha"] - C @ params["gamma"])
    gain = S @ H.T @ np.linalg.inv(H @ S @ H.T)
    cond_mean = mean_s + gain @ (z - H @ mean_s)
    cond_cov = S - gain @ H @ S
    m_s, P_s = model_v3.rts_smoother(params, model_v3.kalman_filter(params, Z, C, y))
    np.testing.assert_allclose(np.asarray(m_s).ravel(), cond_mean, atol=1e-6)
    np.testing.assert_allclose(
        np.asarray(P_s)[:, [0, 1], [0, 1]].ravel(),
        np.diag(cond_cov).reshape(-1, 3)[:, :2].ravel(),
        atol=1e-6,
    )


def test_smoother_covers_true_path_with_true_parameters():
    """Synthetic: b_de goes 0.2 -> 0.7 as an S-curve, b_f -0.4 -> -0.2, over 8 years.

    With the true fixed parameters, the 90 % smoothed band should cover the true path on
    most days. (The full recovery test with NUTS runs via fit --model v3 --source synthetic.)
    """
    rng = np.random.default_rng(2)
    T = 8 * 365
    t = np.arange(T)
    b_de = 0.2 + 0.5 / (1 + np.exp(-(t - 5 * 365) / 120))
    b_f = -0.4 + 0.2 * t / T
    Z = np.column_stack([rng.normal(0, 0.6, T), rng.normal(0, 1, T)])
    C = np.zeros((T, 1))
    u = np.zeros(T)
    for i in range(1, T):
        u[i] = 0.9 * u[i - 1] + rng.normal(0, 0.15)
    y = 4 + b_de * Z[:, 0] + b_f * Z[:, 1] + u
    params = {
        "alpha": jnp.asarray(4.0),
        "gamma": jnp.zeros(1),
        "phi": jnp.asarray(0.9),
        "sigma": jnp.asarray(0.15),
        "tau_de": jnp.asarray(0.005),
        "tau_f": jnp.asarray(0.002),
    }
    m_s, P_s = model_v3.rts_smoother(
        params, model_v3.kalman_filter(params, jnp.asarray(Z), jnp.asarray(C), jnp.asarray(y))
    )
    sd = np.sqrt(np.asarray(P_s)[:, [0, 1], [0, 1]])
    for k, truth in enumerate([b_de, b_f]):
        covered = np.abs(np.asarray(m_s)[:, k] - truth) <= 1.645 * sd[:, k]
        assert covered.mean() >= 0.85
