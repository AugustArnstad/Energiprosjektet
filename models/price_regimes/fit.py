"""Fit a price regime model with NUTS and save results to results/price_regimes/.

    uv run python -m models.price_regimes.fit --model v1 --source synthetic

Outputs in results/price_regimes/<model>_<source>/:
- summary.csv            posterior summary per parameter (ArviZ)
- meta.json              data range, sampler settings and convergence diagnostics
- regime_probs.parquet   (v1 only) filtered and smoothed regime probabilities per day
- recovery.csv           (synthetic only) true value vs posterior interval per parameter
"""

from __future__ import annotations

import argparse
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

from models.price_regimes import model_v0, model_v1  # noqa: E402
from models.price_regimes.data import ModelData, load, prepare  # noqa: E402
from models.price_regimes.synthetic import Truth, simulate  # noqa: E402

RESULTS_DIR = Path(__file__).resolve().parents[2] / "results" / "price_regimes"
MODELS = {"v0": model_v0.model, "v1": model_v1.model}


def run_nuts(
    model_name: str,
    data: ModelData,
    num_warmup: int = 1000,
    num_samples: int = 1000,
    num_chains: int = 4,
    seed: int = 0,
) -> MCMC:
    if model_name == "v1":
        # Start in the right basin; see model_v1.initial_values for why.
        init = init_to_value(values=model_v1.initial_values(data.y, data.X.shape[1]))
    else:
        init = init_to_uniform
    mcmc = MCMC(
        NUTS(MODELS[model_name], init_strategy=init),
        num_warmup=num_warmup,
        num_samples=num_samples,
        num_chains=num_chains,
        progress_bar=False,
    )
    mcmc.run(jax.random.PRNGKey(seed), X=data.X, y=data.y, extra_fields=("diverging",))
    return mcmc


def summarise(mcmc: MCMC, feature_names: list[str]) -> tuple[pl.DataFrame, dict]:
    """Posterior summary table and the convergence diagnostics we check every fit."""
    # Name the coefficient axes so the summary reads beta[1, log_price_de], not beta[1, 1].
    # Passing dims explicitly also avoids an arviz-base/NumPyro bug in automatic dims.
    beta_dims = ["feature"] if mcmc.get_samples()["beta"].ndim == 2 else ["regime", "feature"]
    idata = az.from_numpyro(mcmc, dims={"beta": beta_dims}, coords={"feature": feature_names})
    var_names = [v for v in ("alpha", "beta", "sigma", "transition") if v in mcmc.get_samples()]
    table = az.summary(idata, var_names=var_names, round_to="none")
    summary = pl.DataFrame(
        {"parameter": [str(i) for i in table.index]}
        | {col: table[col].to_numpy(dtype=float) for col in table.columns}
    )
    diagnostics = {
        "max_r_hat": float(summary["r_hat"].max()),
        "min_ess_bulk": float(summary["ess_bulk"].min()),
        "divergences": int(mcmc.get_extra_fields()["diverging"].sum()),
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
    parser.add_argument("--model", choices=MODELS, default="v1")
    parser.add_argument("--source", choices=["synthetic", "real"], default="synthetic")
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--samples", type=int, default=1000)
    parser.add_argument("--chains", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    df = load(args.source, seed=args.seed)
    data = prepare(df)
    out_dir = RESULTS_DIR / f"{args.model}_{args.source}"
    out_dir.mkdir(parents=True, exist_ok=True)

    n_days, n_features = data.X.shape
    print(f"Fitting {args.model} on {args.source} data: {n_days} days, {n_features} features")
    started = time.perf_counter()
    mcmc = run_nuts(args.model, data, args.warmup, args.samples, args.chains, args.seed)
    jax.block_until_ready(mcmc.get_samples())  # JAX runs asynchronously; wait before timing
    runtime = time.perf_counter() - started
    samples = {k: np.asarray(v) for k, v in mcmc.get_samples().items()}

    summary, diagnostics = summarise(mcmc, data.feature_names)
    summary.write_csv(out_dir / "summary.csv")
    meta = {
        "model": args.model,
        "source": args.source,
        "first_date": str(data.dates[0]),
        "last_date": str(data.dates[-1]),
        "n_days": len(data.y),
        "feature_names": data.feature_names,
        "sampler": {k: getattr(args, k) for k in ("warmup", "samples", "chains", "seed")},
        "runtime_seconds": round(runtime, 1),
        "diagnostics": diagnostics,
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    print(f"Done in {runtime:.0f} s. Diagnostics: {diagnostics}")
    if diagnostics["max_r_hat"] > 1.01 or diagnostics["divergences"] > 0:
        print("WARNING: convergence diagnostics look bad; do not trust these results.")

    if args.model == "v1":
        filtered, smoothed = model_v1.posterior_regime_probabilities(samples, data.X, data.y)
        regime_table(data, np.asarray(filtered), np.asarray(smoothed)).write_parquet(
            out_dir / "regime_probs.parquet"
        )

    if args.source == "synthetic" and args.model == "v1":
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
