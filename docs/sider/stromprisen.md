---
flaggskip: strømpris
meny: Strømprisen
sider: [index.qmd, endret.qmd, fyllingsgrad.qmd, kontinentet.qmd, scenario.qmd, hendelser.qmd]
sist_oppdatert: 2026-12-22 (designmøte 22.12, godkjent)
---
# Strømprisen

## Hovedspørsmål
Hvorfor er strømmen dyr eller billig, og har det endret seg?

Modelltung side: dette er siden der de bayesianske modellene (`models/price_regimes/`,
`models/trends/`) og PyPSA-scenarioene vises.

## Spørsmål leseren har
- Hva koster strømmen nå der jeg bor?
- Hva har endret seg i strømmarkedet siden 2015?
- Hva betaler jeg der jeg bor, og hvor mye er strøm, nettleie og avgifter?
- Hvorfor er prisen ulik i de fem prisområdene? (besvares av `spotpris` og `landet-delte-seg`, med lenke til `nettet.qmd`)
- Hvor fulle er magasinene, og hva betyr det for prisen?
- Hva skjer på kontinentet, og hvor tett følger vi prisen der?
- Hva om året hadde vært annerledes (mer vind, tørrere år, flere kabler)?

## Status nå
| Underside | Fil | Innhold |
|---|---|---|
| Hva koster strømmen? | `index.qmd` | Landingssiden: `spotpris` (NO1–NO5 og Norge, 24 t til alle år, hendelser) og `regningen` (prikk per fylke, 2015–19 mot siste år, meny for del av regningen) |
| Hva har endret seg? | `endret.qmd` | Tre kort, `landet-delte-seg` og `prisfingeravtrykk` (ett panel). `underliggende-pris` (Modell) er skjult i kilden. `prisfordeling` er fjernet |
| Hvor mye vann har vi? | `fyllingsgrad.qmd` | Seks tall for fylling per område, `vannaar` (varmekart år × måned, magasin eller samlet med snø) og `vannet-og-prisen` (to paneler over tid per sone, Theil–Sen-tall per sone i teksten) |
| Hvordan henger vi sammen med Europa? | `kontinentet.qmd` | `produksjon-naboer` (Tyskland fra 2015, Norge i en boks) og `sammenkobling` (netto flyt per nabo og prisforskjell mot NO2 i øre, samme pris i menyen) |
| Hva om året hadde vært annerledes? | `scenario.qmd` | PyPSA-scenario (PR #44), nytt oppsett (`scenario-design`): fast panel med snarveier og «Juster selv», fem resultatkort, større månedsgraf, teksten i faner |
| Hendelsesloggen | `hendelser.qmd` | Lista i `data/events.yaml`, uten figur, ikke i menyen |

`pris.qmd` og `fylker.qmd` er fjernet. De gamle adressene sender videre til `index.html`.

## Plan
Vedtatt i designmøtet 22.12 (`design/2026-12-22/beslutning.md`), godkjent av August samme dag.
Fra sju sider til fem. Menyen får spørsmål som navn:
Hva koster strømmen? · Hva har endret seg? · Hvor mye vann har vi? · Hvordan henger vi sammen
med Europa? · Hva om året hadde vært annerledes?

- **Bølge 1:** `spotpris` og `regningen` på en ny landingsside (`index.qmd`). «Hva har endret seg?»
  flytter til `endret.qmd`. `pris.qmd` og `fylker.qmd` fjernes med videresending. fylker-1 flyttes til
  `endret.qmd` som `landet-delte-seg`. Hendelser går ut av menyen og blir en oppslagsside uten figur.
  `events.yaml` får feltet `kort`. Valutakurs fra Norges Bank. `scenario-design`.
- **Bølge 2:** «Hva har endret seg?» får fire trendfigurer: `landet-delte-seg`, `prisfingeravtrykk`,
  `prisfordeling` og `underliggende-pris` (Modell). index-1, index-2 og index-3 går ut. Fyllingsgrad
  blir «Hvor mye vann har vi?» med `vannaar` og `vannet-og-prisen`.
- **Bølge 3:** Kontinentet blir «Hvordan henger vi sammen med Europa?» med `sammenkobling` (utvidet
  med flyt) og `produksjon-naboer` (Elhub-gruppe og tysk produksjon).

## Figurer
Vedtatt 22.12 og godkjent: `spotpris`, `regningen`, `scenario-design`.
Vedtatt 21.12, endret 22.12: `prisfingeravtrykk` (bølge 2), `sammenkobling` (flyttet til Kontinentet,
bølge 3). Plan: `landet-delte-seg`, `prisfordeling`, `underliggende-pris`, `vannaar`,
`vannet-og-prisen`, `produksjon-naboer`. Forkastet: `prissiden`, `vind-og-pris`, `vaer-samlet`.

## Data og kilder
Priser NO1–NO5 fra hvakosterstrommen.no (fra des. 2021), NO2 og naboland fra Energy-Charts
(fra 2015), NVE magasin, tilsig og snø, Open-Meteo, SSB 11011, ENTSO-E flyt, Elhub produksjon
per kilde (fra 2021), SMARD tysk produksjon per kilde (fra 2015, CC BY 4.0). ENTSO-E-priser
og gass bare lokalt, til modellene. Detaljer i `docs/datakatalog.md`.

## Åpne spørsmål til August
- Gass og CO₂: holder månedstall, eller er det verdt å betale for daglige data?

## Logg
- 2026-12-21: designmøte, tre figurvedtak foreslått.
- 2026-12-21: scenarioside publisert under Strømprisen (PR #44). Snø i ukemodellen (PR #43).
- 2026-12-22: designmøte. Ny landingsside, menyen fra sju til fem sider, tre vedtak og en plan i tre bølger. August godkjente alt og svarte på spørsmålene samme dag.
- 2026-12-22: bølge 1, ny landingsside med `spotpris` og `regningen`, ny meny, `pris.qmd` og `fylker.qmd` fjernet, fylker-1 flyttet til `endret.qmd`, Hendelser ut av menyen, `kort` i `events.yaml`.
- 2026-12-22: bølge 2, fire trendfigurer på «Hva har endret seg?» (index-1 til index-3 og regimestripen ut), Fyllingsgrad bygget om til «Hvor mye vann har vi?».
- 2026-12-22: bølge 3, Kontinentet bygget om til «Hvordan henger vi sammen med Europa?» med `produksjon-naboer` og `sammenkobling`. Vind og temperatur ut. Nye data: Elhub produksjon per kilde og SMARD.
- 2026-12-22: `scenario-design`, nytt oppsett på scenariosiden. Samme tall og tekst, sjekket for alle seks snarveier og begge årene.
- 2026-12-22: runde 2, figur for figur med August. Hendelser vises som diskrete merker med hover i alle Python-figurer. Regningen, vannet-og-prisen, vannår, produksjon og sammenkobling bygget om. Prisfordelingen fjernet. Modellseksjonen på «Hva har endret seg?» skjult fordi den leste for kausalt.
