"""Synthetic daily data with known parameters, for testing the models before real data exists.

Covariates are simulated as seasonal patterns plus AR(1) noise, loosely mimicking NO2.
The NO2 price is then simulated from the Markov-switching regression in ``model_v1``
with the parameters in ``default_truth()``, so a correct inference should recover them.

None of the numbers here are estimates of the real market; they are only meant to be
in a plausible range.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, replace

import numpy as np
import polars as pl

from models.price_regimes.data import design_matrix


@dataclass
class Truth:
    """Parameters used to simulate the price, on the same scale as the model."""

    alpha: np.ndarray  # (K,) intercept per regime, log EUR/MWh
    beta: np.ndarray  # (K, P) coefficients per regime, on standardised covariates
    sigma: np.ndarray  # (K,) noise sd per regime, ascending (regime 0 = calm)
    transition: np.ndarray  # (K, K) row i = P(next regime | current regime i)
    regimes: np.ndarray | None = None  # (T,) simulated regime path, filled in by simulate()


def default_truth() -> Truth:
    # Feature order: filling_deviation, log_price_de, net_export_gwh, sin_1, cos_1, sin_2, cos_2
    return Truth(
        alpha=np.array([3.6, 4.4]),  # about 37 and 81 EUR/MWh
        beta=np.array(
            [
                [-0.15, 0.30, 0.05, 0.10, 0.15, 0.00, 0.05],  # calm: weakly coupled to DE
                [-0.40, 0.70, 0.15, 0.10, 0.25, 0.00, 0.05],  # stressed: strongly coupled
            ]
        ),
        sigma=np.array([0.15, 0.35]),
        # Calm spells last ~100 days on average, stressed spells ~25 days.
        transition=np.array([[0.99, 0.01], [0.04, 0.96]]),
    )


def _ar1(rng: np.random.Generator, n: int, phi: float, sd: float) -> np.ndarray:
    """Stationary AR(1) series with autocorrelation phi and marginal sd."""
    innovation_sd = sd * np.sqrt(1 - phi**2)
    x = np.empty(n)
    x[0] = rng.normal(0, sd)
    for t in range(1, n):
        x[t] = phi * x[t - 1] + rng.normal(0, innovation_sd)
    return x


def _markov_chain(rng: np.random.Generator, n: int, transition: np.ndarray) -> np.ndarray:
    n_regimes = transition.shape[0]
    states = np.empty(n, dtype=int)
    states[0] = 0
    for t in range(1, n):
        states[t] = rng.choice(n_regimes, p=transition[states[t - 1]])
    return states


def simulate(
    n_days: int = 3650,
    start: dt.date = dt.date(2015, 1, 1),
    seed: int = 0,
    truth: Truth | None = None,
) -> tuple[pl.DataFrame, Truth]:
    """Simulate a daily table following the data contract, and return it with the truth."""
    rng = np.random.default_rng(seed)
    truth = truth or default_truth()
    dates = pl.date_range(start, start + dt.timedelta(days=n_days - 1), "1d", eager=True)
    phase = 2 * np.pi * (dates.dt.ordinal_day().to_numpy() - 1) / 365.25

    # Reservoir deviation from normal moves slowly (half-life of a few months).
    filling_deviation = _ar1(rng, n_days, phi=0.995, sd=0.08)
    # German price: higher in winter, persistent shocks.
    log_price_de_anomaly = _ar1(rng, n_days, phi=0.97, sd=0.35)
    log_price_de = np.log(70) + 0.15 * np.cos(phase) + log_price_de_anomaly
    # NO2 exports more when reservoirs are full and German prices are high.
    net_export = (
        40 + 150 * filling_deviation + 20 * log_price_de_anomaly / 0.35 + _ar1(rng, n_days, 0.8, 20)
    )

    df = pl.DataFrame(
        {
            "date": dates,
            "price_no2": np.ones(n_days),  # placeholder, replaced below
            "price_de": np.exp(log_price_de),
            "net_export_gwh": np.clip(net_export, -100, 120),
            "filling_deviation": filling_deviation,
        }
    )

    # Simulate log price from the Markov-switching regression.
    X, _, _, _ = design_matrix(df)
    regimes = _markov_chain(rng, n_days, truth.transition)
    mean = truth.alpha[regimes] + np.einsum("tp,tp->t", X, truth.beta[regimes])
    log_price = mean + truth.sigma[regimes] * rng.normal(size=n_days)

    df = df.with_columns(price_no2=pl.Series(np.exp(log_price)))
    return df, replace(truth, regimes=regimes)
