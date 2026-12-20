"""Kalman filter, RTS smoother and backward sampling for diagonal-transition state spaces.

    s_t = a * s_{t-1} + eta_t,    eta_t ~ N(0, diag(q_t))    (a: length k; q: k or (T, k))
    z_t = h_t' s_t + e_t,         e_t ~ N(0, obs_var)        (obs_var = 0: exact observation)

The first state has mean m0 and covariance P0. In our models all noise goes through the
states (the AR(1) error is one of them), so obs_var is 0 unless a model needs it.
Used by model v3 (models/price_regimes/model_v3.py) and v4 (models/trends).
Covariance updates use the Joseph form; everything runs in float64.
"""

from __future__ import annotations

import jax
import jax.numpy as jnp
from jax import Array

jax.config.update("jax_enable_x64", True)

JITTER = 1e-10


def kalman_filter(
    a: Array, q: Array, m0: Array, P0: Array, H: Array, z: Array, obs_var: float = 0.0
) -> dict:
    """Returns per-step log densities and filtered/predicted moments (predicted[t] = s_t | z_<t)."""
    k = a.shape[0]
    T = H.shape[0]
    q = jnp.broadcast_to(q, (T, k))
    q_next = jnp.concatenate([q[1:], q[-1:]])  # noise entering the prediction of t + 1

    def step(carry, inputs):
        m, P = carry
        h, z_t, q_t = inputs
        v = z_t - h @ m
        F = h @ P @ h + obs_var
        K = P @ h / F
        I_KH = jnp.eye(k) - jnp.outer(K, h)
        m_f = m + K * v
        P_f = I_KH @ P @ I_KH.T + obs_var * jnp.outer(K, K)
        log_density = -0.5 * (jnp.log(2 * jnp.pi * F) + v**2 / F)
        m_next = a * m_f
        P_next = a[:, None] * P_f * a[None, :] + jnp.diag(q_t)
        return (m_next, P_next), (log_density, m_f, P_f, m, P, v, F)

    _, (ld, m_f, P_f, m_p, P_p, v, F) = jax.lax.scan(step, (m0, P0), (H, z, q_next))
    return {
        "log_density": ld,
        "filtered_mean": m_f,
        "filtered_cov": P_f,
        "predicted_mean": m_p,
        "predicted_cov": P_p,
        "innovation": v,
        "innovation_var": F,
    }


def _gain(a: Array, P_f: Array, P_p_next: Array) -> Array:
    """J = P_f A' P_p_next^-1."""
    k = a.shape[0]
    return jnp.linalg.solve(P_p_next + JITTER * jnp.eye(k), (P_f * a[None, :]).T).T


def rts_smoother(a: Array, filtered: dict) -> tuple[Array, Array]:
    """Smoothed (mean, cov) of every state given all observations."""
    m_f, P_f = filtered["filtered_mean"], filtered["filtered_cov"]
    m_p, P_p = filtered["predicted_mean"], filtered["predicted_cov"]

    def step(carry, inputs):
        m_next, P_next = carry
        mf, Pf, mp_next, Pp_next = inputs
        J = _gain(a, Pf, Pp_next)
        m = mf + J @ (m_next - mp_next)
        P = Pf + J @ (P_next - Pp_next) @ J.T
        P = 0.5 * (P + P.T)
        return (m, P), (m, P)

    inputs = (m_f[:-1], P_f[:-1], m_p[1:], P_p[1:])
    _, (m_s, P_s) = jax.lax.scan(step, (m_f[-1], P_f[-1]), inputs, reverse=True)
    return jnp.concatenate([m_s, m_f[-1:]]), jnp.concatenate([P_s, P_f[-1:]])


def _mvn(key: Array, mean: Array, cov: Array) -> Array:
    """Draw from N(mean, cov) for a possibly singular cov (eigen-decomposition)."""
    w, V = jnp.linalg.eigh(0.5 * (cov + cov.T))
    return mean + V @ (jnp.sqrt(jnp.clip(w, 0.0)) * jax.random.normal(key, mean.shape))


def backward_sample(a: Array, filtered: dict, key: Array) -> Array:
    """One joint draw of all states given all observations (forward filter, backward sample)."""
    m_f, P_f = filtered["filtered_mean"], filtered["filtered_cov"]
    m_p, P_p = filtered["predicted_mean"], filtered["predicted_cov"]
    T = m_f.shape[0]
    keys = jax.random.split(key, T)
    last = _mvn(keys[-1], m_f[-1], P_f[-1])

    def step(s_next, inputs):
        mf, Pf, mp_next, Pp_next, k = inputs
        J = _gain(a, Pf, Pp_next)
        mean = mf + J @ (s_next - mp_next)
        cov = Pf - J @ Pp_next @ J.T
        s = _mvn(k, mean, cov)
        return s, s

    inputs = (m_f[:-1], P_f[:-1], m_p[1:], P_p[1:], keys[:-1])
    _, rest = jax.lax.scan(step, last, inputs, reverse=True)
    return jnp.concatenate([rest, last[None]])
