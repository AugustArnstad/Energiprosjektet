"""Fit a price regime model with NUTS and save results to results/price_regimes/.

    uv run python -m models.price_regimes.fit --model v1 --source synthetic
    uv run python -m models.price_regimes.fit --model v2 --regimes 3 --source real
    uv run python -m models.price_regimes.fit --model v3 --source real   (see fit_v3.py)

Outputs in results/price_regimes/<model>[_k<K>]_<source>/:
- summary.csv            posterior summary per parameter (ArviZ)
- meta.json              data range, sampler settings and convergence diagnostics
- regime_probs.parquet   (v1, v2) filtered and smoothed regime probabilities per day
- recovery.csv           (synthetic only) true value vs posterior interval per parameter
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import time
from pathlib import Path

import numpyro

numpyro.set_host_device_count(4)  # run chains in parallel on CPU; must precede JAX use

import arviz as az  # noqa: E402
import jax  # noqa: E402
import numpy as np  # noqa: E402
import polars as pl  # noqa: E402
from numpyro.infer import MCMC, NUTS, init_to_uniform, init_to_value  # noqa: E402

from models.price_regimes import model_v0, model_v1, model_v2  # noqa: E402
from models.price_regimes.data import ModelData, load, prepare  # noqa: E402
from models.price_regimes.synthetic import Truth, simulate  # noqa: E402

RESULTS_DIR = Path(__file__).resolve().parents[2] / "results" / "price_regimes"
MODELS = {"v0": model_v0, "v1": model_v1, "v2": model_v2}
REGIME_MODELS = {"v1": model_v1, "v2": model_v2}


def run_nuts(
    model_name: str,
    data: ModelData,
    num_warmup: int = 1000,
    num_samples: int = 1000,
    num_chains: int = 4,
    seed: int = 0,
    n_regimes: int = 2,
    random_init: bool = False,
) -> MCMC:
    """NUTS fit. Regime models start from data-driven values unless ``random_init``."""
    kwargs = {}
    init = init_to_uniform
    if model_name in REGIME_MODELS:
        kwargs["n_regimes"] = n_regimes
        if not random_init:
            # Start in the right basin; see model_v1.initial_values for why.
            values = MODELS[model_name].initial_values(data.y, data.X.shape[1], n_regimes)
            init = init_to_value(values=values)
    mcmc = MCMC(
        NUTS(MODELS[model_name].model, init_strategy=init),
        num_warmup=num_warmup,
        num_samples=num_samples,
        num_chains=num_chains,
        progress_bar=False,
    )
    mcmc.run(
        jax.random.PRNGKey(seed),
        X=data.X,
        y=data.y,
        extra_fields=("diverging", "potential_energy"),
        **kwargs,
    )
    return mcmc


def run_name(model_name: str, source: str, n_regimes: int) -> str:
    """Results folder name, e.g. v0_real, v1_k2_real, v2_k3_real (v1 K=2 keeps v1_<source>)."""
    if model_name == "v0" or (model_name == "v1" and n_regimes == 2 and source == "synthetic"):
        return f"{model_name}_{source}"
    return f"{model_name}_k{n_regimes}_{source}"


# A chain whose mean log density is this much worse than the best chain is treated as stuck
# in another local mode and left out (see README, "Known issue"). Recorded in meta.json.
# Chains in the same mode differ by < 1 on real data; a chain 8 worse was a different mode.
STUCK_TOLERANCE = 3.0
PARAMS = ("alpha", "beta", "sigma", "phi", "transition")


def kept_chains(mcmc: MCMC, tolerance: float = STUCK_TOLERANCE) -> list[int]:
    """Chains whose mean potential energy (minus log density) is near the best chain's."""
    potential = np.asarray(mcmc.get_extra_fields(group_by_chain=True)["potential_energy"])
    mean = potential.mean(axis=1)
    return [int(c) for c in np.flatnonzero(mean <= mean.min() + tolerance)]


