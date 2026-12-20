"""Checks for the trend model: out-of-sample variants, residuals and placebo events.

    uv run python -m models.trends.check --target "level NO2"

1. Variants, fitted up to --train-until and scored on the later weeks by the one-step
   log score of the *price in EUR/MWh* (the Jacobian of asinh(p / s) is added, so targets
   on different scales are comparable). Events after the training period are left out:
   a forecaster could not have known their effect.
2. Residuals of the chosen variant on all weeks: standardised one-step innovations should be
   roughly iid N(0, 1); we report lag-1 autocorrelation, kurtosis and the share beyond +-2.
3. Placebo events: fake dates at least half a year from every real event, added one at a
   time. With a calibrated model about 10 % of them get a 90 % interval excluding zero.

Writes results/trends/checks_<slug>.json.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json

import numpy as np

from models.trends import data as tdata
from models.trends.fit import RESULTS, TARGETS, run_nuts, slug
from models.trends.model import Arrays, Config, one_step_log_density, standardised_innovations

VARIANTS = {
    "asinh(p)": dict(),
    "asinh(p), robust": dict(robust=True),
    "asinh(p), robust, no events": dict(robust=True, events=False),
    "asinh(p), robust, fixed beta": dict(robust=True, time_varying_beta=False),
}
PLACEBO_DATES = [
    dt.date(y, m, 1)
    for y, m in [
        (2016, 6),
        (2017, 9),
        (2018, 11),
        (2019, 9),
        (2023, 5),
        (2023, 12),
        (2016, 2),
        (2018, 3),
    ]
]


def jacobian(data: tdata.WeeklyData, scale: float) -> np.ndarray:
    """log |dy/dp| for y = asinh(p / s): turns a density of y into a density of p."""
    p = scale * np.sinh(data.y)
    return -0.5 * np.log(p**2 + scale**2)


def score_variants(target: str, train_until: dt.date, args) -> dict:
    out = {}
    for name, v in VARIANTS.items():
        if target.startswith("coupling") and "price_scale" in v and v["price_scale"] != 1.0:
            continue
        build = TARGETS[target] | (
            {"price_scale": v.get("price_scale", 1.0)} if target.startswith("level") else {}
        )
        data = tdata.build(**build)
        cfg = Config.for_target(
            data,
            events=v.get("events", True),
            time_varying_beta=v.get("time_varying_beta", True),
            robust=v.get("robust", False),
        )
        if "tau_beta" in v:
            cfg = dataclasses.replace(
                cfg, priors=dataclasses.replace(cfg.priors, tau_beta=v["tau_beta"])
            )
        train = data.weeks <= np.datetime64(train_until)
        train_data = data.subset(train)
        # Score on all weeks with the training events only.
        full = dataclasses.replace(
            data,
            steps=data.steps[:, [data.events.index(e) for e in train_data.events]],
            events=train_data.events,
        )
        samples, diag = run_nuts(
            Arrays.of(train_data, cfg.events), cfg, args.warmup, args.samples, args.chains
        )
        samples.pop("_summary")
        lpd = one_step_log_density(samples, Arrays.of(full, cfg.events), cfg)
        if target.startswith("level"):
            lpd = lpd + jacobian(full, build.get("price_scale", 1.0))
        test = ~train
        rw = _random_walk(full, train, build.get("price_scale", 1.0), target)
        out[name] = {
            "test_log_score": round(float(lpd[test].sum()), 1),
            "random_walk": round(float(rw[test].sum()), 1),
            "divergences": diag["divergences"],
            "max_r_hat": round(diag["max_r_hat"], 4),
        }
        print(target, name, out[name])
    return out


def _random_walk(data, train, scale, target) -> np.ndarray:
    from scipy.stats import norm

    d = np.diff(data.y)
    sd = d[train[1:]].std()
    lpd = np.r_[np.nan, norm.logpdf(data.y[1:], data.y[:-1], sd)]
    return lpd + (jacobian(data, scale) if target.startswith("level") else 0)


def residuals(target: str, build: dict, cfg_kwargs: dict, args) -> dict:
    data = tdata.build(**build)
    cfg = Config.for_target(data, **cfg_kwargs)
    arr = Arrays.of(data, cfg.events)
    samples, _ = run_nuts(arr, cfg, args.warmup, args.samples, args.chains)
    samples.pop("_summary")
    median = {k: np.median(v, axis=0) for k, v in samples.items()}
    median.setdefault("theta", 0.0)
    e = np.asarray(standardised_innovations(median, arr, cfg))[13:]  # skip the burn-in
    out = {
        "lag1_autocorrelation": round(float(np.corrcoef(e[:-1], e[1:])[0, 1]), 3),
        "sd": round(float(e.std()), 3),
        "excess_kurtosis": round(float(((e - e.mean()) ** 4).mean() / e.var() ** 2 - 3), 2),
        "share_beyond_2sd": round(float((np.abs(e) > 2).mean()), 3),
        "largest": [
            (str(data.weeks[13 + i]), round(float(e[i]), 1)) for i in np.argsort(-np.abs(e))[:5]
        ],
    }
    print(target, "residuals", out)
    return out


def placebo(target: str, build: dict, cfg_kwargs: dict, args) -> dict:
    real = tdata.load_events()
    rows = []
    for d in PLACEBO_DATES:
        fake = tdata.Event(f"placebo-{d}", d, "placebo")
        data = tdata.build(**build, events=[*real, fake])
        cfg = Config.for_target(data, **cfg_kwargs)
        samples, _ = run_nuts(Arrays.of(data), cfg, args.warmup, args.samples, args.chains)
        i = [e.id for e in data.events].index(fake.id)
        res = {"date": str(d)}
        for name in ("delta", "kappa"):
            if name in samples and samples[name].shape[1]:
                lo, hi = np.quantile(samples[name][:, i], [0.05, 0.95])
                res[name] = [round(float(lo), 3), round(float(hi), 3)]
                res[f"{name}_excludes_0"] = bool(lo > 0 or hi < 0)
        rows.append(res)
        print(target, "placebo", res)
    flags = [r[k] for r in rows for k in r if k.endswith("excludes_0")]
    return {"share_excluding_zero": round(float(np.mean(flags)), 3), "runs": rows}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--target", choices=TARGETS, default="level NO2")
    parser.add_argument("--train-until", type=dt.date.fromisoformat, default=dt.date(2023, 12, 31))
    parser.add_argument("--price-scale", type=float, default=1.0)
    parser.add_argument("--skip", action="append", default=[], choices=["variants", "placebo"])
    parser.add_argument("--warmup", type=int, default=500)
    parser.add_argument("--samples", type=int, default=500)
    parser.add_argument("--chains", type=int, default=4)
    args = parser.parse_args()

    build = TARGETS[args.target] | (
        {"price_scale": args.price_scale} if args.target.startswith("level") else {}
    )
    report = {"target": args.target, "train_until": str(args.train_until), "build": build}
    if "variants" not in args.skip:
        report["variants"] = score_variants(args.target, args.train_until, args)
    report["residuals"] = residuals(args.target, build, {}, args)
    if "placebo" not in args.skip:
        report["placebo"] = placebo(args.target, build, {}, args)
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / f"checks_{slug(args.target)}.json"
    path.write_text(json.dumps(report, indent=2, default=str) + "\n")
    print(f"Written to {path}")


if __name__ == "__main__":
    main()
