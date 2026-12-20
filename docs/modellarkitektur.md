# Modellarkitektur: én kombinert, modulær modell

*PI foreslår endringer, August godkjenner og endrer dokumentet. Status oppdateres når et modellforslag er godkjent eller et eksperiment er forkastet.*

## Ideen
I stedet for v0, v1, v2, v3 og senere modeller som lever hver for seg, bygger vi **én tilstandsrommodell med moduler** som kan slås av og på. Hver modul legger til ledd i observasjonslikningen, tilstander i tilstandsvektoren eller en støymodell. Når en modul er slått av, reduseres modellen til en modell vi allerede har testet. Det gjør hver modul testbar, og det gjør modellen forklarbar på nettsiden én bit om gangen.

## Tidsoppløsning: uke er hovedsporet
**Avgjort 2026-12-20 (August):** daglig pris er for støyete til å si noe om hva som har endret seg. Hovedsporet er **ukedata, trender og hendelser** (v4, `models/trends/`). De daglige modellene (v2, v3 i `models/price_regimes/`) beholdes for spørsmål som faktisk handler om dager, som sjokk og regimer (A3). Kjernen under gjelder begge: $t$ er uke i v4 og døgn i v2/v3.

## Kjernen
For mål $r$ (et prisområdes prisnivå, eller koblingen mellom to områder) og tid $t$:

$$
\begin{aligned}
y_{r,t} &= \mu_{r,t} + \sum_j \beta^{(j)}_{r,t}\, x^{(j)}_{r,t} + \gamma_r^\top c_t + \sum_e \delta_{r,e} S_{e,t} + u_{r,t} \\
u_{r,t} &= \phi_{r,S_t}\, u_{r,t-1} + \varepsilon_{r,t}, \qquad \varepsilon_{r,t} \sim \mathcal N(0, \sigma^2_{r,S_t} \lambda_t)
\end{aligned}
$$

- $y$: $\operatorname{asinh}(\text{pris})$ for prisnivå, empirisk logit av andel tid med lik pris for kobling (M8).
- $\mu_{r,t}$: trend, random walk (v4). I v2/v3 er den en konstant $\alpha_r$.
- $x^{(j)}$: drivere (M3), $c_t$: kalender (M4).
- $\beta^{(j)}_{r,t}$: faste eller tidsvarierende (M2), med egne trinn $\kappa_e$ ved hendelser.
- $S_{e,t}$: 0 før hendelse $e$, 1 etter (M7).
- $S_t$: regime for støy og persistens (M1). $\lambda_t$: Student-t-støy som skalablanding (M1, v4).
- $r$: prisområde eller par av prisområder (M5).

Inferens: Kalman-filter for den lineære delen, forward-algoritme eller Kim-filter når $S_t$ er med, og NUTS over de faste parametrene (og $\lambda_t$ i v4). Tilstandsbaner trekkes med forward filtering, backward sampling (v4).

## Modulene

