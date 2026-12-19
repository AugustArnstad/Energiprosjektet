"""Model v0: Bayesian linear regression baseline (DRAFT, awaiting August's review).

    y_t = alpha + x_t' beta + eps_t,   eps_t ~ Normal(0, sigma)

y_t is the log daily NO2 price, x_t the standardised covariates plus Fourier terms
(see data.prepare). One regime, constant variance: the reference v1 must beat.
"""

from __future__ import annotations

import numpyro
import numpyro.distributions as dist
from jax import Array

# Priors. Intercept is on the log EUR/MWh scale: Normal(4, 1.5) puts 95% of the mass
# between about 3 and 1000 EUR/MWh. Coefficients act on standardised covariates.
ALPHA_PRIOR = dist.Normal(4.0, 1.5)
BETA_PRIOR_SD = 1.0
SIGMA_PRIOR = dist.HalfNormal(1.0)


def model(X: Array, y: Array | None = None) -> None:
    n_features = X.shape[1]
    alpha = numpyro.sample("alpha", ALPHA_PRIOR)
    beta = numpyro.sample("beta", dist.Normal(0.0, BETA_PRIOR_SD).expand([n_features]).to_event(1))
    sigma = numpyro.sample("sigma", SIGMA_PRIOR)

    mu = alpha + X @ beta
    numpyro.sample("y", dist.Normal(mu, sigma), obs=y)
