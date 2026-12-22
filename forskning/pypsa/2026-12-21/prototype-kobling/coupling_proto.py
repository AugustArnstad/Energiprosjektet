"""Smallest v4-PyPSA coupling: NO2 hydro as a water value curve, neighbours as OBSERVED prices.

NOT A RESULT. Capacities marked ASSUMPTION are placeholders. Neighbour prices as inputs means no
gas or CO2 price and no ENTSO-E data are needed. NO1/NO5 exchange is left out.

Per week w: water value curve = level_w * exp(s * z), z evenly spread on [-1, 1].
level_w is set so the weekly mean price equals the observed one (so the price is NOT a test);
s is fitted to the share of uncongested hours in 2023; the shares in 2024 are the test.

    uv run --with pypsa --with highspy --with "netcdf4<1.7.4" python \
        forskning/pypsa/2026-12-21/prototype-kobling/coupling_proto.py
"""

import logging
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl
import pypsa

logging.disable(logging.WARNING)
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[4]
HOURLY = ROOT / "data" / "processed" / "prices" / "hourly" / "*.parquet"

ZONES = ("DE", "NL", "DK1")
CAP = np.array([1400.0, 700.0, 1700.0])  # MW, Statnett (see kobling.md)
LOSS = np.array([0.031, 0.032, 0.029])  # NL 3.2 % sourced; DE, DK1 read off the price ratios
LOAD = 4200.0  # MW, NVE: 703 GWh in week 44 2024; flat profile is an ASSUMPTION
NSL = 1400.0  # MW export every hour: ASSUMPTION (no open GB price)
P_HYDRO = 10000.0  # MW, ASSUMPTION. Below 9 400 (load + NSL + cables) the cables can never fill
K = 30
GRID = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0)
PERIODS = (
    ("2024 before flow-based (test)", "2024-01-01", "2024-10-14"),
    ("Nov 2024-Sep 2025, flow-based (descriptive)", "2024-11-04", "2025-09-15"),
)
Z = np.linspace(-1, 1, K)


def clear(level, s, prices, load):
    """Exact hourly clearing price in NO2. prices (T, 3), level (T,), load (T,)."""
    wv = level[:, None] * np.exp(s * Z)[None, :]
    buy = prices / (1 - LOSS)  # NO2 imports when its price is above this
    sell = prices * (1 - LOSS)  # NO2 exports when its price is below this
    steps = np.concatenate([wv, buy, sell], axis=1)
    # supply minus demand jumps up by these volumes when the price passes each step
    vol = np.concatenate([np.full(wv.shape, P_HYDRO / K), *[np.tile(CAP, (len(wv), 1))] * 2], 1)
    order = np.argsort(steps, axis=1)
    cum = np.cumsum(np.take_along_axis(vol, order, 1), axis=1) - CAP.sum()
    i = np.argmax(cum >= load[:, None] - 1e-6, axis=1)
    return np.take_along_axis(steps, order, 1)[np.arange(len(wv)), i]


def fit_levels(s, prices, no2_week, week, load):
    lo, hi = np.zeros(len(no2_week)), np.full(len(no2_week), 2000.0)
    n = np.bincount(week)
    for _ in range(35):
        mid = (lo + hi) / 2
        p = np.bincount(week, clear(mid[week], s, prices, load)) / n
        lo, hi = np.where(p < no2_week, mid, lo), np.where(p < no2_week, hi, mid)
    return (lo + hi) / 2


def uncongested(p, prices):
    """Same price, or a price gap equal to the cable loss (window 2.8-3.4 %)."""
    d = np.abs(prices - p[:, None])
    rel = d / np.maximum(np.maximum(prices, p[:, None]), 1e-9)
    return ((d < 0.5) | ((rel >= 0.028) & (rel <= 0.034))).mean(axis=0)


def load_year(start, end):
    d = (
        pl.read_parquet(HOURLY)
        .pivot(on="zone", index="time_utc", values="price")
        .sort("time_utc")
        .with_columns(week=pl.col("time_utc").dt.convert_time_zone("Europe/Oslo").dt.truncate("1w"))
        .filter(
            pl.col("week")
            .dt.date()
            .is_between(pl.lit(start).str.to_date(), pl.lit(end).str.to_date())
        )
        .drop_nulls(["NO2", *ZONES])
    )
    # weeks with non-positive neighbour hours are kept; the hours are floored at 0.1
    prices = np.maximum(d.select(ZONES).to_numpy(), 0.1)
    _, week = np.unique(d["week"].dt.date().to_numpy(), return_inverse=True)
    no2 = d["NO2"].to_numpy()
    return prices, no2, week, np.bincount(week, no2) / np.bincount(week)


