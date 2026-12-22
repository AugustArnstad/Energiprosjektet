# Datakatalog

Sist oppdatert: 2026-12-22, commit d8dac55. Lest fra arbeidskopen (på `main`, ren, à jour med origin). Fokus: Strømprisen
(designmøte 22.12).

Merking: **[lokal]** = finnes bare i arbeidskopien eller genereres i bygget (gitignorert), ikke committet på origin/main.

## Lisens (eies av August)

| Data | Kilde | Kan vises? |
|---|---|---|
| Day-ahead-priser NO2, DE, NL, DK1, SE4 | Energy-Charts (CC BY 4.0) | Ja |
| Priser NO1–NO5 fra desember 2021 | Hva koster strømmen.no (fri bruk, krediteres) | Ja |
| Priser NO1, NO3, NO4, NO5 før desember 2021, og SE1–SE3, FI, GB | Energy-Charts privat / ENTSO-E | **Nei** |
| Fysisk flyt over alle grenser | ENTSO-E 12.1.G (CC BY 4.0) | Ja |
| Last og produksjon fra ENTSO-E | ENTSO-E 6.1.A / 16.1 | **Nei** |
| Fyllingsgrad | NVE | Ja |
| Temperatur NO1–NO5, vind Nord-Tyskland | Open-Meteo (CC BY 4.0) | Ja |
| Kraftbalanse, forbruk, fylkespriser | SSB | Ja |
| Elhub (Norgespris, datasentre, balanse) | Elhub | Ja (sjekk vilkår per datasett) |

Lisenser lest i modulene (ikke i tabellen over):

| Kilde (modul) | Lisens ifølge modulen | Status |
|---|---|---|
| `ingest/hvakosterstrommen.py` | Siden: gratis for alle, til all bruk, ønsker kreditering. Prisene kommer fra ENTSO-E | Ja, godkjent av August 2026-12-21 |
| `ingest/nve_hydrology.py` | Ingen lisens nevnt. Hentes via Power BI-eksport uten dokumentert API | **uklar**, se spørsmål 2 |
| `ingest/worldbank.py` (gass, månedlig) | Ikke bekreftet. Rådata gitignorert, ingenting publiseres | **uklar**, ikke på nettsiden |
| `ingest/ssb.py`, `ingest/ssb_prices.py` | CC BY 4.0, kreditering SSB | Ja |
| `ingest/elhub.py` | CC BY 4.0, kreditering Elhub | Ja |
| `ingest/entsoe.py` | Kun fysisk flyt (12.1.G). Priser, last, produksjon er ikke på ENTSO-Es frie liste | Flyt: ja |
| `ingest/openmeteo.py` | CC BY 4.0 (modulen: gratis for ikke-kommersiell bruk med kreditering) | Ja |
| `ingest/local_prices.py` | Energy-Charts «private/internal use only». Gitignorert, aldri på siden | **Nei** |
| `scenarios/fetch.py` (tysk produksjon/last, Elexon GB, ECB kurs) | Tysk data: Energy-Charts CC BY 4.0 ifølge modulen. Elexon og ECB: ikke angitt | Tysk: ja. GB/ECB: **uklar** |

## For designmøtet 22.12: de tre spørsmålene

### 1. Spotpris NO1–NO5: hva kan publiseres, og hvor langt tilbake

| Område | Åpen serie | Fra | Til | Oppløsning | Fil | Kilde |
|---|---|---|---|---|---|---|
| NO1, NO3, NO4, NO5 | ja | 2021-12-01 | 2026-12-23 (morgendagens priser er med) | time | `prices_no/YYYY.parquet` | hvakosterstrommen.no |
| NO2 | ja, **to serier** | 2015-01-01 (Energy-Charts) / 2021-12-01 (hvakosterstrommen) | 2026-12-22 / 2026-12-23 | time | `prices/hourly`, `prices/daily`, `prices_no` | Energy-Charts / hvakosterstrommen |
| NO1, NO3–NO5 før des. 2021 | **nei** | (finnes lokalt fra 2024-01-01 i `data/local/prices/`, ikke eldre) | | time | `data/local/prices/` | Energy-Charts privat |
| «Norge samlet» | **finnes ikke** | | | | | ingen vekting (se under) |

