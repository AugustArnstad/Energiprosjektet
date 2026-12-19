"""Model v2: Markov-switching regression with AR(1) errors (DRAFT, awaiting August's review).

v1 assumes independent errors, but on real data its residuals have lag-1 autocorrelation
0.67, so the regimes end up soaking up slow price movements. v2 lets each regime's error
carry over from yesterday:

    s_t | s_{t-1} ~ Categorical(P[s_{t-1}])
    mu_t^k        = alpha[k] + x_t' beta[k]                      (regime k's "level")
    y_t | s_{t-1} = j, s_t = k
                  ~ Normal(mu_t^k + phi[k] (y_{t-1} - mu_{t-1}^j), sigma[k])

so the deviation from the level, u_t = y_t - mu_t^{s_t}, follows u_t = phi u_{t-1} + noise.
beta keeps its meaning as the effect on the level; phi is how persistent deviations are.
Because the density of y_t depends on both s_{t-1} and s_t, the forward recursion sums
over regime pairs (Hamilton 1989). The first day uses the stationary AR(1) distribution.

K = 1 is a plain regression with AR(1) errors (no regimes): the baseline that tells us
how much the regimes add on top of persistence.

Identifiability as in v1: regimes ordered by sigma (regime 0 = calmest).
"""

from __future__ import annotations

import jax
import jax.numpy as jnp
import numpyro
import numpyro.distributions as dist
from jax import Array
from jax.scipy.special import logsumexp
from numpyro.distributions import constraints

from models.price_regimes.model_v1 import (
    ALPHA_PRIOR,
    BETA_PRIOR_SD,
    SIGMA_PRIOR,
    STAY_CONCENTRATION,
    SWITCH_CONCENTRATION,
)

N_REGIMES = 2
# AR(1) coefficient per regime: flat over the stationary range.
PHI_PRIOR = dist.Uniform(-1.0, 1.0)


def emission_log_prob(params: dict[str, Array], X: Array, y: Array) -> tuple[Array, Array]:
    """Log densities of each day's price given the regimes.

    Returns (first, pairs):
    - first[k]         = log p(y_0 | s_0 = k), stationary AR(1). Shape (K,).
    - pairs[t-1, j, k] = log p(y_t | y_{t-1}, s_{t-1} = j, s_t = k). Shape (T-1, K, K).
    """
    alpha, beta, sigma, phi = params["alpha"], params["beta"], params["sigma"], params["phi"]
    mu = alpha + X @ beta.T  # (T, K)
    first = dist.Normal(mu[0], sigma / jnp.sqrt(1 - phi**2)).log_prob(y[0])
    deviation_prev = y[:-1, None] - mu[:-1]  # (T-1, J): yesterday's deviation under regime j
    mean = mu[1:, None, :] + phi * deviation_prev[:, :, None]  # (T-1, J, K)
    pairs = dist.Normal(mean, sigma).log_prob(y[1:, None, None])
    return first, pairs


def forward(log_initial: Array, log_transition: Array, first: Array, pairs: Array) -> Array:
    """log_alpha[t, k] = log p(y_0..y_t, s_t = k). Shape (T, K)."""

    def step(log_alpha_prev: Array, pairs_t: Array) -> tuple[Array, Array]:
        log_alpha_t = logsumexp(log_alpha_prev[:, None] + log_transition + pairs_t, axis=0)
        return log_alpha_t, log_alpha_t

    log_alpha_0 = log_initial + first
    _, log_alpha_rest = jax.lax.scan(step, log_alpha_0, pairs)
    return jnp.concatenate([log_alpha_0[None], log_alpha_rest])


def backward(log_transition: Array, pairs: Array) -> Array:
    """log_beta[t, j] = log p(y_{t+1}..y_T | y_t, s_t = j). Shape (T, K)."""

    def step(log_beta_next: Array, pairs_next: Array) -> tuple[Array, Array]:
        log_beta_t = logsumexp(log_transition + pairs_next + log_beta_next, axis=1)
        return log_beta_t, log_beta_t

    log_beta_last = jnp.zeros(pairs.shape[-1])
    _, log_beta_rest = jax.lax.scan(step, log_beta_last, pairs, reverse=True)
    return jnp.concatenate([log_beta_rest, log_beta_last[None]])


def _transition(K: int) -> Array:
    if K == 1:
        return numpyro.deterministic("transition", jnp.ones((1, 1)))
    concentration = jnp.full((K, K), SWITCH_CONCENTRATION) + jnp.eye(K) * (
        STAY_CONCENTRATION - SWITCH_CONCENTRATION
    )
    return numpyro.sample("transition", dist.Dirichlet(concentration).to_event(1))


