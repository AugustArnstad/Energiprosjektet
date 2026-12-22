"""Scenario model v2: five Norwegian areas, northern and southern Sweden, and the cables.

As in v1, every hour starts from what happened, and the model computes the *change*.

Unknown per hour: the price change d_i in eight areas (data.NODES). They are found so that every
area balances: change in production = change in use + change in net export.

- Hydro (NO1-NO5, SEN, SES): production rises with the price, d = w + k * level * (change in MW).
  w is the change in the water value, one number per week and area.
- Germany: price along the residual-load curve of v1. NL and DK1 follow it, GB and FI are fixed.
- Borders: a border with a price gap was full, so the observed flow is its limit in that
  direction. A border without a gap has room up to what it carried on its best hours that month.
  Flow moves with the gap over RAMP EUR/MWh instead of jumping, as after flow-based coupling.
- Water is conserved in three stocks: southern Norway (NO1, NO2, NO5), the middle and north
  (NO3, NO4) and Sweden. What is not produced lowers the water value in the weeks after.
"""

import datetime as dt
from dataclasses import dataclass
from functools import partial

import jax
import jax.numpy as jnp
import numpy as np

import data

jax.config.update("jax_enable_x64", True)

N, NN = len(data.NODES), 5
IDX = {n: i for i, n in enumerate(data.NODES)}
FOLLOW = {"NL": 0.92, "DK1": 0.94, "GB": 0.0, "FI": 0.0}  # change per unit of German change (v1)
OUTER = 25  # most steps in the weekly loop
TOL, RAMP = 1.0, 4.0  # EUR/MWh: smaller gaps count as none; width of the ramp
CAPACITY = {"NO1": 6.0, "NO2": 34.0, "NO5": 17.4, "NO3": 8.9, "NO4": 21.1, "SE": 33.7}  # TWh
STOCK = np.array([0, 0, 1, 1, 0, 2, 2])  # stock of each hydro area
STOCK_TWH = np.array([57.4, 30.0, 33.7])


@dataclass(frozen=True)
class Scenario:
    nordlink: float = 1400.0  # MW, never above
    nsl: float = 1449.0
    water: float = 0.0  # share of Norwegian reservoir capacity added at the start
    wind: float = 0.0  # relative change in German wind power
    load: float = 0.0  # relative change in Norwegian use


@dataclass(frozen=True)
class Water:
    """theta: log price per 10 pp of the stock (v4 per area: about -0.2 in the south, -0.37 in
    the middle and north). k_week: share of the hourly slope that also holds for a whole week.
    follow: share of a German price change that goes straight into the water value."""

    theta: tuple = (-0.21, -0.37, -0.21)
    k_week: float = 0.35
    follow: float = 0.35
    sweden: float = 1.0  # factor on the Swedish slope


WATER = {
    "low": Water(theta=(-0.16, -0.30, -0.16), k_week=0.15, follow=0.0, sweden=0.5),
    "main": Water(),
    "high": Water(theta=(-0.27, -0.48, -0.27), k_week=0.7, follow=0.7, sweden=2.0),
}


def _within(y, x, g):
    n = np.bincount(g)
    dy, dx = (v - (np.bincount(g, v) / n)[g] for v in (y, x))
    return (dx @ dy) / (dx @ dx)


def _eff_gap(pa, pb, loss):
    """What a trade from a to b earns after losses (positive), or from b to a (negative)."""
    out = pb - pa - loss * jnp.abs(pb)
    back = pa - pb - loss * jnp.abs(pa)
    return jnp.maximum(out, 0) - jnp.maximum(back, 0)


