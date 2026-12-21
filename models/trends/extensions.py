"""Do net export and snow add anything to the trend model? One comparison per Norwegian zone.

    uv run python -m models.trends.extensions                     # all five zones
    uv run python -m models.trends.extensions --only NO2

Variants of v4 for each zone, with the zone's own filling and Germany as reference:

- base:    v4 without snow and net export
- same:    + psi * net export in the same week. Price and flow come out of the same auction,
           so psi says how they move together, not what export does to the price.
- lagged:  + psi * mean net export of the four weeks before, which is known in advance.
- snow:    + zeta * snow, soil and ground water minus normal. Known in advance like the filling.
           This is what fit.py uses for the Norwegian zones (approved by August 2026-12-21).

Each variant is fitted up to ``--train-until`` and scored on the later weeks (one-step log
score of the price in EUR/MWh, as in check.py), and then fitted on all weeks for psi, beta and
theta. Writes results/local/trends/ext_<zone>_<variants>.json and the components on all weeks,
since four of the five zones use prices that may not be published.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json

import numpy as np

from models.trends import data as tdata
from models.trends.check import _random_walk, jacobian
from models.trends.fit import LOCAL_RESULTS, TARGETS, quantile_table, run_nuts
from models.trends.model import Arrays, Config, components, one_step_log_density

VARIANTS = {
    "base": {},
    "same": {"flow": "same"},
    "lagged": {"flow": "lagged"},
    "snow": {"snow": True},
}


def interval(draws: np.ndarray) -> list[float]:
    return [round(float(q), 3) for q in np.quantile(draws, [0.05, 0.5, 0.95])]


def score(data: tdata.WeeklyData, train_until: dt.date, args) -> np.ndarray:
    """Log score per test week, after fitting on the weeks up to ``train_until``."""
    train = data.weeks <= np.datetime64(train_until)
    train_data = data.subset(train)
    cfg = Config.for_target(train_data)
    known = [data.events.index(e) for e in train_data.events]
    full = dataclasses.replace(data, steps=data.steps[:, known], events=train_data.events)
    samples, _ = run_nuts(Arrays.of(train_data), cfg, args.warmup, args.samples, args.chains)
    samples.pop("_summary")
    lpd = one_step_log_density(samples, Arrays.of(full), cfg) + jacobian(full, 1.0)
    return np.asarray(lpd)[~train]


def compare(zone: str, table, args) -> dict:
    build = TARGETS[f"level {zone}"] | {"snow": False}  # each variant adds its own terms
    out, scores = {}, {}
    for name in ["base", *args.variant]:
        data = tdata.build(**build | VARIANTS[name], table=table)
        scores[name] = score(data, args.train_until, args)
        cfg, arr = Config.for_target(data), Arrays.of(data)
        samples, diag = run_nuts(arr, cfg, args.warmup, args.samples, args.chains)
        samples.pop("_summary")
        comp = components(samples, arr, cfg)
        LOCAL_RESULTS.mkdir(parents=True, exist_ok=True)
        quantile_table(data, comp).write_parquet(LOCAL_RESULTS / f"ext_{zone}_{name}.parquet")
        out[name] = {
            "test_log_score": round(float(scores[name].sum()), 1),
            **{k: interval(samples[k]) for k in ("theta", "psi", "zeta", "phi") if k in samples},
            "beta_last_year": interval(comp["beta"][:, -52:].mean(axis=1)),
            "beta_2015_2019": interval(comp["beta"][:, :260].mean(axis=1)),
            "diagnostics": diag,
        }
    train = data.weeks <= np.datetime64(args.train_until)
    out["random_walk"] = round(
        float(np.asarray(_random_walk(data, train, 1.0, "level"))[~train].sum()), 1
    )
    for name in args.variant:
        diff = scores[name] - scores["base"]
        out[name]["gain"] = round(float(diff.sum()), 1)
        # Standard error of the summed gain, treating the weeks as independent.
        out[name]["gain_se"] = round(float(diff.std() * np.sqrt(len(diff))), 1)
    out["n_test_weeks"] = int((~train).sum())
    (LOCAL_RESULTS / f"ext_{zone}_{'-'.join(args.variant)}.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    print(zone, json.dumps(out), flush=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", action="append", choices=tdata.NORWAY)
    parser.add_argument("--variant", action="append", choices=[v for v in VARIANTS if v != "base"])
    parser.add_argument("--train-until", type=dt.date.fromisoformat, default=dt.date(2023, 12, 31))
    parser.add_argument("--warmup", type=int, default=500)
    parser.add_argument("--samples", type=int, default=500)
    parser.add_argument("--chains", type=int, default=4)
    args = parser.parse_args()
    args.variant = args.variant or [v for v in VARIANTS if v != "base"]
    table = tdata.weekly_table()
    for zone in args.only or tdata.NORWAY:
        compare(zone, table, args)


if __name__ == "__main__":
    main()
