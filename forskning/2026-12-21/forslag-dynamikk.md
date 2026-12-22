# Forslag fra dynamikk-forskeren, 2026-12-21

Lite møte: to små forslag på v4 (uke), bare eksisterende data, ingen endring i `models/`. Begge bruker `check.py`-oppsettet (tilpasning til og med 2023-12-31, 156 testuker, 10–18 s per tilpasning).

### 1. Placebotest og «uten trinn»-kontroll for de nye hendelsestrinnene
- **Spørsmål i agendaen:** A7 (og A4)
- **Modul:** M7
- **Hypotese:** Trinnene ved flytbasert markedskobling (kobling mot DE, NL, DK1, SE4) og Nord Stream-stansen (kobling DE, DK1, SE4) holder placebokravet i publiseringsregelen, mens Viking Link-trinnet for nivå NO2 (−0,45) ikke gjør det. Viking Link ligger tre dager før testperioden og nær slutten av treningsperioden, så det er et typisk sted for overattribusjon.
- **Hvorfor nå:** Placebo finnes bare for nivå NO2 og kobling NO2-DK1, og ble kjørt før fem hendelser ble lagt til. Tre av de nye funnene (flytbasert, Nord Stream, Viking Link) har ikke vært prøvd mot regelen i `docs/forskningsprinsipper.md`.
- **Eksperiment:** Kjør `check.placebo` (8 falske datoer ≥ 6 måneder fra ekte hendelser, ett om gangen, ny tilpasning med alle 9 hendelser) for kobling NO2-DE, -NL, -SE4 og -DK1 og for nivå NO2. Tell hvor mange av placebointervallene (5 %–95 %) som utelukker null. Kjør i tillegg hver av disse fem modellene uten noen hendelsestrinn, og rapporter test-log-score (EUR/MWh) og om nivået rundt Viking Link-datoen endrer seg i den glattede trenden. Ingen kodeendring i `models/`; skript i eksperimentmappen.
- **Foreslått suksesskriterium:** (a) For hver av de fem modellene utelukker høyst 10 % av placebointervallene null (høyst 1 av 8 for kobling-målene, høyst 1 av 16 for nivå NO2 med to trinntyper). (b) «Bestått» for et ekte trinn betyr at det i tillegg utelukker null i hovedmodellen. Rapporter per trinn (flytbasert, Nord Stream, Viking Link) bestått/ikke bestått mot (a)+(b). (c) Forskjell i test-log-score mellom «med» og «uten trinn» regnes som likhet hvis den er under 3.
- **Omfang:** liten, ca. 5 modeller × 9 tilpasninger ≈ 15 minutter kjøretid, ca. 30 minutter koding.
- **Risiko:** Med 8 placebodatoer er 10 %-grensen grov (ett intervall mer eller mindre flytter andelen med 12 prosentpoeng). Placebo kan ikke avsløre overattribusjon når et ekte regimeskifte ligger nær en dato; bestått placebo er nødvendig, ikke tilstrekkelig for publisering.

### 2. Fast ν mot ν med prior, og følsomhet for ν i hendelsesintervallene
- **Spørsmål i agendaen:** A7 (og A1)
- **Modul:** M1 (støy) og M7
- **Hypotese:** Student-t-støyen i v4 (ν = 4 fast) er hovedgevinsten (+8,4 i test-log-score for nivå NO2), men verdien er ikke estimert. Hvis ν på data ligger vesentlig over 4 (tyngre haler ikke trengs) eller under 3, endres bredden på hendelsesintervallene og dermed hvor mange som utelukker null.
- **Hvorfor nå:** README (åpent punkt 5) lister ν = 4 som fast og «koster samplingtid». Den bruker 10–18 s per tilpasning, så kostnaden er liten. Trinnene ved NordLink (+0,32) og Viking Link (−0,45) har intervaller som kan være følsomme for halene, fordi våt-året 2020 tidligere skapte et falskt β-trinn med Gaussisk støy.
- **Eksperiment:** Tilpass nivå NO2 og kobling NO2-DK1 for ν ∈ {2,5; 4; 8; 30} (skalablanding InvGamma(ν/2, ν/2)), alt annet likt, med samme trenings- og testperiode som `check.py`. Rapporter test-log-score på EUR/MWh-skalaen, 90 %-intervall for NordLink- og Viking Link-trinnet (nivå NO2), og antall intervaller som utelukker null av totalt. Så en variant der ν har prior (f.eks. Gamma(2, 0,1) begrenset til [2, 30]) og posterior for ν. Alt i eksperimentmappen, kopi av modellfila.
- **Foreslått suksesskriterium:** Robust hvis (a) test-log-score for ν = 4 ligger innenfor 3 av det beste av de fire verdiene, og (b) NordLink- og Viking Link-trinnene beholder fortegn og utelukker null (eller ikke) likt for alle ν ≤ 8. Hvis (a) feiler, anbefales å la ν ha prior i v4. Rapporter posterior-median og 90 %-intervall for ν; «ν er identifisert» betyr at intervallet er smalere enn [2, 20].
- **Omfang:** liten, ca. 6 tilpasninger per mål, under 10 minutter kjøretid, ca. 30–40 minutter koding.
- **Risiko:** 156 testuker og 468 treningsuker gir svak identifikasjon av ν; prioren kan dominere. Test-log-score på 156 uker har liten oppløsning (terskel ca. 3). Både ν og τ kan trade off mot hverandre i en stiv trend.

Hvis PI bare velger ett, bør det være nr. 1, fordi det er det eneste som lukker hullet mot publiseringsregelen for tre nye funn (flytbasert, Nord Stream, Viking Link) som allerede ligger i resultatene.