def chain_samples(mcmc: MCMC, keep: list[int]) -> dict[str, np.ndarray]:
    """Posterior draws of the kept chains, shape (chain, draw, ...)."""
    by_chain = mcmc.get_samples(group_by_chain=True)
    return {k: np.asarray(v)[keep] for k, v in by_chain.items() if k in PARAMS}


def flat_samples(mcmc: MCMC, keep: list[int]) -> dict[str, np.ndarray]:
    """Posterior draws of the kept chains, chains stacked: shape (draw, ...)."""
    return {k: v.reshape(-1, *v.shape[2:]) for k, v in chain_samples(mcmc, keep).items()}


def summarise(
    mcmc: MCMC, feature_names: list[str], keep: list[int] | None = None
) -> tuple[pl.DataFrame, dict]:
    """Posterior summary table and the convergence diagnostics we check every fit.

    ``keep`` lists the chains to summarise (default: all). R-hat is computed over those.
    """
    n_chains = mcmc.num_chains
    keep = list(range(n_chains)) if keep is None else keep
    samples = chain_samples(mcmc, keep)
    if "transition" in samples and samples["transition"].shape[-1] == 1:
        del samples["transition"]  # K = 1: fixed at 1, nothing to diagnose
    # Name the coefficient axes so the summary reads beta[1, asinh_price_de], not beta[1, 1].
    beta_dims = ["feature"] if samples["beta"].ndim == 3 else ["regime", "feature"]
    idata = az.from_dict(
        {"posterior": samples}, dims={"beta": beta_dims}, coords={"feature": feature_names}
    )
    table = az.summary(idata, var_names=[v for v in PARAMS if v in samples], round_to="none")
    summary = pl.DataFrame(
        {"parameter": [str(i) for i in table.index]}
        | {col: table[col].to_numpy(dtype=float) for col in table.columns}
    )
    potential = np.asarray(mcmc.get_extra_fields(group_by_chain=True)["potential_energy"])
    diverging = np.asarray(mcmc.get_extra_fields(group_by_chain=True)["diverging"])
    diagnostics = {
        "max_r_hat": float(summary["r_hat"].drop_nans().max()),
        "min_ess_bulk": float(summary["ess_bulk"].drop_nans().min()),
        "divergences": int(diverging[keep].sum()),
        # Same mode in every chain -> similar values. A chain far above the rest is stuck.
        "mean_potential_energy_per_chain": [round(float(v), 1) for v in potential.mean(axis=1)],
        "kept_chains": keep,
        "n_chains": n_chains,
    }
    return summary, diagnostics


def recovery_table(samples: dict, truth: Truth, feature_names: list[str]) -> pl.DataFrame:
    """Compare true parameters with 90% posterior intervals (synthetic data only)."""
    rows = []
    n_regimes = truth.alpha.shape[0]
    for k in range(n_regimes):
        entries = [(f"alpha[{k}]", truth.alpha[k], samples["alpha"][:, k])]
        entries.append((f"sigma[{k}]", truth.sigma[k], samples["sigma"][:, k]))
        entries.append(
            (f"transition[{k},{k}]", truth.transition[k, k], samples["transition"][:, k, k])
        )
        for p, name in enumerate(feature_names):
            entries.append((f"beta[{k}] {name}", truth.beta[k, p], samples["beta"][:, k, p]))
        for name, true_value, draws in entries:
            lo, hi = np.quantile(draws, [0.05, 0.95])
            rows.append(
                {
                    "parameter": name,
                    "truth": float(true_value),
                    "posterior_mean": float(draws.mean()),
                    "q05": float(lo),
                    "q95": float(hi),
                    "covered": bool(lo <= true_value <= hi),
                }
            )
    return pl.DataFrame(rows)


