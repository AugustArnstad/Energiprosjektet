"""Scoring helpers shared by the model evaluations."""

from __future__ import annotations

import numpy as np
from scipy.stats import norm


def asinh_jacobian(y: np.ndarray, scale: float = 1.0) -> np.ndarray:
    """log |dy/dp| for y = asinh(p / scale): turns a density of y into a density of p."""
    p = scale * np.sinh(y)
    return -0.5 * np.log(p**2 + scale**2)


def random_walk_log_density(y: np.ndarray, train: np.ndarray) -> np.ndarray:
    """One-step log density of a Gaussian random walk, sd from the training period.

    The first value is NaN (no previous observation).
    """
    sd = np.diff(y)[train[1:]].std()
    return np.r_[np.nan, norm.logpdf(y[1:], y[:-1], sd)]
