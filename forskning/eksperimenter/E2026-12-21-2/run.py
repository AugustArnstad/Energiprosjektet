"""Run stages: uv run python -m forskning.eksperimenter.E2026-12-21-2 is not importable (dashes),
so run as: uv run python forskning/eksperimenter/E2026-12-21-2/run.py <stage> [worker nworkers]"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import jax  # noqa: E402
import numpy as np  # noqa: E402
import numpyro  # noqa: E402

import exp  # noqa: E402
from models.trends import model as m  # noqa: E402
from models.trends.model import Arrays, Config  # noqa: E402


def reduction():
    data = exp.build(True)
    cfg = Config.for_target(data)
    arr_t, arr_0 = Arrays.of(data), Arrays.of(exp.build(False))
    diffs = []
    for s in range(10):
        with numpyro.handlers.seed(rng_seed=s):
            p = m.sample_params(arr_t, cfg)
        p["eta"] = 0.0
        diffs.append(float(m.log_density(p, arr_t, cfg).sum() - m.log_density(p, arr_0, cfg).sum()))
    print("reduction max |diff|", max(abs(d) for d in diffs), diffs[:3])
    (exp.RUNS / "reduction.txt").write_text(f"{max(abs(d) for d in diffs)!r}\n")


def real_tasks():
    t = []
    for seed in (0, 1, 2):
        t.append((f"train_T_s{seed}", dict(with_t=True, train_only=True, seed=seed)))
        t.append((f"train_0_s{seed}", dict(with_t=False, train_only=True, seed=seed)))
    t.append(("all_0", dict(with_t=False, train_only=False, seed=0, save_medians=True)))
    t.append(("all_T", dict(with_t=True, train_only=False, seed=0)))
    return t


def sim(k, psi_true, medians):
    """Simulate y from the fitted v4 structure plus psi * T."""
    data = exp.build(True)
    cfg = Config.for_target(data)
    arr = Arrays.of(data)
    rng = np.random.default_rng(1000 + k)
    p = medians
    T = len(data.y)
    lam = 1 / rng.gamma(m.NU / 2, 2 / m.NU, T)  # InvGamma(2, 2)
    sig, phi = p["sigma"], p["phi"]
    u = np.zeros(T); mu = np.zeros(T); b = np.zeros(T)
    mu_prev = data.y[:13].mean(); b_prev = 0.5; u_prev = rng.normal(0, sig / np.sqrt(1 - phi**2))
    for t in range(T):
        mu_prev += rng.normal(0, p["tau_level"]); b_prev += rng.normal(0, p["tau_beta"])
        u_prev = phi * u_prev + rng.normal(0, sig * np.sqrt(lam[t]))
        mu[t], b[t], u[t] = mu_prev, b_prev, u_prev
    S = data.steps
    beta = b + S @ np.array(p["kappa"])
    y = (mu + beta * data.x + p["theta"] * data.fill + data.calendar @ np.array(p["gamma"])
         + S @ np.array(p["delta"]) + psi_true * data.gas + u)
    return y


def synth_tasks(medians):
    t = []
    for k in range(40):
        psi = 0.0 if k < 20 else 0.15
        y = sim(k, psi, medians)
        t.append((f"syn_{k:02d}_psi{psi}", dict(with_t=True, train_only=False, seed=k, y_override=y)))
    return t


if __name__ == "__main__":
    stage = sys.argv[1]
    w, n = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    if stage == "reduction":
        reduction()
    elif stage == "first":
        exp.fit(*real_tasks()[0][:1], **real_tasks()[0][1])
    elif stage == "real":
        for rid, kw in real_tasks()[w::n]:
            exp.fit(rid, **kw)
    elif stage == "synth":
        import json
        med = json.loads((exp.RUNS / "all_0.json").read_text())["median_params"]
        for rid, kw in synth_tasks(med)[w::n]:
            exp.fit(rid, **kw)