def run_pypsa(level, s, prices, week, nsl, keep_energy=None):
    """The same system in PyPSA. keep_energy = weekly hydro (MWh) to hold fixed, or None."""
    t = pd.RangeIndex(len(prices))
    n = pypsa.Network()
    n.set_snapshots(t)
    n.add("Bus", "NO2")
    n.add("Load", "NO2", bus="NO2", p_set=LOAD + nsl)
    for k in range(K):
        mc = pd.Series(level[week] * np.exp(s * Z[k]), t)
        n.add("Generator", f"hydro{k}", bus="NO2", p_nom=P_HYDRO / K, marginal_cost=mc)
    for j, z in enumerate(ZONES):
        n.add("Bus", z)
        # price node: buys and sells any volume at the observed price
        n.add(
            "Generator",
            f"market {z}",
            bus=z,
            p_nom=1e5,
            p_min_pu=-1,
            marginal_cost=pd.Series(prices[:, j], t),
        )
        n.add("Link", f"NO2>{z}", bus0="NO2", bus1=z, p_nom=CAP[j], efficiency=1 - LOSS[j])
        # capacity measured at the NO2 side in both directions
        n.add(
            "Link",
            f"{z}>NO2",
            bus0=z,
            bus1="NO2",
            p_nom=CAP[j] / (1 - LOSS[j]),
            efficiency=1 - LOSS[j],
        )

    def extra(n, sns):
        if keep_energy is None:
            return
        p = n.model.variables["Generator-p"]
        hydro = [f"hydro{k}" for k in range(K)]
        for w, e in enumerate(keep_energy):
            hours = t[week == w]
            n.model.add_constraints(p.loc[hours, hydro].sum() == e, name=f"water{w}")

    n.optimize(solver_name="highs", extra_functionality=extra, log_to_console=False, progress=False)
    price = n.buses_t.marginal_price["NO2"].to_numpy()
    hydro = n.generators_t.p.filter(like="hydro").sum(axis=1).to_numpy()
    return price, np.bincount(week, hydro)


def weekly(x, week):
    return np.bincount(week, x) / np.bincount(week)


def effect(p, p0, week):
    """Mean change on the asinh scale of the WEEKLY mean price (v4's scale), and in per cent."""
    d = np.mean(np.arcsinh(weekly(p, week)) - np.arcsinh(weekly(p0, week)))
    return d, 100 * np.expm1(d)


def weekly_shares(p, prices, week):
    return np.array([uncongested(p[week == w], prices[week == w]) for w in range(week.max() + 1)])


def main():
    started = time.time()
    prices, no2, week, target = load_year("2023-01-02", "2023-12-25")
    base = np.full(len(prices), LOAD + NSL)
    obs23 = uncongested(no2, prices)
    print("Share of hours with an uncongested cable, DE NL DK1")
    print("2023 (fit) observed", obs23.round(2))
    errs = {}
    for s in GRID:
        p = clear(fit_levels(s, prices, target, week, base)[week], s, prices, base)
        errs[s] = np.abs(uncongested(p, prices) - obs23).mean()
        print(f"  s={s:.1f} model {uncongested(p, prices).round(2)} mean abs error {errs[s]:.3f}")
    s = min(errs, key=errs.get)
    keep = [v for v in GRID if errs[v] < 0.05]
    print(f"chosen on 2023: s={s}, acceptable set {keep}")

    for name, a, b in PERIODS:
        prices, no2, week, target = load_year(a, b)
        base = np.full(len(prices), LOAD + NSL)
        p = clear(fit_levels(s, prices, target, week, base)[week], s, prices, base)
        o, m = weekly_shares(no2, prices, week), weekly_shares(p, prices, week)
        print(
            f"\n{name}: observed {uncongested(no2, prices).round(2)}",
            f"model {uncongested(p, prices).round(2)}",
        )
        print(
            "  weekly shares, mean abs error: model",
            np.abs(o - m).mean(0).round(2),
            " 'same as 2023'",
            np.abs(o - obs23).mean(0).round(2),
        )
        print("  hourly correlation with the NO2 price:", np.corrcoef(p, no2)[0, 1].round(2))

    # Scenarios on the 2024 weeks
    prices, no2, week, target = load_year(*PERIODS[0][1:])
    base = np.full(len(prices), LOAD + NSL)
    rng = np.random.default_rng(0)
    theta = rng.normal(-0.199, 0.0235, 500)  # v4 posterior (mean, sd) from summary.csv
    print("\nPer s: beta analogue | water value factor that gives v4's theta | NSL -300 MW")
    for v in keep:
        level = fit_levels(v, prices, target, week, base)
        p0 = clear(level[week], v, prices, base)
        beta = effect(clear(level[week], v, prices * 1.1, base), p0, week)[0] / np.log(1.1)
        ms = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
        resp = [effect(clear(level[week] * m, v, prices, base), p0, week)[0] for m in ms]
        factor = np.quantile(np.interp(theta, resp, ms), [0.05, 0.5, 0.95])
        nsl = effect(clear(level[week], v, prices, base - 300), p0, week)[1]
        print(f"  s={v}: {beta:.2f} | {factor.round(2)} | {nsl:.1f} %")

    level = fit_levels(s, prices, target, week, base)
    t0 = time.time()
    pb, energy = run_pypsa(level, s, prices, week, NSL)
    diff = np.abs(weekly(pb, week) - weekly(clear(level[week], s, prices, base), week)).max()
    print(
        f"\nPyPSA, {len(prices)} hours: {time.time() - t0:.1f} s,",
        f"max weekly gap to the exact solution {diff:.3f} EUR/MWh",
    )
    for name, k in (("water value fixed", None), ("same water use per week", energy)):
        ps, _ = run_pypsa(level, s, prices, week, NSL - 300, k)
        print(
            f"NSL -300 MW, {name}: {np.mean(weekly(ps, week) - weekly(pb, week)):.2f} EUR/MWh,",
            f"{effect(ps, pb, week)[1]:.1f} %",
        )
    print(f"total {time.time() - started:.0f} s")


if __name__ == "__main__":
    main()