Funn:
- `prices_no`: 44 351 timer per område, ingen manglende verdier, ett hull på 2 timer mellom to påfølgende rader (årsak ikke undersøkt). Prisene er
  -62 til 898 EUR/MWh. Kolonner: `eur_mwh` og `ore_kwh` (uten mva).
- Grenser per periode i forsiden: 24 t, uke, måned, år og 5 år kan alle vises for alle fem områder (5 år = fra des. 2021,
  dekker nesten nøyaktig 5 år). **«Alle år» er bare for NO2 fra 2015** (og DE, NL, DK1, SE4). For NO1, NO3, NO4, NO5 er
  «alle år» det samme som «siden des. 2021». Figuren må si det, ikke late som.
- Siste 24 timer: `prices_no` har timer inn i morgendagen, `prices/hourly` (Energy-Charts) slutter samme dag.
- Kvartersoppløsning (siden okt 2025) er snittet til time i begge filer. Kvarterspriser er ikke i `data/processed/`
  (rådata finnes i `data/raw/`).
- Filene committes, og er nye daglig. De er små nok til å legges som JSON for forsiden.
- Hendelser: `data/events.yaml` har 11 hendelser, 3 med `vis: false` (stromstotte-innfort, viking-link-drift,
  kvarterspriser-day-ahead). Feltene: `dato`, `tittel`, `kategori` (kabel/politikk/marked/annet), `prisområder`.
  `add_markers` (`site/_events.py`) viser bare en liten ▾ med `tittel` i hover og ingen tekst på selve figuren. Alle har
  `prisområder` (liste), så filtrering på region er mulig, men `"NO"` betyr «hele landet» og må tolkes av siden.
  Titlene er kilde til dårlig label: kort tekst/«kort_tittel» finnes ikke som felt.
- «Generelt» (hele Norge) som filter: ingen samlet Norge-pris finnes i dataene. Alternativer: enkelt snitt av
  NO1–NO5 (enkelt, men misvisende), eller vektet etter forbruk. Vekter: `elhub/balance.parquet` (forbruk per område per
  måned, publiserbar) kan brukes. ENTSO-E-last er ikke publiserbar. Valget er redaksjonelt, ikke tatt.

### 2. Produksjon per kilde, forbruk og flyt mot kontinentet (Kontinentet-siden)

| Spørsmål | Data som finnes (publiserbar) | Oppløsning | Periode | Hull |
|---|---|---|---|---|
| Hva produserer strømmen i Norge? | `power_balance.parquet`: vann, vind, sol, varme (TWh) | år | 1990 → 2025 | Ikke per time/måned, ikke per område |
| Produksjon totalt per område | `elhub/balance.parquet`: production, consumption, loss, surplus (GWh) | måned | 2021-02 → 2026-11 | Ingen kilde-/gruppeoppdeling (se under) |
| Forbruk | `consumption.parquet` (per gruppe, TWh), `elhub/balance.parquet` (per område, måned) | år / måned | 2010 → 2025 / 2021 → | Ikke time |
| Flyt Norge ↔ kontinentet | `flows/YYYY.parquet`: 15 grenser, netto MW | time | 2015-01-01 → 2026-12-21 14:00 UTC | Ingen kapasitet per kabel i data (bare i `events.yaml`) |
| Priser på den andre siden | `prices` DE, NL, DK1, SE4 (Energy-Charts) | time | 2015 → | Ingen GB, SE1–SE3, FI (ikke åpen) |
| Hva produserer kontinentet? | **[lokal]** `data/local/scenario/public_power_de_*.json`: Tyskland per kilde (vind, sol, kull, gass, kjerne m.m.), 15 min | 15 min | 2024 → 2026 | Bare Tyskland, bare 2024–26, ikke i `processed/`, ikke i bygget |
| Vind på kontinentet | `weather` `wind_de_north` (m/s i 100 m, daglig, ERA5) | dag | 1991 → 2026-12-19 | Vindstyrke, ikke produksjon (ifølge `openmeteo.py`) |
| Norsk last og produksjon per time | `data/local/scenario/load_*.parquet` (ENTSO-E 6.1.A) | time | 2024 → | **Ikke publiserbar** |