def regime_table(data: ModelData, filtered: np.ndarray, smoothed: np.ndarray) -> pl.DataFrame:
    columns = {"date": data.dates}
    for k in range(filtered.shape[1]):
        columns[f"p_regime_{k}_filtered"] = np.asarray(filtered[:, k])
        columns[f"p_regime_{k}_smoothed"] = np.asarray(smoothed[:, k])
    return pl.DataFrame(columns)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", choices=[*MODELS, "v3"], default="v1")
    parser.add_argument("--regimes", type=int, default=2, help="K, for v1 and v2")
    parser.add_argument("--source", choices=["synthetic", "real"], default="synthetic")
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--samples", type=int, default=1000)
    parser.add_argument("--chains", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--all-chains", action="store_true", help="keep chains stuck in a poor local mode"
    )
    parser.add_argument(
        "--train-until", type=dt.date.fromisoformat, default=None, help="v3: fit up to this day"
    )
    args = parser.parse_args()

    if args.model == "v3":
        # Imported here: v3 switches JAX to float64, which the other models do not need.
        from models.price_regimes import fit_v3

        fit_v3.main(args)
        return

    df = load(args.source, seed=args.seed)
    data = prepare(df)
    out_dir = RESULTS_DIR / run_name(args.model, args.source, args.regimes)
    out_dir.mkdir(parents=True, exist_ok=True)

    n_days, n_features = data.X.shape
    print(f"Fitting {out_dir.name} on {args.source} data: {n_days} days, {n_features} features")
    started = time.perf_counter()
    mcmc = run_nuts(
        args.model, data, args.warmup, args.samples, args.chains, args.seed, args.regimes
    )
    jax.block_until_ready(mcmc.get_samples())  # JAX runs asynchronously; wait before timing
    runtime = time.perf_counter() - started
    keep = list(range(args.chains)) if args.all_chains else kept_chains(mcmc)
    samples = flat_samples(mcmc, keep)

    summary, diagnostics = summarise(mcmc, data.feature_names, keep)
    summary.write_csv(out_dir / "summary.csv")
    meta = {
        "model": args.model,
        "n_regimes": args.regimes if args.model in REGIME_MODELS else 1,
        "source": args.source,
        "first_date": str(data.dates[0]),
        "last_date": str(data.dates[-1]),
        "n_days": len(data.y),
        "feature_names": data.feature_names,
        "sampler": {k: getattr(args, k) for k in ("warmup", "samples", "chains", "seed")},
        "runtime_seconds": round(runtime, 1),
        "diagnostics": diagnostics,
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Done in {runtime:.0f} s. Diagnostics: {diagnostics}")
    if len(keep) < args.chains:
        print(f"WARNING: kept chains {keep} of {args.chains}; the others were stuck.")
    if diagnostics["max_r_hat"] > 1.01 or diagnostics["divergences"] > 0:
        print("WARNING: convergence diagnostics look bad; do not trust these results.")

    if args.model in REGIME_MODELS:
        module = REGIME_MODELS[args.model]
        filtered, smoothed = module.posterior_regime_probabilities(samples, data.X, data.y)
        regime_table(data, np.asarray(filtered), np.asarray(smoothed)).write_parquet(
            out_dir / "regime_probs.parquet"
        )

    if args.source == "synthetic" and args.model == "v1" and args.regimes == 2:
        _, truth = simulate(seed=args.seed)
        recovery = recovery_table(samples, truth, data.feature_names)
        recovery.write_csv(out_dir / "recovery.csv")
        n_covered = recovery["covered"].sum()
        print(f"Recovery: {n_covered}/{recovery.height} true values inside the 90% interval")
        with pl.Config(tbl_rows=-1, float_precision=3):
            print(recovery)
        accuracy = ((smoothed[:, 1] > 0.5) == (truth.regimes == 1)).mean()
        print(f"Regime classification accuracy (smoothed p > 0.5): {accuracy:.1%}")

    print(f"Results written to {out_dir.relative_to(RESULTS_DIR.parents[1])}")


if __name__ == "__main__":
    main()
