---
status: godkjent   # August, 2026-12-21
kilde: forskning/2026-12-21/beslutning.md
---
# E2026-12-21-2: Temperatur som driver for nivå NO2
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
