# Oppdrag: PyPSA-utredning 2026-12-21

**Fokus fra August:** Kort utredning. Hvordan kan ukemodellen v4 (`models/trends/`) kobles mot PyPSA, og hva er den minste nyttige første versjonen? August vil gjerne koble modellene mot PyPSA og høre hva forskerne mener.

**Forrige utredning:** ingen.

## Rammer
- **Kort:** hver fil på høyst ca. 2 sider. En prototype er valgfri og skal være liten (under ca. 5 min kjøretid).
- **Nå eller senere:** merk hvert ledd som «kan gjøres nå» eller «må vente på ENTSO-E / gasslisens / CO2-pris». August venter bevisst med begge deler, så ikke gjør førsteversjonen avhengig av dem.
- **Ingen endring i `pyproject.toml`:** bruk `uv run --with pypsa --with highspy --with "netcdf4<1.7.4" python ...` (nyeste netcdf4 må bygges fra kilde og feiler på denne maskinen; testet med PyPSA 1.4.0). Ingen betalte kilder. Kode bare under denne mappa.
- **Ikke finn på tall.** Kapasiteter, tilsig og kostnader skal ha en kilde med lenke, eller merkes tydelig som antakelse. Si om lisensen er sjekket.
- **Lisens:** NO1 og NO3–NO5 fra Energy-Charts er privat bruk og kan ikke publiseres.

## Felles utgangspunkt (så de to utredningene henger sammen)
Avvik gjerne, men si det tydelig og begrunn.
- Noder: NO2 (ev. Sør-Norge samlet), DE, NL, DK1, SE4, og GB som ytre node. Dette er sonene v4 har åpne priser for, pluss GB for NSL.
- Tid: PyPSA på timer (ev. 3-timers), resultatene aggregert til **uke** for å kunne sammenlignes med v4.
- Koblingspunktene i v4: prisnivå per uke (EUR/MWh) og andel tid med lik pris mot DE, NL, DK1 og SE4.

## Det v4 kan gi, og hvor sikkert det er
- Vann: 10 prosentpoeng mer vann enn normalt henger sammen med ca. 18 % lavere NO2-pris (θ = −0,20 ± 0,02).
- Kobling til tysk pris: β_t med posterior per uke.
- Hendelsestrinn (NordLink, flytbasert, Viking Link m.fl.) er **ikke** godkjent som funn ennå; de testes i E2026-12-21-1. Ikke bygg førsteversjonen på dem.
- «Betinget beregning» fra PyPSA er aldri en prognose og skal holdes atskilt fra det som har skjedd.

## Merknader fra møtelederen (kontrollert etter at utredningene kom)

### 1. Kabeltap: funnet i `kobling.md` er bekreftet
Kontrollert uavhengig i `data/processed/prices/hourly/`. I 2021 har prisforskjellen NO2/DK1 to smale topper ved ca. ±2,7–3,3 % som nesten ikke finnes før 2021. Andel timer med lik pris, med regelen forsiden og v4 bruker (≤ 0,5 EUR/MWh), og når timer med 2,7–3,4 % forskjell (begge priser > 10 EUR/MWh) regnes med:

| NO2 mot | 2015 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| DK1, dagens regel | 66 | 34 | 25 | 14 | 10 | 15 | 13 | 2 | 3 |
| DK1, med tapstimer | 67 | 40 | 25 | 36 | 42 | 42 | 30 | 8 | 19 |
| DE, dagens regel | 8 | 14 | 3 | 9 | 4 | 7 | 6 | 1 | 3 |
| DE, med tapstimer | 8 | 21 | 4 | 20 | 28 | 26 | 16 | 6 | 15 |

- Fallet 2015–2020 og fallet etter flytbasert markedskobling (okt. 2024) står seg. At andelen mot DK1 er lav i 2021–2023, er derimot i hovedsak et utslag av tapsregelen.
- Noen timer vil treffe vinduet tilfeldig, så «med tapstimer» er et øvre anslag.
- **Angår:** koblingsmålene i v4, forsiden (`site/index.qmd`: andelen «falt gradvis fra 2015», og kortet som sammenligner 2015–2019 med i dag) og **E2026-12-21-1**, der sju av ni trinn er koblingstrinn. Nord Stream-trinnet må sees på nytt.

### 2. De to utredningene er ulike på disse punktene
| | `systemmodell.md` | `kobling.md` |
|---|---|---|
| SE4 | egen node med kabel SE4–DK1 | utelatt, fordi SE4 ikke har kabel til NO2 |
| Vannkraftkapasitet NO2 | 8 GW (plassholder) | 10 GW (antakelse) |
| Vann | magasin med sluttfylling | vannverdikurve med én parameter, uten magasin |
| Tid | sammenhengende horisont på uker | timer uten kobling mellom dem |

`kobling.md` har rett om SE4: Danmarks forbindelse til SE4 går fra DK2, mens DK1 er knyttet til SE3. En kabel SE4–DK1 finnes ikke. Avvikene gjelder førsteversjonens omfang og avgjøres av PI; `koblingsarkitekt` er derfor ikke kjørt på nytt.
