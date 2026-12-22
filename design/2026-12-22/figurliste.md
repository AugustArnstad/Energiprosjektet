# Figurliste, designmøte 2026-12-22

Fokus: Strømprisen, hele nedtrekksmenyen (sju sider). 22 figurer pluss scenarioverktøyet. Bygget fra
`main`, commit d8dac55. Modul og funksjon ligger i `site/`. Skjermbildene heter
`<side>-<nr>-desktop-lys.png` og `<side>-<nr>-desktop-mork.png`. `<side>-mobil.png` viser hele siden
på mobil (390 px), og `<side>-helside-desktop-lys.png` viser hele siden på 1440 px.
`meny-stromprisen-desktop-lys.png` viser nedtrekksmenyen slik den er i dag.

**Zoom** (dra i grafen) og klikk i forklaringen finnes i de fleste Plotly-figurene og er ikke listet som valg.

| Nr | Side (menynavn) | Figurtittel | Modul og funksjon | Datafiler | Valg |
|---|---|---|---|---|---|
| index-1 | Hva har endret seg? | Tolv år i kraftmarkedet (4 paneler: ukepris NO2 og naboland, NO2 i % av tysk pris, fyllingsavvik NO2, Modell: regimer) | `_overview.main_chart` | `results/coupling/{weekly,yearly}.parquet`, `results/filling_normal/weekly.parquet`, `results/price_regimes/regime_probs.parquet` (**Modell**), `data/events.yaml` | Alle år / Siste 5 år / Siste 2 år |
| index-2 | Hva har endret seg? | Når på døgnet er strømmen dyr? | `_daily.chart` | `results/daily_profile/profile.parquet`, `monthly.parquet` | Knapper: Prosent av snittet / EUR/MWh |
| index-3 | Hva har endret seg? | Betyr vannet mindre enn før? (vinter og sommer) | `_water.chart` | `results/coupling/weekly.parquet`, `results/filling_normal/weekly.parquet` | Meny: NO2 i prosent av tysk pris / NO2 minus tysk pris |
| fylker-1 | Strømprisen der du bor | Landet delte seg i 2021 | `_counties.power_chart` | `data/processed/county_prices.parquet` | ingen |
| fylker-2 | Strømprisen der du bor | Hva regningen består av (2025) | `_counties.parts_chart` | `data/processed/county_prices.parquet` | ingen |
| fylker-3 | Strømprisen der du bor | Hvem betaler mer enn før? (2025 mot 2015–2019) | `_counties.change_chart` | `data/processed/county_prices.parquet` | ingen |
| pris-1 | Prisen i fem områder | Fem prisområder (månedssnitt, øre/kWh) | `_zones.monthly_chart` | `data/processed/prices_no/` | ingen |
| pris-2 | Prisen i fem områder | Siste 30 dager | `_prices.recent_chart` | `data/processed/prices/daily/` | ingen |
| pris-3 | Prisen i fem områder | Gjennom døgnet (siste 30 dager) | `_prices.profile_chart` | `data/processed/prices/hourly/` | ingen |
| pris-4 | Prisen i fem områder | I år mot tidligere år | `_prices.season_chart` | `data/processed/prices/daily/` | Meny: NO2 / Tyskland |
| pris-5 | Prisen i fem områder | Siden 2015 (månedssnitt) | `_prices.monthly_chart` + `_events.add_markers` | `data/processed/prices/daily/`, `data/events.yaml` | ingen |
| pris-6 | Prisen i fem områder | Prisforskjellen mellom NO2 og Tyskland | `_prices.spread_chart` + `_events.add_markers` | `data/processed/prices/daily/`, `data/events.yaml` | ingen |
| pris-7 | Prisen i fem områder | Pris og fyllingsgrad (spredningsplott) | `_prices.filling_scatter` | `data/processed/prices/daily/`, `data/processed/nve_reservoir.parquet` | ingen |
| fyllingsgrad-1 | Fyllingsgrad | Vannet i magasinene og snøen som skal fylle dem | `_filling.season_chart` | `data/processed/nve_reservoir.parquet`, `data/processed/nve_hydrology.parquet` | Meny: hele landet / NO1–NO5 |
| fyllingsgrad-2 | Fyllingsgrad | Avvik fra normalen siden 1995 | `_filling.deviation_chart` + `_events.add_markers` | `data/processed/nve_reservoir.parquet`, `data/events.yaml` | Meny: hele landet / NO1–NO5. Knapper: 5 år / 10 år / Alt |
| kontinentet-1 | Kontinentet | Vind i Nord-Tyskland og Nordsjøen | `_weather.season_chart` | `data/processed/weather/` | ingen |
| kontinentet-2 | Kontinentet | Temperatur i Norge | `_weather.season_chart` | `data/processed/weather/` | Meny: NO1 Oslo – NO5 Bergen |
| kontinentet-3 | Kontinentet | Vind og tysk strømpris (siste år) | `_prices.wind_scatter` | `data/processed/prices/daily/`, `data/processed/weather/` | ingen |
| scenario-1 | Hva om året hadde vært annerledes? | Hele verktøyet: «Prøv»-knapper, seks brytere, overskrift, områdene, to grafer | `site/scenario/scenario.js` (ikke Plotly fra Python) | `site/scenario/scenarios_2025.json`, `scenarios_siste52.json` (**Modell**: PyPSA-lignende scenarioberegning) | År: 2025 / siste 52 uker. Kabel DE, kabel GB, vann, forbruk, vind DE. Seks snarveier |
| scenario-2 | Hva om året hadde vært annerledes? | Pris per område, slik det var mot modellens spenn | `scenario.js` (`#sc-areas`) | som over | Klikk på område for å bytte månedsgrafen |
| scenario-3 | Hva om året hadde vært annerledes? | Måned for måned i valgt område | `scenario.js` (`#sc-months`) | som over | følger områdevalget |
| scenario-4 | Hva om året hadde vært annerledes? | Hvem går strømmen til? (netto utveksling per nabo) | `scenario.js` (`#sc-trade`) | som over | ingen |
| hendelser-1 | Hendelser | Tidslinje (uten egen overskrift) | `_events.timeline_chart` | `data/events.yaml` | ingen |

## Sett på skjermbildene (tekniske feil, ikke en vurdering)

- **index-1, hendelsesetikettene:** etikettene står i en tett rad over grafen («NordLink», «Ukraina»,
  «Kjernekraft DE», «Norgespris»), noen kuttes av forklaringen, og det er ikke tydelig hvilken
  stiplet linje de hører til. Tittelen ligger bare i hover. `events.yaml` har ikke noe kortfelt til etiketter
  (datakatalogen).
- **Nedtrekksmenyen:** «Strømprisen» er bare en meny. Klikk gir ingen side.
- **scenario, hel side:** den faste menylinjen ligger midt i helsidebildet. Det kommer av måten bildet
  er tatt på og er ikke en feil på siden.
- **Fra forrige møte, ikke sjekket på nytt i detalj:** mobilfeilene som ble listet 21.12 (fyllingsgrad
  for bred, overlapp i index-1, index-3, fylker-3). Se `<side>-mobil.png`.
- **Lokal bygging:** `results/daily_profile/` (ignorert av git) var fra 20.12 og manglet kolonnen
  `swing_eur`, så forsiden feilet. Den ble generert på nytt med `analysis.daily_profile` før
  byggingen. Den publiserte siden bygges i CI og har ikke dette problemet.
