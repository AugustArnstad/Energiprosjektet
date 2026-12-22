"""E2026-12-21-2: temperature as a driver for the NO2 level (v4 vs v4 + psi * T_t).

T_t = climatology - weekly mean of temp_NO2, scaled by sd(2015-2023): positive = colder.
T goes into the `gas` slot of WeeklyData, so its coefficient (named eta in v4) is psi.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import glob
import json
from pathlib import Path

import numpy as np
import polars as pl

from models.core.scoring import asinh_jacobian
from models.trends import data as tdata
from models.trends.fit import run_nuts
from models.trends.model import Arrays, Config, one_step_log_density

ROOT = Path(__file__).resolve().parents[3]
RUNS = Path(__file__).resolve().parent / "runs"
TRAIN_UNTIL = np.datetime64("2023-12-31")


def temperature_t(weeks: np.ndarray) -> np.ndarray:
    """Weekly T (positive = colder than normal), NaN for weeks without 7 days of data."""
    d = pl.concat(
        [pl.read_parquet(f) for f in sorted(glob.glob(str(ROOT / "data/processed/weather/*.parquet")))]
    ).filter(pl.col("series") == "temp_NO2")
    d = d.with_columns(
        week=pl.col("date").dt.truncate("1w"),
        iso_week=pl.col("date").dt.week(),
        year=pl.col("date").dt.iso_year(),
    )
    wk = (
        d.group_by("week")
        .agg(t=pl.col("value").mean(), n=pl.len(), iso_week=pl.col("iso_week").first(),
             year=pl.col("year").first())
        .filter(pl.col("n") == 7)
        .with_columns(iso_week=pl.when(pl.col("iso_week") == 53).then(52).otherwise(pl.col("iso_week")))
    )
    clim = (
        wk.filter(pl.col("year").is_between(1991, 2023))
        .group_by("iso_week").agg(clim=pl.col("t").mean())
    )
    wk = wk.join(clim, on="iso_week").with_columns(raw=pl.col("clim") - pl.col("t"))
    sd = wk.filter(pl.col("year").is_between(2015, 2023))["raw"].std()
    wk = wk.with_columns(T=pl.col("raw") / sd)
    m = dict(zip(wk["week"].to_list(), wk["T"].to_list(), strict=True))
    return np.array([m.get(w.astype("datetime64[D]").astype(dt.date), np.nan) for w in weeks])


def build(with_t: bool) -> tdata.WeeklyData:
    """NO2 level data; weeks without 7 temperature days are dropped from both models."""
    data = tdata.build("level", "NO2")
    T = temperature_t(data.weeks)
    ok = ~np.isnan(T)
    data = dataclasses.replace(data, gas=T)
    data = data.subset(ok)
    return data if with_t else dataclasses.replace(data, gas=None)


def _q(x, qs=(0.05, 0.5, 0.95)):
    return [float(v) for v in np.quantile(x, qs)]


def fit(run_id: str, with_t: bool, train_only: bool, seed: int, y_override=None,
        warmup=1000, samples=1000, chains=4, save_medians=False) -> dict:
    path = RUNS / f"{run_id}.json"
    if path.exists():
        return json.loads(path.read_text())
    data = build(with_t)
    if y_override is not None:
        data = dataclasses.replace(data, y=y_override)
    cfg = Config.for_target(data)
    train = data.weeks <= TRAIN_UNTIL
    fit_data = data.subset(train) if train_only else data
    s, diag = run_nuts(Arrays.of(fit_data), cfg, warmup, samples, chains, seed)
    s.pop("_summary")
    ids = [e.id for e in fit_data.events]
    out = {
        "run": run_id, "with_t": with_t, "train_only": train_only, "seed": seed, "diag": diag,
        "n_weeks": len(fit_data.y), "events": ids,
        "psi": _q(s["eta"]) if with_t else None,
        "psi_p_pos": float((s["eta"] > 0).mean()) if with_t else None,
        "theta": _q(s["theta"]),
        "delta": {i: _q(s["delta"][:, k]) for k, i in enumerate(ids)},
        "kappa": {i: _q(s["kappa"][:, k]) for k, i in enumerate(ids)},
    }
    if save_medians:
        out["median_params"] = {
            k: np.median(s[k], axis=0).tolist()
            for k in ("gamma", "phi", "sigma", "tau_level", "tau_beta", "theta", "delta", "kappa")
        } | ({"eta": float(np.median(s["eta"]))} if with_t else {})
    if train_only:
        full = dataclasses.replace(
            data,
            steps=data.steps[:, [data.events.index(e) for e in fit_data.events]],
            events=fit_data.events,
        )
        lpd = one_step_log_density(s, Arrays.of(full), cfg) + asinh_jacobian(full.y, 1.0)
        test = ~train
        years = full.weeks.astype("datetime64[Y]").astype(int) + 1970
        out["test_total"] = float(lpd[test].sum())
        out["test_by_year"] = {int(y): float(lpd[test & (years == y)].sum()) for y in (2024, 2025, 2026)}
        out["n_test"] = int(test.sum())
    RUNS.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(run_id, out["diag"], out.get("psi"), out["theta"], flush=True)
    return out
