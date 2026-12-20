"""How NO2 prices move with its neighbours, week by week since 2015. Data only, no model.

Four measures:

- **Weekly mean price** per zone, weighted by time (hourly periods before October 2025,
  quarter-hourly after, so a week that spans the switch is not skewed).
- **Share of time with the same price** as each neighbour: |NO2 - X| < ``TOLERANCE``,
  counted at the market's own resolution. Averaging quarter-hours to hours first would make
  zones look less coupled from October 2025 than they are.
- **Typical price gap** to each neighbour: the weekly median of |NO2 - X|. It does not depend
  on a tolerance, which matters after flow-based market coupling (October 2024), when zones
  are often a little apart instead of exactly equal.
- **NO2 as a share of the German price** over a rolling 52-week window (ratio of the means),
  with a moving-block bootstrap band over weeks.

Per calendar year, the change in NO2's mean price from the 2015-2020 mean splits exactly into
two factors: the change in the German price and the change in the NO2/DE ratio,

    NO2_y / NO2_ref = (DE_y / DE_ref) * (r_y / r_ref),  r = NO2 / DE.

That is an identity, not a causal split: it says how much of the change came with a dearer
Germany and how much with NO2 sitting closer to (or further from) the German level.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import numpy as np
import polars as pl

from ingest.energycharts import RAW_DIR, to_native
from ingest.storage import read_years

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results" / "coupling"

ZONES = ("NO2", "DE", "NL", "DK1", "SE4")
PARTNERS = ("DE", "DK1", "NL", "SE4")
TOLERANCE = 0.5  # EUR/MWh: "same price"
TOLERANCES = (0.1, 0.5, 1.0)  # stored so the page can show the choice barely matters
REFERENCE = (2015, 2020)  # inclusive years for the yearly split
RATIO_WINDOW = 52  # weeks
SHARE_WINDOW = 13  # weeks
BLOCK = 4  # weeks per bootstrap block
N_BOOT = 400
SEED = 0


def tol_name(tol: float) -> str:
    return f"{tol:.1f}".replace(".", "_")


def load_native() -> pl.DataFrame:
    return to_native(read_years(RAW_DIR))


def to_wide(native: pl.DataFrame) -> pl.DataFrame:
    """One row per price period with a column per zone, its length in minutes and its week."""
    wide = native.pivot(on="zone", index="time_utc", values="price").sort("time_utc")
    step = pl.col("time_utc").diff().shift(-1).dt.total_minutes()
    local = pl.col("time_utc").dt.convert_time_zone("Europe/Oslo")
    return wide.with_columns(
        minutes=step.fill_null(strategy="forward").clip(upper_bound=60),
        week=local.dt.truncate("1w").dt.date(),
        year=local.dt.year(),
    )


def _same_price(wide: pl.DataFrame) -> list[pl.Expr]:
    """Minutes with the same price and minutes compared, per partner and tolerance."""
    exprs = []
    for partner in PARTNERS:
        both = pl.col("NO2").is_not_null() & pl.col(partner).is_not_null()
        exprs.append(pl.col("minutes").filter(both).sum().alias(f"minutes_{partner}"))
        gap = (pl.col("NO2") - pl.col(partner)).abs()
        for tol in TOLERANCES:
            same = both & (gap < tol)
            exprs.append(
                pl.col("minutes").filter(same).sum().alias(f"same_{partner}_{tol_name(tol)}")
            )
    return exprs


def _mean_prices(zones=ZONES) -> list[pl.Expr]:
    return [
        (
            (pl.col(z) * pl.col("minutes")).sum()
            / pl.col("minutes").filter(pl.col(z).is_not_null()).sum()
        ).alias(f"price_{z}")
        for z in zones
    ]


def weekly(wide: pl.DataFrame) -> pl.DataFrame:
    """Weekly means, same-price minutes and rolling measures."""
    weeks = (
        wide.group_by("week")
        .agg(
            *_mean_prices(),
            *_same_price(wide),
            *[(pl.col("NO2") - pl.col(p)).abs().median().alias(f"gap_{p}") for p in PARTNERS],
            cheaper_minutes=pl.col("minutes").filter(pl.col("NO2") < pl.col("DE")).sum(),
            total_minutes=pl.col("minutes").sum(),
        )
        .sort("week")
        # The first and the current week can be partial (a DST week is 7 days +-1 hour).
        .with_columns(complete=pl.col("total_minutes") >= 7 * 24 * 60 - 60)
    )
    rolling = []
    for partner in PARTNERS:
        for tol in TOLERANCES:
            name = f"same_{partner}_{tol_name(tol)}"
            rolling.append(
                (
                    pl.col(name).rolling_sum(SHARE_WINDOW)
                    / pl.col(f"minutes_{partner}").rolling_sum(SHARE_WINDOW)
                ).alias(f"share_{partner}_{tol_name(tol)}")
            )
    weeks = weeks.with_columns(
        *rolling,
        ratio=(
            pl.col("price_NO2").rolling_mean(RATIO_WINDOW)
            / pl.col("price_DE").rolling_mean(RATIO_WINDOW)
        ),
    )
    lo, hi = ratio_band(weeks["price_NO2"].to_numpy(), weeks["price_DE"].to_numpy())
    return weeks.with_columns(ratio_lo=pl.Series(lo), ratio_hi=pl.Series(hi))


def ratio_band(
    no2: np.ndarray,
    de: np.ndarray,
    window: int = RATIO_WINDOW,
    block: int = BLOCK,
    n_boot: int = N_BOOT,
    level: float = 0.9,
    seed: int = SEED,
) -> tuple[np.ndarray, np.ndarray]:
    """Moving-block bootstrap of mean(NO2)/mean(DE) over each trailing window of weeks.

    Blocks of ``block`` consecutive weeks keep the strong week-to-week dependence.
    Returns NaN where the window is incomplete or has missing weeks.
    """
    rng = np.random.default_rng(seed)
    n = len(no2)
    n_blocks = window // block
    starts_in_window = window - block + 1
    lo = np.full(n, np.nan)
    hi = np.full(n, np.nan)
    offsets = np.arange(block)
    for end in range(window, n + 1):
        a, b = no2[end - window : end], de[end - window : end]
        if np.isnan(a).any() or np.isnan(b).any():
            continue
        starts = rng.integers(0, starts_in_window, size=(n_boot, n_blocks))
        idx = (starts[..., None] + offsets).reshape(n_boot, -1)
        ratios = a[idx].mean(axis=1) / b[idx].mean(axis=1)
        q = (1 - level) / 2
        lo[end - 1], hi[end - 1] = np.quantile(ratios, [q, 1 - q])
    return lo, hi


def yearly(wide: pl.DataFrame, reference: tuple[int, int] = REFERENCE) -> pl.DataFrame:
    """Yearly means and the exact split of NO2's change into a German and a ratio factor."""
    years = (
        wide.group_by("year")
        .agg(
            *_mean_prices(("NO2", "DE")),
            *_same_price(wide),
            cheaper_minutes=pl.col("minutes").filter(pl.col("NO2") < pl.col("DE")).sum(),
            total_minutes=pl.col("minutes").sum(),
            last_time=pl.col("time_utc").max(),
        )
        .sort("year")
    )
    ref = wide.filter(pl.col("year").is_between(*reference)).select(_mean_prices(("NO2", "DE")))
    no2_ref, de_ref = ref["price_NO2"].item(), ref["price_DE"].item()
    shares = [
        (pl.col(f"same_{p}_{tol_name(TOLERANCE)}") / pl.col(f"minutes_{p}")).alias(f"share_{p}")
        for p in PARTNERS
    ]
    return years.with_columns(
        *shares,
        share_cheaper=pl.col("cheaper_minutes") / pl.col("total_minutes"),
        ratio=pl.col("price_NO2") / pl.col("price_DE"),
        factor_total=pl.col("price_NO2") / no2_ref,
        factor_de=pl.col("price_DE") / de_ref,
        factor_ratio=(pl.col("price_NO2") / pl.col("price_DE")) / (no2_ref / de_ref),
        ref_price_NO2=pl.lit(no2_ref),
        ref_price_DE=pl.lit(de_ref),
    )


def main() -> tuple[pl.DataFrame, pl.DataFrame]:
    wide = to_wide(load_native())
    weeks, years = weekly(wide), yearly(wide)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    weeks.write_parquet(OUT_DIR / "weekly.parquet")
    years.write_parquet(OUT_DIR / "yearly.parquet")
    meta = {
        "generated_at": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
        "last_period_utc": wide["time_utc"].max().isoformat(),
        "tolerance": TOLERANCE,
        "tolerances": TOLERANCES,
        "reference_years": REFERENCE,
        "ratio_window_weeks": RATIO_WINDOW,
        "share_window_weeks": SHARE_WINDOW,
        "bootstrap": {"block_weeks": BLOCK, "draws": N_BOOT, "level": 0.9, "seed": SEED},
    }
    (OUT_DIR / "meta.json").write_text(json.dumps(meta, indent=2))
    print(f"coupling: {weeks.height} weeks, {years.height} years to {OUT_DIR}")
    return weeks, years


if __name__ == "__main__":
    main()