Funn:
- Flytdataene er den sterkeste åpne dataen for «hvordan henger Norge sammen med kontinentet»: 15 grenser, time, 2015 →.
  NO2-DE er bare fra 2020-12-09, NO2-GB fra 2021-10-01, NO2-NL og NO2-DK1 fra 2015. Eksporten ligger i `flows` og i
  `power_balance` (import/eksport, år), men Kontinentet-siden bruker ingen av dem i dag (siden bruker `weather`, `prices`
  og `filling`). Flyt vises i dag bare i `kablene.qmd` (Kraftbalansen).
- Elhub-ingesten henter `production_per_group_mba_hour` (produksjon per gruppe, time, CC BY 4.0), men **summerer til
  total per måned og område** før lagring. Gruppen (vann/vind/varme/sol) kastes. Hvis ingesten beholdt gruppene, ville
  vi fått åpen produksjon per kilde per prisområde per måned fra 2021. Dette er en dataendring (ikke gjort, jeg endrer
  ingen kode).
- Tysk produksjon per kilde finnes bare lokalt og for 2024–26. Kan legges i `processed/` (Energy-Charts CC BY ifølge
  `scenarios/fetch.py`), men lisensen må bekreftes for «public_power» (modulen sier kun CC BY 4.0).
- Norsk produksjon per time per kilde: bare ENTSO-E 16.1, ikke publiserbar. Ingen åpen erstatning i repoet.

### 3. Trendfigurer: fyllingsgrad, snø, tilsig, prisforskjeller

| Størrelse | Fil | Oppløsning | Periode | Områder |
|---|---|---|---|---|
| Fyllingsgrad, TWh, normal (min/median/maks over 20 år) | `nve_reservoir.parquet` | uke | 1995 → 2026-12-13 | NO, NO1–NO5, VASS1–3 |
| Fyllingsavvik mot glidende normal | `results/filling_normal/weekly.parquet` **[lokal/bygges]** | uke | 1995 → | samme |
| Snø, markvann, tilsig, nedbør, balanse (TWh), avvik | `nve_hydrology.parquet` | uke | 1958 → 2026-12-20 (siste uke er prognose, `is_forecast`) | NO, NO1–NO5 |
| Prisforskjell NO2 mot DE/NL/DK1/SE4, andel timer lik pris | `results/coupling/weekly.parquet`, `yearly.parquet` **[lokal/bygges]** | uke / år | 2015 → | NO2 mot fire |
| Prisforskjell mellom NO1–NO5 | `prices_no` (beregnes) | time | 2021-12 → | NO1–NO5 |
| Modellkomponenter (trend, sesong, fylling, kontinent, støy, «underliggende») | `results/trends/level_*`, `coupling_NO2-*` (**Modell**) | uke | 2015 → 2026-12-14 | NO2, DE, NL, DK1, SE4 |
| Modellkoeffisienter mot DE og fylling over tid | `results/price_regimes/v3_real/states.parquet` (**Modell**) | dag | 2015 → 2026-12-13 | NO2 |

Funn:
- Hydrologien (snø, tilsig, balanse) er 69 år lang, mye lenger enn prisene. Den er allerede i trendform og brukes bare
  i `fyllingsgrad.qmd`. Lisens er uklar (spørsmål 2).
