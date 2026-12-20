"""Fit model v3 (time-varying regression) with NUTS. Called from fit.py with --model v3.

    uv run python -m models.price_regimes.fit --model v3 --source synthetic
    uv run python -m models.price_regimes.fit --model v3 --source real
    uv run python -m models.price_regimes.fit --model v3 --source real --train-until 2023-12-31

Outputs in results/price_regimes/v3_<source>/:
- summary.csv, meta.json     fixed parameters and diagnostics, as for v1/v2
- states.parquet             date, {filtered,smoothed}_{beta_de,beta_fill}_{mean,q05,q50,q95}
- recovery.csv               (synthetic) coverage of the true coefficient paths
- evaluation.json            (with --train-until) one-step log score on the later days,
                             against v2 K=3 from results/price_regimes/evaluation_real
"""

from __future__ import annotations

import json
import time

import arviz as az
import jax
import jax.numpy as jnp
import numpy as np
import polars as pl
from numpyro.infer import MCMC, NUTS, init_to_value

from models.price_regimes import model_v3
from models.price_regimes.data import load, prepare
from models.price_regimes.fit import RESULTS_DIR, STUCK_TOLERANCE

SYNTHETIC_YEARS = 8


def simulate(seed: int = 0) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, dict]:
    """Synthetic data as in the spec: b_de 0.2 -> 0.7 (S-curve around year 5), b_f -0.4 -> -0.2.

    Returns (Z, C, y, dates, truth) where truth holds the coefficient paths.
    """
    rng = np.random.default_rng(seed)
    T = SYNTHETIC_YEARS * 365
    t = np.arange(T)
    b_de = 0.2 + 0.5 / (1 + np.exp(-(t - 5 * 365) / 120))
    b_f = -0.4 + 0.2 * t / T
    d = np.zeros(T)
    for i in range(1, T):  # German price deviations are persistent too
        d[i] = 0.95 * d[i - 1] + rng.normal(0, 0.3)
    f = np.convolve(rng.normal(0, 0.5, T + 60), np.ones(60) / np.sqrt(60), "valid")[:T]
    dates = np.arange(np.datetime64("2015-01-01"), np.datetime64("2015-01-01") + T)
    C = np.column_stack([np.sin(2 * np.pi * t / 365.25), np.cos(2 * np.pi * t / 365.25)])
    u = np.zeros(T)
    for i in range(1, T):
        u[i] = 0.95 * u[i - 1] + rng.normal(0, 0.12)
    y = 4 + b_de * d + b_f * f + C @ np.array([0.2, 0.1]) + u
    return np.column_stack([d, f]), C, y, dates, {"beta_de": b_de, "beta_fill": b_f}


def run(Z, C, y, warmup: int, samples: int, chains: int, seed: int) -> MCMC:
    init = init_to_value(values=model_v3.initial_values(y, C.shape[1]))
    mcmc = MCMC(
        NUTS(model_v3.model, init_strategy=init),
        num_warmup=warmup,
        num_samples=samples,
        num_chains=chains,
        progress_bar=False,
    )
    mcmc.run(
        jax.random.PRNGKey(seed),
        Z=jnp.asarray(Z),
        C=jnp.asarray(C),
        y=jnp.asarray(y),
        extra_fields=("diverging", "potential_energy"),
    )
    return mcmc


def diagnose(mcmc: MCMC, calendar: list[str]) -> tuple[pl.DataFrame, dict, dict]:
    """Summary table, diagnostics and flat samples of the kept chains (as fit.kept_chains)."""
    extra = mcmc.get_extra_fields(group_by_chain=True)
    potential = np.asarray(extra["potential_energy"]).mean(axis=1)
    keep = [int(c) for c in np.flatnonzero(potential <= potential.min() + STUCK_TOLERANCE)]
    by_chain = {
        k: np.asarray(v)[keep]
        for k, v in mcmc.get_samples(group_by_chain=True).items()
        if k in model_v3.PARAM_NAMES
    }
    idata = az.from_dict(
        {"posterior": by_chain}, dims={"gamma": ["calendar"]}, coords={"calendar": calendar}
    )
    table = az.summary(idata, round_to="none")
    summary = pl.DataFrame(
        {"parameter": [str(i) for i in table.index]}
        | {col: table[col].to_numpy(dtype=float) for col in table.columns}
    )
    diagnostics = {
        "max_r_hat": float(summary["r_hat"].max()),
        "min_ess_bulk": float(summary["ess_bulk"].min()),
        "divergences": int(np.asarray(extra["diverging"])[keep].sum()),
        "mean_potential_energy_per_chain": [round(float(v), 1) for v in potential],
        "kept_chains": keep,
        "n_chains": mcmc.num_chains,
    }
    flat = {k: v.reshape(-1, *v.shape[2:]) for k, v in by_chain.items()}
    return summary, diagnostics, flat


