---
status: godkjent   # August, 2026-12-21. E2026-12-21-1 er delt: del A nå, del B når koblingsmålet er rettet
---
# Forskningsmøte 2026-12-21

## Hvor står vi
Ukemodellen v4 er tilpasset for alle ni mål og slår random walk klart for nivå NO2. 16 av 117 hendelsesintervaller utelukker null (13,7 %), mot ca. 10 % ved ren tilfeldighet. Placebotesten finnes bare for to mål, ble kjørt før fem hendelser kom til, og to av de åtte datoene er ikke lenger gyldige. **Viktigste uavklarte spørsmål:** hvilke av trinnene er skilt fra tilfeldige brudd (A7)? Før det er svart på, kan ingen av dem omtales på nettsiden som funn fra modellen.

## Vedtatte eksperimenter (i prioritert rekkefølge)

### E2026-12-21-1: Holder hendelsestrinnene publiseringsregelen?
- **Spørsmål i agendaen:** A7, A4
- **Modul:** M7, M8
- **Hypotese:** Trinnet ved flytbasert markedskobling holder placebo og stabilitet for minst 3 av 4 naboer. Nord Stream-trinnet (kobling) og Viking Link-trinnet (nivå NO2) gjør det ikke.
- **Trinn som dømmes (9, alle i nivå, δ):** flytbasert for kobling NO2 mot DE, NL, DK1 og SE4; Nord Stream for kobling mot DE, DK1 og SE4; NordLink og Viking Link for nivå NO2.
- **Eksperiment:** Fem mål (kobling NO2 mot DE, NL, DK1, SE4 og nivå NO2), alle uker, alle ekte hendelser med, 4 × (1000 + 1000) trekk som i `fit.py`. Egen løkke rundt `run_nuts` i eksperimentmappa, siden `check.py` har ugyldige datoer og ikke lagrer medianen.
  1. *Referanse:* ny tilpasning per mål. Den skal gjengi `events.csv` (median innen 0,05 for nivå NO2 og 0,15 for kobling). Ellers stopp og finn årsaken.
  2. *Placebo:* 20 datoer, én om gangen:
     - 2015-10-01
     - 1. januar, 1. april, 1. juli og 1. oktober i 2016, 2017, 2018 og 2019 (16 datoer)
     - 2020-01-01 og 2020-04-01
     - 2026-04-15
  3. *Stabilitet:* samme modell med gass (`gas=True`). Tallene er **lokale**: lagres i `.cache/` i eksperimentmappa, og rapporten sier bare «holdt» eller «holdt ikke».
  4. *Datering:* et konkurrerende trinn 13 uker før og 13 uker etter, ett om gangen, sammen med det ekte: flytbasert 2024-07-31 / 2025-01-29, Nord Stream 2022-06-01 / 2022-11-30, NordLink 2020-09-09 / 2021-03-10, Viking Link 2023-09-29 / 2024-03-29.
  5. *Urolig periode (bare beskrivende):* 2021-05-06, 2024-05-30 og 2025-04-16. De ligger 148–168 dager fra nærmeste hendelse og bryter halvårsregelen, så de rapporteres for seg og avgjør ingenting.
- **Suksesskriterium (bestemt nå), per trinn:**
  - (a) Høyst 2 av de 20 placebointervallene (δ, 5 %–95 %) for målet utelukker null.
  - (b) Trinnets eget intervall utelukker null i referansen.
  - (c) Trinnets |median| er større enn |median| for alle 20 placebodatoene.
  - (d) Med gass utelukker intervallet fortsatt null, med samme fortegn, og |median| er minst halvparten av referansen.
  - **Holder** = (a)–(d) alle oppfylt. **Holder ikke** = minst én feiler. En hendelse holder for koblingen samlet hvis den holder for minst 3 av de 4 naboene, ellers omtales bare parene som holdt.
  - *Datering avgjør ordlyden, ikke om trinnet holder:* utelukker det ekte trinnet null i begge kjøringene mens det konkurrerende ikke gjør det i noen av dem, kan vi skrive «samtidig med». Ellers bare «i løpet av halvåret rundt».
  - *Diagnostikk:* R-hat ≤ 1,01, ESS ≥ 400 og 0 divergenser. Feiler en kjøring, kjøres den én gang til med seed 1 og dobbelt så mange trekk. Feiler den igjen, regnes en placebokjøring som treff og en kjøring av et ekte trinn som «holder ikke».
  - κ (β-trinn) for nivå NO2 rapporteres, men dømmes ikke.
