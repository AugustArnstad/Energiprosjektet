# Datakatalog

Sist oppdatert: 2026-12-21, commit 60e0794 (origin/main). Lest fra eksport av origin/main, ikke fra arbeidskopien
(den ligger 31 commits bak). Fokus: Strømprisen.

Merking: **[lokal]** = finnes bare ucommittet i arbeidskopien eller genereres i bygget (gitignorert), ikke
committet på origin/main.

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

## Datasett

Alle tider UTC i filene. Prisfiler i EUR/MWh der ikke annet står.

| Fil | Innhold (skjema) | Oppløsning | Periode | Brukes i |
|---|---|---|---|---|
| `data/processed/prices/hourly/YYYY-MM.parquet` | zone (NO2, DE, NL, DK1, SE4), time_utc, price, n_values (4 = snitt av kvarter) | time (kvart fra okt 2025, snittet til time) | 2015-01-01 → 2026-12-21 | `_prices` (`profile_chart` i `pris.qmd`), `analysis/daily_profile`, `analysis/coupling`, `analysis/flows` (`kablene.qmd` `price_chart`) |
| `data/processed/prices/daily/YYYY.parquet` | zone, date (Oslo), price_mean/min/max, n_hours | dag | 2015 → 2026-12-21 | `pris.qmd` (`recent_chart`, `season_chart`, `monthly_chart`, `spread_chart`, `filling_scatter`), `kontinentet.qmd` (`wind_scatter`) |
| `data/processed/prices_no/YYYY.parquet` | zone (NO1–NO5), time_utc, eur_mwh, ore_kwh (uten mva) | time | 2021-12-01 → 2026-12-22 (inkl. morgendagen) | `_zones` (`z.monthly_chart`, «Fem prisområder» i `pris.qmd`) |
| `data/processed/flows/YYYY.parquet` | border (15 grenser), time_utc, mw (positiv = fra første til andre) | time | 2015 → 2026-12-21 | `_flows`, `kablene.qmd`, `analysis/flows` |
| `data/processed/nve_reservoir.parquet` | area (NO, NO1–NO5, VASS1–3), week_end, filling_ratio/twh, capacity_twh, min/median/max 20 år, avvik fra median | uke | 1995 → 2026-12-13 | `_filling` (`fyllingsgrad.qmd`), `pris.qmd` (`filling_scatter`), `analysis/filling_normal` |
| `data/processed/nve_hydrology.parquet` | area, week_end, tilsig, nedbør, balanse, snø, markvann (TWh), avvik, is_forecast | uke | 1958 → 2026-12-20 | `_filling` (`HYDROLOGY_PATH`, `fyllingsgrad.qmd`) |
| `data/processed/weather/YYYY.parquet` | series (temp_NO1–5, wind_de_north), date, value, n_points | dag | 1991 → 2026-12-19 | `_weather`, `kontinentet.qmd`, `pris.qmd` (via `wind_scatter`) |
| `data/processed/county_prices.parquet` | year, county, power, grid, taxes, support, total (øre/kWh), cpi | år | 2008 → 2025 | `_counties`, `fylker.qmd` |
| `data/processed/power_balance.parquet` | produksjon per type, import, eksport, forbruk, overskudd (TWh) | år | 1990 → 2025 | `kraftbalansen.qmd`, `_grid` (`nettet.qmd`) |
| `data/processed/consumption.parquet` | year, group, twh | år | 2010 → 2025 | `forbruk.qmd` |
| `data/processed/elhub/datacentres.parquet` | date, area, kwh, metering_points | dag | 2022 → 2026-12-19 | `forbruk.qmd` |
| `data/processed/elhub/norgespris_counts.parquet` | date, area, group (home/holiday_home), with_norgespris, metering_points | dag | 2025-10-01 → 2026-12-16 | `forbruk.qmd` |
| `data/processed/elhub/norgespris_daily.parquet`, `norgespris_hourly.parquet` | forbruk for hjem i NO1, NO2, NO5 etter størrelse og Norgespris-status (lukket uttrekk) | dag / time-på-døgnet per måned | 2023-10 → 2026-04 (fast, oppdateres ikke) | `forbruk.qmd` |
| `data/processed/elhub/balance.parquet` | month, area, production, consumption, loss, surplus | måned | 2021-02 → 2026-11 | ikke funnet i `site/` (usikker) |
| `data/events.yaml` | 11 hendelser: dato, kategori, kilde, prisområder | | | `hendelser.qmd`, `add_markers` i `pris.qmd` og `fyllingsgrad.qmd` |
| `results/coupling/{weekly,yearly}.parquet`, `meta.json` **[lokal/bygges]** | ukesnitt pris NO2/DE/NL/DK1/SE4, andel timer lik pris (0,1/0,5/1 EUR), NO2/DE-forhold med usikkerhet | uke, år | 2015 → | `_overview` (`index.qmd`), `_water` |
| `results/filling_normal/weekly.parquet` **[lokal/bygges]** | fyllingsavvik mot glidende normal | uke | 1995 → | `_overview`, `_water` |
| `results/daily_profile/{profile,monthly}.parquet` **[lokal/bygges]** | pris per time på døgnet per måned (NO2, DE), besparelse, andel negative timer | måned | 2015 → | `_daily` (`index.qmd`, «Når på døgnet er strømmen dyr?») |
| `results/price_regimes/v2_k3_real/regime_probs.parquet` (**Modell**) | sannsynlighet for tre regimer, filtrert og glattet | dag | 2015 → 2026-12-13 | `_overview` (`index.qmd`) |
| `results/price_regimes/v3_real/states.parquet` (**Modell**) | tidsvarierende beta mot DE og fyllingsgrad (filtrert/glattet, kvantiler) | dag | 2015 → 2026-12-13 | ingen figur på nettsiden (PNG/HTML i `results/`, `*.html` er **[lokal]**) |
| `results/price_regimes/evaluation_real/`, `v3_real_train_2023-12-31/` (**Modell**) | ut-av-utvalg-evaluering | dag | 2015 → | ingen |
| `results/trends/level_{NO2,DE,NL,DK1,SE4}/`, `coupling_NO2-{DE,DK1,NL,SE4}/` (**Modell**) | ukentlig dekomponering: trend, sesong, fylling, kontinent, støy, «underliggende» (q05/q50/q95), hendelsesliste | uke | 2015 → 2026-12-14 | ingen figur på nettsiden (`figures/*.html` er **[lokal]**) |