class Base:
    def __init__(self, start: dt.date, weeks: int = 52, v1_curve: bool = True):
        c = data.load(start, weeks)
        self.c, self.weeks, self.T = c, weeks, weeks * 168
        self.week = np.repeat(np.arange(weeks), 168)
        price = {n: c[n] for n in (*data.NO, "DE")} | {"SEN": c["SE2"], "SES": c["SE3"]}
        self.price = np.array([price[n] for n in data.NODES])  # (N, T)
        mean = self.price.reshape(N, weeks, 168).mean(2)
        self.level = np.maximum(mean, 10.0)  # (N, weeks)
        self.level_t = np.repeat(self.level, 168, axis=1)
        self._borders()
        self._slopes()
        self._german()
        self.load = np.array([c[f"load_{z}"] for z in data.NO])

    def _borders(self):
        a, b, side = [], [], []
        for name in data.BORDERS:
            za, zb = name.split("-")
            a.append(IDX[za])
            b.append(IDX.get(data.NODE_OF.get(zb), N))  # N = fixed price abroad
            side.append(zb)
        self.a, self.b, self.side = np.array(a), np.array(b), side
        self.pa = np.array([self.c[n.split("-")[0]] for n in data.BORDERS])
        self.pb = np.array([self.c["p_GB"] if s == "GB" else self.c[s] for s in side])
        self.x0 = np.array([self.c[n] for n in data.BORDERS])
        self.loss = np.array([data.LOSS.get(n, 0.0) for n in data.BORDERS])
        self.follow = np.array([FOLLOW.get(s, 0.0) for s in side])
        g0 = np.asarray(_eff_gap(self.pa, self.pb, self.loss[:, None]))
        month = np.arange(self.T) // (168 * 4)
        top, bottom = np.zeros_like(self.x0), np.zeros_like(self.x0)
        for m in np.unique(month):
            h = month == m
            top[:, h] = np.quantile(self.x0[:, h], 0.98, axis=1)[:, None]
            bottom[:, h] = np.quantile(self.x0[:, h], 0.02, axis=1)[:, None]
        self.top = np.where(g0 > TOL, self.x0, np.maximum(top, self.x0))
        self.bottom = np.where(g0 < -TOL, self.x0, np.minimum(bottom, self.x0))
        # The flow is x0 as long as the gap is at least TOL, and moves when it gets smaller
        self.ref = np.clip(g0, -TOL, TOL)
        size = np.quantile(np.abs(self.x0), 0.98, axis=1)
        self.kappa = np.maximum(size, 100.0) / RAMP  # MW per EUR/MWh

    def _slopes(self):
        k = []
        for z in data.NO:
            volume = self.c[f"load_{z}"].copy()
            for name, x in zip(data.BORDERS, self.x0, strict=True):
                za, zb = name.split("-")
                volume += x * (za == z) - x * (zb == z)
            k.append(_within(self.price[IDX[z]] / self.level_t[IDX[z]], volume, self.week))
        swedish = self.c["load_SE1"] + self.c["load_SE2"] + self.c["load_SE3"]
        for n in ("SEN", "SES"):
            k.append(_within(self.price[IDX[n]] / self.level_t[IDX[n]], swedish, self.week))
        self.k_raw = np.array(k)

    def _german(self):
        c = self.c
        rl = c["load_DE"] - c["wind_DE"] - c["solar_DE"]
        month = np.arange(self.T) // (168 * 4)
        n = np.bincount(month)
        level = np.maximum((np.bincount(month, c["DE"]) / n)[month], 10.0)
        poly = np.polyfit(rl / 1e4, c["DE"] / level, 3)
        grid = np.linspace(rl.min(), rl.max(), 400)
        curve = np.maximum.accumulate(np.polyval(poly, grid / 1e4))
        end = (curve[-1] - curve[-40]) / (grid[-1] - grid[-40])

        def price(v):
            return level * (np.interp(v, grid, curve) + np.maximum(v - grid[-1], 0) * end)

        self.german_price, self.rl = price, rl
        self.slope_de = np.maximum((price(rl + 1000) - price(rl - 1000)) / 2000, 2e-4)

    def slopes(self, w: Water) -> np.ndarray:
        """Relative price change per MW for the seven hydro areas."""
        k = self.k_raw.copy()
        k[5:] *= w.sweden
        return k


