# Model v4: weekly trends with event steps (DRAFT, awaiting August's review)

Why: daily prices are too noisy to say anything about what changed (model v3 spent its
time-varying coefficient on day-to-day noise). The site's questions are about years and
seasons, and about what happened when. v4 models **weekly** targets as slow trends plus
steps at dated events from `data/events.yaml`.

Two kinds of target, one model:

| target | y_t | continental driver | water |
|---|---|---|---|
| `level <zone>` | asinh(weekly mean price) | DE price (not for DE itself) | filling and snow in the zone (Norwegian zones only) |
| `coupling NO2-<n>` | empirical logit of the share of the week with the same price | – | NO2 filling |

Zones: NO2, DE, NL, DK1, SE4 (openly licensed prices, results in `results/trends/`). NO1 and
NO3–NO5 use their own filling and prices that may not be published: fetch them with
`uv run python -m ingest.local_prices`; results go to `results/local/trends/` (git-ignored).

**Snow** (snow, soil and ground water, `snow=True`) is part of the model for the Norwegian price
levels, approved by August 2026-12-21 ([background](../../docs/modell-v4-flyt-og-sno.md)). It is
not tested for the coupling targets, which are unchanged. **Net export** (`flow="same"` or
`"lagged"`) stays out: price and flow are set in the same auction. `extensions.py` compares both.

## Model

$$
\begin{aligned}
y_t &= \mu_t + \beta_t x_t + \theta f_t + \zeta s_t + \gamma^\top c_t + \textstyle\sum_e \delta_e S_{et} + u_t \\
\mu_t &= \mu_{t-1} + \nu_t, \quad \nu_t \sim \mathcal N(0, \tau_\mu^2) && \text{trend} \\
\beta_t &= b_t + \textstyle\sum_e \kappa_e S_{et}, \quad b_t = b_{t-1} + w_t,\ w_t \sim \mathcal N(0, \tau_\beta^2) && \text{coupling to the continent} \\
u_t &= \phi u_{t-1} + \varepsilon_t, \quad \varepsilon_t \sim \mathcal N(0, \sigma^2 \lambda_t),\ \lambda_t \sim \text{InvGamma}(2, 2) && \text{short run, Student-}t_4
\end{aligned}
$$

$S_{et}$ = 1 from the week of event $e$ (events need ≥ 26 weeks after them). $x_t$ = centred
asinh(DE price); $f_t$ = filling minus its moving normal × 10; $s_t$ = snow, soil and ground water
minus NVE's normal, in the same energy unit as $f_t$; $c_t$ = Fourier ($k=1,2$).

**Priors** (`model.PRIORS`): $\gamma \sim \mathcal N(0, 0.5^2)$, $\theta \sim \mathcal N(0, 0.5^2)$,
$\zeta \sim \mathcal N(0, 0.5^2)$,
$\phi \sim U(-1,1)$, $\sigma \sim HN(0.5)$ (coupling $HN(1)$), $\tau_\mu \sim HN(0.03)$ per week
(coupling $HN(0.1)$), $\tau_\beta \sim HN(0.02)$, $\mu_0 \sim \mathcal N(\bar y_{1:13}, 1)$ (coupling
$1.5^2$), $b_0 \sim \mathcal N(0.5, 0.5^2)$. Event steps: $\delta_e, \kappa_e \sim t_3(0, 0.25)$
(coupling $\delta_e \sim t_3(0, 0.75)$): heavy tails, mass near zero.

**Inference.** Given $\lambda$, the model is linear-Gaussian: the Kalman filter (`models/core/kalman.py`,
Joseph form, float64) sums out $(\mu, b, u)$; NUTS samples the fixed parameters and the
$\lambda_t$. Joint state paths per draw by forward filtering, backward sampling, so every
component and every difference between periods has a proper posterior.
`model.components` gives trend, continent ($\beta_t x_t$), filling, snow, season and noise; they
add up to $y_t$ exactly in every draw. "Underlying" = trend + continent.

## Tuning (what was tried, and why the current choices)

