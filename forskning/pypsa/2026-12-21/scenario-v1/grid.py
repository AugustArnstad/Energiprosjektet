"""Run every combination of the switches and write one JSON file per base period.

    uv run --with pypsa --with highspy --with "netcdf4<1.7.4" python grid.py

Finished batches are kept in cache/batches/, so the run can be stopped and resumed.
"""

import itertools
import json
import os
import sys
import time
from multiprocessing import get_context
from pathlib import Path

import fast
import numpy as np
from model import WATER, Base, Scenario

import data

HERE = Path(__file__).parent
BATCHES = HERE / "cache" / "batches"
PERIODS = {
    "2025": ("2025-01-01", "2026-01-01"),
    "siste52": ("2025-12-15", "2026-12-14"),
}
AXES = {
    "nordlink": (1400, 700, 0),
    "nsl": (1449, 1100, 700, 0),
    "water": (0.0, -0.1, -0.05, 0.05, 0.1),
    "wind": (0.0, -0.2, -0.1, 0.1, 0.2),
    "load": (0.0, -0.1, -0.05, 0.05, 0.1),
}  # first value = as it was
SIZE = 25
_base = {}


def monthly(b, x):
    n = np.bincount(b.month)
    return np.array([np.bincount(b.month, row) / n for row in np.atleast_2d(x)])


def batch(job):
    period, start = job
    path = BATCHES / f"{period}_{start:05d}.json"
    if path.exists():
        return
    if period not in _base:
        _base[period] = Base(*PERIODS[period])
    b = _base[period]
    combos = list(itertools.product(*AXES.values()))[start : start + SIZE]
    scenarios = [Scenario(**dict(zip(AXES, c, strict=True))) for c in combos]
    runs = [fast.run(b, scenarios, WATER[k]) for k in ("low", "main", "high")]
    price = np.array([monthly(b, r["NO2"] - b.price) for r in runs])
    net = np.array([[r[f"x_{z}"].sum(1) / 1e6 for z in data.CABLES] for r in runs])
    end = np.array([r["stored"][:, -1] for r in runs])
    content = np.array([r["stored"] + b.stored for r in runs])
    year = np.array([(r["NO2"] - b.price).mean(1) for r in runs])
    german = np.array([(r["DE"] - b.c["p_DE"]).mean(1) for r in runs])
    rows = []
    for i in range(len(combos)):
        rows.append(
            {
                "p": np.rint(10 * price[:, i]).astype(int).tolist(),  # 0.1 EUR/MWh, low/main/high
                "y": np.rint(10 * year[:, i]).astype(int).tolist(),
                "d": int(np.rint(10 * german[1, i])),
                "x": np.rint(10 * net[:, :, i]).astype(int).tolist(),  # 0.1 TWh per cable
                "w": np.rint(10 * end[:, i]).astype(int).tolist(),  # 0.1 TWh at the end
                # 1 = the reservoirs would run over, 2 = lower than ever observed
                "f": int((content[:, i].max(1) > b.full).any())
                + 2 * int((content[:, i].min(1) < min(b.lowest, b.stored.min() - 0.1)).any()),
            }
        )
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows))
    tmp.rename(path)


def main():
    BATCHES.mkdir(parents=True, exist_ok=True)
    total = int(np.prod([len(v) for v in AXES.values()]))
    periods = sys.argv[1:] or list(PERIODS)
    jobs = [(p, i) for p in periods for i in range(0, total, SIZE)]
    started = time.time()
    with get_context("spawn").Pool(3) as pool:
        for i, _ in enumerate(pool.imap_unordered(batch, jobs), 1):
            if i % 10 == 0:
                print(f"{i}/{len(jobs)} batches, {time.time() - started:.0f} s", flush=True)
    for p in periods:
        b = Base(*PERIODS[p])
        rows = []
        for i in range(0, total, SIZE):
            rows += json.loads((BATCHES / f"{p}_{i:05d}.json").read_text())
        first = b.t.dt.convert_time_zone("Europe/Oslo").dt.strftime("%Y-%m").to_list()
        months = [first[np.flatnonzero(b.month == m)[len(np.flatnonzero(b.month == m)) // 2]]
                  for m in range(b.month.max() + 1)]  # fmt: skip
        out = {
            "period": PERIODS[p],
            "axes": {k: list(v) for k, v in AXES.items()},
            "months": months,
            "price": monthly(b, b.price)[0].round(1).tolist(),
            "price_year": round(float(b.price.mean()), 1),
            "german_year": round(float(b.c["p_DE"].mean()), 1),
            "cables": list(data.CABLES),
            "net": [round(b.c[f"x_{z}"].sum() / 1e6, 1) for z in data.CABLES],
            "water_end": round(float(b.stored[-1]), 1),
            "rows": [[r["p"], r["y"], r["d"], r["x"], r["w"], r["f"]] for r in rows],
        }
        path = HERE / f"scenarios_{p}.json"
        path.write_text(json.dumps(out, separators=(",", ":")))
        print(path.name, round(os.path.getsize(path) / 1e3), "kB", flush=True)


if __name__ == "__main__":
    main()
