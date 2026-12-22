---
status: godkjent med endring   # August, 2026-12-21, se nederst
---
# PyPSA-utredning 2026-12-21: beslutning

## Anbefaling
Vi går for **variant 2, kalibrering**, i en liten NO2-modell med observerte nabopriser. Første versjon er en **intern test uten noe på nettsiden**. Prototypen viser at koblingen er teknisk mulig og rask, men ikke at den kan svare på et prisspørsmål. Før noe av dette måles, må koblingsmålet ta hensyn til kabeltap.

## 1. Første versjon
| Punkt | Valg | Grunn |
|---|---|---|
| Noder | NO2 modelleres. DE, NL og DK1 har observert pris. SE4 er ute, og GB er fast eksport på NSL. | SE4 har ingen kabel til NO2 eller DK1. |
| Vannkraft | 9,5–12 GW som spenn, ikke ett tall. Hent installert effekt fra NVE før kjøring. | 8 GW er mindre enn last + kabler (9,4 GW), så kablene kan aldri bli fulle. |
| Vann | Vannverdikurve med én parameter (s), uten magasin. Alltid to ytterpunkter: fast vannverdi, og samme vannbruk per uke. | Et magasin trenger tilsig, og det venter på ENTSO-E. |
| Tid | Markedets egen oppløsning, uten kobling mellom timene, aggregert til uke | Holder uten magasin. |
| v4 inn (θ) | **Ute.** Overslaget på 4 % i `kobling.md` strykes. | θ er en sammenheng og kan ikke brukes som årsak. |

v4 er altså sammenligning, ikke inndata. Det mest interessante er at NO2 følger naboprisene med 0,27–0,35 i prototypen (fast vannverdi), mot 0,89 i v4. Med én node og uten magasin gir en enkel beregning samme svar som PyPSA. PyPSA lønner seg først når magasin og naboland modelleres, men vi bruker det fra start så modellen kan bygges ut.

### Kriterier (bestemt nå, alle må holde)
Ukesprisen i NO2 stilles inn på observert pris og er derfor **ikke** en test i K1 og K2.
- **K1 Kabler:** ukefeilen i andelen timer innenfor kabeltapet er minst 20 % lavere enn den beste av tre enkle regler: snittet i kalibreringsperioden, snittet av de 13 siste ukene, og flat NO2-pris på observert ukesnitt. Det må holde for minst 2 av 3 naboer, og modellen skal ikke være dårligere for den tredje.
- **K2 Timeform:** etter at ukesnittet er trukket fra, er korrelasjonen med NO2-prisen minst 0,05 høyere enn for den beste naboprisen alene.
- **K3 Prisnivå, den eneste testen av pris:** bruk forrige ukes vannverdi og denne ukens nabopriser. Ukefeilen (asinh) er minst 10 % lavere enn for «samme pris som forrige uke».
- **K4 Stabilt svar:** for NSL −300 MW er største prisutslag høyst dobbelt så stort som minste, innenfor hver vannantakelse, over alle s som passer, 9,5–12 GW og last ±15 %. Kombinasjoner der kablene ikke kan fylles, utelates på forhånd. Fortegnet teller ikke, for det er gitt.

### Rene tester
- **T1, før flytbasert:** kalibrer på 2023, test på mars–desember 2022. Kapasiteten på NSL per uke mangler kilde, så kriteriene må holde med både 700 og 1 400 MW.
- **T2, dagens marked:** kalibrer på nov. 2024–sep. 2025, test på okt. 2025–des. 2026.
- Modellen er ikke kjørt på noen av testperiodene, men vi har sett de observerte årsandelene. Jan.–okt. 2024 er brukt opp.

Feiler K3 eller K4, lages ingen beregning av prisvirkning. Feiler T2, sier vi ingenting om dagens marked. Jeg venter at T2 er vanskeligst, siden prototypen bommet der (DK1 17 % mot observert 7 %).

## 2. Leser, kostnad og hva som venter
- **Leseren ser ingenting nå.** Holder både T1 og T2, foreslår jeg glidebryteren fra `kobling.md`: kabelkapasitet mot ukespris, med ett bånd per vannantakelse, stiplet og merket «Beregning».
- **Kostnad:** 0 kr. Målt er 1,7 s per PyPSA-kjøring på 7 055 timer og 9 s for hele prototypen, lokalt. Kjøretid i Actions er ikke målt og må måles før vi bygger rutenettet.
- **Venter på ENTSO-E:** last, produksjon, tilsig, flyt, kapasitet, magasin og modellerte naboland. Det er usikkert om GB-prisen finnes der etter brexit.
- **Venter på gasslisens og CO2-pris:** historisk test med modellerte naboland. Som valgte scenariotall trengs ingen av dem.

## 3. Kabeltap og koblingsmålet
**Foreslått regel:** en time teller når |prisforskjell| < 0,5 EUR/MWh + tap × den høyeste av de to prisene i absoluttverdi. Med tap = 0 er det dagens regel. Dette er bedre enn et vindu rundt 3 %: er forskjellen mindre enn tapet, lønner det seg ikke å handle, og kabelen er heller ikke full. Tapet gjelder den direkte kabelen, fra datoen i kilden. Navnet bør være «prisforskjell innenfor kabeltapet», ikke «samme pris».

