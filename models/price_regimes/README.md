# Flagship 1: price regimes in NO2

**Status: DRAFT written by Claude, awaiting August's review.** Runs on synthetic data and
on real NO2 data (Energy-Charts prices + NVE filling). Net export waits for ENTSO-E.

```bash
uv run python -m models.price_regimes.fit --model v1 --source synthetic        # ~20 s
uv run python -m models.price_regimes.fit --model v2 --regimes 3 --source real # ~5 min
uv run python -m models.price_regimes.evaluate --source real                   # ~8 min
uv run pytest tests/test_price_regimes.py
```

## Files

| File | What |
|---|---|
| `data.py` | Data contract (`SCHEMA`), `load(source)`, calendar terms, `prepare()` → `ModelData` |
| `synthetic.py` | Simulated data with known parameters (`default_truth()`), optional AR(1) errors |
| `model_v0.py` | Baseline: Bayesian linear regression |
| `model_v1.py` | Markov-switching regression, forward-backward, regime probabilities |
| `model_v2.py` | Markov-switching regression with AR(1) errors per regime; one-step densities |
| `fit.py` | NUTS, ArviZ diagnostics, writes `results/price_regimes/<model>[_k<K>]_<source>/` |
| `evaluate.py` | Out-of-sample comparison by one-step-ahead log score |

## Data

