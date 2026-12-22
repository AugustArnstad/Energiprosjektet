---
flaggskip: strømpris
meny: Strømprisen
sider: [index.qmd, fylker.qmd, pris.qmd, fyllingsgrad.qmd, kontinentet.qmd, scenario.qmd, hendelser.qmd]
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
| Hva har endret seg? | `index.qmd` | Forsiden, oversikt over tid med hendelser |
| Strømprisen der du bor | `fylker.qmd` | Pris, nettleie og avgifter per fylke (SSB 11011) |
| Prisen i fem områder | `pris.qmd` | Spotpris NO1–NO5 og naboland |
| Fyllingsgrad | `fyllingsgrad.qmd` | Magasiner mot normalen, tilsig og snø |
| Kontinentet | `kontinentet.qmd` | Vind, temperatur og priser i nabolandene |
| Hva om året hadde vært annerledes? | `scenario.qmd` | PyPSA-scenario (PR #44) |
| Hendelser | `hendelser.qmd` | Loggen i `data/events.yaml` |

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
(fra 2015), NVE magasin, tilsig og snø, Open-Meteo, SSB 11011, ENTSO-E flyt. ENTSO-E-priser
og gass bare lokalt, til modellene. Detaljer i `docs/datakatalog.md`.

## Åpne spørsmål til August
- Gass og CO₂: holder månedstall, eller er det verdt å betale for daglige data?

## Logg
- 2026-12-21: designmøte, tre figurvedtak foreslått.
- 2026-12-21: scenarioside publisert under Strømprisen (PR #44). Snø i ukemodellen (PR #43).
- 2026-12-22: designmøte. Ny landingsside, menyen fra sju til fem sider, tre vedtak og en plan i tre bølger. August godkjente alt og svarte på spørsmålene samme dag.