All on `level NO2`, fitted up to 2023-12-31 and scored on the 156 weeks of 2024–2026 by the
one-step log score of the **price in EUR/MWh** (Jacobian added, so scales are comparable;
events after the training period left out). `uv run python -m models.trends.check`.

| variant | test log score |
|---|---|
| asinh(p), Gaussian noise | −630.7 |
| asinh(p/20) / asinh(p/50) | −642.8 / −655.3 |
| asinh(p/20), fixed β | −633.9 |
| asinh(p), fixed β / τ_β prior 0.005 / no events | −632.0 / −631.2 / −631.9 |
| **asinh(p), Student-t noise (chosen)** | **−622.3** |
| Student-t, fixed β / no events | −620.3 / −622.3 |
| random walk | −687.6 |

The table is from before snow. With snow, on the same weeks: chosen model **−617.1** (gain 5.6 ± 2.1),
Gaussian noise −626.2, fixed β −615.7, no events −616.8 (`checks_level_NO2.json`).

- **Event prior**: a horseshoe (λ ~ HalfCauchy) gave 17–25 divergences on synthetic data;
  Student-t(3) on the effect directly gives 0 and the same shrinkage. Scale 0.1 vs 0.25
  made little difference to calibration; 0.25 shrinks large true effects less.
- **Student-t noise** is the largest gain (+8.4). With Gaussian noise the wet year 2020
  (NO2 near zero, residuals −6.6σ) pushed β up to 1.1 and created a spurious β step at
  NordLink. Residual excess kurtosis 11.4 → −0.2.
- Fixed vs random-walk β differ by ≤ 2: not distinguishable out of sample. Random walk kept,
  so gradual change is not forced into the event dates.
- Events do not improve forecasts of 2024–26 (expected: they describe level shifts).

## Checks (`tests/test_trends.py`, `check.py`)

- Kalman likelihood = brute-force multivariate normal; RTS smoother and backward sampler =
  exact Gaussian conditional (means 1e-6; sampler moments from 4 000 draws).
- Components add up to $y_t$; event steps drop events with too little data after them.
- Synthetic recovery (slow test, and 20 extra simulations with random true steps): 90 %
  coverage 0.80 / 0.95 / 0.90 for a step that coincides with a β step, a zero step, and a
  separate step; posterior median ≈ 0.9 × truth (mild shrinkage); 0 divergences.
- **Placebo events** on real data (10 fake dates ≥ 20 weeks from real events, one at a time):
  for `level NO2` with snow, 3 of 20 intervals exclude zero (level step at 2025-04, β steps at
  2016-02 and 2016-06). Without snow it was 2 of 20, and 2 are expected for 90 % intervals. The two
  dates in 2016 are four months apart and probably pick up the same change in β. `coupling NO2-DK1` 1 of 8 with the old dates, see below.
- Residuals (standardised innovations, Student-t model with snow): lag-1 autocorrelation −0.01,
  excess kurtosis −0.1, 3 % beyond ±2.
- All 9 real fits: 0 divergences, R-hat ≤ 1.004, bulk ESS ≥ 1 400, 11–19 s each.

## Results (2015 – 2026-12, figures in `results/trends/figures/`)

**Coupling (same price as NO2).** "Same price" allows for cable losses since 2026-12-21: gaps
below 0.5 EUR/MWh, or equal to the loss on the direct cable (`analysis/coupling.py`; 2.9 % on
Skagerrak from 18 Feb 2021, 3.2 % on NorNed from 18 Nov 2015, 3.1 % on NordLink). Before that
fix, hours with spare cable capacity counted as different prices.

- The share against DK1 fell from 66 % (2015) to 24 % (2020), stayed near 30 % from 2021 until
  October 2024, and is 6 % since. SE4 (no cable to NO2, no loss rule): 66 %, 29 %, 17 %, 6 %.
- At flow-based market coupling (Oct 2024) all four pairs fall abruptly: logit step −1.5 (DE),
  −1.8 (NL), −1.4 (DK1), −1.1 (SE4), all 90 % intervals below zero.
- The steps at the Nord Stream stop (+1.1 to +1.2 for DE and DK1) were an artefact of the old
  measure: now +0.1, intervals around zero. NL (+0.8) includes zero as before; SE4 (+1.3) is
  unaffected by the fix and still excludes zero.