One row per day, columns in `data.SCHEMA`: `price_no2`, `price_de` (EUR/MWh daily mean),
`net_export_gwh` (NO2 net physical export, optional until ENTSO-E) and `filling_deviation`
(NO2 filling minus NVE's 20-year median). `load("real")` builds it from
`data/processed/prices/daily/` and `data/processed/nve_reservoir.parquet`; the models only see
`prepare()`'s output.

- $y_t = \operatorname{asinh}(\text{price}_{\text{NO2},t})$. Daily means are sometimes ≤ 0
  (NO2: 3 days since 2015, DE: 33), so log is not an option. Above ~10 EUR/MWh,
  $\operatorname{asinh}(x) \approx \log(2x)$, so coefficients still read as log effects.
- $x_t$ = standardised `filling_deviation`, `asinh(price_de)` and `net_export_gwh` (when
  present), then `off_day` (1 on Saturdays, Sundays and Norwegian public holidays, not
  standardised) and annual Fourier terms $\sin(2\pi k d_t / 365.25)$, $\cos(2\pi k d_t / 365.25)$
  for $k = 1, 2$, where $d_t$ is the day of the year.
- NVE filling is weekly (week ending Sunday) and is interpolated linearly to days.

## Model v0: linear regression

$$
y_t = \alpha + x_t^\top \beta + \varepsilon_t, \qquad \varepsilon_t \sim \mathcal N(0, \sigma^2)
$$

Priors: $\alpha \sim \mathcal N(4, 1.5^2)$ (asinh EUR/MWh, so roughly 1.5 to 500 EUR/MWh),
$\beta_j \sim \mathcal N(0, 1)$, $\sigma \sim \text{HalfNormal}(1)$.

## Model v1: Markov-switching regression

Hidden regime $s_t \in \{0, \dots, K-1\}$, $K = 2$:

$$
\begin{aligned}
s_1 &\sim \text{Uniform}\{0, \dots, K-1\} \\
s_t \mid s_{t-1} &\sim \text{Categorical}(P_{s_{t-1}, \cdot}) \\
y_t \mid s_t &\sim \mathcal N\!\left(\alpha_{s_t} + x_t^\top \beta_{s_t},\ \sigma_{s_t}^2\right)
\end{aligned}
$$

Priors: $\alpha_k \sim \mathcal N(4, 1.5^2)$, $\beta_{kj} \sim \mathcal N(0, 1)$,
$\sigma_k \sim \text{HalfNormal}(1)$ restricted to $\sigma_0 < \sigma_1$ (ordering removes
label switching: regime 0 = "normal", regime 1 = "stressed"), and each row
$P_{k,\cdot} \sim \text{Dirichlet}$ with 20 on the diagonal and 1 elsewhere (prior mean
≈ 0.95 probability of staying, i.e. spells of a few weeks).

**Inference.** The discrete states are summed out with the forward algorithm, so the
likelihood NUTS sees is

$$
p(y_{1:T} \mid \theta) = \sum_k \alpha_T(k), \qquad
\alpha_t(k) = p(y_t \mid s_t = k) \sum_j \alpha_{t-1}(j) P_{jk},
$$

computed in log space with `jax.lax.scan`. After sampling, forward-backward gives per draw
the **filtered** $p(s_t \mid y_{1:t})$ (what we could have said on day $t$) and the
**smoothed** $p(s_t \mid y_{1:T})$, averaged over draws. Both algorithms are tested against
brute-force enumeration of all regime paths (`tests/test_price_regimes.py`).

## Model v2: Markov-switching regression with AR(1) errors

v1's residuals on real data have lag-1 autocorrelation 0.67, so its regimes soak up slow
price movements. v2 lets the deviation from each regime's level carry over (Hamilton 1989):

$$
\begin{aligned}
\mu_t^{k} &= \alpha_k + x_t^\top \beta_k \\
y_t \mid s_{t-1} = j,\ s_t = k &\sim \mathcal N\!\left(\mu_t^{k} + \phi_k\,(y_{t-1} - \mu_{t-1}^{j}),\ \sigma_k^2\right)
\end{aligned}
$$

Because the density of $y_t$ depends on both $s_{t-1}$ and $s_t$, the forward recursion sums
over regime pairs: $\alpha_t(k) = \sum_j \alpha_{t-1}(j)\, P_{jk}\, p(y_t \mid y_{t-1}, j, k)$.
The first day uses the stationary AR(1) density. $K = 1$ is a plain regression with AR(1)
errors. Priors as v1, plus $\phi_k \sim \text{Uniform}(-1, 1)$. Starting values: equal
$\alpha$ and $\phi = 0.7$ in every regime, σ ascending from sd($\Delta y$). The
forward-backward pass, the one-step densities and the reduction to v1 at $\phi = 0$ are tested
against brute force; on synthetic data with $\phi = (0.7, 0.3)$ the posterior covers the truth.

**Reading the coefficients.** With $\phi$ near 1 (see results), $y_t - y_{t-1} \approx
\mu_t - \mu_{t-1}$ plus noise, so $\beta$ mainly measures how *changes* in the covariates
move the price, and $\alpha$ is weakly identified.

## Model comparison (`evaluate.py`)

Fit on 2015–2023, then score 2024-01-01 to 2026-12-13 (1078 days) by the one-step-ahead log
predictive density $\log \tfrac1S \sum_s p(y_t \mid y_{<t}, \theta_s)$, parameters held at the
training posterior. v0 and v1 are scored as v2 with $\phi = 0$. Random walk = $y_t \sim
\mathcal N(y_{t-1}, s)$ with $s$ from the training period.

| Model | Test log score | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| v2, K = 3 | **260** | −5 | 27 | 239 |
| v2, K = 2 | −173 | −133 | −105 | 64 |
| v2, K = 1 (AR(1), no regimes) | −320 | −220 | −129 | 29 |
| v1, K = 2 | −326 | −300 | −136 | 110 |
| random walk | −540 | −297 | −213 | −29 |
| v0 | −781 | −269 | −283 | −228 |

v2 with K = 3 is best in every test year: ~0.40 per day better than K = 2, i.e. the observed
prices get on average ~1.5 times higher predictive density. Persistence alone (v2, K = 1)
beats v0 by ~0.43 per day; regimes add more on top.

## Results on real data (v2, K = 3, 2015-01-01 to 2026-12-13, 2 of 4 chains kept)

| | Regime 0 | Regime 1 | Regime 2 |
|---|---|---|---|
| σ (innovation) | 0.045 | 0.10 | 0.73 |
| φ | 0.995 | 0.98 | 0.74 |
| β asinh DE price | 0.02 | **0.49** | 0.11 |
| β filling deviation | −0.37 | −0.18 | −0.30 |
| β off-day | −0.04 | −0.03 | −0.19 |
| P(stay) | 0.96 | 0.93 | 0.73 |
| Share of days | 40 % | 52 % | 9 % |

- **Regime 0** (calm, NO2 barely moves with Germany) dominates 2015–2019 (57–87 % of days)
  and almost disappears after 2022 (≤ 2 % per year).
- **Regime 1** (tracks German price changes) dominates from 2021 (71–93 % of days).
- **Regime 2** (shocks): median spell 2 days, more weekends than average, median NO2/DE ratio
  0.54 (NO2 drops well below Germany). 26 % of days in 2024.

The shift from regime 0 to 1 falls in 2020–2021, the same time as NordLink (Dec 2020), North
Sea Link (Oct 2021) and the start of the energy crisis. The model finds the break from prices
and filling alone; it does not say which of these explains it. R-hat ≤ 1.007, ESS ≥ 460, no
divergences in the kept chains.

## Results on synthetic data (v1, 10 years, 4 chains × 1000 draws)

- R-hat ≤ 1.004, bulk ESS ≥ 2500, no divergences.
- 22 of 22 true parameters inside their 90% posterior intervals.
- Smoothed regime classification correct on 99.4% of days.

## Known issue: a poor local mode (handled by initialisation)

With default random initialisation, single chains on 2 years of synthetic data got stuck
in 3 of 4 seeds, in a mode where both $\sigma_k$ squeeze together (≈ 0.165) and the log
density is ~35 lower than at the truth. Cause: the ordering constraint stops a chain that
starts with the calm regime in the high-$\sigma$ slot from swapping labels. Fix:
`model_v1.initial_values` starts every chain at α = quantiles of $y$, σ = low/high
fractions of sd($y$), β = 0, $P_{kk}$ = 0.95. After that, 0 of 24 chains got stuck.

**Caveat:** all chains now start at the same point, so R-hat can no longer reveal
multimodality. On real data, also run some chains from random starting points
(`init_to_uniform`) and compare log densities. If the regimes in real data are not
separated mainly by volatility, ordering by σ may be the wrong identifying restriction.

**On real data, chains still get stuck despite the same start** (warmup randomness): v1 K = 2
on 2015–2023 kept 2 of 4 chains (the others ~790 worse in mean potential energy), v2 K = 3 on
all data kept 2 of 4 (one ~200 worse, one ~8 worse in a nearby mode with R-hat 1.67 if
included). `fit.kept_chains` drops chains more than `STUCK_TOLERANCE = 3` worse than the best;
chains in the same mode differ by < 1. Which chains were kept is in `meta.json`. This is a
pragmatic fix, not a sampler that explores the modes; tempering or more chains would be
the principled route.

## Open decisions for August

Decided for now (2026-12-19, can be revisited): `asinh` transform, linear interpolation of
filling, off-day dummy, AR(1) errors (v2), out-of-sample log score for model comparison.

1. **"Normal" filling.** NVE's median uses today's 20-year window, which looks into the
   future for early years. Option: compute our own rolling median from past years only.
2. **Priors.** All are first guesses, especially the stickiness (20 vs 1), $\alpha$'s scale
   and the flat prior on $\phi$. Prior predictive checks are not done yet.
3. **K = 3, and what switches.** $\alpha$ is nearly the same in all regimes; letting only
   σ, φ and β switch (shared α) is a natural simplification.
4. **φ near 1 in regimes 0 and 1.** Close to a unit root. Alternatives: model changes
   $\Delta y$ directly, or an error-correction form where the price is pulled toward a level
   set by Germany and filling.
5. **Stuck chains.** Dropping chains is pragmatic (see above); consider more chains or
   parallel tempering, and whether σ is the right ordering.
6. **Net export and more covariates** (ENTSO-E): flows, NO1/NO5 prices, gas price, wind.

## Model v3: time-varying regression (state space, DRAFT)

Specification: [`docs/modell-v3-tidsvarierende.md`](../../docs/modell-v3-tidsvarierende.md)
(August). Implemented as specified; deviations are listed under "Open questions (v3)".

$$
\begin{aligned}
y_t &= \alpha + \beta^{DE}_t d_t + \beta^{F}_t f_t + \gamma^\top c_t + u_t, &
u_t &= \phi u_{t-1} + \varepsilon_t, \ \varepsilon_t \sim \mathcal N(0,\sigma^2) \\
\beta^{DE}_t &= \beta^{DE}_{t-1} + \eta^{DE}_t, \ \eta^{DE}_t \sim \mathcal N(0,\tau_{DE}^2) &
\beta^{F}_t &= \beta^{F}_{t-1} + \eta^{F}_t, \ \eta^{F}_t \sim \mathcal N(0,\tau_F^2)
\end{aligned}
$$

$d_t$ = centred asinh(DE price), $f_t$ = filling deviation × 10, $c_t$ = off-day + Fourier
($k = 1, 2$). Priors as in the spec: $\alpha \sim \mathcal N(4, 1.5^2)$, $\gamma_j \sim \mathcal N(0,1)$,
$\phi \sim U(-1,1)$, $\sigma \sim HN(1)$, $\tau_{DE} \sim HN(0.01)$, $\tau_F \sim HN(0.005)$,
$\beta^{DE}_0 \sim \mathcal N(0.3, 0.3^2)$, $\beta^F_0 \sim \mathcal N(-0.3, 0.3^2)$, stationary $u_0$.

**Inference.** `model_v3.kalman_filter` (Joseph form, float64) gives the exact marginal
likelihood, added with `numpyro.factor`; NUTS runs over the 10 fixed parameters. States per
posterior draw from the RTS smoother (`rts_smoother`). One likelihood + gradient on 4 365
days takes 0.55 ms; a full fit (4 × 1000 draws) takes 17 s. No observation noise was needed.

**Tests** (`tests/test_model_v3.py`): Kalman likelihood = brute-force multivariate normal
(T = 30, 1e-6); $\tau = 0$ with a known initial state = `model_v2.one_step_log_density`, K = 1;
RTS smoother = exact Gaussian conditional (T = 20); with the true parameters the smoothed 90 %
band covers an S-curve $\beta^{DE}$ and a linear $\beta^F$ on ≥ 85 % of days.
**Synthetic NUTS fit** (`fit --model v3 --source synthetic`, 8 years, spec section 4): the
90 % band covers the true path on 95 % ($\beta^{DE}$) and 100 % ($\beta^F$) of days.

### Results on real data (2015-01-01 to 2026-12-13, 4 of 4 chains, 0 divergences, R-hat ≤ 1.003)

| | posterior mean | 89 % interval |
|---|---|---|
| $\phi$ | 0.960 | 0.952 – 0.968 |
| $\sigma$ | 0.165 | 0.161 – 0.169 |
| $\tau_{DE}$ | **0.108** | 0.101 – 0.114 |
| $\tau_F$ | 0.0024 | 0.0002 – 0.0055 |

Smoothed states, yearly medians (`results/price_regimes/v3_real/states.parquet`,
figures `beta_de.png`, `beta_fill.png`):

| year | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $\beta^{DE}$ | 0.16 | 0.12 | 0.10 | 0.20 | 0.12 | 0.13 | 0.37 | 0.60 | 0.54 | 0.59 | 0.69 | 0.56 |
| % per 10 pp less water | 39 | 40 | 42 | 45 | 49 | 53 | 51 | 49 | 46 | 44 | 44 | 44 |

What the model says, and what it does not:

1. **$\tau_{DE}$ is ten times its prior scale.** The data do not support a slowly wandering
   $\beta^{DE}$: the coefficient moves a lot from day to day (daily 90 % band ≈ 0.55 wide),
   and the random walk is soaking up day-to-day noise that scales with $|d_t|$ (a form of
   heteroscedasticity). The *level* of $\beta^{DE}$ still shifts clearly: yearly median
   0.10–0.20 in 2015–2020, 0.37 in 2021, 0.54–0.69 in 2022–2026.
2. **The filling effect has not clearly weakened.** $\tau_F$ is small, and the change in
   $\beta^F$ over time (39 % → 53 % → 44 % per 10 pp less water) lies well inside the 90 %
   band (≈ ±15–20 percentage points). The crude weekly regression in the spec (33 % → 18 %)
   is not reproduced. So figure 2 does *not* currently support the hypothesis that the
   water is priced less by its own scarcity. Neither result would be a causal proof.
3. **Out-of-sample log score** (fit up to 2023-12-31, 1 078 test days, same days as
   `evaluate.py`): v3 **179**, v2 K = 3 **260**, v2 K = 1 −320, random walk −540. Letting the
   coefficients vary gains 500 over a fixed regression, but the three-regime model is still
   better, mostly in 2024 (v3 −81 vs v2 −5) and 2026 (172 vs 239); v3 is better in 2025
   (88 vs 27).

### Known weaknesses (v3)

- **Gaussian noise.** Price spikes have heavy tails; a t-distribution breaks the Kalman
  filter. Alternatives: a mixture, or a regime-switching Kalman filter (Kim filter), i.e.
  v2 and v3 combined. The large $\tau_{DE}$ suggests this is the next step (see below).
- **Filling against the normal:** NVE's 20-year median looks forward in the early years
  (v2, point 1). This affects the level of $\beta^F_t$ early on more than its change.
- **No gas price:** a higher $\beta^{DE}_t$ may partly reflect gas becoming a larger common
  driver of both prices, not only the cables. No openly licensed gas price yet.
- **Net export** comes with ENTSO-E and is a natural third time-varying term.

### Open questions (v3), for August

1. **Deviations from the spec.**
   - State bands are drawn from each draw's Gaussian *marginal* (filtered and smoothed), not
     from whole paths with a Durbin–Koopman simulation smoother. The daily quantiles are the
     same; only path functionals (e.g. "β rose by X between two dates") need paths.
   - Tests are in `tests/test_model_v3.py`, not `tests/test_price_regimes.py`, and the NUTS
     recovery (spec 4.4) runs through `fit --source synthetic`, not pytest. With a
     deterministic S-curve there is no true $\tau$, so "τ is covered" cannot be checked.
   - v3 is not yet in `evaluate.py` SPECS (that refits every model); `fit --train-until`
     scores v3 against the stored v2 one-step densities on the same days instead.
   - `site/_regimes.pass_through_data` does not exist on main; `plot_v3.py` computes a
     365-day rolling OLS of daily changes. It gives 0.03–0.09 before 2021 and 0.2–0.45 after,
     lower than the 25 % → 65–75 % quoted in the spec. Which OLS did the spec use?
2. **Fast + slow coefficient.** $\beta^{DE}_t = b_t + \xi_t$ with $b_t$ a slow random walk and
   $\xi_t$ iid daily noise is still linear-Gaussian (add $\xi$ to the state) and would
   separate the slow trend the spec is after from the daily noise. Needs your approval.
3. **Merge v2 and v3** (Kim filter): regimes for the noise level (calm / shocks), time-varying
   coefficients within. Approximate likelihood (collapsing K² Gaussians to K per step).
