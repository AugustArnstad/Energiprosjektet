# Scenarioverktøy v1 (prototype)

Åpne `scenario.html` i en nettleser. Siden svarer på «dette året, hvis X hadde vært annerledes». Den er ikke en prognose, og den konkurrerer ikke med v4.

**Basisår:** 2025 er siste hele kalenderår, og hele året har flytbasert markedskobling. Leseren kan også velge de siste 52 ukene (15.12.2025–13.12.2026), med lite vann og høye priser.

## Slik virker den
1. **Utgangspunktet er observert**, time for time: priser, handel på hver kabel, tysk forbruk, vind og sol, og magasinene. Uten endringer gir modellen derfor året igjen. Det beviser ikke at den er god.
2. **Tysk pris** følger forbruk minus vind og sol, med en kurve tilpasset samme periode (R² 0,64–0,70). NL og DK1 får 92–94 % av den tyske endringen. Britisk pris er fast.
3. **Kablene:** når prisforskjellen er større enn tapet, regnes kabelen som full den timen. Tap: Skagerrak 2,9 %, NorNed 3,2 %, NordLink 3,1 % (som i `analysis/coupling.py`).
4. **Vannet bevares.** Spart vann blir liggende i magasinene og senker prisen i ukene etter. Styrken er θ fra v4: 10 prosentpoeng mer vann gir 18 % lavere pris. θ er en sammenheng, og her brukes den som om den var en virkning.
5. **Spennet** er tre kjøringer. Middels bruker norske magasiner (87 TWh). Svak bruker nordiske (ca. 127 TWh) og sterk bare Sør-Norge (57 TWh). Hvor direkte NO2 følger volum og tysk pris, varierer også (`WATER` i `model.py`).

`model.py` er PyPSA-modellen. Rutenettet er regnet med `fast.py`, som løser de samme likningene for mange scenarioer samtidig. Fem hele år er kjørt i begge: største avvik er 0,05 EUR/MWh i en måned og 0,03 TWh på en kabel.

## Rimelighet (`check.py`), endring i snittprisen i NO2, svak / middels / sterk
| | Jan.–okt. 2024 (før flytbasert) | Jan.–okt. 2025 (etter) | 2025 | Siste 52 uker |
|---|---|---|---|---|
| NordLink stengt | −2 / −4 / −7 % | −4 / −8 / −12 % | −5 / −9 / −14 % | −2 / −4 / −5 % |
| NSL maks 1 100 MW | −1 / −2 / −3 % | −1 / −2 / −4 % | −1 / −3 / −4 % | −1 / −2 / −3 % |
| Vann −10 prosentpoeng | +10 / +12 / +15 % | +14 / +18 / +24 % | +13 / +17 / +21 % | +8 / +10 / +10 % |
| Tysk vind −20 % | +5 / +10 / +13 % | +1 / +5 / +9 % | +2 / +6 / +9 % | +3 / +6 / +8 % |
| Forbruk +5 % | +2 / +5 / +7 % | +3 / +5 / +9 % | +3 / +6 / +9 % | +4 / +6 / +7 % |

Fortegnene er som ventet, og energibalansen går opp. Unntak: i den tørre perioden kan stengt NordLink gi høyere pris når andre valg gjør det enda strammere, fordi Norge da importerer. [Statnett](https://www.statnett.no/contentassets/489321f1ecf74728b0d8e376921bf39c/prisvirkning-av-nordlink-og-nsl---metode-og-oppdatert-estimat-mars-2022.pdf) anslo at NordLink og NSL sto for ca. 10 % av prisen i Sør-Norge i 2021. Vi får 12–32 % for begge i 2025. Året er et annet, men tallet er trolig for høyt.

## Svakeste antakelser
- **Ingen handel med Sverige eller resten av Norge.** Spart vann har færre veier ut enn i virkeligheten, så kabelvirkningen blir trolig for stor.
- **Vind:** resultatet avhenger mest av hvor mye av den tyske prisendringen norske produsenter tar inn med en gang (0, 35 eller 70 %). 70 % er β i v4, og 35 % er valgt midt imellom.
- **Sør-Norges andel av forbruket (63 %)** er fra én uke ([NVE, uke 44 2024](https://nve.no/media/17714/2024_44_kraftsituasjonen.pdf)).
- **NSL-tapet (2,7 %)** er antatt. Britisk pris er en indeks for korttidshandel, ikke auksjonsprisen.
- **Nesten tomme eller fulle magasiner:** prisen kan endre seg mye mer enn vist. Siden varsler ved overløp (159 av 1 500 valg for 2025, ingen med bare én bryter) og når leseren tar vann fra den tørre perioden.

**Kan ikke svare på:** neste års pris, NO1 og NO3–NO5, eller tilpasninger i industri, utbygging og politikk.

## Kilder og vilkår
- [Energy-Charts API](https://api.energy-charts.info/): priser (NO2, DE, NL, DK1) er CC BY 4.0 fra Bundesnetzagentur | SMARD.de. Forbruk, produksjon og utveksling er CC BY 4.0 «unless stated otherwise». Utvekslingen for Norge er altså åpen uten ENTSO-E-nøkkel.
- [NVE magasinstatistikk](https://api.nve.no/doc/magasinstatistikk/). [ECB](https://data.ecb.europa.eu/) valutakurs (vilkår ikke lest).
- [Elexon](https://www.elexon.co.uk/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/): fri bruk med kreditering.

## Kjøring
`fetch.py` (ca. 2 min) → `grid.py` (14 min, 3 prosesser, 1 500 scenarioer per periode, 0,7 MB JSON) → `build_page.py`. `check.py` tar noen minutter. PyPSA-skriptene kjøres med `uv run --with pypsa --with highspy --with "netcdf4<1.7.4" python …`. En PyPSA-kjøring av ett år tar ca. 5 s.