def state_table(dates, filtered: np.ndarray, smoothed: np.ndarray) -> pl.DataFrame:
    cols = {"date": dates}
    for kind, draws in (("filtered", filtered), ("smoothed", smoothed)):
        for k, name in enumerate(model_v3.STATE_NAMES):
            x = draws[:, :, k]
            cols[f"{kind}_{name}_mean"] = x.mean(axis=0)
            for q in (5, 50, 95):
                cols[f"{kind}_{name}_q{q:02d}"] = np.percentile(x, q, axis=0)
    return pl.DataFrame(cols)


def main(args) -> None:
    if args.source == "synthetic":
        Z, C, y, dates, truth = simulate(args.seed)
        calendar = ["sin_1", "cos_1"]
    else:
        data = prepare(load("real"))
        Z, C, calendar = model_v3.covariates(data)
        y, dates, truth = data.y, data.dates, None
    train_until = getattr(args, "train_until", None)
    mask = np.ones(len(y), bool) if train_until is None else dates <= np.datetime64(train_until)
    suffix = "" if train_until is None else f"_train_{train_until}"
    out_dir = RESULTS_DIR / f"v3_{args.source}{suffix}"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Fitting {out_dir.name}: {int(mask.sum())} of {len(y)} days")

    started = time.perf_counter()
    mcmc = run(Z[mask], C[mask], y[mask], args.warmup, args.samples, args.chains, args.seed)
    jax.block_until_ready(mcmc.get_samples())
    runtime = time.perf_counter() - started
    summary, diagnostics, samples = diagnose(mcmc, calendar)
    summary.write_csv(out_dir / "summary.csv")
    with pl.Config(tbl_rows=-1, float_precision=4):
        print(summary.select("parameter", "mean", "eti89_lb", "eti89_ub", "r_hat", "ess_bulk"))
    print(f"Done in {runtime:.0f} s. Diagnostics: {diagnostics}")

    meta = {
        "model": "v3",
        "source": args.source,
        "first_date": str(dates[0]),
        "last_date": str(dates[mask][-1]),
        "n_days": int(mask.sum()),
        "calendar": calendar,
        "sampler": {k: getattr(args, k) for k in ("warmup", "samples", "chains", "seed")},
        "runtime_seconds": round(runtime, 1),
        "diagnostics": diagnostics,
        "tau_quantiles": {
            name: [float(v) for v in np.quantile(samples[name], [0.05, 0.5, 0.95])]
            for name in ("tau_de", "tau_f")
        },
    }

    # States over all days (with --train-until, the filter runs on past the training data).
    filtered, smoothed = model_v3.posterior_states(samples, Z, C, y)
    states = state_table(dates, filtered, smoothed)
    states.write_parquet(out_dir / "states.parquet")

    if truth is not None:
        rows = []
        for name, path in truth.items():
            lo = states[f"smoothed_{name}_q05"].to_numpy()
            hi = states[f"smoothed_{name}_q95"].to_numpy()
            covered = ((lo <= path) & (path <= hi)).mean()
            rows.append({"state": name, "share_of_days_covered": float(covered)})
        recovery = pl.DataFrame(rows)
        recovery.write_csv(out_dir / "recovery.csv")
        print(recovery)
        meta["recovery"] = {r["state"]: r["share_of_days_covered"] for r in rows}

    if train_until is not None:
        lpd = model_v3.posterior_one_step_log_density(samples, Z, C, y)
        test = ~mask
        evaluation = {"train_until": str(train_until), "test_days": int(test.sum())}
        evaluation["v3"] = _scores(dates[test], lpd[test])
        reference = RESULTS_DIR / "evaluation_real" / "one_step.parquet"
        if args.source == "real" and reference.exists():
            ref = pl.read_parquet(reference).filter("test")
            for col in ("random_walk", "v2_k1", "v2_k3"):
                evaluation[col] = _scores(ref["date"].to_numpy(), ref[col].to_numpy())
        (out_dir / "evaluation.json").write_text(json.dumps(evaluation, indent=2) + "\n")
        print(json.dumps(evaluation, indent=2))

    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Results written to {out_dir.relative_to(RESULTS_DIR.parents[1])}")


def _scores(dates: np.ndarray, lpd: np.ndarray) -> dict:
    years = dates.astype("datetime64[Y]").astype(int) + 1970
    return {
        "log_score": round(float(np.sum(lpd)), 1),
        "per_day": round(float(np.mean(lpd)), 4),
        "per_year": {str(y): round(float(lpd[years == y].sum()), 1) for y in np.unique(years)},
    }