- Prisforskjell mellom norske områder har ikke en egen fil. Beregningen er enkel fra `prices_no` (2021 →).
- Modelltrendene for NO2 er committet og ferdige, men ingen side bruker dem. `site/_water_price.py` leser
  `level_NO2/components.parquet`, men ingen `.qmd` importerer modulen (ubrukt kode). Kun forslag,
  modellene eies av August.
- Trender for NO1, NO3–NO5 finnes ikke i modellene (kun NO2 og naboland). Prisdata fra des. 2021 er tilgjengelig.

## Datasett

Alle tider UTC i filene. Prisfiler i EUR/MWh der ikke annet står. «Brukes i» er lest fra `site/` og `analysis/`;
flaggskip i parentes (Strømprisen = S, Kraftbalansen = K).

| Fil | Innhold (skjema) | Oppløsning | Periode | Brukes i |
|---|---|---|---|---|
| `data/processed/prices/hourly/YYYY-MM.parquet` | zone (NO2, DE, NL, DK1, SE4), time_utc, price, n_values (4 = snitt av kvarter) | time | 2015-01-01 → 2026-12-22 22:00 | `pris.qmd` (`profile_chart`) (S), `analysis/daily_profile`, `analysis/coupling`, `kablene.qmd` (`price_chart`) (K) |
| `data/processed/prices/daily/YYYY.parquet` | zone, date (Oslo), price_mean/min/max, n_hours | dag | 2015 → 2026-12-22 | `pris.qmd` (`recent_chart`, `season_chart`, `monthly_chart`, `spread_chart`, `filling_scatter`) (S), `kontinentet.qmd` (`wind_scatter` via `_prices`) (S) |
| `data/processed/prices_no/YYYY.parquet` | zone (NO1–NO5), time_utc, eur_mwh, ore_kwh (uten mva) | time | 2021-12-01 → 2026-12-23 (morgendagen) | `pris.qmd` (`z.monthly_chart`, tabell) (S) |
| `data/processed/flows/YYYY.parquet` | border (15), time_utc, mw (positiv = fra første til andre) | time | 2015 → 2026-12-21 14:00 | `kablene.qmd`, `_flows`, `analysis/flows` (K) |
| `data/processed/nve_reservoir.parquet` | area, week_end, filling_ratio/twh, capacity_twh, min/median/max 20 år, avvik fra median | uke | 1995 → 2026-12-13 | `fyllingsgrad.qmd` (`season_chart`, `deviation_chart`) (S), `pris.qmd` (`filling_scatter`) (S), `analysis/filling_normal` |
| `data/processed/nve_hydrology.parquet` | area, week_end, inflow/precip/balance/snow/ground (TWh), avvik, is_forecast | uke | 1958 → 2026-12-20 | `fyllingsgrad.qmd` (S) |
| `data/processed/weather/YYYY.parquet` | series (temp_NO1–5, wind_de_north), date, value, n_points | dag | 1991 → 2026-12-19 | `kontinentet.qmd` (`w.season_chart`) (S), `pris.qmd` (`wind_scatter`) (S), `analysis/norgespris` |
| `data/processed/county_prices.parquet` | year, county, power, grid, taxes, support, total (øre/kWh), cpi | år | 2008 → 2025 | `fylker.qmd` (`power_chart`, `parts_chart`, `change_chart`) (S) |
| `data/processed/power_balance.parquet` | produksjon per type (vann, vind, sol, varme), import, eksport, forbruk, overskudd (TWh) | år | 1990 → 2025 | `kraftbalansen.qmd`, `_grid` (`nettet.qmd`) (K) |
| `data/processed/consumption.parquet` | year, group, twh | år | 2010 → 2025 | `forbruk.qmd` (K) |
| `data/processed/elhub/datacentres.parquet` | date, area, kwh, metering_points | dag | 2022 → 2026-12-19 | `forbruk.qmd` (K) |
| `data/processed/elhub/norgespris_counts.parquet` | date, area, group, with_norgespris, metering_points | dag | 2025-10-01 → 2026-12-16 | `forbruk.qmd` (K) |
| `data/processed/elhub/norgespris_daily.parquet`, `norgespris_hourly.parquet` | forbruk for hjem i NO1, NO2, NO5 etter størrelse og Norgespris-status (lukket uttrekk) | dag / time-på-døgnet per måned | 2023-10 → 2026-04 (fast) | `forbruk.qmd` via `analysis/norgespris` (K) |
| `data/processed/elhub/balance.parquet` | month, area, production, consumption, loss, surplus | måned | 2021-02 → 2026-11 | `analysis/grid.py` → `nettet.qmd` (K). (Rettelse: forrige versjon sa «ikke funnet».) |
| `data/processed/elhub/production_sources.parquet` | month, area, source (vann, vind, sol, varme, annet), gwh | måned | 2021-01 → 2026-11 | `site/_europa.py` → `kontinentet.qmd` (K) |
| `data/processed/smard_generation_de.parquet` | month, source (brunkull, steinkull, gass, kjernekraft, vind, sol, vann, bio, pumpekraft, annet), gwh. SMARD, CC BY 4.0 | måned | 2015-01 → 2026-11 | `site/_europa.py` → `kontinentet.qmd` (K) |
| `data/events.yaml` | 11 hendelser: dato, tittel, beskrivelse, prisområder, kategori, kilde, url, vis | | 2020-12 → 2026-12-13 | `hendelser.qmd` (`timeline_chart`), `add_markers` i `pris.qmd` og `fyllingsgrad.qmd` (S), trendmodellen |
| `data/projections/power_balance.csv`, `grid.csv` | scenarioer fra NVE/Statnett, med side og kilde | år | 2020 → | `_balance`, `analysis/grid` (K) |
| `results/coupling/{weekly,yearly}.parquet`, `meta.json` **[lokal/bygges]** | ukesnitt pris NO2/DE/NL/DK1/SE4, andel timer lik pris, NO2/DE-forhold | uke, år | 2014-12-29 → 2026-12-21 | `_overview` (`index.qmd`, hovedfigur) (S) |
| `results/filling_normal/weekly.parquet` **[lokal/bygges]** | fyllingsavvik mot glidende normal | uke | 1995 → 2026-12-13 | `_overview` (`index.qmd`), `_water` (S) |
| `results/daily_profile/{profile,monthly}.parquet` **[lokal/bygges]** | pris per time på døgnet per måned (NO2, DE), besparelse, andel negative timer | måned | 2015 → 2026-12 | `_daily` (`index.qmd`) (S) |
| `results/price_regimes/v2_k3_real/regime_probs.parquet` (**Modell**) | sannsynlighet for tre regimer | dag | 2015 → 2026-12-13 | `_overview` (`index.qmd`) (S) |
| `results/price_regimes/v3_real/states.parquet` (**Modell**) | tidsvarierende beta mot DE og fylling (q05/q50/q95) | dag | 2015 → 2026-12-13 | ingen figur |
| `results/trends/level_NO2/components.parquet` (**Modell**) | ukentlig dekomponering: trend, sesong, fylling, kontinent, støy, «underliggende» | uke | 2015 → 2026-12-14 | `site/_water_price.py` (ingen side importerer den) |
| `results/trends/level_{DE,NL,DK1,SE4}/`, `coupling_NO2-{DE,DK1,NL,SE4}/` (**Modell**) | samme for naboland og NO2-kobling | uke | 2015 → | ingen figur |
| `results/price_regimes/evaluation_real/`, `v3_real_train_2023-12-31/` (**Modell**) | ut-av-utvalg-evaluering | dag | 2015 → | ingen |
| `site/scenario/scenarios_{2025,siste52}.json` | PyPSA-scenarioer: månedspriser per område ved endret kabel, vann, vind, last | måned | 2025 / siste 52 uker | `scenario.qmd` (S) |

