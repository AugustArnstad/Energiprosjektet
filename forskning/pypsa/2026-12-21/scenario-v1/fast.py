"""The equations of model.py solved directly: one clearing price per hour, week by week.

PyPSA needs about 10 s per scenario and year, and the water has to be followed week by week.
Here all scenarios are solved together. check.py compares the two.
"""

import numpy as np
from model import Base, Scenario, Water, shifted

import data


def _net_flow(p, z, price, lim, slope_de, fixed0):
    """Export to z at NO2 price p (falling in p). Prices abroad are fixed, except in Germany."""
    fixed, top, bottom = lim
    e = 1 - data.LOSS[z]
    if z != "DE":
        return np.where(p < price * e, top, np.where(p > price / e, bottom, fixed))
    # Germany: price = price0 - slope * (delivered change); flow where the cable just pays
    k = np.maximum(slope_de, 1e-9)
    out = fixed0 + (price - p / e) / (k * e)  # exporting more until p_DE * e = p
    back = fixed0 + (price - p * e) * e / k  # importing until p * e = p_DE
    return np.where(
        out > fixed, np.minimum(out, top), np.where(back < fixed, np.maximum(back, bottom), fixed)
    )


def _clear(shift, x, lo_hi=400.0, steps=34):
    """Hourly NO2 price. shift: change in water value (EUR/MWh). x: dict of arrays."""
    centre = x["p0"] + shift
    lo, hi = centre - lo_hi * 3, centre + lo_hi * 3

    def excess(p):  # hydro minus demand, rising in p
        hydro = (p - centre) / x["slope"]
        d = x["extra"]
        for z in data.CABLES:
            d = (
                d
                + _net_flow(p, z, x["price"][z], x["lim"][z], x["slope_de"], x["x0"][z])
                - x["x0"][z]
            )
        return hydro - d

    for _ in range(steps):
        mid = (lo + hi) / 2
        up = excess(mid) < 0
        lo, hi = np.where(up, mid, lo), np.where(up, hi, mid)
    p = (lo + hi) / 2
    hydro = (p - centre) / x["slope"]
    # On a flat stretch (a cable partly used) the flows take whatever hydro leaves over
    flows, need = {}, hydro - x["extra"]
    low, high = {}, {}
    for z in data.CABLES:
        args = (z, x["price"][z], x["lim"][z], x["slope_de"], x["x0"][z])
        low[z] = _net_flow(p + 1e-3, *args) - x["x0"][z]
        high[z] = _net_flow(p - 1e-3, *args) - x["x0"][z]
    room = sum(high[z] - low[z] for z in data.CABLES)
    part = np.clip((need - sum(low.values())) / np.maximum(room, 1e-6), 0, 1)
    for z in data.CABLES:
        flows[z] = x["x0"][z] + low[z] + part * (high[z] - low[z])
    return p, hydro, flows


def run(b: Base, scenarios: list[Scenario], water: Water) -> dict:
    """All scenarios for the year. Returns hourly arrays (S, T)."""
    per = [shifted(b, s) for s in scenarios]
    S, T = len(scenarios), b.n
    price = {z: np.array([q[0][z] for q in per]) for z in data.CABLES}
    lim = {z: tuple(np.array([q[1][z][i] for q in per]) for i in range(3)) for z in data.CABLES}
    extra = np.array([np.broadcast_to(q[2], (T,)) for q in per])
    water0 = np.array([s.water for s in scenarios]) * 87.4e6  # MWh in all Norwegian reservoirs
    stored = np.zeros((S, T))
    out = {
        k: np.zeros((S, T))
        for k in ("NO2", "DE", "hydro", "shift", *[f"x_{z}" for z in data.CABLES])
    }
    change = water0.copy()
    for w in range(b.week.max() + 1):
        h = np.flatnonzero(b.week == w)
        x = {
            "p0": b.price[h], "slope": b.slope_no[h], "slope_de": b.slope_de[h],
            "extra": extra[:, h], "price": {z: price[z][:, h] for z in data.CABLES},
            "lim": {z: tuple(v[:, h] for v in lim[z]) for z in data.CABLES},
            "x0": {z: b.fixed[z][h] for z in data.CABLES},
        }  # fmt: skip
        level = np.expm1(np.clip(water.theta * 10 * change / water.capacity, -3, 3))
        german = np.array([(q[0]["DE"][h] - b.c["p_DE"][h]).mean() for q in per])
        level += water.follow * german / max(b.c["p_DE"][h].mean(), 10.0)
        level *= b.level_no[w]

        # The week's volume v shifts the whole week by k_week, not by k_hour. Find v such that
        # the mean hydro change of the week is v (false position, Illinois variant).
        def shift_of(v, level=level, w=w):
            return level + b.level_no[w] * (water.k_week - b.k_hour) * v

        def gap(v, x=x):
            return _clear(shift_of(v)[:, None], x, steps=24)[1].mean(1) - v

        lo, hi = np.full(S, -6000.0), np.full(S, 6000.0)
        g_lo, g_hi = gap(lo), gap(hi)
        for _ in range(9):
            v = np.clip((lo * g_hi - hi * g_lo) / (g_hi - g_lo - 1e-9), lo, hi)
            g = gap(v)
            up = g > 0
            lo, hi = np.where(up, v, lo), np.where(up, hi, v)
            g_lo, g_hi = np.where(up, g, g_lo / 2), np.where(up, g_hi / 2, g)
        shift = shift_of(v)
        out["gap"] = max(out.get("gap", 0.0), float(np.abs(g).max()))
        p, hydro, flows = _clear(shift[:, None], x)
        out["NO2"][:, h], out["hydro"][:, h], out["shift"][:, h] = p, hydro, shift[:, None]
        for z in data.CABLES:
            out[f"x_{z}"][:, h] = flows[z]
        delta = (flows["DE"] - b.fixed["DE"][h]) * (1 - data.LOSS["DE"])
        out["DE"][:, h] = price["DE"][:, h] - b.slope_de[h] * delta
        used = hydro.sum(1)
        stored[:, h] = (change[:, None] - np.cumsum(hydro, 1)) / 1e6
        change = change - used
    out["stored"] = stored  # TWh more water than in the observed year
    return out
