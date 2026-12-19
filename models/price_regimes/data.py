"""Data contract for the price regime models.

Every data source (synthetic now, ENTSO-E + NVE later) must produce a daily table with
exactly the columns in ``SCHEMA``. The models only ever see the output of ``prepare()``,
so swapping the source does not touch the model code.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import polars as pl

SCHEMA = {
    "date": pl.Date,  # calendar day (Europe/Oslo delivery day)
    "price_no2": pl.Float64,  # daily mean day-ahead price, EUR/MWh
    "price_de": pl.Float64,  # daily mean day-ahead price DE-LU, EUR/MWh
    "net_export_gwh": pl.Float64,  # NO2 net physical export that day, GWh (import < 0)
    "filling_deviation": pl.Float64,  # NO2 reservoir filling minus 20-year median, as a ratio
}

# Covariates that are standardised before entering the model, and how they are transformed.
COVARIATES = {
    "filling_deviation": pl.col("filling_deviation"),
    "log_price_de": pl.col("price_de").log(),
    "net_export_gwh": pl.col("net_export_gwh"),
}
N_HARMONICS = 2  # annual Fourier terms for seasonality


def load(source: str = "synthetic", seed: int = 0) -> pl.DataFrame:
    """Load the daily modelling table from ``source`` ("synthetic" or "real")."""
    if source == "synthetic":
        from models.price_regimes.synthetic import simulate

        df, _ = simulate(seed=seed)
    elif source == "real":
        raise NotImplementedError("Real data needs ENTSO-E ingest (phase 2). Use 'synthetic'.")
    else:
        raise ValueError(f"Unknown source {source!r}")
    validate(df)
    return df


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if ``df`` does not follow the data contract."""
    if dict(df.schema) != SCHEMA:
        raise ValueError(f"Schema mismatch.\nExpected: {SCHEMA}\nGot:      {dict(df.schema)}")
    if df["date"].is_duplicated().any():
        raise ValueError("Duplicate dates")
    if (df["date"].diff().drop_nulls().dt.total_days() != 1).any():
        raise ValueError("Dates are not sorted consecutive days")
    if df.null_count().sum_horizontal().item():
        raise ValueError("Missing values")
    if (df["price_no2"] <= 0).any() or (df["price_de"] <= 0).any():
        # The models use log prices. How to treat zero/negative prices in real data is an
        # open modelling decision (see README.md), so fail loudly instead of guessing.
        raise ValueError("Non-positive prices: decide on a transform before modelling")


@dataclass
class ModelData:
    """Arrays the models consume, plus what is needed to interpret them."""

    y: np.ndarray  # (T,) log price NO2
    X: np.ndarray  # (T, P) standardised covariates followed by Fourier terms
    feature_names: list[str]
    dates: np.ndarray  # (T,) numpy datetime64[D]
    covariate_mean: dict[str, float]  # to undo standardisation
    covariate_std: dict[str, float]


def seasonal_terms(dates: pl.Series, n_harmonics: int = N_HARMONICS) -> pl.DataFrame:
    """sin/cos of the position in the year, k = 1..n_harmonics."""
    phase = 2 * np.pi * (dates.dt.ordinal_day().to_numpy() - 1) / 365.25
    cols = {}
    for k in range(1, n_harmonics + 1):
        cols[f"sin_{k}"] = np.sin(k * phase)
        cols[f"cos_{k}"] = np.cos(k * phase)
    return pl.DataFrame(cols)


def design_matrix(
    df: pl.DataFrame,
) -> tuple[np.ndarray, list[str], dict[str, float], dict[str, float]]:
    """Standardised covariates followed by Fourier terms. Returns (X, names, mean, std)."""
    raw = df.select(**COVARIATES)
    mean = {c: raw[c].mean() for c in raw.columns}
    std = {c: raw[c].std() for c in raw.columns}
    standardised = raw.select((pl.col(c) - mean[c]) / std[c] for c in raw.columns)
    X = pl.concat([standardised, seasonal_terms(df["date"])], how="horizontal")
    return X.to_numpy(), X.columns, mean, std


def prepare(df: pl.DataFrame) -> ModelData:
    """Turn the daily table into model arrays: y = log price, X = covariates + season."""
    X, names, mean, std = design_matrix(df)
    return ModelData(
        y=np.log(df["price_no2"].to_numpy()),
        X=X,
        feature_names=names,
        dates=df["date"].to_numpy(),
        covariate_mean=mean,
        covariate_std=std,
    )
