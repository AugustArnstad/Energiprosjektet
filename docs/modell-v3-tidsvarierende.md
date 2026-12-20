# Modell v3: tidsvarierende regresjon (tilstandsrom)

> Oppgavebeskrivelse for kodeagenten i VS Code. Les hele før du begynner.
> Modellen er et **utkast som August skal godkjenne**: implementer, test og rapporter, men ikke endre
> spesifikasjonen (priors, likelihood, struktur) uten at han har sagt ja. Avvik skal stå i
> «Åpne spørsmål» nederst i README, ikke bare gjøres.

## 1. Hvorfor

Figuren på «Pris og regimer» viser tre ting som v2 ikke kan måle godt:

1. Hvor mye av en tysk prisendring som slår inn i NO2, har steget fra ca. 25 % før 2021 til 65–75 % nå
   (glidende OLS på daglige endringer). v2 med tre faste regimer flater ut på ca. 45 % og henger etter.
2. En grov regresjon på ukedata tyder på at effekten av fyllingsgraden har blitt **svakere**
   (+33 % pris per 10 prosentpoeng mindre vann i 2015–2020, +18 % i 2023–2026).
3. Augusts hypotese: tettere kobling til kontinentet gjør at vannet prises mer etter kontinentets pris
   og mindre etter egen knapphet («vannet har blitt dyrere fordi vi er tettere på kontinentet»).

Spørsmålet v3 skal svare på, med usikkerhet: **Hvordan har effekten av tysk pris og effekten av
fyllingsgraden endret seg over tid?** Det gjør vi ved å la koeffisientene være tilstander som vandrer
sakte, i stedet for å bytte mellom noen få faste verdier.

## 2. Modellen

Samme data og transformasjon som v2 (`models/price_regimes/data.py`):
$y_t = \operatorname{asinh}(\text{pris}_{\text{NO2},t})$, ett døgn per rad, 2015-01-01 til siste dag.

**Kovariater, ikke standardisert, slik at koeffisientene kan leses direkte:**

| Symbol | Hva | Skala |
|---|---|---|
| $d_t$ | $\operatorname{asinh}(\text{pris}_{\text{DE},t}) - \overline{\operatorname{asinh}(\text{pris}_{\text{DE}})}$ | sentrert; $\beta^{DE}$ er da elastisitet (≈ «andel som slår inn») |
| $f_t$ | `filling_deviation` × 10 | 1 enhet = 10 prosentpoeng over normalt |
| $c_t$ | `off_day` og Fourier-ledd ($k = 1, 2$) | som i v2 |

**Tilstandsrom:**

$$
\begin{aligned}
y_t &= \alpha + \beta^{DE}_t d_t + \beta^{F}_t f_t + \gamma^\top c_t + u_t \\
u_t &= \phi\, u_{t-1} + \varepsilon_t, && \varepsilon_t \sim \mathcal N(0, \sigma^2) \\
\beta^{DE}_t &= \beta^{DE}_{t-1} + \eta^{DE}_t, && \eta^{DE}_t \sim \mathcal N(0, \tau_{DE}^2) \\
\beta^{F}_t &= \beta^{F}_{t-1} + \eta^{F}_t, && \eta^{F}_t \sim \mathcal N(0, \tau_{F}^2)
\end{aligned}
$$

Tilstandsvektoren er $s_t = (\beta^{DE}_t, \beta^{F}_t, u_t)$ med transisjonsmatrise
$\operatorname{diag}(1, 1, \phi)$ og støykovarians $\operatorname{diag}(\tau_{DE}^2, \tau_F^2, \sigma^2)$.
Observasjonslikningen er $y_t - \alpha - \gamma^\top c_t = (d_t, f_t, 1)\, s_t$, uten egen
observasjonsstøy, fordi all støy går gjennom $u_t$. Hvis Kalman-filteret blir numerisk ustabilt,
legg til en liten observasjonsstøy $\sigma_{obs} = 10^{-3}$ og si fra.

**Hvorfor $u_t$ ligger i tilstanden:** v2 fant $\phi \approx 0{,}99$. Uten AR-ledd ville tilstandene
$\beta_t$ absorbert de trege avvikene, akkurat slik v1-regimene gjorde.

**Faste parametre og priorer (første forslag, August vurderer):**

| Parameter | Prior | Begrunnelse |
|---|---|---|
| $\alpha$ | $\mathcal N(4, 1{,}5^2)$ | som v2 |
| $\gamma_j$ | $\mathcal N(0, 1)$ | som v2 |
| $\phi$ | $\text{Uniform}(-1, 1)$ | som v2 |
| $\sigma$ | $\text{HalfNormal}(1)$ | som v2 |
| $\tau_{DE}$ | $\text{HalfNormal}(0{,}01)$ | per døgn; 0,01 gir sd ≈ 0,19 i $\beta^{DE}$ over et år |
| $\tau_{F}$ | $\text{HalfNormal}(0{,}005)$ | effekten av fylling ventes å endre seg tregere |
| $\beta^{DE}_0$ | $\mathcal N(0{,}3, 0{,}3^2)$ | startverdi 2015, diffus |
| $\beta^{F}_0$ | $\mathcal N(-0{,}3, 0{,}3^2)$ | startverdi 2015, diffus |
| $u_0$ | stasjonær: $\mathcal N(0, \sigma^2/(1-\phi^2))$ | som v2 |

$\tau = 0$ gir en vanlig regresjon med AR(1)-feil, altså v2 med $K = 1$ (men med usentrert $d_t$).
Det er testen på at implementasjonen henger sammen (se 4).

## 3. Inferens

