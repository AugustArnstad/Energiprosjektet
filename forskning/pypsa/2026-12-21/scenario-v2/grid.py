"""Run every combination of the switches and write one JSON file per base period.

    SCENARIO_REPO=<repo> uv run --project $SCENARIO_REPO python grid.py [period ...]

Prices are published in øre/kWh: the observed price is the open one from Hva koster strømmen.no,
and the change from the model is converted with the exchange rate of the same source.
"""

import datetime as dt
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import polars as pl
from model import WATER, Base, Scenario, prepare, run

import data

HERE = Path(__file__).parent
PERIODS = {"2025": dt.date(2024, 12, 30), "siste52": dt.date(2025, 12, 15)}
AXES = {
    "nordlink": (1400, 700, 0),
    "nsl": (1449, 1100, 700, 0),
    "water": (0.0, -0.1, -0.05, 0.05, 0.1),
    "wind": (0.0, -0.2, 0.2),
    "load": (0.0, -0.1, -0.05, 0.05, 0.1),
}  # first value = as it was
SEA = ("NO2-DE", "NO2-GB", "NO2-NL", "NO2-DK1")
# Positive = out of Norway. Swedish and Finnish borders together
EAST = ("NO1-SE3", "NO3-SE2", "NO4-SE1", "NO4-SE2", "NO4-FI")
STOCKS = (("NO1", "NO2", "NO5"), ("NO3", "NO4"))


def observed(b: Base):
    """Monthly and yearly price in øre/kWh, and øre/kWh per EUR/MWh in each month."""
    p = pl.concat([pl.read_parquet(f) for f in sorted((data.REPO / "data/processed/prices_no").glob("*.parquet"))])
    t = pl.DataFrame({"time_utc": b.c["t"]}).with_columns(
        month=pl.col("time_utc").dt.convert_time_zone("Europe/Oslo").dt.strftime("%Y-%m")
    )
    wide = t.join(p.pivot(on="zone", index="time_utc", values="ore_kwh"), on="time_utc", how="left")
    ore = wide.select(data.NO).interpolate().to_numpy().T
    rate = p.filter(pl.col("eur_mwh") > 20).with_columns(r=pl.col("ore_kwh") / pl.col("eur_mwh"))
    rate = t.join(rate.group_by("time_utc").agg(pl.col("r").median()), on="time_utc", how="left")
    rate = rate.group_by("month").agg(pl.col("r").median())
    month = t.join(rate, on="month", how="left", maintain_order="left")
    names = month["month"].to_list()
    # A few hours of a month at the ends of the period go to the neighbouring month
    count = {m: names.count(m) for m in dict.fromkeys(names)}
    keep = [m for m, n in count.items() if n >= 200]
    names = [m if m in keep else (keep[0] if m < keep[0] else keep[-1]) for m in names]
    idx = np.array([keep.index(m) for m in names])
    return ore, month["r"].to_numpy(), idx, keep


def contents(b: Base):
    """Observed content at the end of each week per stock, and its limits since 1995 (TWh)."""
    d = pl.read_parquet(data.REPO / "data/processed/nve_reservoir.parquet")
    out = []
    ends = [b.c["t"][0].date() + dt.timedelta(days=7 * (i + 1)) for i in range(b.weeks)]
    for zones in STOCKS:
        s = d.filter(pl.col("area").is_in(zones)).group_by(date="week_end").agg(
            twh=pl.col("filling_twh").sum(), cap=pl.col("capacity_twh").sum(), n=pl.len()
        ).filter(pl.col("n") == len(zones)).sort("date")  # fmt: skip
        x = np.interp(np.array(ends, "datetime64[D]").astype(int), s["date"].to_numpy().astype("datetime64[D]").astype(int), s["twh"])
        out.append((x, s["cap"][-1], s["twh"].min()))
    return out


def main():
    for name in sys.argv[1:] or PERIODS:
        began = time.time()
        b = Base(PERIODS[name])
        ore, rate, idx, months = observed(b)
        hours = np.bincount(idx)
        monthly = lambda x: np.array([np.bincount(idx, v) / hours for v in x])  # noqa: E731
        stock = contents(b)
        border = {n: i for i, n in enumerate(data.BORDERS)}
        sea, east = [border[n] for n in SEA], [border[n] for n in EAST]
        ready = {k: prepare(b, w) for k, w in WATER.items()}
        rows, worst = [], 0.0
        for combo in itertools.product(*AXES.values()):
            s = Scenario(**dict(zip(AXES, combo, strict=True)))
            p, y, x, w, flag, de = [], [], [], [], 0, 0.0
            for k, water in WATER.items():
                r = run(b, s, water, ready[k])
                worst = max(worst, r["err"].max(), r["gap"].max())
                d = r["d"].T[:5] * rate
                p.append(monthly(d))
                y.append(d.mean(1))
                net = r["x"].sum(0) / 1e6
                x.append([*net[sea], net[east].sum()])
                w.append(r["stock"][-1, :2])
                if k == "main":
                    de = r["d"][:, 7].mean()
                    for i, (seen, cap, low) in enumerate(stock):
                        v = seen + r["stock"][:, i]
                        flag |= (1 if v.max() > cap else 0) | (2 if v.min() < min(low, seen.min()) - 0.1 else 0)
            p, y, x, w = (np.array(v) for v in (p, y, x, w))
            band = lambda v, m=1: np.rint(m * np.array([v[1], v.min(0), v.max(0)])).astype(int).tolist()  # noqa: E731
            rows.append([band(p), band(y, 10), round(float(de), 1), band(x, 10), band(w, 10), flag])
        out = {
            "period": [str(b.c["t"][0].date()), str(b.c["t"][-1].date())],
            "axes": {k: list(v) for k, v in AXES.items()},
            "zones": list(data.NO), "months": months,
            "price": monthly(ore).round(1).tolist(), "price_year": ore.mean(1).round(1).tolist(),
            "german_year": round(float(b.price[7].mean()), 1),
            "net": [round(float(v), 1) for v in [*(b.x0[sea].sum(1) / 1e6), b.x0[east].sum() / 1e6]],
            "rows": rows,
        }  # fmt: skip
        path = HERE / f"scenarios_{name}.json"
        path.write_text(json.dumps(out, separators=(",", ":")))
        size = path.stat().st_size / 1e3
        print(f"{path.name} {len(rows)} rows, {size:.0f} kB, largest error {worst:.2f} MW, {time.time() - began:.0f} s", flush=True)


if __name__ == "__main__":
    main()
