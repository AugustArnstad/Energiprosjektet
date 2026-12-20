# Forskningsagenda

*Spørsmålene modellarbeidet jobber mot. PI foreslår endringer i `beslutning.md`, August oppdaterer dokumentet. Hvert spørsmål er knyttet til et av spørsmålene i `docs/redaksjonelle-prinsipper.md`.*

## Åpne spørsmål

| Nr | Spørsmål | Redaksjonelt spm. | Moduler | Status |
|---|---|---|---|---|
| A1 | Hvor mye av en tysk prisendring slår inn i NO2, og hvordan har det endret seg siden 2015? | 3 | M2, M3 | v3 (døgn): nivået steg fra 0,10–0,20 (2015–20) til 0,54–0,69 (2022–26), men β tar opp døgnstøy. v4 (uke): β vandrer, fast og vandrende β kan ikke skilles ut av utvalget. Gass (lokalt) forklarer en del: η = 0,41 for NO2 i tillegg til tysk pris. |
| A2 | Hvor mye betyr vannet i magasinene for prisen, og har det endret seg? | 2 | M2, M3 | v3: ingen klar svekkelse (39 → 53 → 44 % per 10 pp, innenfor båndet). v4 (uke, glidende normal): 10 pp mer vann ≈ 18 % lavere NO2-pris (θ = −0,20 ± 0,02, fast). Vannet påvirker ikke andelen tid med lik pris. Augusts vannverdihypotese er ikke støttet ennå. |
| A3 | Når er markedet i sjokk, og hva kjennetegner sjokkene? | 1 | M1 | v2: regime 2, median 2 dager, oftere i helger, NO2 langt under DE. |
| A4 | Hva betyr kablene og flyten for prisen, og hva skjer når kapasiteten endres? | 4 | M3, M6, M7, M8 | v4: andel tid med lik pris falt gradvis mot DK1 og SE4 (2015–21, i trenden) og brått mot alle fire naboer samtidig med flytbasert markedskobling (okt. 2024). NordLink faller sammen med et nivåskift i NO2 (+0,26–0,32), men kan ikke skilles fra starten på energikrisen. Flyt per kabel venter på ENTSO-E. |
| A5 | Hvordan henger NO1–NO5 sammen, og når skiller de seg? | 1, 3 | M5 | Ikke startet. |
| A6 | Hva skjer hvis forutsetningene endres (vind, fylling, kapasitet, forbruk)? | 5 | M6 | PyPSA-utredning. |
| A7 | Hva skjedde med pris og kobling rundt hendelsene i hendelsesloggen, og hvilke endringer kan vi faktisk knytte til en dato? | 3, 4 | M7, M8 | v4: ca. 11 % av hendelsesintervallene utelukker 0, nær det tilfeldighet gir. Stabile funn: flytbasert markedskobling (kobling) og NordLink (nivå NO2). Formuleringen er alltid «samtidig med». |

## Avgjort (kan tas opp igjen)
- 2026-12-19: `asinh`-transformasjon, lineær interpolasjon av fylling, off-day-dummy, AR(1)-feil, ut-av-utvalget log score som hovedmål for sammenligning.
- 2026-12-20: «NO2 følger Tyskland» er ikke hovedhistorien på nettsiden. Kobling er poenget med markedet. Hovedhistorien vurderes når ENTSO-E-data er inne.
- 2026-12-20 (August): modeller **trender på ukedata koblet til hendelser**, ikke daglig pris. Både prisnivå og kobling, for alle norske prisområder og naboene. Implementert som v4 (`models/trends/`).
- 2026-12-20 (v4-tuning): Student-t-støy (ν = 4) i stedet for normal; asinh(p) slår asinh(p/20) og asinh(p/50); Student-t(3)-prior på hendelsestrinn i stedet for horseshoe (0 mot ca. 20 divergenser); hendelser i samme uke slås sammen.

## Venter på data eller nøkler
- ENTSO-E API-token (netto eksport, flyt, flere prisområder, vind og last).
- NVE HydAPI-nøkkel (tilsig, snø).
- Lisens for Verdensbankens Pink Sheet (gass, månedlig). Hentes av `ingest/worldbank.py`, men holdes lokalt til lisensen er bekreftet.
- Åpent lisensiert CO2-pris (EU ETS). Ingen funnet: Ember bruker Montel-data uten nedlasting.
