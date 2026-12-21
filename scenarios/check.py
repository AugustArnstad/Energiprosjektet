"""Does the model answer like the market did? See README.

    uv run python -m scenarios.check --days     # about 12 s

1. No change gives the observed year back. 2. Every hour and week is solved. 3. From one day to
the next: feed in the observed change in use and in the prices abroad, and compare the change in
flows and prices with what happened.
"""

import datetime as dt
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np

from scenarios import data
from scenarios.model import WATER, Base, N, Scenario, flows_of, prepare, run, solve_hour

PERIODS = {"2025": dt.date(2024, 12, 30), "last 52 weeks": dt.date(2025, 12, 15)}


def day_to_day(b: Base, lag: int = 24):
    """Predict hour t from hour t - lag. Sweden: the observed price change enters as a shift."""
    w = WATER["main"]
    y = {k: np.asarray(v).reshape(b.T, -1) for k, v in prepare(b, w).items() if np.ndim(v) == 3}
    old, new = np.arange(0, b.T - lag), np.arange(lag, b.T)
    h = {k: jnp.asarray(y[k][old]) for k in ("pa", "pb", "x0", "top", "bottom", "ref", "slope")}
    fixed = {"a": jnp.asarray(b.a), "b": jnp.asarray(b.b), "loss": jnp.asarray(b.loss),
             "kappa": jnp.asarray(b.kappa), "cap": jnp.full(len(data.BORDERS), 1e5)}  # fmt: skip
    dp = (b.price[:, new] - b.price[:, old]).T
    extra = np.zeros((len(old), N))
    extra[:, :5] = (b.load[:, new] - b.load[:, old]).T
    foreign = np.where(b.b[:, None] == N, b.pb[:, new] - b.pb[:, old], 0).T
    water = np.zeros((len(old), 7))
    water[:, 5:] = dp[:, 5:7]
    fn = jax.jit(
        jax.vmap(lambda hh, e, f, ww, g: solve_hour(jnp.zeros(N), hh | fixed, f, e, ww, g))
    )
    d, _, err, _ = fn(
        h, jnp.asarray(extra), jnp.asarray(foreign), jnp.asarray(water), jnp.asarray(dp[:, 7])
    )
    x = jax.vmap(lambda dd, hh, f: flows_of(dd, f, hh | fixed))(d, h, jnp.asarray(foreign))
    dx_model = np.asarray(x) - b.x0[:, old].T
    dx_true = (b.x0[:, new] - b.x0[:, old]).T
    e = np.asarray(err)
    print(
        f"  day to day: hours off by more than 1 MW: {(e > 1).sum()} of {len(e)}, "
        f"largest {e.max():.0f} MW"
    )

    def line(name, model, true):
        r = np.corrcoef(model, true)[0, 1]
        skill = 1 - ((true - model) ** 2).mean() / (true**2).mean()
        print(
            f"    {name:9s} correlation {r:5.2f}  model size {model.std() / true.std():4.2f}  "
            f"skill {skill:5.2f}"
        )

    print("   prices")
    [line(n, np.asarray(d)[:, i], dp[:, i]) for i, n in enumerate(data.NO)]
    print("   flows")
    [line(n, dx_model[:, i], dx_true[:, i]) for i, n in enumerate(data.BORDERS)]


CASES = {
    "as it was": Scenario(),
    "NordLink closed": Scenario(nordlink=0),
    "NSL max 1100": Scenario(nsl=1100),
    "both closed": Scenario(nordlink=0, nsl=0),
    "water -10 pp": Scenario(water=-0.1),
    "water +10 pp": Scenario(water=0.1),
    "wind -20 %": Scenario(wind=-0.2),
    "load +5 %": Scenario(load=0.05),
}


def main():
    for name, start in PERIODS.items():
        t0 = time.time()
        b = Base(start)
        print(
            f"\n== {name}. Mean price",
            dict(zip(data.NODES, b.price.mean(1).round(1).tolist(), strict=True)),
        )
        print(
            "  slope, % per GW:",
            dict(zip(data.NODES, (1e5 * b.k_raw).round(1).tolist(), strict=False)),
        )
        if "--days" in sys.argv:
            day_to_day(b)
        for case, s in CASES.items():
            text = []
            for w in WATER.values():
                r = run(b, s, w)
                e = 100 * r["d"].mean(0) / b.price.mean(1)
                text.append(" ".join(f"{v:6.1f}" for v in e))
                if r["err"].max() > 1 or r["gap"].max() > 5:
                    text[-1] += f" !err {r['err'].max():.0f} gap {r['gap'].max():.0f}"
            print(f"  {case:16s} low {text[0]}\n{'':18s} main{text[1]}\n{'':18s} high{text[2]}")
        print(f"  {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
