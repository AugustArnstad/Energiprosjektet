# Status 2026-12-21

## Modellene
| Modell | Oppløsning | Spesifikasjon i én linje | Log score, ut av utvalget | Viktigste funn |
|---|---|---|---|---|
| v0 | døgn | Bayesiansk lineær regresjon på asinh(pris) | −781 | Referanse |
| v1, K = 2 | døgn | Markov-regimer uten AR | −326 | Regimene tar opp treghet (residual lag-1 0,67) |
| v2, K = 3 | døgn | Markov-regimer med AR(1) per regime | **260** | Rolig regime til 2020, tysk-følgende fra 2021, korte sjokk |
| v3 | døgn | Kalman, vandrende β^DE og β^F | 179 | β^DE tar opp døgnstøy (τ_DE ti ganger priorskalaen); nivået steg likevel i 2021 |
| **v4** (hovedspor) | uke | Trend + β_t · tysk pris + fylling + hendelsestrinn + AR(1) med Student-t-støy | **−622,3** (nivå NO2, 156 uker; random walk −687,6) | Se under |

Døgn (1078 dager, asinh-skala) og uke (156 uker, EUR/MWh) kan ikke sammenlignes med hverandre. v3 og v4 deler nå Kalman-filter i `models/core/`.

## Siste resultater
- v4: 9 mål (nivå NO2, DE, NL, DK1, SE4; kobling NO2 mot DE, NL, DK1, SE4), 624 uker, 2015-01-05 til 2026-12-14. Alle: 0 divergenser, R-hat ≤ 1,004, ESS ≥ 1390, 10–18 s per tilpasning.
- v2 K = 3: 2 av 4 kjeder beholdt, R-hat 1,007, ESS 460. v3: 4 av 4 kjeder, R-hat 1,002. Data til 2026-12-13.

### Hendelsestrinn i v4 (`results/trends/*/events.csv`, 9 hendelser, 5 %–95 %)
16 av 117 intervaller utelukker null (13,7 %): 9 av 81 for nivåmålene (11 %) og 7 av 36 for kobling (19 %). Agendaens «ca. 11 %» gjelder altså bare nivåmålene.

| Mål | Hendelse | Trinn | Median [5 %, 95 %] |
|---|---|---|---|
| kobling DE / DK1 / NL / SE4 | flytbasert (2024-10-30) | nivå | −2,85 / −1,81 / −2,25 / −1,11 (alle under 0) |
| kobling DE / DK1 / SE4 | Nord Stream-stans (2022-08-31) | nivå | +1,14 / +1,21 / +1,31 (alle over 0) |
| nivå NO2 | NordLink (2020-12-09) | nivå | +0,32 [0,12, 0,51] |
| nivå NO2 | **Viking Link (2023-12-29)** | nivå | **−0,45 [−0,72, −0,11]** |
| nivå DE | NSL / invasjonen | nivå | +0,31 / +0,31 |
| nivå NL | NSL (nivå), strømstøtte (β) | | +0,23 / +0,21 |
| nivå DK1 | Norgespris + kvarterspriser (nivå, β), invasjonen (β) | | +0,13 / −0,29 / +0,24 |

### Hull i kontrollene
- `results/trends/checks_*.json` (placebo og residualer) finnes bare for **nivå NO2** (placebo 0 av 16) og **kobling NO2-DK1** (1 av 8), og ble kjørt **før** fem nye hendelser ble lagt til og modellene tilpasset på nytt.
- Kobling mot DE, NL og SE4 og de andre nivåmålene mangler placebotest.
- Trinnene ved Viking Link og Nord Stream-stansen er nye og ikke omtalt i `models/trends/README.md`. Ingen av dem er prøvd mot regelen for publisering (placebo OG stabilitet når drivere legges til).
- Trinnet ved NordLink med gass (lokalt): +0,26 [0,02, 0,44], altså svakere og nær null.
- Testperioden starter 2024-01-01, tre dager etter Viking Link-datoen.

## Åpne beslutninger og spørsmål for August (ordrett fra README-ene)

### v4 (`models/trends/README.md`)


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

### v0–v2 (`models/price_regimes/README.md`)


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

### v3 (`models/price_regimes/README.md`)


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

*Merknad: v4 punkt 1 er delvis løst (gass finnes lokalt, CO2 mangler), og 15-minutters day-ahead i punkt 3 er lagt inn i `data/events.yaml`.*

## Data
| Data | Periode | Merknad |
|---|---|---|
| `data/processed/prices/` (time og døgn: NO2, DE, NL, DK1, SE4) | 2015-01-01 – 2026-12-21 | Åpen lisens |
| `data/processed/nve_reservoir.parquet` | 1995 – 2026-12-13 | Uke, alle områder |
| `data/processed/weather/` (temperatur NO1–NO5, vind Nord-Tyskland) | til 2026-12-17 | Døgn, **ikke brukt i noen modell ennå** |
| `results/coupling/weekly.parquet` | 2014-12-29 – 2026-12-21 | Ukepris og andel tid med lik pris |
| `results/filling_normal/weekly.parquet` | 1995 – 2026-12-13 | Glidende normal |
| `results/daily_profile/` | 2015 – 2026-12 | Ikke committet ennå |
| `data/raw/worldbank/pink_sheet.parquet` (gass, måned) | til 2026-11 | **Bare lokalt**: lisensen er ikke bekreftet |

**Mangler:** ENTSO-E (NO1, NO3–NO5, flyt, eksport, last, produksjon), åpen CO2-pris, tilsig og snø (NVE HydAPI).

## Eksperimenter
Ingen ennå: `forskning/eksperimenter/` finnes ikke.

## Siste beslutning
Ingen. Dette er det første forskningsmøtet.
