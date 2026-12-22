"""Which scenarios are not solved? uv run python scan.py <period> <part> <parts>"""
import itertools, sys, time
import numpy as np
from grid import AXES, PERIODS
from model import WATER, Base, Scenario, prepare, run
name, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
b = Base(PERIODS[name]); ready = {k: prepare(b, w) for k, w in WATER.items()}
t = time.time(); n = bad = 0
for c in list(itertools.product(*AXES.values()))[part::parts]:
    for k, w in WATER.items():
        r = run(b, Scenario(**dict(zip(AXES, c, strict=True))), w, ready[k]); n += 1
        if r["err"].max() > 1 or r["gap"].max() > 1:
            bad += 1
            print(c, k, "err", r["err"].max().round(1), np.argmax(r["err"]), "gap", r["gap"].max().round(1), "weeks", np.flatnonzero((r["gap"] > 1) | (r["err"] > 1)), flush=True)
print(f"{n} runs, {bad} bad, {time.time() - t:.0f} s")