Grenser i flytdataene: NO1-NO2, NO1-NO3, NO1-NO5, NO1-SE3, NO2-DE, NO2-DK1, NO2-GB, NO2-NL,
NO2-NO5, NO3-NO4, NO3-NO5, NO3-SE2, NO4-FI, NO4-SE1, NO4-SE2.

Forskjell mellom prisfilene: `prices/` (Energy-Charts) har NO2, DE, NL, DK1, SE4 fra 2015.
`prices_no/` (hvakosterstrommen) har NO1–NO5 men bare fra desember 2021. Ingen felles fil, og to ulike kilder for NO2.

## Mangler

- Gasspris og CO2-pris (åpen kilde). World Bank-gass finnes lokalt, lisens ikke bekreftet.
- Britiske day-ahead-priser (åpen kilde)
- NO1–NO5 før desember 2021
- Last og produksjon per time (ENTSO-E, ikke publiserbar)

## Ubrukte kombinasjoner

| # | Kombinasjon | Leserspørsmål | Figurtype |
|---|---|---|---|
| 1 | `prices_no` (NO1–NO5 time) × `flows` NO1-NO2, NO1-NO3, NO2-NO5, NO3-NO4 | «Når og hvorfor er prisen ulik mellom to områder?» Flyt per intern grense mot prisforskjellen samme time. Se også `nettet.qmd`, som i dag bare har et sammendrag per år | Spredning (prisforskjell mot flyt, farget etter år) eller to-akset tidsserie for en valgt uke |
| 2 | `weather` temp_NO1–5 × `prices_no` (NO1–NO5) | «Blir strømmen dyrere når det er kaldt?» Temperatur vises bare som sesongnormal, aldri mot pris | Spredning daglig temperatur mot dagspris per område, glidende kurve per vinter |
| 3 | `nve_hydrology` (snø, tilsig, balanse) × `prices_no`/`prices` | «Kan snømengden i dag si noe om prisen i vår?» Hydrologi vises kun på `fyllingsgrad.qmd`, `pris.qmd` bruker bare fyllingsgrad | Spredning ukepris mot snø + magasin (vannreserve), eller småmultipler per område |
| 4 | `prices_no` (NO1–NO5) × `elhub/norgespris_counts` × `county_prices` (`power`) | «Hva har det betydd å velge fastpris, og hvor mye av regningen er egentlig strømmen?» Spotpris per område mot andel med Norgespris, i samme tidsakse | Kumulativ differanse (spot minus fastpris) per område, med andel Norgespris som sekundærakse |
| 5 | `results/trends/level_NO2` («underliggende» nivå) × `data/events.yaml` × `price_regimes/v3_real` beta_de/beta_fill | «Hvordan har prisen i sørvest endret seg bak støyen, og når ble den knyttet til Tyskland/vannet?» Modellkomponentene er ferdige men vises ikke. Kun forslag, modellene eies av August | Dekomponert linjefigur (trend, sesong, fyllingseffekt) med hendelsesmarkører og usikkerhetsbånd |