- **Ansvarlig:** forsker-validering
- **Omfang:** liten. Ca. 143 tilpasninger à 10–18 s, altså ca. 25–45 min kjøretid.
- **Fra:** dynamikk 1 + validering 1 + validering 2, slått sammen og med rettede kriterier.
- **Forbehold (skal stå i rapporten):**
  - Er den sanne raten nøyaktig 10 %, feiler (a) likevel i ca. 32 % av tilfellene, og nabodatoer er korrelerte. «Holder ikke» betyr «ikke vist», ikke «tilbakevist».
  - 19 av 20 datoer ligger i 2015–2020. Bare perioden 2026-04-02 til 2026-06-13 er gyldig etter NordLink.
  - Placebo avslører ikke at et ekte regimeskifte havner på nærmeste hendelse.
  - Vi vet allerede at kobling NO2-DK1 ga treff for 2016-06-01 i den gamle testen. Nabodatoen 2016-07-01 beholdes likevel.

### E2026-12-21-2: Temperatur som driver for nivå NO2
- **Spørsmål i agendaen:** A2 (delvis A7)
- **Modul:** M3
- **Hypotese:** Uker som er kaldere enn normalt, har høyere NO2-pris også når tysk pris, fylling og sesong er med, og vannkoeffisienten θ står seg.
- **Hvorfor:** Temperatur er den eneste nye driveren vi har med åpen lisens for å prøve stabiliteten til vann- og hendelsesleddene. Gassresultatene må holdes lokale.
- **Eksperiment:** v4 mot v4 + $\psi T_t$.
  - $T_t$ = klimatologi minus ukesmiddel av `temp_NO2`, så **positivt = kaldere enn normalt** (forslaget hadde motsatt fortegn). Klimatologi per ISO-uke fra 1991–2023 (uke 53 = uke 52), skalert med standardavviket i 2015–2023.
  - Bruk `gas`-plassen i `WeeklyData` til $T_t$. Det gir en fast koeffisient uten å kopiere modellkoden, med prior N(0, 1).
  - Uker uten sju dager med temperatur droppes fra **begge** modellene (gjelder siste uke).
  - Trening til og med 2023-12-31, skår fra 2024-01-01 i EUR/MWh, med seed 0, 1 og 2 for begge modellene. Deretter begge på alle uker, for ψ, θ og trinnene.
  - Referansen tilpasses på nytt. Kravet om å treffe −622,3 ± 0,5 **strykes**, for tallet er fra før nye hendelser kom inn i treningsperioden.
- **Suksesskriterium (bestemt nå), alle må holde:**
  1. Reduksjonstest: ψ = 0 gir samme log-likelihood som v4 (|Δ| < 1e-6).
  2. Syntetisk: 90 %-intervallet dekker sann ψ i minst 34 av 40 simuleringer (20 med ψ = 0 og 20 med ψ = 0,15).
  3. ψ har 5 %–95 %-intervall over null, både i treningsperioden og på alle uker.
  4. Log score (snitt over tre seeds) er minst 3 bedre enn v4 totalt, og bedre i hvert av årene 2024, 2025 og 2026.
  5. Medianen til θ flytter seg høyst 0,02 (ett standardavvik) på alle uker.
  6. R-hat ≤ 1,01, ESS ≥ 400, 0 divergenser.
- **Hva utfallet betyr:**
  - Alle holder: PI skriver modellforslag til August.
  - 1–3 og 6 holder, men ikke 4: temperatur går ikke inn i modellen, men brukes som stabilitetskontroll.
  - 5 feiler: hovedfunnet er at vanneffekten avhenger av været, og 18 %-tallet må tas opp igjen.
  - 3 feiler: temperatur føres under «Avgjort».
