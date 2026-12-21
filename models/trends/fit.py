"""Fit the weekly trend models (v4) with NUTS and write results/trends/.

    uv run python -m models.trends.fit                # all targets with open prices
    uv run python -m models.trends.fit --only "level NO2"
    uv run python -m models.trends.fit --check        # also out-of-sample + placebo checks

NO1, NO3, NO4 and NO5 need the local prices (ingest/local_prices.py) and write to
results/local/trends/ instead.

The price level of the Norwegian zones includes snow (approved by August 2026-12-21). The
coupling targets do not: snow has not been tested there.

Per target, in results/trends/<slug>/:
- summary.csv       fixed parameters and event effects (ArviZ), diagnostics in meta.json
- components.parquet  week, y, and q05/q50/q95 of trend, continent, beta, filling, snow, season
- events.csv        posterior of each event's step in level (delta) and in beta (kappa)
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpyro

numpyro.set_host_device_count(4)

import arviz as az  # noqa: E402
import jax  # noqa: E402
import numpy as np  # noqa: E402
import polars as pl  # noqa: E402
from numpyro.infer import MCMC, NUTS, init_to_median  # noqa: E402

from models.trends import data as tdata  # noqa: E402
from models.trends.model import Arrays, Config, components, model  # noqa: E402

RESULTS = Path(__file__).resolve().parents[2] / "results" / "trends"
LOCAL_RESULTS = RESULTS.parent / "local" / "trends"  # git-ignored: not openly licensed prices
LOCAL_ZONES = ("NO1", "NO3", "NO4", "NO5")
NEIGHBOURS = ("DE", "NL", "DK1", "SE4")
TARGETS = {
    "level NO2": dict(kind="level", zone="NO2", snow=True),
    "level DK1": dict(kind="level", zone="DK1", filling=None),
    "level SE4": dict(kind="level", zone="SE4", filling=None),
    "level NL": dict(kind="level", zone="NL", filling=None),
    "level DE": dict(kind="level", zone="DE", filling=None),
} | {f"coupling NO2-{n}": dict(kind="coupling", zone="NO2", neighbour=n) for n in NEIGHBOURS}
TARGETS |= {f"level {z}": dict(kind="level", zone=z, filling=z, snow=True) for z in LOCAL_ZONES}
KEEP = (
    "gamma",
    "phi",
    "sigma",
    "tau_level",
    "tau_beta",
    "theta",
    "eta",
    "psi",
    "zeta",
    "delta",
    "kappa",
)


def slug(target: str) -> str:
    return target.replace(" ", "_")


def results_dir(target: str) -> Path:
    """Where a target's results go: git-ignored when the price may not be published."""
    local = TARGETS[target]["zone"] in LOCAL_ZONES
    return (LOCAL_RESULTS if local else RESULTS) / slug(target)


def run_nuts(arr: Arrays, cfg: Config, warmup=1000, samples=1000, chains=4, seed=0):
    mcmc = MCMC(
        NUTS(model, init_strategy=init_to_median, target_accept_prob=0.95),
        num_warmup=warmup,
        num_samples=samples,
        num_chains=chains,
        progress_bar=False,
    )
    mcmc.run(jax.random.PRNGKey(seed), arr=arr, cfg=cfg, extra_fields=("diverging",))
    by_chain = {k: np.asarray(v) for k, v in mcmc.get_samples(group_by_chain=True).items()}
    keep = {k: v for k, v in by_chain.items() if k in KEEP}
    summary = az.summary(az.from_dict({"posterior": keep}), round_to="none")
    diag = {
        "max_r_hat": float(np.nanmax(summary["r_hat"])),
        "min_ess_bulk": float(np.nanmin(summary["ess_bulk"])),
        "divergences": int(np.asarray(mcmc.get_extra_fields()["diverging"]).sum()),
    }
    flat = {k: v.reshape(v.shape[0] * v.shape[1], *v.shape[2:]) for k, v in by_chain.items()}
    flat["_summary"] = summary
    return flat, diag


def quantile_table(data: tdata.WeeklyData, comp: dict) -> pl.DataFrame:
    cols = {"week": data.weeks, "y": data.y}
    for name, draws in comp.items():
        for q in (5, 50, 95):
            cols[f"{name}_q{q:02d}"] = np.percentile(draws, q, axis=0)
    return pl.DataFrame(cols)


def event_table(samples: dict, data: tdata.WeeklyData) -> pl.DataFrame:
    rows = []
    for name in ("delta", "kappa"):
        if name not in samples or samples[name].shape[1] == 0:
            continue
        for i, e in enumerate(data.events):
            d = samples[name][:, i]
            q = np.quantile(d, [0.05, 0.5, 0.95])
            rows.append(
                {
                    "target": data.target,
                    "event": e.id,
                    "date": e.date,
                    "effect_on": "level" if name == "delta" else "beta",
                    "q05": q[0],
                    "q50": q[1],
                    "q95": q[2],
                    "p_positive": float((d > 0).mean()),
                }
            )
    return pl.DataFrame(rows)


def fit_target(target: str, args) -> dict:
    data = tdata.build(**TARGETS[target])
    cfg = Config.for_target(data)
    arr = Arrays.of(data)
    started = time.perf_counter()
    samples, diag = run_nuts(arr, cfg, args.warmup, args.samples, args.chains, args.seed)
    runtime = time.perf_counter() - started
    out = results_dir(target)
    out.mkdir(parents=True, exist_ok=True)
    summary = samples.pop("_summary")
    summary.reset_index(names="parameter").to_csv(out / "summary.csv", index=False)
    quantile_table(data, components(samples, arr, cfg)).write_parquet(out / "components.parquet")
    events = event_table(samples, data)
    events.write_csv(out / "events.csv")
    meta = {
        "target": target,
        "first_week": str(data.weeks[0]),
        "last_week": str(data.weeks[-1]),
        "n_weeks": len(data.y),
        "events": [e.id for e in data.events],
        "priors": cfg.priors.__dict__,
        "runtime_seconds": round(runtime, 1),
        "diagnostics": diag,
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str) + "\n")
    print(f"{target}: {runtime:.0f} s, {diag}")
    with pl.Config(tbl_rows=-1, float_precision=3, tbl_width_chars=140):
        print(events.drop("target", "date"))
    return {"samples": samples, "data": data, "diag": diag}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", action="append", choices=TARGETS)
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--samples", type=int, default=1000)
    parser.add_argument("--chains", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    open_targets = [t for t in TARGETS if TARGETS[t]["zone"] not in LOCAL_ZONES]
    for target in args.only or open_targets:
        fit_target(target, args)


if __name__ == "__main__":
    main()