| Modul | Hva den gjør | Varianter | Status (2026-12-20) | Ansvar |
|---|---|---|---|---|
| **M1 Regimer og støy** | Rolig og sjokk: σ, φ (og ev. β) bytter med en Markov-kjede; tunge haler | ingen, K = 2, K = 3; Student-t ($\nu = 4$) som skalablanding | Daglig: v2, K = 3 er best (log score 260). Ukentlig (v4): Student-t ga +8,4 og fjernet kurtose (11,4 → −0,2); 2020 drar ikke lenger β med seg | forsker-dynamikk |
| **M2 Tidsvarierende koeffisienter** | β vandrer over tid | fast, random walk, sakte + rask ($b_t + \xi_t$) | Daglig (v3): $\tau_{DE}$ ti ganger prioren, β tar opp døgnstøy. Ukentlig (v4): random walk og fast β kan ikke skilles ut av utvalget (≤ 2) | forsker-dynamikk |
| **M3 Drivere** | Hva prisen forklares med | tysk pris, fylling, gass; senere netto eksport, vind, tilsig, CO2 | Tysk pris og fylling (glidende normal) i bruk. Gass (Pink Sheet, månedlig) virker lokalt: η = 0,61 for DE, 0,41 for NO2, men **lisensen er ikke bekreftet**, så ingen resultater publiseres. Ingen åpen CO2-pris funnet | forsker-drivere |
| **M4 Kalender** | Helg, helligdager, sesong | off-day + Fourier k = 1, 2 (døgn); Fourier i uke av året (v4) | i bruk | forsker-drivere |
| **M5 Prisområder** | Flere områder og par | løse modeller per mål, felles faktor, hierarkiske β | v4: løse modeller for nivå i NO2, DE, NL, DK1, SE4 og kobling NO2–{DE, NL, DK1, SE4}. NO1, NO3–NO5 venter på ENTSO-E | forsker-drivere |
| **M6 Scenariogrensesnitt** | Kobling til PyPSA | usikkerhet inn, kalibrering, emulator, struktur ut | utredes (`pypsa-kobling.md`) | koblingsarkitekt, pypsa-modellerer |
| **M7 Hendelser** | Trinn i nivå (δ) og i β (κ) ved datoene i `data/events.yaml` | av, trinn med Student-t(3)-prior; senere gradvise overganger | v4: kalibrert med placebodatoer (1 av 24 intervaller utelukker 0). Hendelser i samme uke slås sammen. **Risiko:** en stiv trend legger reelle regimeskift (energikrisen) på nærmeste hendelse; DE fikk trinn ved NSL til gass kom inn | forsker-dynamikk, forsker-validering |
| **M8 Mål** | Hva som forklares | prisnivå (asinh), kobling (logit av andel lik pris); senere prisforskjell, flyt | v4: begge. Flytbasert markedskobling (okt. 2024) faller sammen med et brått fall i andel lik pris mot alle fire naboer | PI |

Validering (`forsker-validering`) går på tvers av alle modulene.

## Kjente reduksjoner (testes ved hver endring)
- M1 av (K = 1) og M2 av ($\tau = 0$): regresjon med AR(1)-feil = v2 med K = 1.
- M2 av: v2 med K regimer.
- M1 av: v3.
- En driver med koeffisient 0: modellen uten driveren.
- v4: `robust=False` gir normalfordelt støy, `events=False` fjerner M7, `time_varying_beta=False` gir fast β. Kalman-filteret i `models/core/kalman.py` (felles for v3 og v4) er testet mot eksakt multivariat normal.

## Evaluering for ukemodellen (v4)
Samme protokoll som i `forskningsprinsipper.md`, men på uker: tilpass til og med 2023-12-31, skår ukene 2024–2026 med `uv run python -m models.trends.check` (log score for **prisen i EUR/MWh**, med Jacobi-ledd, så ulike transformasjoner kan sammenlignes; hendelser etter treningsperioden utelates). Det er ca. 156 testuker, så terskelen for en klar forbedring er lavere enn de ca. 30 for døgn: v4-tuningen behandlet forskjeller under ca. 3 som uavgjort. I tillegg: placebohendelser (falske datoer, andel intervaller som utelukker 0 skal være ca. 10 % eller lavere) og standardiserte innovasjoner (autokorrelasjon, kurtose).

## Naturlig neste steg
1. **Gass og CO2 i M3** når lisensene er avklart. Gass tok over de falske krisetrinnene i Tyskland; uten den er M7-trinnene på prisnivå vanskelige å tolke.
2. **Flere mål i M5** når ENTSO-E er inne, og en felles struktur (felles kontinentfaktor, hierarkiske β) i stedet for løse modeller.
3. **Daglig sporet:** v2 og v3 sammen: regimer for støynivå og persistens (M1), og tidsvarierende koeffisienter innenfor (M2), med et Kim-filter (omtrentlig likelihood). Det er i dag åpent spørsmål 3 i README for v3. Det bør vurderes mot det enklere alternativet sakte + rask komponent (åpent spørsmål 2), fordi den store $\tau_{DE}$ kan skyldes heteroskedastisitet som M1 tar bedre.

## Hva som ikke hører hjemme i kjernen
- Optimering av kraftsystemet (det er PyPSA, M6).
- Black-box-modeller og nevrale nett.
- Drivere uten åpen, varig datakilde.