# --- One hour --------------------------------------------------------------------------


def flows_of(d, foreign, h):
    """Flow on every border (MW) for price changes d (N,) and foreign (borders,)."""
    pa = h["pa"] + d[h["a"]]
    pb = h["pb"] + jnp.where(h["b"] < N, d[jnp.minimum(h["b"], N - 1)], foreign)
    g = _eff_gap(pa, pb, h["loss"])
    x = jnp.clip(h["x0"] + h["kappa"] * (g - h["ref"]), h["bottom"], h["top"])
    # A gap of at least TOL in the observed direction keeps the border at its limit
    return jnp.clip(x, -h["cap"], h["cap"])


def excess(d, h, foreign, extra, water, german):
    """Production minus use and net export, in change from the base, per area (MW)."""
    dx = flows_of(d, foreign, h) - h["x0"]
    out = jnp.zeros(N).at[h["a"]].add(dx)
    arrives = -dx * (1 - h["loss"])
    out = out.at[jnp.minimum(h["b"], N - 1)].add(jnp.where(h["b"] < N, arrives, 0.0))
    made = (d - jnp.append(water, german)) / h["slope"]
    return made - extra - out, made


def solve_hour(d0, h, foreign, extra, water, german, steps=60):
    def f(d):
        return excess(d, h, foreign, extra, water, german)[0]

    def step(state):
        """Newton with an exact line search. f is (nearly) the gradient of a convex function,
        so the best length is where f along the direction changes sign."""
        d, r, i = state
        jac = jax.jacfwd(f)(d) + 1e-9 * jnp.eye(N)
        move = jnp.linalg.solve(jac, r)

        def halve(_, q):
            lo, hi = q
            mid = (lo + hi) / 2
            before = f(d - mid * move) @ move > 0
            return jnp.where(before, mid, lo), jnp.where(before, hi, mid)

        lo, hi = jax.lax.fori_loop(0, 20, halve, (0.0, 1.0))
        full = f(d - move) @ move >= 0
        good = jnp.abs(f(d - move)).sum() < 0.5 * jnp.abs(r).sum()
        new = d - jnp.where(full | good, 1.0, (lo + hi) / 2) * move
        return new, f(new), i + 1

    d, _, _ = jax.lax.while_loop(
        lambda q: (jnp.abs(q[1]).max() > 1e-3) & (q[2] < steps), step, (d0, f(d0), 0)
    )
    r, made = excess(d, h, foreign, extra, water, german)
    # Change in hydro per change in water value, for the weekly step
    jac = jax.jacfwd(f)(d) + 1e-9 * jnp.eye(N)
    dd = jnp.linalg.solve(jac, jnp.diag(1 / h["slope"]))
    return d, made, jnp.abs(r).max(), (dd - jnp.eye(N)) / h["slope"][:, None]


# --- The year --------------------------------------------------------------------------


def prepare(b: Base, w: Water) -> dict:
    slope = b.slopes(w)[:, None] * b.level_t[:7]
    per_hour = {
        "pa": b.pa, "pb": b.pb, "x0": b.x0, "top": b.top, "bottom": b.bottom, "ref": b.ref,
        "slope": np.vstack([slope, b.slope_de]),
    }  # fmt: skip
    out = {k: jnp.asarray(v.T.reshape(b.weeks, 168, -1)) for k, v in per_hour.items()}
    out["level"] = jnp.asarray(b.level[:7].T)
    out["k"] = jnp.asarray(b.slopes(w))
    out["load"] = jnp.asarray(b.load.T.reshape(b.weeks, 168, NN))
    out["p_de"] = jnp.asarray(np.maximum(b.price[7].reshape(b.weeks, 168).mean(1), 10.0))
    return out