Lokale filer, aldri på siden (`data/local/`):

| Fil | Innhold | Periode | Lisens |
|---|---|---|---|
| `prices/{NO1,NO3,NO4,NO5,SE1,SE2,SE3,FI}_YYYY.parquet` | time_utc, price | 2024-01-01 → 2026-12-21 | Energy-Charts privat: **nei** |
| `scenario/load_{NO1–NO5,SE1–SE3}_YYYY.parquet` | t, mw (forbruk) | 2024 → 2026-12-20 | ENTSO-E 6.1.A: **nei** |
| `scenario/public_power_de_YYYY.json` | Tyskland per kilde, 15 min | 2024 → 2026 | CC BY 4.0 ifølge modul, ikke bekreftet |
| `scenario/gb_YYYY.json`, `eurgbp.csv` | GB markedsindeks (Elexon), GBP/EUR (ECB) | 2023-12 → | **uklar** |

Grenser i flytdataene: NO1-NO2, NO1-NO3, NO1-NO5, NO1-SE3, NO2-DE, NO2-DK1, NO2-GB, NO2-NL,
NO2-NO5, NO3-NO4, NO3-NO5, NO3-SE2, NO4-FI, NO4-SE1, NO4-SE2.

Forskjell mellom prisfilene: `prices/` (Energy-Charts) har NO2, DE, NL, DK1, SE4 fra 2015. `prices_no/` (hvakosterstrommen)
har NO1–NO5 men bare fra desember 2021. Ingen felles fil, og to ulike kilder for NO2.

