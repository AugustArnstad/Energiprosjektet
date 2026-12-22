"""Sanity checks: PyPSA against the fast solver, signs, energy balance, before/after flow-based.

uv run --with pypsa --with highspy --with "netcdf4<1.7.4" python check.py
"""

import time

import fast
import numpy as np
from model import WATER, Base, Scenario, solve_pypsa

import data

CASES = {
    "as it was": Scenario(),
    "NordLink closed": Scenario(nordlink=0),
    "NSL max 1100": Scenario(nsl=1100),
    "NSL closed": Scenario(nsl=0),
    "both closed": Scenario(nordlink=0, nsl=0),
    "water -10 pp": Scenario(water=-0.1),
    "water +10 pp": Scenario(water=0.1),
    "wind -20 %": Scenario(wind=-0.2),
    "wind +20 %": Scenario(wind=0.2),
    "load -5 %": Scenario(load=-0.05),
    "load +5 %": Scenario(load=0.05),
}
PERIODS = {
    "Jan-Oct 2024 (before flow-based)": ("2024-01-01", "2024-10-28"),
    "Jan-Oct 2025 (after)": ("2025-01-01", "2025-10-28"),
    "2025": ("2025-01-01", "2026-01-01"),
    "last 52 weeks": ("2025-12-15", "2026-12-14"),
}


def main():
    names, cases = list(CASES), list(CASES.values())
    for period, dates in PERIODS.items():
        b = Base(*dates)
        runs = {k: fast.run(b, cases, w) for k, w in WATER.items()}
        print(f"\n== {period}: NO2 {b.price.mean():.1f}, DE {b.c['p_DE'].mean():.1f} EUR/MWh.",
              f"slope {1e5 * b.k_hour:.1f} %/GW, DE {1e3 * b.slope_de.mean():.1f} EUR/GW,",
              f"DE curve R2 {b.r2_de:.2f}")  # fmt: skip
        for i, name in enumerate(names):
            e = [100 * (r["NO2"][i] - b.price).mean() / b.price.mean() for r in runs.values()]
            r = runs["main"]
            de = (r["DE"][i] - b.c["p_DE"]).mean()
            print(f"  {name:16s} NO2 {e[0]:6.1f} {e[1]:6.1f} {e[2]:6.1f} %   DE {de:6.2f}"
                  f"   water at end {r['stored'][i][-1]:6.2f} TWh")  # fmt: skip
        r = runs["main"]
        # hydro change = change in extra load + change in net export, every hour
        worst = 0.0
        for i, s in enumerate(cases):
            dx = sum(r[f"x_{z}"][i] - b.fixed[z] for z in data.CABLES)
            extra = s.load * 0.63 * b.c["load_NO"]
            worst = max(worst, abs((r["hydro"][i] - dx - extra).sum()) / 1e6)
        print(f"  energy balance: largest yearly gap {worst:.3f} TWh")
        if period != "2025":
            continue
        for name in ("as it was", "both closed", "water -10 pp", "wind -20 %", "load +5 %"):
            i, t0 = names.index(name), time.time()
            q = solve_pypsa(b, cases[i], r["shift"][i])
            m = [np.bincount(b.month, v) / np.bincount(b.month) for v in (q["NO2"], r["NO2"][i])]
            flows = max(abs(q[f"x_{z}"].sum() - r[f"x_{z}"][i].sum()) / 1e6 for z in data.CABLES)
            print(f"  PyPSA {name:14s} mean {q['NO2'].mean():6.2f} fast {r['NO2'][i].mean():6.2f},",
                  f"largest month gap {np.abs(m[0] - m[1]).max():.2f} EUR/MWh, largest cable gap",
                  f"{flows:.2f} TWh, hydro {(q['hydro'] - r['hydro'][i]).sum() / 1e6:.2f} TWh,",
                  f"{time.time() - t0:.0f} s", flush=True)  # fmt: skip


if __name__ == "__main__":
    main()
