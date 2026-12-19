"""Model v1: Markov-switching regression (DRAFT, awaiting August's review).

A hidden regime s_t in {0, ..., K-1} follows a Markov chain, and the regression
coefficients and noise level depend on the regime:

    s_t | s_{t-1} ~ Categorical(P[s_{t-1}])
    y_t | s_t     ~ Normal(alpha[s_t] + x_t' beta[s_t], sigma[s_t])

The discrete s_t are summed out with the forward algorithm, so NUTS only samples the
continuous parameters. Regime probabilities are recovered afterwards per posterior draw
with forward-backward (``regime_probabilities``).

Identifiability: regimes are ordered by sigma (regime 0 = calmest), which removes
label switching. With K = 2 we read regime 0 as "normal" and regime 1 as "stressed".
"""

from __future__ import annotations

import jax
import jax.numpy as jnp
import numpyro
import numpyro.distributions as dist
from jax import Array
from jax.scipy.special import logsumexp
from numpyro.distributions import constraints

N_REGIMES = 2

# Priors (see model_v0 for the scale of alpha and beta).
ALPHA_PRIOR = dist.Normal(4.0, 1.5)
BETA_PRIOR_SD = 1.0
SIGMA_PRIOR = dist.HalfNormal(1.0)
# "Sticky" transitions: Dirichlet(20 on the diagonal, 1 elsewhere) for each row, i.e. a
# prior mean of staying ~95% per day (K = 2), so regimes last weeks rather than days.
STAY_CONCENTRATION = 20.0
SWITCH_CONCENTRATION = 1.0


def emission_log_prob(params: dict[str, Array], X: Array, y: Array) -> Array:
    """log p(y_t | s_t = k) for every day t and regime k. Shape (T, K)."""
    mu = params["alpha"] + X @ params["beta"].T  # (T, K)
    return dist.Normal(mu, params["sigma"]).log_prob(y[:, None])


def forward(log_initial: Array, log_transition: Array, log_emission: Array) -> Array:
    """Forward algorithm in log space.

    Returns log_alpha with log_alpha[t, k] = log p(y_1..y_t, s_t = k). Shape (T, K).
    """

    def step(log_alpha_prev: Array, log_emission_t: Array) -> tuple[Array, Array]:
        # Sum over the previous regime j: alpha_t(k) = sum_j alpha_{t-1}(j) P[j, k] * p(y_t | k)
        log_alpha_t = logsumexp(log_alpha_prev[:, None] + log_transition, axis=0)
        log_alpha_t = log_alpha_t + log_emission_t
        return log_alpha_t, log_alpha_t

    log_alpha_0 = log_initial + log_emission[0]
    _, log_alpha_rest = jax.lax.scan(step, log_alpha_0, log_emission[1:])
    return jnp.concatenate([log_alpha_0[None], log_alpha_rest])


def backward(log_transition: Array, log_emission: Array) -> Array:
    """Backward algorithm in log space.

    Returns log_beta with log_beta[t, k] = log p(y_{t+1}..y_T | s_t = k). Shape (T, K).
    """

    def step(log_beta_next: Array, log_emission_next: Array) -> tuple[Array, Array]:
        # beta_t(j) = sum_k P[j, k] * p(y_{t+1} | k) * beta_{t+1}(k)
        log_beta_t = logsumexp(log_transition + log_emission_next + log_beta_next, axis=1)
        return log_beta_t, log_beta_t

    n_regimes = log_emission.shape[1]
    log_beta_last = jnp.zeros(n_regimes)
    _, log_beta_rest = jax.lax.scan(step, log_beta_last, log_emission[1:], reverse=True)
    return jnp.concatenate([log_beta_rest, log_beta_last[None]])


