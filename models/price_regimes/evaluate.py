"""Out-of-sample comparison of the price regime models by one-step-ahead log score.

    uv run python -m models.price_regimes.evaluate --source real --train-until 2023-12-31

Each model is fitted on the days up to ``--train-until`` (chains stuck in a poor local
mode are left out, see ``fit.kept_chains``). Its parameters are then held at
that posterior, and the regime filter runs over every day, giving the predictive density
of each day's price given all earlier prices:

    log p(y_t | y_{<t}) = log (1/S) sum_s p(y_t | y_{<t}, theta_s)

Summed over the test days this is the log score: higher is better, and a difference of
d per day means the better model gives the observed prices on average exp(d) times
higher density. Unlike PSIS-LOO it respects the time order, which matters for an HMM.

v0 and v1 are v2 with phi = 0 (and K = 1 for v0), so all models are scored with the same
forward pass in ``model_v2``. A random walk (y_t ~ Normal(y_{t-1}, s), s from the
training period) is included as the naive reference any model must beat.

Writes results/price_regimes/evaluation_<source>/{scores.json, one_step.parquet}.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import time

import jax.numpy as jnp
import numpy as np
import polars as pl
from jax.scipy.stats import norm

from models.price_regimes import model_v2
from models.price_regimes.data import load, prepare
from models.price_regimes.fit import (
    RESULTS_DIR,
    flat_samples,
    kept_chains,
    run_nuts,
    summarise,
)

SPECS = [("v0", 1), ("v1", 2), ("v2", 1), ("v2", 2), ("v2", 3)]


def as_v2_params(model_name: str, samples: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Express v0 / v1 draws as v2 parameters (phi = 0; K = 1 for v0)."""
    s = {k: np.asarray(v) for k, v in samples.items()}
    if model_name == "v0":
        n = s["alpha"].shape[0]
        s = {
            "alpha": s["alpha"][:, None],
            "beta": s["beta"][:, None, :],
            "sigma": s["sigma"][:, None],
            "transition": np.ones((n, 1, 1)),
        }
    if "phi" not in s:
        s["phi"] = np.zeros_like(s["sigma"])
    return s


def label(model_name: str, n_regimes: int) -> str:
    return model_name if model_name == "v0" else f"{model_name}_k{n_regimes}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", choices=["synthetic", "real"], default="real")
    parser.add_argument("--train-until", type=dt.date.fromisoformat, default=dt.date(2023, 12, 31))
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--samples", type=int, default=1000)
    parser.add_argument("--chains", type=int, default=4)
    args = parser.parse_args()

    df = load(args.source)
    data = prepare(df)  # standardised on all days: a linear rescaling, no information leak
    train_mask = df["date"].to_numpy() <= np.datetime64(args.train_until)
    train = data.subset(train_mask)
    test_days = int((~train_mask).sum())
    print(f"Train {train.dates[0]}..{train.dates[-1]} ({len(train.y)} d), test {test_days} d")

    sd_rw = float(np.std(np.diff(train.y)))
    random_walk = np.asarray(norm.logpdf(data.y[1:], data.y[:-1], sd_rw))
    one_step = {"date": data.dates, "random_walk": np.r_[np.nan, random_walk]}
    fits = {}
    for model_name, K in SPECS:
        name = label(model_name, K)
        started = time.perf_counter()
        mcmc = run_nuts(model_name, train, args.warmup, args.samples, args.chains, n_regimes=K)
        keep = kept_chains(mcmc)
        _, diagnostics = summarise(mcmc, train.feature_names, keep)
        params = as_v2_params(model_name, flat_samples(mcmc, keep))
        lpd = model_v2.posterior_one_step_log_density(
            {k: jnp.asarray(v) for k, v in params.items()}, data.X, data.y
        )
        one_step[name] = np.asarray(lpd)
        fits[name] = diagnostics | {"runtime_seconds": round(time.perf_counter() - started, 1)}
        print(name, fits[name])

    table = pl.DataFrame(one_step).with_columns(test=pl.Series(~train_mask))
    models = [c for c in table.columns if c not in ("date", "test")]
    scores = {}
    for name in models:
        col = table[name]
        scores[name] = {
            "train_log_score_per_day": float(col.filter(~table["test"]).drop_nans().mean()),
            "test_log_score": float(col.filter(table["test"]).sum()),
            "test_log_score_per_day": float(col.filter(table["test"]).mean()),
            "test_log_score_per_year": {
                str(y): round(float(v), 1)
                for y, v in table.filter("test")
                .group_by(pl.col("date").dt.year().alias("year"))
                .agg(pl.col(name).sum())
                .sort("year")
                .iter_rows()
            },
        }

    out_dir = RESULTS_DIR / f"evaluation_{args.source}"
    out_dir.mkdir(parents=True, exist_ok=True)
    table.write_parquet(out_dir / "one_step.parquet")
    meta = {
        "train_until": str(args.train_until),
        "train_days": int(train_mask.sum()),
        "test_days": test_days,
        "sampler": {k: getattr(args, k) for k in ("warmup", "samples", "chains")},
        "fits": fits,
        "scores": scores,
    }
    (out_dir / "scores.json").write_text(json.dumps(meta, indent=2) + "\n")
    with pl.Config(tbl_rows=-1, float_precision=3):
        print(
            pl.DataFrame(
                [
                    {"model": m} | {k: v for k, v in s.items() if k != "test_log_score_per_year"}
                    for m, s in scores.items()
                ]
            ).sort("test_log_score", descending=True)
        )
    print(f"Written to {out_dir.relative_to(RESULTS_DIR.parents[1])}")


if __name__ == "__main__":
    main()
