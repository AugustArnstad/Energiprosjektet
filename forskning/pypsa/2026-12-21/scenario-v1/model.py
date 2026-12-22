"""Small PyPSA scenario model: "that year, if X had been different".

Every hour starts from what actually happened: prices, German residual load and the exchange on
each cable. The model only computes what changes.
- NO2: within a week, more volume means a higher price (slope k_hour, estimated). The level of
  the week is the water value. It moves with the change in the reservoirs (theta from the weekly
  model v4) and a little with the week's volume (k_week).
- DE: price as a function of residual load (load - wind - solar), estimated per month. NL and DK1
  follow the German price change; GB does not.
- Water is conserved: what is not produced stays in the reservoirs and lowers the water value in
  the weeks after.

``Base`` holds data and estimates, ``build``/``solve_pypsa`` is the market in PyPSA for given water
values, and fast.py solves the same equations for many scenarios at once.
"""

import logging
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd
import polars as pl
import pypsa

import data

logging.disable(logging.WARNING)
warnings.filterwarnings("ignore")

NOM = {"DE": 1400.0, "GB": 1449.0, "NL": 700.0, "DK1": 1681.0}  # MW, largest exchange observed
SOUTH = 0.63  # share of Norwegian load in NO1 + NO2 + NO5 (NVE, week 44 2024)
STEP_NO, N_NO = 200.0, 25  # MW per step in the NO2 curve, steps on each side
STEP_DE, N_DE = 400.0, 8
FOLLOW = {"NL": 0.92, "DK1": 0.94}  # price change per unit of German price change, see estimate()


@dataclass(frozen=True)
class Scenario:
    nordlink: float = 1400.0  # MW, never above
    nsl: float = 1449.0
    water: float = 0.0  # share of reservoir capacity added at the start (0.1 = 10 pp)
    wind: float = 0.0  # relative change in German wind power
    load: float = 0.0  # relative change in southern Norwegian load


@dataclass(frozen=True)
class Water:
    """How the water value answers. theta: log price per 10 pp more water (v4: -0.20 +- 0.02).
    capacity: MWh that 10 pp refers to. k_week: relative price change per MW of weekly volume.
    follow: how much of a German price change producers put straight into the water value
    (v4: NO2 follows Germany by about 0.7, an association that also holds common causes)."""

    theta: float = -0.20
    capacity: float = 87.4e6
    k_week: float = 3e-5
    follow: float = 0.35


WATER = {
    "low": Water(capacity=127e6, k_week=0.0, follow=0.0),
    "main": Water(),
    "high": Water(capacity=57.4e6, k_week=6e-5, follow=0.7),
}


def _within(y, x, g):
    g = np.unique(g, return_inverse=True)[1]
    n = np.bincount(g)
    dy, dx = (v - (np.bincount(g, v) / n)[g] for v in (y, x))
    return (dx @ dy) / (dx @ dx)