def model(X: Array, y: Array, n_regimes: int = N_REGIMES) -> None:
    """Markov-switching regression. ``y`` is required: the likelihood uses the forward pass."""
    K, n_features = n_regimes, X.shape[1]

    alpha = numpyro.sample("alpha", ALPHA_PRIOR.expand([K]).to_event(1))
    beta = numpyro.sample(
        "beta", dist.Normal(0.0, BETA_PRIOR_SD).expand([K, n_features]).to_event(2)
    )
    # Ordered sigma: sample on the ordered positive vectors, then add the HalfNormal prior
    # for each element. This is HalfNormal restricted to sigma_0 < sigma_1 < ...
    sigma = numpyro.sample(
        "sigma",
        dist.ImproperUniform(constraints.positive_ordered_vector, (), event_shape=(K,)),
    )
    numpyro.factor("sigma_prior", SIGMA_PRIOR.log_prob(sigma).sum())

    concentration = jnp.full((K, K), SWITCH_CONCENTRATION) + jnp.eye(K) * (
        STAY_CONCENTRATION - SWITCH_CONCENTRATION
    )
    transition = numpyro.sample("transition", dist.Dirichlet(concentration).to_event(1))

    params = {"alpha": alpha, "beta": beta, "sigma": sigma}
    log_emission = emission_log_prob(params, X, y)
    log_initial = jnp.log(jnp.full(K, 1.0 / K))  # uniform over the first day's regime
    log_alpha = forward(log_initial, jnp.log(transition), log_emission)

    # Marginal likelihood p(y_1..y_T) = sum_k alpha_T(k).
    numpyro.factor("log_likelihood", logsumexp(log_alpha[-1]))


def initial_values(y: Array, n_features: int, n_regimes: int = N_REGIMES) -> dict[str, Array]:
    """Data-driven starting values for every parameter.

    Why: ordering sigma prevents label switching, but it also stops a chain from swapping
    labels on its way to the right answer. A chain that starts with the calm regime in the
    high-sigma slot gets stuck in a poor local mode where both sigmas squeeze together
    (seen on synthetic data: log density ~35 lower). Starting with low price / low sigma
    first and high price / high sigma last puts the chain in the right basin. Random
    starting values for beta and the transitions could still push it out, so those start
    at "no effect" and "regimes are persistent".
    """
    K = n_regimes
    return {
        "alpha": jnp.quantile(y, jnp.linspace(0.25, 0.75, K)),
        "sigma": jnp.std(y) * jnp.linspace(0.5, 1.5, K),
        "beta": jnp.zeros((K, n_features)),
        "transition": jnp.full((K, K), 0.05 / (K - 1)) + jnp.eye(K) * (0.95 - 0.05 / (K - 1)),
    }


def regime_probabilities(params: dict[str, Array], X: Array, y: Array) -> tuple[Array, Array]:
    """Regime probabilities for one parameter draw.

    Returns (filtered, smoothed), each of shape (T, K):
    - filtered[t, k] = p(s_t = k | y_1..y_t): what we would have said on day t
    - smoothed[t, k] = p(s_t = k | y_1..y_T): using all data, past and future
    """
    K = params["alpha"].shape[0]
    log_emission = emission_log_prob(params, X, y)
    log_transition = jnp.log(params["transition"])
    log_alpha = forward(jnp.log(jnp.full(K, 1.0 / K)), log_transition, log_emission)
    log_beta = backward(log_transition, log_emission)

    filtered = jnp.exp(log_alpha - logsumexp(log_alpha, axis=1, keepdims=True))
    log_gamma = log_alpha + log_beta
    smoothed = jnp.exp(log_gamma - logsumexp(log_gamma, axis=1, keepdims=True))
    return filtered, smoothed


def posterior_regime_probabilities(
    samples: dict[str, Array], X: Array, y: Array, chunk_size: int = 250
) -> tuple[Array, Array]:
    """Average ``regime_probabilities`` over posterior draws. Returns (filtered, smoothed).

    Draws are processed in chunks so memory stays small (all draws at once is ~1 GB).
    """
    params = {k: samples[k] for k in ("alpha", "beta", "sigma", "transition")}
    n_draws = params["alpha"].shape[0]
    per_draw = jax.jit(jax.vmap(regime_probabilities, in_axes=(0, None, None)))

    filtered_sum, smoothed_sum = 0.0, 0.0
    for start in range(0, n_draws, chunk_size):
        chunk = {k: v[start : start + chunk_size] for k, v in params.items()}
        filtered, smoothed = per_draw(chunk, X, y)
        filtered_sum = filtered_sum + filtered.sum(axis=0)
        smoothed_sum = smoothed_sum + smoothed.sum(axis=0)
    return filtered_sum / n_draws, smoothed_sum / n_draws
