"""Model v3: time-varying regression with AR(1) errors, as a state-space model (DRAFT).

Specification: modell-v3-tidsvarierende.md (August). Awaiting his review.

    y_t       = alpha + b_de_t d_t + b_f_t f_t + gamma' c_t + u_t
    u_t       = phi u_{t-1} + eps_t,          eps_t ~ N(0, sigma^2)
    b_de_t    = b_de_{t-1} + eta_de_t,        eta_de_t ~ N(0, tau_de^2)
    b_f_t     = b_f_{t-1} + eta_f_t,          eta_f_t ~ N(0, tau_f^2)

y_t = asinh(NO2 price), d_t = asinh(DE price) centred (b_de reads as an elasticity),
f_t = filling deviation x 10 (one unit = 10 percentage points above normal), c_t = off-day
dummy and Fourier terms. The state s_t = (b_de_t, b_f_t, u_t) has transition diag(1, 1, phi)
and noise covariance diag(tau_de^2, tau_f^2, sigma^2). The observation
y_t - alpha - gamma' c_t = (d_t, f_t, 1) s_t has no noise of its own.

The Kalman filter gives the exact marginal likelihood p(y | alpha, gamma, phi, sigma, tau)
with the states summed out, so NUTS only runs over the ~10 fixed parameters. The states are
recovered per posterior draw with the Rauch-Tung-Striebel smoother.

tau = 0 and a fixed initial state give a plain regression with AR(1) errors: v2 with K = 1.
"""

from __future__ import annotations

import jax
import jax.numpy as jnp
import numpy as np
import numpyro
import numpyro.distributions as dist
from jax import Array

jax.config.update("jax_enable_x64", True)

ALPHA_PRIOR = dist.Normal(4.0, 1.5)
GAMMA_PRIOR_SD = 1.0
PHI_PRIOR = dist.Uniform(-1.0, 1.0)
SIGMA_PRIOR = dist.HalfNormal(1.0)
TAU_DE_SCALE = 0.01  # per day; 0.01 gives sd ~0.19 in b_de over a year
TAU_F_SCALE = 0.005
STATE0_MEAN = (0.3, -0.3)  # (b_de, b_f) in 2015, diffuse
STATE0_SD = (0.3, 0.3)
HALF_NORMAL_MEDIAN = 0.6745  # median of HalfNormal(1)

PARAM_NAMES = ("alpha", "gamma", "phi", "sigma", "tau_de", "tau_f")
STATE_NAMES = ("beta_de", "beta_fill")


# --- Covariates -------------------------------------------------------------------------


def covariates(data) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """(Z, C, calendar names) from a ModelData: Z = (d_t, f_t) unstandardised, C = calendar.

    ModelData standardises the covariates; v3 wants them on their natural scale so the
    coefficients read directly. d_t is centred on the mean of the full table.
    """
    names = list(data.feature_names)
    col = {n: data.X[:, i] for i, n in enumerate(names)}
    d = col["asinh_price_de"] * data.covariate_std["asinh_price_de"]
    f = (
        col["filling_deviation"] * data.covariate_std["filling_deviation"]
        + data.covariate_mean["filling_deviation"]
    ) * 10
    calendar = [n for n in names if n == "off_day" or n.startswith(("sin_", "cos_"))]
    C = np.column_stack([col[n] for n in calendar])
    return np.column_stack([d, f]), C, calendar


# --- Kalman filter and smoother -----------------------------------------------------------


def system(params: dict[str, Array]) -> tuple[Array, Array, Array, Array]:
    """(transition diagonal, noise covariance, initial mean, initial covariance)."""
    phi, sigma = params["phi"], params["sigma"]
    transition = jnp.stack([1.0, 1.0, phi])
    noise = jnp.diag(jnp.stack([params["tau_de"] ** 2, params["tau_f"] ** 2, sigma**2]))
    m0 = jnp.array([*STATE0_MEAN, 0.0])
    beta0_var = params.get("beta0_var", jnp.square(jnp.array(STATE0_SD)))
    P0 = jnp.diag(jnp.concatenate([beta0_var, (sigma**2 / (1 - phi**2))[None]]))
    return transition, noise, m0, P0


def kalman_filter(params: dict[str, Array], Z: Array, C: Array, y: Array, obs_var: float = 0.0):
    """Kalman filter. Returns dict with per-day log density and filtered/predicted moments.

    log_density[t] = log p(y_t | y_{<t}); filtered_mean[t] = E[s_t | y_{<=t}];
    predicted_mean[t] = E[s_t | y_{<t}]. Covariance update in Joseph form.
    """
    transition, noise, m0, P0 = system(params)
    z = y - params["alpha"] - C @ params["gamma"]
    H = jnp.concatenate([Z, jnp.ones((Z.shape[0], 1))], axis=1)  # (T, 3)

    def step(carry, inputs):
        m, P = carry  # predicted for day t
        h, z_t = inputs
        v = z_t - h @ m
        F = h @ P @ h + obs_var
        K = P @ h / F
        I_KH = jnp.eye(3) - jnp.outer(K, h)
        m_f = m + K * v
        P_f = I_KH @ P @ I_KH.T + obs_var * jnp.outer(K, K)
        log_density = -0.5 * (jnp.log(2 * jnp.pi * F) + v**2 / F)
        m_next = transition * m_f
        P_next = transition[:, None] * P_f * transition[None, :] + noise
        return (m_next, P_next), (log_density, m_f, P_f, m, P)

    _, (log_density, m_f, P_f, m_p, P_p) = jax.lax.scan(step, (m0, P0), (H, z))
    return {
        "log_density": log_density,
        "filtered_mean": m_f,
        "filtered_cov": P_f,
        "predicted_mean": m_p,
        "predicted_cov": P_p,
    }