| Kabel | Kilde vi har | Mangler |
|---|---|---|
| NorNed (NL) | 3,2 % fra 18.11.2015 (NVE-dokument) | om satsen fortsatt gjelder |
| Skagerrak (DK1) | 2,9 % fra februar 2021 (Energinet) | nøyaktig dato, og om satsen gjelder etter okt. 2024 |
| **NordLink (DE)** | **ingen** (3,1 % er lest av dataene) | sats og startdato |
| SE4 | ingen direkte kabel | beholder dagens regel, med forbehold |

Kildene er funnet av `koblingsarkitekt`. Jeg har ikke åpnet dem selv.

**Hva det betyr for v4:** fallet 2015–2020 og fallet høsten 2024 står seg. Det lave nivået mot DK1 i 2021–2023 er i hovedsak tapsregelen. Målet regnes ut i `analysis/coupling.py`. v4 trenger bare å lese en ny kolonne, uten endring i priorer eller struktur.

### Foreslått endring av E2026-12-21-1
1. **Del A, nivå NO2 (NordLink og Viking Link):** uendret, 29 tilpasninger, kan kjøres nå.
2. **Del B, kobling (sju trinn):** venter på kildene. Målet regnes i eksperimentmappa og sendes inn via `table` i `data.build`. For DE, NL og DK1 dømmer **bare tapsmålet**. Dagens regel kjøres én gang per mål, for å gjengi `events.csv` og vise hvor mye regelen betyr. SE4 dømmes på dagens regel.
3. **Kontroll før del B:** tap = 0 gir nøyaktig dagens tall, og toppen i prisforskjellene ligger innen 0,3 prosentpoeng fra kildens sats, både før og etter okt. 2024. Ellers stopp. Dataene kontrollerer satsen, men setter den ikke.
4. **Uten kilde for NordLink** dømmes ikke DE. Da må alle de tre andre holde for at flytbasert skal holde samlet, og Nord Stream omtales bare per par.
5. **Placebo for NL:** 2015-10-01, 2016-01-01 og 2016-04-01 utgår, fordi de ligger under et halvt år fra NorNed-tapet. Kravet blir høyst 2 av 17. De andre målene beholder 20 datoer, også 2020-01-01 og 2020-04-01, som ligger 10–13 måneder før Skagerrak-tapet.
6. **Ingen nye datoer i 2021–2026**, selv om reviewen ber om det. Bare 2026-04-02 til 2026-06-13 er gyldig, og 2026-04-15 er alt med. August har godtatt at den urolige perioden bare beskrives.

Del B blir ca. 114 tilpasninger, anslått til 19–34 min kjøretid. Kriterium (b)–(d) er uendret.

## 4. Rekkefølge
1. **Nå:** E1 del A, kilder for kabeltap, og forbehold på forsiden.
2. Godkjenn og kontroller koblingsmålet, og kjør E1 del B.
3. Rett `analysis/coupling.py`, v4-koblingen og forsidetallene.
4. PyPSA T1, så T2. Den trenger tapsregelen, men ikke E1 del B.
5. E2026-12-21-2 (temperatur) er uavhengig av kabeltapet og kan kjøres når som helst etter del A, **hvis August godkjenner den**.

## Forslag til docs/ og site/
- **Forsiden:** teksten bør si at markedet regner med kabeltap, og at timer med rundt 3 % forskjell derfor ikke teller som samme pris (Vest-Danmark fra februar 2021). Kortet sammenligner 2015–2019 med tiden etter okt. 2024 og overdriver fallet mot DK1: andelen nå er 2–3 % med dagens regel, og opptil 8–19 % med tapstimer.
- **Agenda A4:** «falt gradvis 2015–21» endres til 2015–2020, med merknad om tapsregelen. **M6:** «variant 2, intern test».

## Spørsmål til August
1. Godkjenner du første PyPSA-versjon som intern test, med K1–K4, T1 og T2?
2. Godkjenner du tapsregelen som nytt koblingsmål i `analysis/` og v4?
3. Godkjenner du endringene i E2026-12-21-1, og at del A kjøres først?
4. Skal forsiden få forbeholdet nå, før tallene er rettet?
5. Holder T1, men ikke T2: vil du vise en beregning for markedet slik det var før okt. 2024? Jeg fraråder det, for leseren vil tro at den gjelder i dag.
6. Skal E2026-12-21-2 kjøres?

## Svar fra August (2026-12-21), overstyrer teksten over
- **PyPSA er et scenarioverktøy for leseren, ikke en konkurrent til v4.** Den skal gi brukeren fleksibilitet til å se ulike scenarioer. Kravene om å slå enkle regler (K1–K3) utgår som portvakt. Modellen vurderes på om scenarioene er rimelige, tydelig forklart og nyttige.
- Koblingsmålet rettes for kabeltap i analysen med en gang; ikke noe eget forbehold på forsiden først.
- E2026-12-21-1 deles (del A nå), og E2026-12-21-2 kjøres.
- August vil snart ha noe matnyttig. Små kontroller skal ikke stå i veien for det.
