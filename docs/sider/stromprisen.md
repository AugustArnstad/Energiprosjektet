---
flaggskip: strømpris
meny: Strømprisen
sider: [index.qmd, fylker.qmd, pris.qmd, fyllingsgrad.qmd, kontinentet.qmd, scenario.qmd, hendelser.qmd]
sist_oppdatert: 2026-12-22 (laget fra flaggskip-utkast.md og design/backlog.md)
---
# Strømprisen

## Hovedspørsmål
Hvorfor er strømmen dyr eller billig, og har det endret seg?

Modelltung side: dette er siden der de bayesianske modellene (`models/price_regimes/`,
`models/trends/`) og PyPSA-scenarioene vises.

## Spørsmål leseren har
- Hva har endret seg i strømmarkedet siden 2015?
- Hva betaler jeg der jeg bor, og hvor mye er strøm, nettleie og avgifter?
- Hvorfor er prisen ulik i de fem prisområdene?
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
- Rydde prissiden og forsiden etter designmøtet 21.12 (vedtak 1–3, venter på August).
- Modelltrender knyttet til hendelser og vedtak, ikke daglige priser.
- Trender for NO1, NO3–NO5 fra desember 2021 (hvakosterstrommen.no).
- Senere: regimestripe under tidsseriene, bidrag til prisen, massebalanse og prognose for
  fyllingen, hva-om-glidebrytere (se `docs/portal-plan.md`).

## Figurer
Fra `design/backlog.md`: `prissiden`, `prisfingeravtrykk`, `sammenkobling` (vedtatt 21.12),
`fylkesregning`, `egen-tidslinje`, `fylling-normal`, `vind-og-pris`, `vaer-samlet`,
`temperatur-og-pris` (idé).

## Data og kilder
Priser NO1–NO5 fra hvakosterstrommen.no (fra des. 2021), NO2 og naboland fra Energy-Charts
(fra 2015), NVE magasin, tilsig og snø, Open-Meteo, SSB 11011, ENTSO-E flyt. ENTSO-E-priser
og gass bare lokalt, til modellene. Detaljer i `docs/datakatalog.md`.

## Åpne spørsmål til August
- Vedtakene fra designmøtet 21.12 (`design/2026-12-21/beslutning.md`).
- Gass og CO₂: holder månedstall, eller er det verdt å betale for daglige data?

## Logg
- 2026-12-21: designmøte, tre figurvedtak foreslått.
- 2026-12-21: scenarioside publisert under Strømprisen (PR #44). Snø i ukemodellen (PR #43).