def log_likelihood(params, Z, C, y, obs_var: float = 0.0) -> Array:
    return kalman_filter(params, Z, C, y, obs_var)["log_density"].sum()


def rts_smoother(params: dict[str, Array], filtered: dict[str, Array]) -> tuple[Array, Array]:
    """Rauch-Tung-Striebel smoother: (mean, cov) of s_t given all days."""
    transition = system(params)[0]
    m_f, P_f = filtered["filtered_mean"], filtered["filtered_cov"]
    m_p, P_p = filtered["predicted_mean"], filtered["predicted_cov"]

    def step(carry, inputs):
        m_next, P_next = carry  # smoothed at t+1
        mf, Pf, mp_next, Pp_next = inputs
        J = jnp.linalg.solve(Pp_next.T, (Pf * transition[None, :]).T).T  # Pf T' Pp^-1
        m = mf + J @ (m_next - mp_next)
        P = Pf + J @ (P_next - Pp_next) @ J.T
        P = 0.5 * (P + P.T)
        return (m, P), (m, P)

    inputs = (m_f[:-1], P_f[:-1], m_p[1:], P_p[1:])
    _, (m_s, P_s) = jax.lax.scan(step, (m_f[-1], P_f[-1]), inputs, reverse=True)
    return jnp.concatenate([m_s, m_f[-1:]]), jnp.concatenate([P_s, P_f[-1:]])


# --- NumPyro model ------------------------------------------------------------------------


def model(Z: Array, C: Array, y: Array, obs_var: float = 0.0) -> None:
    params = {
        "alpha": numpyro.sample("alpha", ALPHA_PRIOR),
        "gamma": numpyro.sample(
            "gamma", dist.Normal(0.0, GAMMA_PRIOR_SD).expand([C.shape[1]]).to_event(1)
        ),
        "phi": numpyro.sample("phi", PHI_PRIOR),
        "sigma": numpyro.sample("sigma", SIGMA_PRIOR),
        "tau_de": numpyro.sample("tau_de", dist.HalfNormal(TAU_DE_SCALE)),
        "tau_f": numpyro.sample("tau_f", dist.HalfNormal(TAU_F_SCALE)),
    }
    numpyro.factor("log_likelihood", log_likelihood(params, Z, C, y, obs_var))


def initial_values(y: np.ndarray, n_calendar: int) -> dict[str, Array]:
    return {
        "alpha": jnp.median(y),
        "gamma": jnp.zeros(n_calendar),
        "phi": jnp.asarray(0.95),
        "sigma": jnp.std(jnp.diff(y)),
        "tau_de": jnp.asarray(HALF_NORMAL_MEDIAN * TAU_DE_SCALE),
        "tau_f": jnp.asarray(HALF_NORMAL_MEDIAN * TAU_F_SCALE),
    }


# --- Posterior summaries ------------------------------------------------------------------


def _draw_states(params, Z, C, y, key):
    """One draw from the filtered and the smoothed marginal of (b_de_t, b_f_t), each (T, 2)."""
    filt = kalman_filter(params, Z, C, y)
    m_s, P_s = rts_smoother(params, filt)
    k1, k2 = jax.random.split(key)
    shape = (y.shape[0], 2)

    def draw(mean, cov, k):
        sd = jnp.sqrt(jnp.clip(jnp.diagonal(cov, axis1=1, axis2=2)[:, :2], 0.0))
        return mean[:, :2] + sd * jax.random.normal(k, shape)

    return draw(filt["filtered_mean"], filt["filtered_cov"], k1), draw(m_s, P_s, k2)


def posterior_states(samples: dict, Z, C, y, max_draws: int = 1000, seed: int = 0):
    """Draws of (b_de, b_f) per day: (filtered, smoothed), each (S, T, 2).

    Each posterior draw of the fixed parameters gives one draw from the Gaussian state
    marginal, so the quantiles over draws are posterior quantiles that include the
    uncertainty in tau, phi and the rest.
    """
    n = samples["alpha"].shape[0]
    idx = np.linspace(0, n - 1, min(n, max_draws)).astype(int)
    params = {k: jnp.asarray(samples[k])[idx] for k in PARAM_NAMES}
    keys = jax.random.split(jax.random.PRNGKey(seed), len(idx))
    fn = jax.jit(jax.vmap(_draw_states, in_axes=(0, None, None, None, 0)))
    out = [
        fn({k: v[s : s + 100] for k, v in params.items()}, Z, C, y, keys[s : s + 100])
        for s in range(0, len(idx), 100)
    ]
    return (
        np.concatenate([np.asarray(f) for f, _ in out]),
        np.concatenate([np.asarray(s) for _, s in out]),
    )


def posterior_one_step_log_density(samples: dict, Z, C, y, max_draws: int = 1000) -> np.ndarray:
    """log (1/S) sum_s p(y_t | y_{<t}, theta_s) per day. Shape (T,)."""
    n = samples["alpha"].shape[0]
    idx = np.linspace(0, n - 1, min(n, max_draws)).astype(int)
    params = {k: jnp.asarray(samples[k])[idx] for k in PARAM_NAMES}
    fn = jax.jit(jax.vmap(lambda p: kalman_filter(p, Z, C, y)["log_density"], in_axes=(0,)))
    per_draw = jnp.concatenate(
        [fn({k: v[s : s + 100] for k, v in params.items()}) for s in range(0, len(idx), 100)]
    )
    return np.asarray(jax.scipy.special.logsumexp(per_draw, axis=0) - jnp.log(len(idx)))
