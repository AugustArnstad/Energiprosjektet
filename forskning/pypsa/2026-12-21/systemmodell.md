# Systemmodell: minste nyttige PyPSA-modell (utredning 2026-12-21)

*Utkast. «I modellen, gitt disse forutsetningene» – aldri en prognose. Skyggepriser er ikke markedspriser.*

## Anbefaling
Bygg en **egen liten modell** (ikke PyPSA-Eur) i to trinn: **A (kan gjøres nå)** NO2 med magasin og kabler mot nabosoner med *observerte* priser som randbetingelse; **B (venter på ENTSO-E)** gjør nabosonene endogene med last, vind og sol.

## 1. Noder og kabler
| Node | Trinn A | Trinn B |
|---|---|---|
| NO2 (Sør-Norge, ett magasin) | modellert, vannkraft + last | samme |
| DE, NL, DK1, SE4 | fast pris = observert (Energy-Charts/SMARD) | egne noder med last, vind, sol, gass |
| GB | utelatt eller fast antatt pris (ingen åpen GB-pris) | node |

Kabler (MW) er **antakelser fra hukommelsen, ikke sjekket mot kilde**; må verifiseres mot [Statnett](https://www.statnett.no/om-statnett/bli-bedre-kjent-med-statnett/vare-utenlandsforbindelser/) og [ENTSO-E TYNDP](https://tyndp.entsoe.eu/): NO2–DE NordLink 1400, NO2–GB NSL 1400, NO2–NL NorNed 700, NO2–DK1 Skagerrak ca. 1700, DK1–NL COBRA 700, DK1–GB Viking 1400, SE4–DK1 ca. 740. Flytbasert kapasitet er ikke med; hver kabel er én fast `p_nom` (scenario: endre den).

## 2. Vannkraft (vanskeligste punkt)
- `StorageUnit` med `inflow`, `p_nom` (turbin) og `max_hours = magasin/p_nom`. Magasinstørrelse og ukentlig fylling for NO2 (ca. 34 TWh) ligger i `data/processed/nve_reservoir.parquet` ([NVE magasinstatistikk](https://api.nve.no/doc/magasinstatistikk/), NLOD).
- **Tilsig:** ingen åpen, ferdig NO2-serie funnet. Kan utledes fra fylling pluss produksjon (produksjon krever ENTSO-E, **venter**). Nå: konstant ukesnitt eller ERA5-avrenning ([Copernicus](https://cds.climate.copernicus.eu/)). **Grov tilnærming, antakelse.**
- **Vannverdi:** sluttfylling som restriksjon (`extra_functionality`): lik observert fylling (tilbakeprøving) eller lik startfylling (scenario). Dualverdien er modellens vannverdi. Dette gjelder bare horisonten (uker); sesongvannverdi krever rullering eller stokastikk. Ett magasin per sone skjuler elvekraft, pumper og flyt mot NO1/NO5: modellen sier mer om retning enn nivå.

## 3. Brensel og kontinent
Gass/CO2 er scenarioforutsetninger (eks. 35 €/MWh, 70 €/t gir CCGT ca. 89 €/MWh = gass/0,55 + 0,37·CO2; virkningsgrad og utslippsfaktor er antakelser) og kan publiseres som forutsetning. Trinn A trenger dem ikke. Last/vind/sol for DE m.fl. (B) fra ENTSO-E Transparency ([vilkår](https://transparency.entsoe.eu/)) – **venter**. `wind_de_north` i `data/processed/weather` er en indeks uten MW-skala.

## 4. Tid og kjøretid
Timer, aggregert til uke som v4. **Målt** lokalt (Mac arm64, 8 kjerner, HiGHS, PyPSA 1.4.0), prototype med 6 noder, 11 kabler, ett magasin, placeholder-data: **0,4 s for 1 uke, 1,0 s for 13 uker, 4,6 s for 8760 t**. Actions-maskin (2–4 CPU) **anslått** 2–5× tregere, altså under ett minutt per år; ikke målt. Flere magasin, ramping og flytbasert kapasitet vil øke tiden. Monte Carlo med hundrevis av trekk er realistisk.

## 5. PyPSA-Eur eller egen modell
PyPSA-Eur gir nett, kraftpark og tidsserier, men krever Snakemake, store nedlastinger og lang første bygging, og gir ingen styring på vannverdi. Egen modell (~100 linjer) er enklere å forklare på siden. Bruk PyPSA-Eur senere som kilde til kapasiteter.

## 6. Tilbakeprøving mot NO2 uten gass/CO2
- **Trinn A:** nabopriser inn som observerte serier, så gass/CO2 trengs ikke. Test på ukenivå mot v4: gjengir modellen NO2-prisnivå og andel tid med lik pris mot hver nabo, gitt fylling og kabelkapasitet?
- **Trinn B:** estimer en «implisitt termisk marginalkost» per uke fra observert DE-pris som fri parameter. Faktisk gass (World Bank Pink Sheet, lisens ubekreftet) gir bare lokal tilbakeprøving.
- **«Godt nok» (forslag):** rangkorrelasjon av ukespriser > 0,8, ukentlig bias < ca. 15 %, riktig flytretning de fleste uker. Forventede avvik: vannverdi, budstrategi, flytbasert kapasitet, flaskehalser NO2–NO1/NO5.
- Tilbakeprøving viser at modellen kan gjengi det som skjedde; den validerer ikke et scenario.

## 7. Lisenser
| Data | Lisens | Publiserbart |
|---|---|---|
| NVE magasin | NLOD | ja, med kreditering |
| Energy-Charts/SMARD: NO2, DE, NL, DK1, SE4 | CC BY 4.0 | ja |
| NO1, NO3–NO5 fra Energy-Charts | privat bruk | nei |
| ENTSO-E Transparency | gjenbruk med kreditering (vilkår ikke lest i detalj) | ja, etter at nøkkel finnes |
| ERA5 | Copernicus, kreditering | ja |
| Kabeltall (Statnett, TYNDP) | ikke sjekket | sjekk |
| Gass (World Bank) | ubekreftet | lokalt |
| CO2-pris | ingen åpen kilde | scenarioforutsetning |

## Nå / venter
**Nå:** trinn A, NVE-fylling, antatt tilsig, sluttfylling, kabelscenarioer, ukevis tilbakeprøving. **Venter:** produksjon og last (ENTSO-E), tilsig fra massebalanse, endogene naboer, GB-pris, faktisk gass/CO2, flytbasert kapasitet.

## Viktigste antakelser
Kabler, tilsig, turbinkapasitet (8 GW), last og vindpark i prototypen er placeholder. Prototypen viser at oppsettet virker og hvor rask den er, ikke noe om virkeligheten (80–87 % lik pris NO2–DE der er et artefakt av antatte tall).