- New: steps at NordLink for DE (+1.8 [0.5, 3.2]) and NL (+2.2 [0.9, 3.6]). They follow the wet
  year 2020, when NO2 was decoupled from everyone, so they are not evidence of a cable effect.
- Water: 10 pp more than normal goes with a lower share against DE (θ = −0.20 ± 0.09) and NL
  (−0.36 ± 0.09); nothing detectable for DK1 (0.01 ± 0.08) and SE4 (−0.02 ± 0.09).

The placebo test for the coupling targets (`checks_coupling_NO2-DK1.json`) predates the fix and
must be rerun before any coupling step is published (experiment E2026-12-21-1, part B).

**Price level.** NO2's underlying level was below the continent's until 2020 and has
followed it more closely since, still lower. The NO2 trend is stiff ($\tau_\mu$ ≈ 0.007) and
the long-run rise shows up as steps at NordLink (+0.31 [0.11, 0.48], ≈ +36 %) and, weaker, at
NSL. Water: 10 pp more water than normal ≈ 19 % lower NO2 price ($\theta$ = −0.21 ± 0.02). Snow: the
same energy in snow and soil water ≈ 12 % lower ($\zeta$ = −0.12 ± 0.02), about 60 % as much. $\theta$
and the event steps hardly change when snow is added, so the two measure different things
(correlation 0.03).

**How to read the event steps (important).** A step measures how much the level changed
around that date, *not* the effect of the event. The built-in control shows this: Germany
gets steps of +0.31 at North Sea Link (a Norway–UK cable) and at the invasion of Ukraine:
that is the gas crisis of autumn 2021–2022 landing on the nearest event dates. NordLink,
NSL and the energy crisis are within 15 months of each other and cannot be separated. Site
text must say "samtidig med", never "på grunn av".

## Known weaknesses and open questions for August

1. **No gas or CO2 price.** The trend and the event steps absorb what are common drivers.
   With gas/CO2 as regressors the steps at NordLink/NSL would mean much more. Highest priority.
2. **Overattribution to events** when the trend is stiff and a real regime change happens
   near an event (above). A placebo test cannot detect this; only better covariates can.
   Option: also report a model without event steps next to it.
3. **Norgespris (1 Oct 2025) coincides with 15-minute day-ahead** (go-live 1 Oct 2025): the
   DK1 β step at that date (−0.28) cannot be attributed to either. Add the 15-min switch to
   `data/events.yaml`?
4. Continental driver is Germany only; with ENTSO-E, a cable-capacity-weighted index of
   neighbours (DE, NL, DK1, SE, GB) is the natural replacement.
5. ν = 4 is fixed; a prior on ν is possible but costs sampling time.

## Gas price (optional, local only until the licence is confirmed)

`tdata.build(..., gas=True)` adds $g_t$ = centred log of the World Bank Pink Sheet
"Natural gas, Europe" (TTF from April 2015, monthly, $/mmbtu, interpolated to weeks) with a
fixed coefficient $\eta \sim \mathcal N(0, 1)$: the elasticity of the target to the gas price.
Fetch with `uv run python -m ingest.worldbank`. The licence of the Pink Sheet is not stated
(see `ingest/worldbank.py`), so the raw data is gitignored and no result using it is
committed. Local comparison (2026-12-20, before snow, all 0 divergences):

| target | η | event steps that changed | test log score without → with gas |
|---|---|---|---|
| level DE | 0.61 [0.51, 0.72] | NSL +0.31 → +0.20, invasion +0.30 → +0.17 (both now include 0) | −687.5 → −686.3 |
| level NO2 | 0.41 [0.20, 0.62] | NordLink +0.32 → +0.26 [0.02, 0.44] | −622.7 → −622.3 |
| coupling NO2-DK1 | −0.19 [−0.82, 0.41] | none | −224.9 → −225.3 |

Gas takes over what the crisis-period event steps absorbed in Germany, as expected. Monthly
resolution limits what it adds to weekly forecasts. The gas price is in US dollars; the
EUR/USD rate moved 1.05–1.20 in this period, small next to the gas price itself.
