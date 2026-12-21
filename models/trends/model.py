"""Model v4: weekly structural trend model with event steps (DRAFT, awaiting August's review).

For one target (a zone's price level, or the coupling between two zones), week t:

    y_t = mu_t + beta_t x_t + theta f_t + zeta s_t + psi n_t + gamma' c_t + sum_e delta_e S_et + u_t
    mu_t   = mu_{t-1} + nu_t,                        nu_t  ~ N(0, tau_level^2)   trend
    beta_t = b_t + sum_e kappa_e S_et,  b_t = b_{t-1} + w_t,  w_t ~ N(0, tau_beta^2)
    u_t    = phi u_{t-1} + eps_t,                     eps_t ~ N(0, sigma^2)      short-run

- x_t: continental price (centred asinh, Germany for now); beta_t is how strongly the target
  follows it. Left out for the continent itself and for coupling targets.
- f_t: NO2 filling minus its moving normal, x 10. theta = effect of 10 pp more water.
- s_t: snow, soil and ground water minus normal, in the same energy unit as f_t. Used for the
  Norwegian price levels.
- n_t: net export of the zone in GW, centred. Optional; left out, the model is v4 as before.
- c_t: Fourier terms in the week of the year (k = 1, 2).
- S_et: 0 before event e, 1 after. delta_e is a step in the level at the event, kappa_e a
  step in beta. Both get a heavy-tailed prior centred at 0 (Student-t, 3 df): the data must pull
  an effect away from zero. Events that are close in time cannot be told apart; the joint
  posterior shows that as negative correlation.

The Kalman filter sums out the states (mu, b, u), so NUTS samples only the fixed parameters.
Joint state paths come from forward filtering, backward sampling.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import jax
import jax.numpy as jnp
import numpy as np
import numpyro
import numpyro.distributions as dist

from models.core import kalman
from models.trends.data import WeeklyData


@dataclass(frozen=True)
class Priors:
    """Prior scales. Level targets are in asinh units (~log), coupling targets in logits."""

    level_sd: float  # initial trend: N(mean of first quarter, level_sd^2)
    tau_level: float  # HalfNormal scale, per week
    sigma: float  # HalfNormal scale
    event: float  # scale of the event steps in the level
    tau_beta: float = 0.02
    beta0: tuple[float, float] = (0.5, 0.5)
    event_beta: float = 0.25
    gamma_sd: float = 0.5
    theta_sd: float = 0.5
    psi_sd: float = 0.2  # per GW net export
    zeta_sd: float = 0.5  # same as theta: the same unit, and no reason to expect less


PRIORS = {
    "level": Priors(level_sd=1.0, tau_level=0.03, sigma=0.5, event=0.25, event_beta=0.25),
    "coupling": Priors(level_sd=1.5, tau_level=0.1, sigma=1.0, event=0.75),
}


@dataclass(frozen=True)
class Config:
    priors: Priors
    events: bool = True
    time_varying_beta: bool = True
    robust: bool = True  # Student-t noise as a scale mixture (see README, "Tuning")

    @staticmethod
    def for_target(data: WeeklyData, **kwargs) -> Config:
        return Config(PRIORS[data.target.split()[0]], **kwargs)


@dataclass
class Arrays:
    y: jnp.ndarray
    x: jnp.ndarray  # zeros if unused
    fill: jnp.ndarray  # zeros if unused
    C: jnp.ndarray
    S: jnp.ndarray
    has_x: bool = field(default=False)
    has_fill: bool = field(default=False)
    gas: jnp.ndarray | None = None
    has_gas: bool = field(default=False)
    flow: jnp.ndarray | None = None
    has_flow: bool = field(default=False)
    snow: jnp.ndarray | None = None
    has_snow: bool = field(default=False)

    @staticmethod
    def of(data: WeeklyData, use_events: bool = True) -> Arrays:
        T = len(data.y)
        S = data.steps if use_events else np.zeros((T, 0))
        return Arrays(
            jnp.asarray(data.y),
            jnp.zeros(T) if data.x is None else jnp.asarray(data.x),
            jnp.zeros(T) if data.fill is None else jnp.asarray(data.fill),
            jnp.asarray(data.calendar),
            jnp.asarray(S),
            data.x is not None,
            data.fill is not None,
            None if data.gas is None else jnp.asarray(data.gas),
            data.gas is not None,
            None if data.flow is None else jnp.asarray(data.flow),
            data.flow is not None,
            None if data.snow is None else jnp.asarray(data.snow),
            data.snow is not None,
        )


NU = 4.0  # degrees of freedom of the robust (Student-t) noise
SHRINKAGE = "student_t"  # or "horseshoe": see README, "Tuning"
STUDENT_DF = 3.0


def _shrunk(name: str, n: int, scale: float) -> jnp.ndarray:
    """Event effects with a heavy-tailed prior centred at 0.

    student_t: effect ~ StudentT(3, 0, scale), sampled directly (no funnel).
    horseshoe: effect = scale * lambda * z, lambda ~ HalfCauchy(1), z ~ N(0, 1).
    """
    if n == 0:
        return jnp.zeros(0)
    if SHRINKAGE == "student_t":
        return numpyro.sample(name, dist.StudentT(STUDENT_DF, 0.0, scale).expand([n]).to_event(1))
    lam = numpyro.sample(f"{name}_lambda", dist.HalfCauchy(1.0).expand([n]).to_event(1))
    z = numpyro.sample(f"{name}_z", dist.Normal(0.0, 1.0).expand([n]).to_event(1))
    return numpyro.deterministic(name, scale * lam * z)


def sample_params(arr: Arrays, cfg: Config) -> dict:
    p = cfg.priors
    E = arr.S.shape[1]
    params = {
        "gamma": numpyro.sample(
            "gamma", dist.Normal(0, p.gamma_sd).expand([arr.C.shape[1]]).to_event(1)
        ),
        "phi": numpyro.sample("phi", dist.Uniform(-1.0, 1.0)),
        "sigma": numpyro.sample("sigma", dist.HalfNormal(p.sigma)),
        "tau_level": numpyro.sample("tau_level", dist.HalfNormal(p.tau_level)),
        "theta": numpyro.sample("theta", dist.Normal(0, p.theta_sd)) if arr.has_fill else 0.0,
        "eta": numpyro.sample("eta", dist.Normal(0, 1.0)) if arr.has_gas else 0.0,
        "psi": numpyro.sample("psi", dist.Normal(0, p.psi_sd)) if arr.has_flow else 0.0,
        "zeta": numpyro.sample("zeta", dist.Normal(0, p.zeta_sd)) if arr.has_snow else 0.0,
        "delta": _shrunk("delta", E, p.event),
    }
    if cfg.robust:
        T = arr.y.shape[0]
        params["lam"] = numpyro.sample(
            "lam", dist.InverseGamma(NU / 2, NU / 2).expand([T]).to_event(1)
        )
    if arr.has_x:
        params["tau_beta"] = (
            numpyro.sample("tau_beta", dist.HalfNormal(p.tau_beta))
            if cfg.time_varying_beta
            else 0.0
        )
        params["kappa"] = _shrunk("kappa", E, p.event_beta)
    return params


def system(params: dict, arr: Arrays, cfg: Config):
    """(a, q, m0, P0, H, z) for the Kalman filter. States: (mu, [b,] u)."""
    p = cfg.priors
    phi, sigma = params["phi"], params["sigma"]
    y0 = arr.y[:13].mean()
    u0_var = sigma**2 / jnp.clip(1 - phi**2, 1e-4)
    z = arr.y - arr.C @ params["gamma"] - params["theta"] * arr.fill - arr.S @ params["delta"]
    if arr.has_gas:
        z = z - params["eta"] * arr.gas
    if arr.has_flow:
        z = z - params["psi"] * arr.flow
    if arr.has_snow:
        z = z - params["zeta"] * arr.snow
    T = arr.y.shape[0]
    var_u = sigma**2 * params["lam"] if "lam" in params else jnp.full(T, sigma**2)
    if arr.has_x:
        z = z - (arr.S @ params["kappa"]) * arr.x
        a = jnp.stack([1.0, 1.0, phi])
        q = jnp.stack(
            [
                jnp.full(T, params["tau_level"] ** 2),
                jnp.full(T, jnp.asarray(params["tau_beta"]) ** 2),
                var_u,
            ],
            axis=1,
        )
        m0 = jnp.stack([y0, p.beta0[0], 0.0])
        P0 = jnp.diag(jnp.stack([p.level_sd**2, p.beta0[1] ** 2, u0_var]))
        H = jnp.stack([jnp.ones(T), arr.x, jnp.ones(T)], axis=1)
    else:
        a = jnp.stack([1.0, phi])
        q = jnp.stack([jnp.full(T, params["tau_level"] ** 2), var_u], axis=1)
        m0 = jnp.stack([y0, 0.0])
        P0 = jnp.diag(jnp.stack([jnp.asarray(p.level_sd**2), u0_var]))
        H = jnp.stack([jnp.ones(T), jnp.ones(T)], axis=1)
    return a, q, m0, P0, H, z


def log_density(params: dict, arr: Arrays, cfg: Config) -> jnp.ndarray:
    a, q, m0, P0, H, z = system(params, arr, cfg)
    return kalman.kalman_filter(a, q, m0, P0, H, z)["log_density"]


def standardised_innovations(params: dict, arr: Arrays, cfg: Config) -> jnp.ndarray:
    """(y_t - E[y_t | y_<t]) / sd: iid N(0, 1) if the model is right."""
    a, q, m0, P0, H, z = system(params, arr, cfg)
    f = kalman.kalman_filter(a, q, m0, P0, H, z)
    return f["innovation"] / jnp.sqrt(f["innovation_var"])


def model(arr: Arrays, cfg: Config) -> None:
    params = sample_params(arr, cfg)
    numpyro.factor("log_likelihood", log_density(params, arr, cfg).sum())


# --- Posterior ------------------------------------------------------------------------


PARAMS = (
    "gamma", "phi", "sigma", "tau_level", "theta", "eta", "psi", "zeta", "delta", "tau_beta",
    "kappa", "lam",
)  # fmt: skip


def _params_of(samples: dict, arr: Arrays, cfg: Config) -> dict:
    n = samples["phi"].shape[0]
    out = {k: jnp.asarray(samples[k]) for k in PARAMS if k in samples}
    out.setdefault("theta", jnp.zeros(n))
    out.setdefault("eta", jnp.zeros(n))
    out.setdefault("psi", jnp.zeros(n))
    out.setdefault("zeta", jnp.zeros(n))
    E = arr.S.shape[1]
    out.setdefault("delta", jnp.zeros((n, E)))
    if arr.has_x:
        out.setdefault("tau_beta", jnp.zeros(n))
        out.setdefault("kappa", jnp.zeros((n, E)))
    T = arr.y.shape[0]
    if "lam" in out and out["lam"].shape[1] < T:
        # Weeks after the fitted period: draw their noise scale from the prior.
        extra = dist.InverseGamma(NU / 2, NU / 2).sample(
            jax.random.PRNGKey(1), (n, T - out["lam"].shape[1])
        )
        out["lam"] = jnp.concatenate([out["lam"], extra], axis=1)
    return out


def components(samples: dict, arr: Arrays, cfg: Config, seed: int = 0, max_draws: int = 1000):
    """Joint posterior draws of each component per week, dict of (S, T) arrays.

    trend = mu_t + event steps in the level; continent = beta_t x_t (beta_t incl. its event
    steps); filling = theta f_t; season = gamma' c_t; noise = u_t; beta = beta_t.
    underlying = trend + continent: the target without season, water and short-run noise.
    trend + continent + filling + season + noise = y_t exactly in every draw.
    """
    params = _params_of(samples, arr, cfg)
    n = params["phi"].shape[0]
    idx = np.linspace(0, n - 1, min(n, max_draws)).astype(int)
    params = {k: v[idx] for k, v in params.items()}
    keys = jax.random.split(jax.random.PRNGKey(seed), len(idx))

    def one(p, key):
        a, q, m0, P0, H, z = system(p, arr, cfg)
        path = kalman.backward_sample(a, kalman.kalman_filter(a, q, m0, P0, H, z), key)
        out = {
            "trend": path[:, 0] + arr.S @ p["delta"],
            "filling": p["theta"] * arr.fill,
            "season": arr.C @ p["gamma"],
            "noise": path[:, -1],
        }
        if arr.has_gas:
            out["gas"] = p["eta"] * arr.gas
        if arr.has_flow:
            out["flow"] = p["psi"] * arr.flow
        if arr.has_snow:
            out["snow"] = p["zeta"] * arr.snow
        out["underlying"] = out["trend"] + (out["gas"] if arr.has_gas else 0.0)
        if arr.has_x:
            beta = path[:, 1] + arr.S @ p["kappa"]
            out["beta"] = beta
            out["continent"] = beta * arr.x
            out["underlying"] = out["underlying"] + out["continent"]
        return out

    fn = jax.jit(jax.vmap(one))
    chunks = [
        fn({k: v[s : s + 100] for k, v in params.items()}, keys[s : s + 100])
        for s in range(0, len(idx), 100)
    ]
    return {k: np.concatenate([np.asarray(c[k]) for c in chunks]) for k in chunks[0]}


def one_step_log_density(samples: dict, arr: Arrays, cfg: Config, max_draws: int = 1000):
    """log (1/S) sum_s p(y_t | y_<t, theta_s) per week."""
    params = _params_of(samples, arr, cfg)
    n = params["phi"].shape[0]
    idx = np.linspace(0, n - 1, min(n, max_draws)).astype(int)
    fn = jax.jit(jax.vmap(lambda p: log_density(p, arr, cfg)))
    per_draw = fn({k: v[idx] for k, v in params.items()})
    return np.asarray(jax.scipy.special.logsumexp(per_draw, axis=0) - jnp.log(len(idx)))