def model(X: Array, y: Array, n_regimes: int = N_REGIMES) -> None:
    K, n_features = n_regimes, X.shape[1]
    alpha = numpyro.sample("alpha", ALPHA_PRIOR.expand([K]).to_event(1))
    beta = numpyro.sample(
        "beta", dist.Normal(0.0, BETA_PRIOR_SD).expand([K, n_features]).to_event(2)
    )
    sigma = numpyro.sample(
        "sigma",
        dist.ImproperUniform(constraints.positive_ordered_vector, (), event_shape=(K,)),
    )
    numpyro.factor("sigma_prior", SIGMA_PRIOR.log_prob(sigma).sum())
    phi = numpyro.sample("phi", PHI_PRIOR.expand([K]).to_event(1))
    transition = _transition(K)

    params = {"alpha": alpha, "beta": beta, "sigma": sigma, "phi": phi}
    first, pairs = emission_log_prob(params, X, y)
    log_alpha = forward(jnp.log(jnp.full(K, 1.0 / K)), jnp.log(transition), first, pairs)
    numpyro.factor("log_likelihood", logsumexp(log_alpha[-1]))


def initial_values(y: Array, n_features: int, n_regimes: int = N_REGIMES) -> dict[str, Array]:
    """Starting values (see model_v1.initial_values for why we do not start at random).

    All regimes start at the same level and persistence and differ only in sigma, which
    is the quantity the ordering identifies them by. Innovation sd is scaled from the
    day-to-day changes of y, not from y itself, because the AR term explains most levels.
    """
    K = n_regimes
    innovation_sd = jnp.std(jnp.diff(y))
    values = {
        "alpha": jnp.full(K, jnp.median(y)),
        "sigma": innovation_sd * (jnp.linspace(0.5, 1.5, K) if K > 1 else jnp.ones(1)),
        "beta": jnp.zeros((K, n_features)),
        "phi": jnp.full(K, 0.7),
    }
    if K > 1:
        values["transition"] = jnp.full((K, K), 0.05 / (K - 1)) + jnp.eye(K) * (
            0.95 - 0.05 / (K - 1)
        )
    return values


PARAM_NAMES = ("alpha", "beta", "sigma", "phi", "transition")


def regime_probabilities(params: dict[str, Array], X: Array, y: Array) -> tuple[Array, Array]:
    """(filtered, smoothed) regime probabilities for one draw, each (T, K)."""
    K = params["alpha"].shape[0]
    first, pairs = emission_log_prob(params, X, y)
    log_transition = jnp.log(params["transition"])
    log_alpha = forward(jnp.log(jnp.full(K, 1.0 / K)), log_transition, first, pairs)
    log_beta = backward(log_transition, pairs)
    filtered = jnp.exp(log_alpha - logsumexp(log_alpha, axis=1, keepdims=True))
    log_gamma = log_alpha + log_beta
    smoothed = jnp.exp(log_gamma - logsumexp(log_gamma, axis=1, keepdims=True))
    return filtered, smoothed


def one_step_log_density(params: dict[str, Array], X: Array, y: Array) -> Array:
    """log p(y_t | y_0..y_{t-1}) for every day, for one draw. Shape (T,)."""
    K = params["alpha"].shape[0]
    first, pairs = emission_log_prob(params, X, y)
    log_alpha = forward(jnp.log(jnp.full(K, 1.0 / K)), jnp.log(params["transition"]), first, pairs)
    log_evidence = logsumexp(log_alpha, axis=1)  # log p(y_0..y_t)
    return jnp.concatenate([log_evidence[:1], jnp.diff(log_evidence)])


def _over_draws(fn, samples: dict[str, Array], X: Array, y: Array, chunk_size: int = 250):
    """Apply ``fn`` to every posterior draw in chunks; returns a list of per-chunk outputs."""
    params = {k: samples[k] for k in PARAM_NAMES}
    n_draws = params["alpha"].shape[0]
    per_draw = jax.jit(jax.vmap(fn, in_axes=(0, None, None)))
    return [
        per_draw({k: v[start : start + chunk_size] for k, v in params.items()}, X, y)
        for start in range(0, n_draws, chunk_size)
    ]


def posterior_regime_probabilities(
    samples: dict[str, Array], X: Array, y: Array
) -> tuple[Array, Array]:
    """Regime probabilities averaged over posterior draws. Returns (filtered, smoothed)."""
    chunks = _over_draws(regime_probabilities, samples, X, y)
    n_draws = samples["alpha"].shape[0]
    filtered = sum(f.sum(axis=0) for f, _ in chunks) / n_draws
    smoothed = sum(s.sum(axis=0) for _, s in chunks) / n_draws
    return filtered, smoothed


def posterior_one_step_log_density(samples: dict[str, Array], X: Array, y: Array) -> Array:
    """log of the posterior-averaged one-step-ahead density, per day. Shape (T,).

    log (1/S) sum_s p(y_t | y_{<t}, theta_s): the parameters are held at their posterior
    (fitted on the training period), the regime filter runs over all days.
    """
    per_draw = jnp.concatenate(_over_draws(one_step_log_density, samples, X, y))  # (S, T)
    return logsumexp(per_draw, axis=0) - jnp.log(per_draw.shape[0])
