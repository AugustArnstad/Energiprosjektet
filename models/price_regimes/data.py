"""Data contract for the price regime models.

Every data source (synthetic, or real Energy-Charts + NVE data) must produce a daily table
with the columns in ``SCHEMA``. ``net_export_gwh`` is optional until the ENTSO-E ingest
exists. The models only ever see the output of ``prepare()``, so swapping the source does
not touch the model code.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import polars as pl

REPO = Path(__file__).resolve().parents[2]

SCHEMA = {
    "date": pl.Date,  # calendar day (Europe/Oslo delivery day)
    "price_no2": pl.Float64,  # daily mean day-ahead price, EUR/MWh
    "price_de": pl.Float64,  # daily mean day-ahead price DE-LU (DE-AT-LU before Oct 2018)
    "net_export_gwh": pl.Float64,  # NO2 net physical export that day, GWh (import < 0)
    "filling_deviation": pl.Float64,  # NO2 reservoir filling minus 20-year median, as a ratio
}
OPTIONAL = {"net_export_gwh"}  # not available for real data until the ENTSO-E ingest


def price_transform(price: np.ndarray | pl.Expr):
    """asinh(price): close to log(2 * price) above ~10 EUR/MWh, and defined for prices <= 0.

    Real daily means are sometimes zero or negative (NO2: 3 days since 2015, DE: 33), so a
    plain log is not an option.
    """
    if isinstance(price, pl.Expr):
        return price.arcsinh()
    return np.arcsinh(price)


# Covariates that are standardised before entering the model, and how they are transformed.
COVARIATES = {
    "filling_deviation": pl.col("filling_deviation"),
    "asinh_price_de": price_transform(pl.col("price_de")),
    "net_export_gwh": pl.col("net_export_gwh"),
}
N_HARMONICS = 2  # annual Fourier terms for seasonality


# --- Loading --------------------------------------------------------------------------


def load(source: str = "synthetic", seed: int = 0) -> pl.DataFrame:
    """Load the daily modelling table from ``source`` ("synthetic" or "real")."""
    if source == "synthetic":
        from models.price_regimes.synthetic import simulate

        df, _ = simulate(seed=seed)
    elif source == "real":
        df = load_real()
    else:
        raise ValueError(f"Unknown source {source!r}")
    validate(df)
    return df


def load_real(root: Path = REPO) -> pl.DataFrame:
    """Daily NO2 and DE prices (Energy-Charts) joined with NO2 reservoir filling (NVE).

    NVE publishes filling weekly (week ending Sunday); it is interpolated linearly to days.
    The table runs from the first to the last day where both sources have data, so it
    usually ends on the last NVE Sunday. No net export yet (needs ENTSO-E).
    """
    prices = pl.read_parquet(root / "data/processed/prices/daily/*.parquet")
    wide = (
        prices.filter(pl.col("zone").is_in(["NO2", "DE"]))
        .pivot(on="zone", index="date", values="price_mean")
        .select("date", price_no2="NO2", price_de="DE")
    )
    filling = (
        pl.read_parquet(root / "data/processed/nve_reservoir.parquet")
        .filter(pl.col("area") == "NO2")
        .select(date="week_end", filling_deviation="deviation_from_median")
    )
    first = max(wide["date"].min(), filling["date"].min())
    last = min(wide["date"].max(), filling["date"].max())
    # Interpolate on NVE's whole timeline, so the days before the first Sunday get values.
    days = pl.DataFrame({"date": pl.date_range(filling["date"].min(), last, "1d", eager=True)})
    return (
        days.join(wide, on="date", how="left")
        .join(filling, on="date", how="left")
        .sort("date")
        .with_columns(pl.col("filling_deviation").interpolate())
        .filter(pl.col("date") >= first)
    )


def validate(df: pl.DataFrame) -> None:
    """Raise ValueError if ``df`` does not follow the data contract."""
    expected = {c: t for c, t in SCHEMA.items() if c in df.columns or c not in OPTIONAL}
    if dict(df.schema) != expected:
        raise ValueError(f"Schema mismatch.\nExpected: {expected}\nGot:      {dict(df.schema)}")
    if df["date"].is_duplicated().any():
        raise ValueError("Duplicate dates")
    if (df["date"].diff().drop_nulls().dt.total_days() != 1).any():
        raise ValueError("Dates are not sorted consecutive days")
    if df.null_count().sum_horizontal().item():
        raise ValueError("Missing values")


# --- Calendar -------------------------------------------------------------------------


def easter_sunday(year: int) -> dt.date:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month, day = divmod(h + m - 7 * n + 114, 31)
    return dt.date(year, month, day + 1)


def norwegian_holidays(year: int) -> set[dt.date]:
    """Official Norwegian public holidays (helligdager and 1 and 17 May)."""
    easter = easter_sunday(year)
    easter_offsets = (-3, -2, 0, 1, 39, 49, 50)  # Skjærtorsdag .. 2. pinsedag
    fixed = [(1, 1), (5, 1), (5, 17), (12, 25), (12, 26)]
    return {easter + dt.timedelta(days=o) for o in easter_offsets} | {
        dt.date(year, m, d) for m, d in fixed
    }


def calendar_terms(dates: pl.Series, n_harmonics: int = N_HARMONICS) -> pl.DataFrame:
    """Off-day dummy (weekend or Norwegian holiday) and annual Fourier terms.

    These are not standardised: the dummy reads as "shift on an off-day", and the Fourier
    terms are already on [-1, 1].
    """
    years = range(dates.dt.year().min(), dates.dt.year().max() + 1)
    holidays = set().union(*(norwegian_holidays(y) for y in years))
    off_day = (dates.dt.weekday() >= 6) | dates.is_in(list(holidays))
    phase = 2 * np.pi * (dates.dt.ordinal_day().to_numpy() - 1) / 365.25
    cols = {"off_day": off_day.cast(pl.Float64).to_numpy()}
    for k in range(1, n_harmonics + 1):
        cols[f"sin_{k}"] = np.sin(k * phase)
        cols[f"cos_{k}"] = np.cos(k * phase)
    return pl.DataFrame(cols)


# --- Model arrays ---------------------------------------------------------------------


@dataclass
class ModelData:
    """Arrays the models consume, plus what is needed to interpret them."""

    y: np.ndarray  # (T,) asinh price NO2
    X: np.ndarray  # (T, P) standardised covariates, then off-day dummy and Fourier terms
    feature_names: list[str]
    dates: np.ndarray  # (T,) numpy datetime64[D]
    covariate_mean: dict[str, float]  # to undo standardisation
    covariate_std: dict[str, float]

    def subset(self, mask: np.ndarray) -> ModelData:
        """Rows where ``mask`` is True (keeps the standardisation of the full table)."""
        return ModelData(
            self.y[mask],
            self.X[mask],
            self.feature_names,
            self.dates[mask],
            self.covariate_mean,
            self.covariate_std,
        )


def design_matrix(
    df: pl.DataFrame,
) -> tuple[np.ndarray, list[str], dict[str, float], dict[str, float]]:
    """Standardised covariates, then calendar terms. Returns (X, names, mean, std)."""
    # Use every covariate whose source columns exist (net export is optional).
    available = {
        name: expr
        for name, expr in COVARIATES.items()
        if set(expr.meta.root_names()) <= set(df.columns)
    }
    raw = df.select(**available)
    mean = {c: raw[c].mean() for c in raw.columns}
    std = {c: raw[c].std() for c in raw.columns}
    standardised = raw.select((pl.col(c) - mean[c]) / std[c] for c in raw.columns)
    X = pl.concat([standardised, calendar_terms(df["date"])], how="horizontal")
    return X.to_numpy(), X.columns, mean, std


def prepare(df: pl.DataFrame) -> ModelData:
    """Turn the daily table into model arrays: y = asinh price, X = covariates + calendar."""
    X, names, mean, std = design_matrix(df)
    return ModelData(
        y=price_transform(df["price_no2"].to_numpy()),
        X=X,
        feature_names=names,
        dates=df["date"].to_numpy(),
        covariate_mean=mean,
        covariate_std=std,
    )
