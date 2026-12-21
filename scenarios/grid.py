"""Run every combination of the switches and write one JSON file per base period.

    uv run python -m scenarios.grid 2025        # about 12 minutes per period
    uv run python -m scenarios.grid siste52
    uv run python -m scenarios.grid --verify 15 # recompute a sample, compare with the site

Prices are published in øre/kWh: the observed price is the open one from Hva koster strømmen.no,
and the change from the model is converted with the exchange rate of the same source.
"""

import argparse
import datetime as dt
import itertools
import json
import time

import numpy as np
import polars as pl

from scenarios import data
from scenarios.model import WATER, Base, Scenario, prepare, run

OUT = data.ROOT / "site" / "utkast" / "scenario"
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
    p = pl.concat(
        [
            pl.read_parquet(f)
            for f in sorted((data.ROOT / "data/processed/prices_no").glob("*.parquet"))
        ]
    )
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
    d = pl.read_parquet(data.ROOT / "data/processed/nve_reservoir.parquet")
    out = []
    ends = [b.c["t"][0].date() + dt.timedelta(days=7 * (i + 1)) for i in range(b.weeks)]
    for zones in STOCKS:
        s = d.filter(pl.col("area").is_in(zones)).group_by(date="week_end").agg(
            twh=pl.col("filling_twh").sum(), cap=pl.col("capacity_twh").sum(), n=pl.len()
        ).filter(pl.col("n") == len(zones)).sort("date")  # fmt: skip
        x = np.interp(
            np.array(ends, "datetime64[D]").astype(int),
            s["date"].to_numpy().astype("datetime64[D]").astype(int),
            s["twh"],
        )
        out.append((x, s["cap"][-1], s["twh"].min()))
    return out


def triple(v: np.ndarray, factor: float = 1) -> list:
    """[main, lowest, highest] over the three water variants, as whole numbers."""
    return np.rint(factor * np.array([v[1], v.min(0), v.max(0)])).astype(int).tolist()


class Period:
    """One base period: the observed year, and the answer to any scenario in it."""

    def __init__(self, name: str):
        self.base = Base(PERIODS[name])
        self.ore, self.rate, self.month, self.months = observed(self.base)
        self.stock = contents(self.base)
        self.ready = {k: prepare(self.base, w) for k, w in WATER.items()}
        border = {n: i for i, n in enumerate(data.BORDERS)}
        self.sea, self.east = [border[n] for n in SEA], [border[n] for n in EAST]
        self.worst = 0.0  # largest hour or week that does not balance, MW

    def monthly(self, x: np.ndarray) -> np.ndarray:
        hours = np.bincount(self.month)
        return np.array([np.bincount(self.month, v) / hours for v in x])

    def row(self, scenario: Scenario) -> list:
        """Changes in øre/kWh and TWh, in the order that scenario.js expects."""
        p, y, x, w, flag, german = [], [], [], [], 0, 0.0
        for k, water in WATER.items():
            r = run(self.base, scenario, water, self.ready[k])
            self.worst = max(self.worst, r["err"].max(), r["gap"].max())
            d = r["d"].T[:5] * self.rate
            p.append(self.monthly(d))
            y.append(d.mean(1))
            net = r["x"].sum(0) / 1e6
            x.append([*net[self.sea], net[self.east].sum()])
            w.append(r["stock"][-1, :2])
            if k == "main":
                german = r["d"][:, 7].mean()
                for i, (seen, cap, low) in enumerate(self.stock):
                    v = seen + r["stock"][:, i]
                    flag |= 1 if v.max() > cap else 0
                    flag |= 2 if v.min() < min(low, seen.min()) - 0.1 else 0
        p, y, x, w = (np.array(v) for v in (p, y, x, w))
        change = round(float(german), 1)
        return [triple(p), triple(y, 10), change, triple(x, 10), triple(w, 10), flag]

    def file(self, rows: list) -> dict:
        b = self.base
        net = [*(b.x0[self.sea].sum(1) / 1e6), b.x0[self.east].sum() / 1e6]
        return {
            "period": [str(b.c["t"][0].date()), str(b.c["t"][-1].date())],
            "axes": {k: list(v) for k, v in AXES.items()},
            "zones": list(data.NO),
            "months": self.months,
            "price": self.monthly(self.ore).round(1).tolist(),
            "price_year": self.ore.mean(1).round(1).tolist(),
            "german_year": round(float(b.price[7].mean()), 1),
            "net": [round(float(v), 1) for v in net],
            "rows": rows,
        }


def combinations() -> list[Scenario]:
    return [Scenario(**dict(zip(AXES, c, strict=True))) for c in itertools.product(*AXES.values())]


def flat(row: list) -> np.ndarray:
    return np.concatenate([np.ravel(v) for v in row])


def verify(name: str, n: int) -> None:
    """Recompute ``n`` random scenarios and compare them with the file on the site."""
    stored = json.loads((OUT / f"scenarios_{name}.json").read_text())
    period, scenarios = Period(name), combinations()
    head = {k: v for k, v in period.file([]).items() if k != "rows"}
    differs = [k for k, v in head.items() if v != stored[k]]
    chosen = np.random.default_rng(0).choice(len(scenarios), n, replace=False)
    gap = [np.abs(flat(period.row(scenarios[i])) - flat(stored["rows"][i])).max() for i in chosen]
    print(
        f"{name}: {n} of {len(scenarios)} scenarios, largest difference {max(gap):g} "
        f"(in stored units); base values that differ: {differs or 'none'}",
        flush=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("period", nargs="*", help=f"from {list(PERIODS)}; default: all")
    parser.add_argument("--verify", type=int, metavar="N", help="only check N random scenarios")
    args = parser.parse_args()
    for name in args.period or PERIODS:
        began = time.time()
        if args.verify:
            verify(name, args.verify)
            continue
        period = Period(name)
        rows = [period.row(s) for s in combinations()]
        path = OUT / f"scenarios_{name}.json"
        path.write_text(json.dumps(period.file(rows), separators=(",", ":")) + "\n")
        print(
            f"{path.name}: {len(rows)} scenarios, largest error {period.worst:.2f} MW, "
            f"{time.time() - began:.0f} s",
            flush=True,
        )


if __name__ == "__main__":
    main()