## Mangler

- NO1, NO3, NO4, NO5 før desember 2021 (ingen åpen kilde).
- Vekting for «Norge samlet»-pris.
- Gasspris og CO2-pris (åpen kilde). World Bank-gass finnes lokalt, lisens ikke bekreftet.
- Britiske, svenske og finske priser (åpen kilde).
- Norsk produksjon per kilde med finere oppløsning enn år (Elhub har det, men ingesten kaster gruppen).
- Kabelkapasitet per tidspunkt (bare nevnt i `events.yaml`).
- Last og produksjon per time fra ENTSO-E (ikke publiserbar).

## Ubrukte kombinasjoner

| # | Kombinasjon | Leserspørsmål | Figurtype |
|---|---|---|---|
| 1 | `flows` (NO2-DE, NO2-GB, NO2-NL, NO2-DK1, summert) × `prices` NO2 og DE/NL/DK1 × `events.yaml` (kabel) | «Hvor mye strøm sender Norge ut, og når hjelper det prisen å bli lik?» Flyt vises bare på Kraftbalansen, ikke på Kontinentet | Stablet areal (netto flyt per nabo, uke/måned) over prisforskjell NO2 minus kontinentet, med kabelhendelser |
| 2 | `elhub/balance` (produksjon, forbruk per område/måned) × `flows` (netto per område) × `prices_no` | «Hvilke deler av Norge har overskudd, og følger prisen det?» Overskudd/underskudd per område mot prisforskjellen til naboene | Små multipler per område: overskudd (stolper) og pris (linje), måned |
| 3 | `nve_reservoir` (fyllingsavvik) + `nve_hydrology` (snø, tilsig) × `prices_no` NO1–NO5 | «Er vannet nå dyrt eller billig, og blir det mer eller mindre i vår?» Fylling og snø er trendfigurer som ikke vises ved siden av pris | To-akset ukefigur per område (fylling + snø-reserve mot ukepris), eller sammenligning av dette året mot 20 års bånd |
| 4 | `prices_no` NO1–NO5 (prisforskjell mellom områder) × `flows` NO1-NO2/NO1-NO3/NO1-NO5/NO3-NO4 × `events.yaml` | «Hvorfor er sørvest dyrere enn nord, og hvor lenge?» Fem prisområder-siden er foreslått fjernet, men prisgapet over tid vises ingen steder | Linje med gap (maks minus min per uke), skravert når områdene har lik pris, med hendelser |
| 5 | `power_balance` (produksjon per type, import/eksport, 1990→) × `flows` (summert per år) × `consumption` | «Hvordan har Norge gått fra å dekke eget forbruk til å eksportere, og hva produserer strømmen?» Produksjon per kilde og utveksling vises bare på Kraftbalansen | Stablet areal per kilde med netto utveksling som linje (år), for Kontinentet-siden |
| 6 | `results/trends/level_NO2` («underliggende» nivå, fyllingsbidrag) × `events.yaml` × `nve_reservoir` | «Hvor mye av prisen siden 2015 henger sammen med vannet, og hva skjedde da?» Komponentene er ferdige, men vises ikke. Kun forslag | Dekomponert linjefigur med usikkerhetsbånd og hendelsesmarkører |
| 7 | `weather` temp_NO1–5 × `prices_no` | «Blir strømmen dyrere når det er kaldt?» Temperatur vises bare som sesongnormal | Spredning daglig temperatur mot dagspris per område |