class Base:
    """Observed year, estimated slopes and the cable capacities implied by the prices."""

    def __init__(self, start, end, k_hour=None, de_scale=1.0):
        d = data.load(start, end).with_columns(pl.exclude("t").interpolate().backward_fill())
        self.t = d["t"]
        local = d["t"].dt.convert_time_zone("Europe/Oslo")
        ym = local.dt.year() * 100 + local.dt.month()
        lo, hi = int(start[:4]) * 100 + int(start[5:7]), int(d["t"].dt.year()[-1]) * 100 + 12
        self.month = np.unique(ym.clip(lo, hi).to_numpy(), return_inverse=True)[1]
        week = (d["t"].dt.epoch("d").to_numpy() + 3) // 7
        w = np.unique(week, return_inverse=True)[1]
        c = {k: d[k].to_numpy().astype(float) for k in d.columns if k != "t"}
        self.c, self.n, self.week = c, len(d), w
        self.price = c["p_NO2"]
        self.level_no = np.maximum(np.bincount(w, self.price) / np.bincount(w), 10.0)  # per week
        level = self.level_no[w]
        volume = sum(c[f"x_{z}"] for z in data.CABLES) + SOUTH * c["load_NO"]
        self.k_hour = k_hour or _within(self.price / level, volume, w)  # relative change per MW
        self.slope_no = self.k_hour * level
        self._german_curve(de_scale)
        self._cables()
        r = data.reservoir()
        epoch = r["week_end"].dt.epoch("d").to_numpy().astype(float) + 1  # Sunday night
        h = d["t"].dt.epoch("s").to_numpy() / 86400
        self.stored = np.interp(h, epoch, r["twh"].to_numpy())  # TWh in Norwegian reservoirs
        self.full, self.lowest = r["cap"][-1], r["twh"].min()  # TWh; lowest since 1995
        rng = np.random.default_rng(0)  # spreads the curve steps evenly around the base point
        self.dither = rng.uniform(0, 1, (2, self.n))

    def _german_curve(self, scale):
        rl = self.c["load_DE"] - self.c["wind_DE"] - self.c["solar_DE"]
        p, m = self.c["p_DE"], self.month
        n = np.bincount(m)
        # price relative to the month's mean, as a cubic in residual load
        rel = p / np.maximum((np.bincount(m, p) / n)[m], 10.0)
        self.poly = np.polyfit(rl / 1e4, rel, 3)
        self.rl, self.level_de, self.de_scale = (
            rl,
            np.maximum((np.bincount(m, p) / n)[m], 10),
            scale,
        )
        grid = np.linspace(rl.min(), rl.max(), 400) / 1e4
        self.de_curve = np.maximum.accumulate(np.polyval(self.poly, grid))  # never falling
        self.de_grid = grid * 1e4
        up, down = self.german_price(rl + 1000), self.german_price(rl - 1000)
        self.slope_de = np.maximum((up - down) / 2000, 2e-4)
        self.r2_de = 1 - np.var(p - self.german_price(rl)) / np.var(p)

    def german_price(self, rl):
        f = np.interp(rl, self.de_grid, self.de_curve)
        # straight line beyond the observed range
        end = (self.de_curve[-1] - self.de_curve[-40]) / (self.de_grid[-1] - self.de_grid[-40])
        f = f + np.maximum(rl - self.de_grid[-1], 0) * end
        return self.de_scale * f * self.level_de

    def _cables(self):
        """Fixed flow plus room to export (up) and import (down) more, per hour and cable.

        If the price gap pays for the losses, the cable was full: the observed flow is the limit.
        """
        self.fixed, self.up, self.down = {}, {}, {}
        no = self.price
        for z in data.CABLES:
            p, x, loss, nom = self.c[f"p_{z}"], self.c[f"x_{z}"], data.LOSS[z], NOM[z]
            pays_out = np.where(p > 0, p * (1 - loss), p / (1 - loss)) > no + 0.2
            pays_in = np.where(no > 0, no * (1 - loss), no / (1 - loss)) > p + 0.2
            full_out, full_in = pays_out & (x > 0), pays_in & (x < 0)
            lim = {}
            for key, full, sign in (("out", full_out, 1), ("in", full_in, -1)):
                typical = np.zeros(self.month.max() + 1)
                for i in range(len(typical)):
                    v = sign * x[(self.month == i) & full]
                    typical[i] = np.median(v) if len(v) >= 24 else np.nan
                fill = np.nanmedian(typical) if np.isfinite(typical).any() else nom
                idle = [np.abs(x[self.month == i]).max() < 1 for i in range(len(typical))]
                typical = np.where(np.isnan(typical), np.where(idle, 0.0, fill), typical)
                lim[key] = np.maximum(typical[self.month], np.maximum(sign * x, 0))
            top = np.where(full_out, x, np.where(pays_out, x, lim["out"]))
            bottom = np.where(full_in, x, np.where(pays_in, x, -lim["in"]))
            self.fixed[z], self.up[z], self.down[z] = x, top, bottom