Ekstra, ikke prioritert: varmekart dato × time på døgnet for NO2 (`prices/hourly`). Døgnprofilen vises i dag bare som
snitt per måned (`_daily`, `profile_chart`).

## Spørsmål til August

1. **Avklart 2026-12-21: August har godkjent kilden, og tabellen er rettet.** Opprinnelig spørsmål:
   **Lisensavvik, hvakosterstrommen (NO1–NO5).** Lisenstabellen sier **Nei** for NO1, NO3, NO4, NO5 (Energy-Charts privat /
   ENTSO-E). `ingest/hvakosterstrommen.py` og siden hvakosterstrommen.no/strompris-api sier at API-et er åpent, gratis og
   til all bruk, med ønske om kreditering («Strømpriser levert av Hva koster strømmen.no»). Samme modul sier at prisene
   kommer fra ENTSO-E, og `ingest/entsoe.py` sier at ENTSO-E day-ahead (12.1.D) ikke står på listen for fri gjenbruk.
   Jeg kan ikke avgjøre om hvakosterstrommen.no kan gi videre rett til data de selv har fra ENTSO-E. `site/_zones.py`
   leser `prices_no` og viser alle fem områdene i `pris.qmd` allerede nå. Skal tabellen få en egen rad for
   hvakosterstrommen (ja/nei), og skal siden krediteres i bunnteksten? (Minnenotatet sier at du har godtatt kilden, men
   tabellen er ikke endret.)
2. **NVE-hydrologi: lisens uklar.** `ingest/nve_hydrology.py` nevner ingen lisens, og dataene hentes via Power BI-tokenet
   til rapportsiden, ikke et dokumentert API. Data brukes allerede i `fyllingsgrad.qmd`. Er dette dekket av NVEs åpne lisens
   (NLOD), eller bør vi spørre NVE?
3. **To prisserier for NO2 med ulik kilde** (Energy-Charts og hvakosterstrommen). Skal de sammenlignes som kontroll, og
   hvilken er fasit på nettsiden?
4. **Resultatene `results/coupling`, `filling_normal`, `daily_profile` er gitignorert** og bygges ved sidebygging. De er
   derfor ikke på origin/main, og skjemaene over er lest fra arbeidskopien (kan være utdatert).
5. `elhub/balance.parquet`: fant ingen figur som bruker den. Er det planlagt?
6. Modellene i `results/trends/` og `v3_real` har ingen figur på nettsiden. Hører de hjemme på Strømprisen-sidene, eller
   venter de til modellsiden (`pris.qmd` sier «Regimemodellen kommer»)?
