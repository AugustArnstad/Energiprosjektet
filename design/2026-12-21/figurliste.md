# Figurliste, designmøte 2026-12-21

Fokus: Strømprisen (alle seks sidene i menyen). 19 figurer. Bygget fra `origin/main`, commit
60e0794. Modul og funksjon ligger i `site/`. Skjermbildene heter `<side>-<nr>-desktop-lys.png` og
`<side>-<nr>-desktop-mork.png`. `<side>-mobil.png` viser hele siden på mobil.

**Zoom** (dra i grafen) og klikk i forklaringen finnes i de fleste figurene og er ikke listet som valg.

| Nr | Side (menynavn) | Figurtittel | Modul og funksjon | Datafiler | Valg |
|---|---|---|---|---|---|
| index-1 | Hva har endret seg? | Tolv år i kraftmarkedet (4 paneler: pris, NO2 i % av tysk pris, fyllingsavvik, Modell: regimer) | `_overview.main_chart` | `results/coupling/{weekly,yearly}.parquet`, `results/filling_normal/weekly.parquet`, `results/price_regimes/` (**Modell**), `data/events.yaml` | Alle år / Siste 5 år / Siste 2 år |
| index-2 | Hva har endret seg? | Når på døgnet er strømmen dyr? | `_daily.chart` | `results/daily_profile/profile.parquet` | Knapper: Prosent av snittet / EUR/MWh |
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
| hendelser-1 | Hendelser | Tidslinje (uten egen overskrift) | `_events.timeline_chart` | `data/events.yaml` | ingen |

## Sett på skjermbildene (tekniske feil, ikke en vurdering)

- **Fyllingsgrad, mobil:** siden er 486 px bred på en 390 px skjerm. Tabellen «Status per område»
  stikker ut til høyre, så hele siden kan skyves sidelengs.
- **index-1, mobil:** hendelsesetikettene, periodeknappene og forklaringen ligger oppå hverandre, og
  paneltitlene er kuttet.
- **index-3, mobil:** panel- og aksetitlene til vinter og sommer overlapper.
- **fyllingsgrad-2 og kontinentet-2, mobil:** menyen dekker en knapp eller forklaringen.
- **fylker-3, mobil:** tallene for Nordland og Troms ligger oppå fylkesnavnene.
- **kontinentet-3 og pris-7, mobil:** x-aksetittelen er kuttet.
- **fylker-1, pris-1 og hendelser-1:** hendelsene fra `data/events.yaml` er ikke tegnet inn i de to første,
  selv om de har tidsakse. Hendelser-1 er selve loggen.
- Ingen JavaScript-feil på noen av sidene.