- **Likelihood:** Kalman-filteret gir den eksakte marginale likelihooden
  $p(y_{1:T} \mid \alpha, \gamma, \phi, \sigma, \tau)$ ved å summere ut tilstandene. Implementer det med
  `jax.lax.scan` i `models/price_regimes/model_v3.py` og legg det til med `numpyro.factor`. NUTS kjører
  da bare over de faste parametrene (ca. 10 stykker), ikke over 3 × 4 365 tilstander.
- **Tilstandene:** For hver posterior-trekning kjører du Rauch–Tung–Striebel-glatteren og trekker
  én bane med en simuleringsglatter (Durbin–Koopman 2002). Da blir båndene for $\beta_t$ ekte
  posterior-intervaller som inkluderer usikkerheten i $\tau$, $\phi$ og de andre parametrene.
  Bruk filtrerte verdier ($p(s_t \mid y_{1:t})$) for «hva kunne vi sagt den dagen» og glattede for
  historien, som i v2.
- **Numerikk:** Bruk Joseph-formen for kovariansoppdateringen, eller en kvadratrotform hvis du ser
  ikke-positivt-definite matriser. Arbeid i `float64` (`jax.config.update("jax_enable_x64", True)`).
- **Startverdier:** $\phi = 0{,}95$, $\sigma$ = sd($\Delta y$), $\tau$ = prior-median. Kjør 4 kjeder og
  bruk `fit.kept_chains` som i v2. Rapporter hvis kjeder setter seg fast.

## 4. Tester (`tests/test_price_regimes.py`)

1. **Kalman mot brute force:** For $T = 30$ og faste parametre, bygg den fulle kovariansmatrisen til
   $y_{1:T}$ og sammenlign `multivariate_normal.logpdf` med Kalman-likelihooden (toleranse 1e-6).
2. **Reduksjon til v2:** Med $\tau_{DE} = \tau_F = 0$ skal log-likelihooden være lik
   `model_v2.one_step_log_density(...).sum()` med $K = 1$ og samme (omregnede) parametre.
3. **Glatter mot brute force:** For $T = 20$, sammenlign glattede middelverdier og varianser for
   $\beta_t$ med den eksakte betingede normalfordelingen.
4. **Syntetisk gjenfinning:** Simuler 8 år der $\beta^{DE}_t$ går fra 0,2 til 0,7 som en glatt
   S-kurve rundt år 5, og $\beta^F_t$ går fra −0,4 til −0,2. Sjekk at 90 %-båndet dekker den sanne
   banen på minst 85 % av dagene, og at $\tau$ dekkes av sitt 90 %-intervall.

## 5. Filer og kjøring

```
models/price_regimes/model_v3.py     # model(), kalman_filter(), rts_smoother(), simulation_smoother()
models/price_regimes/fit.py          # --model v3 (ingen --regimes)
models/price_regimes/evaluate.py     # legg v3 til i SPECS; Kalman gir one-step-tettheten direkte
tests/test_price_regimes.py          # testene over
results/price_regimes/v3_real/
    summary.csv                      # faste parametre, som før
    meta.json                        # diagnostikk, kjeder beholdt, kjøretid
    states.parquet                   # date, beta_de_{mean,q05,q50,q95}, beta_fill_{...},
                                     # både filtered_ og smoothed_
```

```bash
uv run python -m models.price_regimes.fit --model v3 --source synthetic
uv run python -m models.price_regimes.fit --model v3 --source real
uv run python -m models.price_regimes.evaluate --source real
uv run pytest tests/test_price_regimes.py
```

Oppdater `models/price_regimes/README.md` med en egen seksjon for v3, i samme stil som v2:
likningene, priorene, testene og resultatene.

## 6. Hva vi vil se når den kjører

Lag disse to figurene som PNG i `results/price_regimes/v3_real/` (ikke på nettsiden ennå):

1. $\beta^{DE}_t$ over tid med 90 %-bånd, sammen med den glidende OLS-linjen fra
   `site/_regimes.pass_through_data` og hendelsene fra `data/events.yaml`.
2. $\beta^{F}_t$ over tid med 90 %-bånd, omregnet til «% høyere pris per 10 prosentpoeng mindre
   vann»: $100\,(e^{-\beta^F_t} - 1)$.

Hvis figur 2 viser at effekten av fyllingsgraden har blitt svakere samtidig som figur 1 viser at
effekten av Tyskland har blitt sterkere, støtter det Augusts hypotese om vannverdien.
Det er ikke et årsaksbevis. Skriv det i README.

Rapporter også:
- Log score ut av utvalget (2024–2026) for v3 mot v2 med $K = 3$.
- Posterior for $\tau_{DE}$ og $\tau_F$: er de klart større enn 0? Hvis ikke, sier dataene at
  koeffisientene er stabile, og det er også et funn.

## 7. Kjente svakheter (skriv dem i README)

- **Gaussisk støy:** prisspikene har tunge haler. En t-fordeling bryter Kalman-filteret.
  Alternativene er en blandingsmodell eller en regimebytte-Kalman (Kim-filteret), altså v2 og v3
  kombinert. Det tas etter at v3 er vurdert.
- **Fyllingsgrad mot normalen:** NVEs 20-årsmedian ser framover for de tidlige årene
  (README v2, punkt 1). Det påvirker nivået til $\beta^F_t$ tidlig i perioden mer enn endringen.
- **Gassprisen mangler:** økt $\beta^{DE}_t$ kan delvis skyldes at gass ble en større felles driver,
  og ikke bare kablene. Vi har ingen åpent lisensiert gasspris ennå.
- **Netto eksport** kommer med ENTSO-E og er et naturlig tredje tidsvarierende ledd.
