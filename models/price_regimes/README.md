# Flagship 1: price regimes in NO2

**Status: DRAFT written by Claude, awaiting August's review.** Runs end to end on synthetic
data. Real data needs the ENTSO-E ingest (phase 2).

```bash
uv run python -m models.price_regimes.fit --model v1 --source synthetic   # ~20 s
uv run python -m models.price_regimes.fit --model v0 --source synthetic
uv run pytest tests/test_price_regimes.py
```

## Files

| File | What |
|---|---|
| `data.py` | Data contract (`SCHEMA`), `load(source)`, `prepare()` → `ModelData(y, X, ...)` |
| `synthetic.py` | Simulated data from v1 with known parameters (`default_truth()`) |
| `model_v0.py` | Baseline: Bayesian linear regression |
| `model_v1.py` | Markov-switching regression, forward-backward, regime probabilities |
| `fit.py` | NUTS, ArviZ diagnostics, writes `results/price_regimes/<model>_<source>/` |

## Data

One row per day, columns in `data.SCHEMA`: `price_no2`, `price_de` (EUR/MWh daily mean),
`net_export_gwh` (NO2 net physical export) and `filling_deviation` (NO2 filling minus
20-year median). Swapping synthetic for real data is `load("real")`; the models only see
`prepare()`'s output.

- $y_t = \log(\text{price}_{\text{NO2},t})$
- $x_t$ = standardised `filling_deviation`, `log(price_de)`, `net_export_gwh`, followed by
  annual Fourier terms $\sin(2\pi k d_t / 365.25)$ and $\cos(2\pi k d_t / 365.25)$ for $k = 1, 2$,
  where $d_t$ is the day of the year.

## Model v0: linear regression

$$
y_t = \alpha + x_t^\top \beta + \varepsilon_t, \qquad \varepsilon_t \sim \mathcal N(0, \sigma^2)
$$

Priors: $\alpha \sim \mathcal N(4, 1.5^2)$ (log EUR/MWh, so roughly 3 to 1000 EUR/MWh),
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

## Results on synthetic data (10 years, 4 chains × 1000 draws)

- R-hat ≤ 1.003, bulk ESS ≥ 2500, no divergences.
- 20 of 20 true parameters inside their 90% posterior intervals.
- Smoothed regime classification correct on 99.2% of days.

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

## Open decisions for August

1. **Zero and negative prices.** `log(price)` fails for them; `data.validate` refuses
   non-positive prices for now. Options: shifted log, `asinh`, or model price directly.
2. **Weekly filling → daily.** NVE is weekly. Options: forward-fill or interpolate.
3. **"Normal" filling.** NVE's median uses today's 20-year window, which looks into the
   future for early years. Option: compute our own rolling median from past years only.
4. **Priors.** All are first guesses (see above), especially the stickiness (20 vs 1) and
   $\alpha$'s scale. Prior predictive checks are not done yet.
5. **K = 2 vs 3**, and whether every coefficient should switch, or only some.
6. **Model comparison.** LOO/WAIC are not implemented yet. For an HMM, pointwise
   log-likelihood is not independent across days; one-step-ahead predictive densities
   $\log p(y_t \mid y_{1:t-1})$ from the forward pass plus out-of-sample evaluation are
   probably more honest than PSIS-LOO.
