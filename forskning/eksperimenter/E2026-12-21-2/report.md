# Rapport E2026-12-21-2: Temperatur som driver for nivå NO2

## Konklusjon i tre setninger
Temperatur (positiv = kaldere enn normalt) har en liten, klar positiv koeffisient ψ ≈ 0,022 (5–95 %: 0,014–0,030, treningsperioden) og forbedrer log score med 10,7, positivt i alle tre testår. Vannkoeffisienten θ flytter seg likevel 0,023 (fra −0,198 til −0,175), like over grensen på 0,02, så kriterium 5 er ikke nådd. NordLink- og Viking Link-trinnene står seg med temperatur.

## Suksesskriteriet
| # | Krav | Tall | |
|---|---|---|---|
| 1 | Reduksjon, \|Δ log-lik\| < 1e-6 | 0 (10 prior-trekk) | nådd |
| 2 | Syntetisk dekning ≥ 34/40 | 37/40 (ψ=0: 17/20, ψ=0,15: 20/20) | nådd |
| 3 | ψ-intervall over null, trening og alle uker | trening [0,014, 0,030]; alle uker [0,022, 0,037] | nådd |
| 4 | Log score ≥ +3 totalt og bedre hvert år | +10,7 totalt (−609,4 mot −620,1); 2024 +6,1; 2025 +2,6; 2026 +2,0 | nådd |
| 5 | θ-median flytter seg ≤ 0,02 | 0,0228 (−0,1980 → −0,1753) | **ikke nådd** |
| 6 | R-hat ≤ 1,01, ESS ≥ 400, 0 divergenser | alle 8 ekte tilpasninger: R-hat ≤ 1,003, ESS ≥ 2 196, 0 div. 5 av 40 syntetiske har 1–5 divergenser | nådd for ekte data |

Utfall etter planen: 5 feiler. Marginalt (0,0228 mot 0,02; Monte Carlo-feilen er rundt 0,0005), og θ-intervallene overlapper nesten helt: [−0,237, −0,160] mot [−0,212, −0,138].

## Modellen
v4 «level NO2» + ψ T_t i `gas`-plassen (fast koeffisient, prior N(0, 1)). T_t = klimatologi (ISO-uke, 1991–2023, uke 53 = 52) minus ukesmiddel av `temp_NO2`, delt på standardavviket 2015–2023. 623 uker (siste uke, uten sju dager, droppet fra begge modellene).

## Tester
Reduksjon: ψ = 0 gir identisk log-likelihood. Syntetisk: 40 serier simulert fra v4-struktur med medianparametre fra v4 på alle uker, pluss ψ·T (ψ = 0 eller 0,15). Gjennomsnittlig median 0,000 og 0,152.

## Resultater på ekte data
Test 2024-01-01 til 2026-12-07, 154 uker, snitt av seed 0–2 (spredning mellom seeds < 0,7). Referansen v4 gir −620,1, med T −609,4. ψ ≈ 0,022 per standardavvik kaldere (ca. 2 % høyere pris); alle uker 0,030. Kjøretid 35–60 s per tilpasning (to samtidig). Ikke undersøkt: kalibrering/PIT.

**Hendelsestrinn (δ, alle uker, median [5 %, 95 %]), krav (d) fra E1:**
| trinn | uten T | med T | (d) |
|---|---|---|---|
| NordLink | 0,321 [0,128, 0,505] | 0,326 [0,139, 0,503] | holder |
| Viking Link | −0,448 [−0,718, −0,112] | −0,487 [−0,757, −0,136] | holder |
Samme fortegn, utelukker null, |median| ≥ halvparten. Viking Link-trinnet er negativt. Kravene (a)–(c) er E1 sine.

## Tolkning
I modellen henger kaldere uker sammen med litt høyere NO2-pris, utover tysk pris, fyllingsgrad og sesong. At θ flytter seg ca. 12 % av verdien når T kommer inn, betyr at vannkoeffisienten delvis fanger kuldeeffekt (kalde uker har ofte lav fylling i forhold til normalen). 18 %-tallet (−0,198) går mot ca. 16 % med temperatur. Trinnene er uberørte.

## Avvik fra planen
- Syntetiske data er simulert av meg fra medianparametrene; planen sa ikke hvordan.
- Kriterium 6 målt på ekte tilpasninger; 5 syntetiske har divergenser (ikke mer enn 5 hver).
- Testuker er 154, ikke ca. 156 (siste uke droppet). Ingen gass brukt, alt kan committes.

## Hva dette ikke viser
`temp_NO2` er ett punkt (Stavanger); ψ skiller ikke norsk oppvarming fra kulde i Nord-Europa. T har trend (middel −0,26 mot klimatologi 1991–2023) og kan ikke skilles fra felles sesongmønster eller tilsig/snø. θ-flyttet er ca. ett standardavvik, ikke et sikkert brudd.

## Neste steg
Ta opp om θ-flyttet er reelt med tilsig/snø (NVE) som driver. Vurder temperaturindeks for flere punkter. Temperatur kan gå inn som stabilitetskontroll; modellforslag avgjøres etter kriterium 5.