def inputs(b: Base, s: Scenario) -> dict:
    change = b.german_price(b.rl - s.wind * b.c["wind_DE"]) - b.german_price(b.rl)
    cap = np.full(len(data.BORDERS), 1e5)
    cap[data.BORDERS.index("NO2-DE")] = s.nordlink
    cap[data.BORDERS.index("NO2-GB")] = s.nsl
    return {
        "german": change.reshape(b.weeks, 168), "cap": cap, "load": s.load,
        "water": s.water * np.array([57.4, 30.0, 0.0]),
    }  # fmt: skip


@partial(jax.jit, static_argnums=(2, 3))
def _run(y, s, static, w: Water):
    a, bb, loss, kappa, follow = (jnp.asarray(v) for v in static)
    fixed = {"a": a, "b": bb, "loss": loss, "kappa": kappa, "cap": s["cap"]}
    theta = jnp.asarray(w.theta)
    stock_of = jnp.asarray(STOCK)

    rate = y["k"] * (w.k_week - 1)  # the weekly mean moves by k_week, not by the full slope

    def week(stock, xs):
        h = {k: xs[k] for k in ("pa", "pb", "x0", "top", "bottom", "ref", "slope")}
        extra = jnp.zeros((168, N)).at[:, :NN].set(s["load"] * xs["load"])
        foreign = follow[None, :] * xs["german"][:, None]
        fill = stock / STOCK_TWH
        shift = jnp.expm1(jnp.clip(theta * 10 * fill, -3, 3))[stock_of]
        shift = shift + w.follow * xs["german"].mean() / xs["p_de"]

        def solve(v, d0):
            """v: mean change in hydro this week (MW). It moves the week by k_week, not k."""
            water = xs["level"] * (shift + rate * v)
            fn = jax.vmap(
                lambda d, hh, f, e, g: solve_hour(d, hh | fixed, f, e, water, g)
            )
            return fn(d0, h, foreign, extra, xs["german"])

        def outer(carry):
            """Newton with step halving: a step that makes the gap larger is tried again, shorter."""
            v, move, short, best, d, i = carry
            cand = v + short * move
            dc, made, _, jac = solve(cand, d)
            gap = made[:, :7].mean(0) - cand
            size = jnp.abs(gap).sum()
            slope = jac[:, :7, :7].mean(0) * (xs["level"] * rate)[None, :] - jnp.eye(7)
            ok = size < best
            keep = partial(jnp.where, ok)
            new = (cand, -jnp.linalg.solve(slope, gap), 1.0, size, dc)
            old = (v, move, short / 2, best, d)
            return *jax.tree.map(keep, new, old), i + 1

        start = (jnp.zeros(7), jnp.zeros(7), 1.0, jnp.inf, jnp.zeros((168, N)), 0)
        v, _, _, _, d, _ = jax.lax.while_loop(lambda q: (q[3] > 0.5) & (q[5] < OUTER), outer, start)
        d, made, err, _ = solve(v, d)
        x = jax.vmap(lambda dd, hh, f: flows_of(dd, f, hh | fixed))(d, h, foreign)
        used = jnp.zeros(3).at[stock_of].add(made[:, :7].sum(0)) / 1e6
        gap = jnp.abs(made[:, :7].mean(0) - v).max()
        return stock - used, (d, made, x, stock - used, err.max(), gap)

    xs = {k: v for k, v in y.items() if k != "k"} | {"german": s["german"]}
    _, (d, made, x, stock, err, gap) = jax.lax.scan(week, s["water"], xs)
    flat = lambda q: q.reshape(-1, q.shape[-1])  # noqa: E731
    return {"d": flat(d), "made": flat(made), "x": flat(x), "stock": stock, "err": err, "gap": gap}


def run(b: Base, s: Scenario, w: Water, y: dict | None = None) -> dict:
    static = tuple(tuple(np.asarray(v).tolist()) for v in (b.a, b.b, b.loss, b.kappa, b.follow))
    out = _run(y or prepare(b, w), inputs(b, s), static, w)
    return {k: np.asarray(v) for k, v in out.items()}