Ekstra: varmekart dato × time på døgnet for NO2 (`prices/hourly`); døgnprofilen vises i dag bare som snitt per måned.
Hvis Elhub-ingesten beholder produksjonsgruppe: åpen figur med vind-/vannandel per område over tid.

## Spørsmål til August

1. **Avklart 2026-12-21:** hvakosterstrommen (NO1–NO5) er godkjent og tabellen er rettet. Gjenstår kun: er siden krediteret
   i bunnteksten? (Ikke sjekket i denne runden.)
2. **NVE-hydrologi: lisens uklar.** `ingest/nve_hydrology.py` nevner ingen lisens, og dataene hentes via Power BI-tokenet
   til rapportsiden, ikke et dokumentert API. Data brukes allerede i `fyllingsgrad.qmd`, og snø og tilsig er en sentral
   kandidat til trendfigurer. Er dette dekket av NVEs åpne lisens (NLOD), eller bør vi spørre NVE?
3. **To prisserier for NO2** (Energy-Charts og hvakosterstrommen). Hvilken er fasit på forsiden? Forslag: Energy-Charts
   for «alle år» (fra 2015), hvakosterstrommen for sammenligning mellom områder. Se bruddet i des. 2021 om begge brukes.
4. **«Alle år» for NO1, NO3–NO5** er bare fra des. 2021. Skal figuren bare si det, eller skjule valget for disse
   områdene?
5. **Hva er «generelt» (hele Norge)?** Enkelt snitt av NO1–NO5, vektet snitt (forbruk fra Elhub-balanse), eller NO2?
   Ingen vekt finnes i dag.
6. **Elhub-ingesten kaster produksjonsgruppen** (vann/vind/varme/sol) når den summerer til måned. Kan vi endre den til å
   beholde gruppe? Gir åpen produksjon per kilde og prisområde fra 2021, nyttig for Kontinentet. (Endrer ikke kode nå.)
7. **Tysk produksjon per kilde** (`public_power`): kan den flyttes fra `data/local/scenario/` til `processed/` og vises?
   Modulen sier CC BY 4.0, men ikke bekreftet i dokumentasjonen til Energy-Charts for alle serier.
8. **Kvartersoppløsning:** prisfilene er snittet til time. Skal forsiden «siste 24 timer» vise kvarter (rådata finnes
   i `data/raw/`)?
9. **Hendelsesetiketter:** `events.yaml` har bare `tittel`. Skal vi legge til et kort felt (f.eks. `kort`) for
   figuretiketter? Kun du kan endre skjemaet.
10. **Resultatene `results/coupling`, `filling_normal`, `daily_profile` er gitignorert** og bygges ved sidebygging.
    Skjemaene over er lest fra arbeidskopien. På origin/main finnes de ikke.
11. Modellene i `results/trends/` og `v3_real` har ingen figur (`_water_price.py` finnes, men er ikke importert). Hører de hjemme på
    Strømprisen-sidene, eller venter de til modellsiden?
