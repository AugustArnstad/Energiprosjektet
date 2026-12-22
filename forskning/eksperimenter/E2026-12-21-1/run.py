"""E2026-12-21-1, part A: do the NordLink and Viking Link steps (level NO2) meet the rule?

    uv run python forskning/eksperimenter/E2026-12-21-1/run.py --worker 0 --workers 2
    uv run python forskning/eksperimenter/E2026-12-21-1/run.py --summarise

Every fit is saved when finished (runs/<name>.json, gas runs in .cache/), and skipped if it
exists. Uses models.trends as it is; nothing in models/ is changed. Gas numbers are local only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import time
from pathlib import Path

import numpy as np

from models.trends import data as tdata
from models.trends.fit import TARGETS, run_nuts
from models.trends.model import Arrays, Config

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
CACHE = HERE / ".cache"  # gitignored? gas numbers must stay here
TARGET = "level NO2"
REAL = {"NordLink": "nordlink-provedrift", "Viking Link": "viking-link-drift"}

PLACEBO = [dt.date(2015, 10, 1)]
PLACEBO += [dt.date(y, m, 1) for y in (2016, 2017, 2018, 2019) for m in (1, 4, 7, 10)]
PLACEBO += [dt.date(2020, 1, 1), dt.date(2020, 4, 1), dt.date(2026, 4, 15)]
DESCRIPTIVE = [dt.date(2021, 5, 6), dt.date(2024, 5, 30), dt.date(2025, 4, 16)]
DATING = {  # competing step 13 weeks before / after the real event
    "nordlink": [dt.date(2020, 9, 9), dt.date(2021, 3, 10)],
    "vikinglink": [dt.date(2023, 9, 29), dt.date(2024, 3, 29)],
}


def run_list() -> list[dict]:
    runs = [dict(name="reference", extra=None, gas=False)]
    runs += [dict(name=f"placebo_{d}", extra=d, gas=False) for d in PLACEBO]
    runs += [dict(name=f"descriptive_{d}", extra=d, gas=False) for d in DESCRIPTIVE]
    runs += [dict(name="gas", extra=None, gas=True)]
    for key, ds in DATING.items():
        runs += [dict(name=f"dating_{key}_{d}", extra=d, gas=False) for d in ds]
    return runs


def path_of(r: dict) -> Path:
    return (CACHE if r["gas"] else RUNS) / f"{r['name']}.json"


def table(samples: dict, events: list[tdata.Event]) -> dict:
    out = {}
    for name in ("delta", "kappa"):
        q = np.quantile(samples[name], [0.05, 0.5, 0.95], axis=0)
        for i, e in enumerate(events):
            out.setdefault(e.id, {})[name] = [float(q[0, i]), float(q[1, i]), float(q[2, i])]
    return out


def one_fit(r: dict) -> dict:
    real = tdata.load_events()
    fake = None
    events = real
    if r["extra"] is not None:
        fake = tdata.Event(f"extra-{r['extra']}", r["extra"], "extra")
        events = [*real, fake]
    data = tdata.build(**TARGETS[TARGET], events=events, gas=r["gas"])
    cfg = Config.for_target(data)
    arr = Arrays.of(data)
    ids = [e.id for e in data.events]
    if fake is not None and fake.id not in ids:
        raise RuntimeError(f"{fake.id} was merged or dropped: {ids}")
    attempts = []
    for seed, n in ((0, 1000), (1, 2000)):
        t0 = time.perf_counter()
        samples, diag = run_nuts(arr, cfg, n, n, 4, seed)
        diag["seconds"] = round(time.perf_counter() - t0, 1)
        diag["seed"], diag["draws"] = seed, n
        diag["ok"] = (
            diag["max_r_hat"] <= 1.01 and diag["min_ess_bulk"] >= 400 and diag["divergences"] == 0
        )
        attempts.append(diag)
        if diag["ok"]:
            break
    res = {
        "run": r["name"],
        "extra": None if r["extra"] is None else str(r["extra"]),
        "gas": r["gas"],
        "events": table(samples, data.events),
        "attempts": attempts,
        "diag_ok": attempts[-1]["ok"],
    }
    if r["gas"]:
        res["eta"] = None  # gas coefficient is not reported
    return res


def work(worker: int, workers: int, only: str | None) -> None:
    RUNS.mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    todo = [r for r in run_list() if not path_of(r).exists()]
    if only:
        todo = [r for r in todo if r["name"].startswith(only)]
    for i, r in enumerate(todo):
        if i % workers != worker:
            continue
        res = one_fit(r)
        path_of(r).write_text(json.dumps(res, indent=1) + "\n")
        print(r["name"], res["attempts"][-1], flush=True)


def load(r: dict) -> dict | None:
    p = path_of(r)
    return json.loads(p.read_text()) if p.exists() else None


def excludes0(iv: list[float]) -> bool:
    return iv[0] > 0 or iv[2] < 0


def summarise() -> dict:
    by = {r["name"]: load(r) for r in run_list()}
    ref = by["reference"]
    out = {"steps": {}, "descriptive": {}, "dating": {}}
    for label, eid in REAL.items():
        d_ref = ref["events"][eid]["delta"]
        pl = [by[f"placebo_{d}"] for d in PLACEBO]
        # a placebo run with failed diagnostics counts as a hit (plan)
        hits = sum(1 for p in pl if (not p["diag_ok"]) or excludes0(p["events"][f"extra-{p['extra']}"]["delta"]))
        pmed = [abs(p["events"][f"extra-{p['extra']}"]["delta"][1]) for p in pl]
        a = hits <= 2
        b = excludes0(d_ref) and ref["diag_ok"]
        c = abs(d_ref[1]) > max(pmed)
        g = by["gas"]
        dg = g["events"][eid]["delta"]
        d = (
            g["diag_ok"]
            and excludes0(dg)
            and np.sign(dg[1]) == np.sign(d_ref[1])
            and abs(dg[1]) >= 0.5 * abs(d_ref[1])
        )
        out["steps"][label] = dict(
            ref=d_ref, kappa=ref["events"][eid]["kappa"], placebo_hits=hits, a=a, b=b, c=c, d=d,
            max_placebo_median=max(pmed), n_ranked_above=int(sum(m >= abs(d_ref[1]) for m in pmed)),
            holds=a and b and c and d, holds_without_c=a and b and d,
            gas_holds=d,
        )
    for d in DESCRIPTIVE:
        p = by[f"descriptive_{d}"]
        out["descriptive"][str(d)] = p["events"][f"extra-{d}"]["delta"] + [p["diag_ok"]]
    for label, eid in REAL.items():
        key = label.lower().replace(" ", "")
        rows = []
        for d in DATING[key]:
            p = by[f"dating_{key}_{d}"]
            rows.append(dict(date=str(d), real=p["events"][eid]["delta"],
                             comp=p["events"][f"extra-{d}"]["delta"], ok=p["diag_ok"]))
        out["dating"][label] = dict(
            runs=rows,
            samtidig=all(excludes0(r["real"]) and r["ok"] for r in rows)
            and not any(excludes0(r["comp"]) for r in rows),
        )
    out["placebo_table"] = {
        str(d): by[f"placebo_{d}"]["events"][f"extra-{d}"]["delta"] + [by[f"placebo_{d}"]["diag_ok"]]
        for d in PLACEBO
    }
    out["retries"] = [k for k, v in by.items() if len(v["attempts"]) > 1]
    out["seconds"] = round(sum(a["seconds"] for v in by.values() for a in v["attempts"]), 0)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--only")
    ap.add_argument("--summarise", action="store_true")
    a = ap.parse_args()
    if a.summarise:
        s = summarise()
        (HERE / "summary_local.json").write_text(json.dumps(s, indent=1, default=bool) + "\n")
        print(json.dumps({k: v for k, v in s.items() if k != "placebo_table"}, indent=1, default=bool))
    else:
        work(a.worker, a.workers, a.only)