def shifted(b: Base, s: Scenario):
    """Neighbour prices, cable limits and extra demand in the scenario (shared with fast.py)."""
    change = b.german_price(b.rl - s.wind * b.c["wind_DE"]) - b.german_price(b.rl)
    price = {"DE": b.c["p_DE"] + change, "GB": b.c["p_GB"]}
    price |= {z: b.c[f"p_{z}"] + f * change for z, f in FOLLOW.items()}
    cap = {"DE": s.nordlink, "GB": s.nsl, "NL": np.inf, "DK1": np.inf}
    limits = {
        z: tuple(np.clip(v[z], -cap[z], cap[z]) for v in (b.fixed, b.up, b.down))
        for z in data.CABLES
    }
    return price, limits, s.load * SOUTH * b.c["load_NO"]


def build(b: Base, s: Scenario, water_value: np.ndarray) -> pypsa.Network:
    """The market of the whole year. water_value: change in EUR/MWh, one number per hour."""
    t = pd.RangeIndex(b.n)

    def ser(v):
        return pd.Series(np.broadcast_to(np.asarray(v, float), (b.n,)), t)

    price, limits, extra = shifted(b, s)
    n = pypsa.Network()
    n.set_snapshots(t)
    n.add("Bus", ["NO2", *data.CABLES])
    # Hydro as steps around the observed production, each step a little dearer
    v = b.dither[0]
    for i in range(2 * N_NO):
        mid = (i + 0.5 - N_NO - v) * STEP_NO
        cost = b.price + water_value + b.slope_no * mid
        n.add("Generator", f"hydro{i:02d}", bus="NO2", p_nom=STEP_NO, marginal_cost=ser(cost))
    demand = (N_NO + v) * STEP_NO + extra
    for z in data.CABLES:
        fixed, top, bottom = limits[z]
        demand = demand + fixed - b.fixed[z]
        eff, nom = 1 - data.LOSS[z], 4000.0
        n.add("Link", f"NO2>{z}", bus0="NO2", bus1=z, p_nom=nom, efficiency=eff,
              p_max_pu=ser(np.maximum(top - fixed, 0) / nom))  # fmt: skip
        n.add("Link", f"{z}>NO2", bus0=z, bus1="NO2", p_nom=nom, efficiency=eff,
              p_max_pu=ser(np.maximum(fixed - bottom, 0) / nom))  # fmt: skip
        if z != "DE":  # these markets buy and sell any volume at their price
            n.add("Generator", f"market {z}", bus=z, p_nom=1e5, p_min_pu=-1,
                  marginal_cost=ser(price[z]))  # fmt: skip
            continue
        # Germany answers along its price curve when the exchange with Norway changes
        u = b.dither[1]
        n.add("Load", "DE", bus="DE",
              p_set=ser((N_DE + u) * STEP_DE - (fixed - b.fixed[z]) * eff))  # fmt: skip
        for i in range(2 * N_DE):
            mid = (i + 0.5 - N_DE - u) * STEP_DE
            n.add("Generator", f"de{i:02d}", bus="DE", p_nom=STEP_DE,
                  marginal_cost=ser(price["DE"] + b.slope_de * mid))  # fmt: skip
    n.add("Load", "NO2", bus="NO2", p_set=ser(demand))
    return n


def solve_pypsa(b: Base, s: Scenario, water_value: np.ndarray) -> dict:
    n = build(b, s, water_value)
    status = n.optimize(solver_name="highs", log_to_console=False, progress=False)
    if status[0] != "ok":
        raise RuntimeError(f"{s}: {status}")
    p, flow = n.buses_t.marginal_price, n.links_t.p0
    hydro = n.generators_t.p.filter(like="hydro").sum(axis=1).to_numpy()
    out = {"NO2": p["NO2"].to_numpy(), "DE": p["DE"].to_numpy()}
    out["hydro"] = hydro - (N_NO + b.dither[0]) * STEP_NO
    limits = shifted(b, s)[1]
    for z in data.CABLES:
        out[f"x_{z}"] = limits[z][0] + (flow[f"NO2>{z}"] - flow[f"{z}>NO2"]).to_numpy()
    return out