- **Rapporter også:** om NordLink- og Viking Link-trinnene holder kravet i E1 (d) med temperatur i stedet for gass. For at de to skal kunne publiseres, må de holde med begge.
- **Ansvarlig:** forsker-drivere
- **Omfang:** liten. Ca. 48 tilpasninger à ca. 14 s, altså 10–15 min kjøretid.
- **Fra:** drivere 1, med rettet fortegn, referanse og kriterier.
- **Forbehold:** `temp_NO2` er ett punkt (Stavanger). ψ kan ikke skille norsk oppvarming fra kulde i hele Nord-Europa.

## Parkert
| Forslag | Fra | Grunn |
|---|---|---|
| Fast ν mot ν med prior | dynamikk 2 | Residualene er allerede fine (kurtose −0,2). Tas opp hvis E1 viser for mange placebotreff. |
| Tysk vind som felles driver | drivere 2 | Interessant for A1, men etter temperatur. Kriterium 2 var «nådd» uansett utfall og må skrives om. |
| Placebo for nivå DE, NL, DK1 og SE4 | validering 1 | Ingen av de trinnene er aktuelle å vise. De forblir upubliserbare til de er testet. |

## Avvist
| Forslag | Fra | Grunn |
|---|---|---|
| Log score med og uten hendelser som test av de nye trinnene | dynamikk 1 | Flytbasert og Viking Link er ikke med når modellen trenes til 2023. |
| Viking Link med trening til 2024-12-31, og krav om null ved ±8 uker | validering 2 | Trinnet er alt estimert med ca. 155 uker etter datoen. Et ekte trinn vil også slå ut når datoen flyttes 8 uker, så kravet ville felt et riktig funn. Erstattet av dateringstesten. |
| Placebogrense på 15 % | validering 1 | Prinsippene sier ca. 10 %. |

## Forslag til endringer i agenda eller arkitektur
- **A7:** «ca. 11 %» gjelder bare nivåmålene. Samlet er det 13,7 %, og 19 % for kobling. Endre «Stabile funn: flytbasert og NordLink» til «Foreløpige, testes i E2026-12-21-1».
- **M7:** «1 av 24 placebointervaller» er fra før fem hendelser kom til, og to av datoene er ugyldige nå. Merk tallet som utdatert.

## Spørsmål til August
1. Godkjenner du de to eksperimentene? Vil du bare ha ett, ta E1.
2. Halvårsregelen gir bare ett gyldig placebovindu etter NordLink. Er det greit at den urolige perioden bare testes beskrivende, med datoer minst 148 dager unna?
3. E1 krever mer enn prinsippene: trinnet må også være større enn alle placebotrinnene (c). Skal det inn i publiseringsregelen?
4. Kan `PLACEBO_DATES` i `models/trends/check.py` rettes etter E1? Det endrer ikke modellspesifikasjonen, men ligger i `models/`.
5. Kan du avklare lisensen for Pink Sheet med Verdensbanken? Uten den kan vi ikke vise leserne stabilitetstesten med gass.

## Svar fra August (2026-12-21)
- **Urolig periode bare beskrivende (spm. 2):** ja.
- **«Større enn alle placebotrinnene» i publiseringsregelen (spm. 3):** avgjøres etter at vi ser hvordan kravet slår ut i E2026-12-21-1. Prinsippene endres ikke nå.
- **Rette `PLACEBO_DATES` i `models/trends/check.py` (spm. 4):** ja, etter E2026-12-21-1.
- **Lisens for Pink Sheet (spm. 5):** ikke ennå. Vi venter også på ENTSO-E. Gassresultater forblir lokale.
- **De to eksperimentene (spm. 1):** svarene over gjelder gjennomføringen av E2026-12-21-1, og møtelederen har lest dem som et ja til det. E2026-12-21-2 ble ikke nevnt og er derfor ikke startet.
- **Tillegg:** August vil koble modellene mot PyPSA og vil høre hva forskerne mener. Se `forskning/pypsa/2026-12-21/`.
