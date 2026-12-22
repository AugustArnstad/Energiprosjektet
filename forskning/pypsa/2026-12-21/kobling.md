# Kobling mellom v4 og PyPSA (utredning 2026-12-21)

*Utkast. Ingenting er bestemt. Tall merket (P) kommer fra prototypen i `prototype-kobling/`, som bruker antatt vannkraftkapasitet og last. De viser hvordan koblingen oppfører seg, og er ikke funn.*

## Anbefaling
**Kalibrering (variant 2) av en liten NO2-modell, der nabolandenes observerte priser er inndata.** Da trengs verken ENTSO-E, gass- eller CO2-pris. Usikkerheten fra v4 følger med som et bånd (variant 1). Leseren får et forhåndsberegnet rutenett, ingen emulator. Dette er trinn A i `systemmodell.md`, men uten eget magasin i første omgang.

Det viktigste prototypen viste: **svaret på et kabelspørsmål avhenger mest av hva vi antar om vannet.** Med 300 MW mindre eksport på NSL faller NO2-prisen 2 % hvis vannverdien holdes fast, og 16 % hvis det sparte vannet må brukes samme uke (P). En figur med bare ett av tallene ville vært misvisende.

## Hva går hvor
| | Størrelse | Skala | Usikkerhet |
|---|---|---|---|
| Data → PyPSA | Timepriser i DE, NL og DK1, og kabelkapasitet | EUR/MWh, time | Ingen (observert) |
| Data → PyPSA | Vannverdinivå per uke, valgt slik at ukesprisen i NO2 treffer | EUR/MWh, uke | Prisnivået er dermed **ikke** en test |
| v4 → PyPSA | θ = −0,20 ± 0,02: hvor mye vannverdien må flyttes når fyllingen endres | asinh, uke | Trekk fra posterioren |
| PyPSA → v4 | Prisendring og andel timer uten full kabel | Timer → ukesnitt → asinh | Bånd over trekk og parametre som passer |

- **Skala:** ta ukesnittet i EUR/MWh først, og asinh etterpå. Motsatt rekkefølge gir et annet tall. En endring d på asinh-skalaen er omtrent exp(d) − 1 i prosent når prisen er over 10 EUR/MWh.
- **v4 lagrer bare kvantiler.** Prototypen trekker θ fra en normalfordeling med snittet og standardavviket i `summary.csv`. Trekk som også bevarer samvariasjonen med β_t, krever ny tilpasning (ca. 14 s) eller at `fit.py` lagrer dem. Det siste må August godkjenne.
- **v4 gir ingen fordeling for fylling eller tysk pris**, for de er inndata i v4. Scenarioer for dem må komme fra historikken.

## Variantene
| Variant | Vurdering | Når |
|---|---|---|
| 1. Usikkerhet inn | Med som bånd rundt variant 2. Alene arver den feilene i en ukalibrert modell. | Nå |
| **2. Kalibrering** | **Anbefalt.** Én parameter, spredningen s i vannverdikurven, tilpasses andelen timer uten full kabel. | Nå |
| 3. Emulator | Unødvendig. En kjøring på 7 055 timer tar 1,7 s lokalt (P), så alle kombinasjoner kan regnes ut på forhånd. Vurder på nytt når nabolandene modelleres. | Senere |
| 4. Struktur ut | «Kabelen er full» kan bli kovariat i v4, men den er regnet ut fra prisen v4 skal forklare. Krever eget modellforslag. | Venter på flytdata (ENTSO-E) |

## Fallgruver
1. **θ er en sammenheng, ikke en vannverdi.** I prototypen må vannverdien ned 19–28 % for å gi v4s prisfall på 18 %, fordi naboprisene demper utslaget. θ brukes til å stille inn modellen og kan derfor ikke også bekrefte den.
2. **β er ikke det samme i de to modellene.** Naboprisene opp 10 % gir en elastisitet på 0,27–0,35 med fast vannverdi (P), mot 0,89 [0,69, 1,09] i v4 for 2024. En rimelig tolkning er at vannverdien selv følger kontinentet. Førsteversjonen skal derfor ikke svare på «hva om tysk pris stiger».
3. **«Samme pris» i v4 overser kabeltap.** Se eget avsnitt.
4. **Flytbasert kobling:** etter oktober 2024 treffer ikke modellen (under). Et scenario for dagens marked, som NSL på 1 100 MW, kan derfor ikke publiseres ennå.
5. **Kapasiteten avgjør.** Last, NSL og kablene krever til sammen 9 400 MW. Med mindre vannkraft kan kablene aldri fylles samtidig, og modellen bryter sammen. `systemmodell.md` antar 8 GW, som er for lite her. Fra 9,5 til 12 GW endrer resultatene seg lite (P).
6. **Utelatt:** NO1 og NO5, vind, og at norsk eksport påvirker naboprisene. SE4 har ingen kabel til NO2 og er utelatt.

## Funn som gjelder v4 uansett: kabeltap
Når markedskoblingen regner med tap, skiller prisene seg med ca. 3 % selv om kabelen ikke er full. v4 krever under 0,5 EUR/MWh forskjell og teller slike timer som «ulik pris». Tap ble innført på NorNed [18. november 2015 (3,2 %)](https://www.nve.no/media/8684/søknad-om-innføring-av-implistt-tapshåndtering-skagerak.pdf) og på Skagerrak i [februar 2021 (2,9 %)](https://energinet.dk/media/4h4bwnhb/ex-post-evaluation-of-implicit-grid-loss-at-skagerrak-interconnector-final-report-march-2024.pdf). Andel timer mot DK1, der NO2-prisen er over 10 EUR/MWh (`loss_check.py`):

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| Samme pris (som v4) | 34 % | 37 % | 13 % | 10 % | 11 % | 10 % | 2 % |
| Pluss timer med bare tapsforskjell | 37 % | 37 % | 34 % | 39 % | 38 % | 26 % | 5 % |

Fallet mot DK1 i 2021 ser altså i hovedsak ut til å være en regelendring. Nedgangen fra 65 % i 2015 til 2019 og fallet etter flytbasert kobling står seg. I 2020 er bare 3 233 timer med, fordi NO2-prisen ofte var under 10 EUR/MWh. Tapsvinduet (2,8–3,4 %) er lest av prisdataene og trukket fra tilfeldige treff. **Forslag:** PI vurderer tapet i v4s koblingsmål, og forsideteksten om «samme pris» sjekkes.

## Første versjon
1. **Kan gjøres nå:** kalibrer s på 2023, test på perioder som ikke er brukt, og behold alle s som passer.
2. **Kan gjøres nå:** la spart vann øke fyllingen, og la θ senke vannverdien. 300 MW i 13 uker er høyst 0,66 TWh, eller 1,9 prosentpoeng av magasinet på 34 TWh. Med θ tilsvarer det ca. 4 % lavere pris, i tillegg til de 2 % med fast vannverdi. Dette er et overslag og ikke kjørt.
3. **Kan gjøres nå, etter kriteriet:** rutenett med 5 kabelnivåer × 3 fyllinger × 2 vannantakelser × 20 trekk = 600 kjøringer. Med 2 s hver blir det ca. 20 min lokalt. Jobben kjøres manuelt i GitHub Actions, lagrer kvantiler i `results/scenarioer/` (anslått under 100 kB) og leses som JSON. JavaScript-emulator og Pyodide trengs ikke.

**Må vente på ENTSO-E:** last, produksjon, tilsig, flyt, GB-pris og flytbasert kapasitet. **Må vente på gasslisens og CO2-pris:** historisk test med modellerte naboland. (I scenarioer kan vi velge gass- og CO2-pris selv.)

**Leseren ser** ett spørsmål: «Hva betyr kablene, og hva skjer når kapasiteten endres?» (spørsmål 4). En glidebryter for kabelkapasitet flytter ukesprisen i NO2, med ett bånd for «vannet spares» og ett for «vannet brukes med en gang». Ved siden av står andelen timer uten full kabel.
Grafen får egen bakgrunnsfarge, stiplede linjer og merket «Beregning: hvis dette endres». Historiske grafer beholder hel linje og «Dette har skjedd». De to deler aldri akse.

*Forklart i tre setninger:* Vi lar en enkel modell av Sørvest-Norge handle med nabolandene til prisene de faktisk hadde. Modellen er stilt inn slik at kablene er fulle omtrent like ofte som i virkeligheten. Så endrer vi én kabel og ser hva prisen blir i modellen.

## Kriterium: er koblingen god nok?
Alle tre må holde:
1. **Treffer kablene:** andelen timer uten full kabel er innen 5 prosentpoeng for hver av DE, NL og DK1.
2. **Slår det enkle:** ukentlig gjennomsnittsfeil er minst 30 % lavere enn «samme andel som i kalibreringsåret».
3. **Entydig svar:** 90 %-båndet for prisendringen utelukker null under begge vannantakelsene.

| Test (P, kalibrert på 2023) | DE | NL | DK1 | Krav 1 | Krav 2 |
|---|---|---|---|---|---|
| Jan.–okt. 2024, observert / modell | 19 / 19 % | 16 / 15 % | 33 / 30 % | holdt | holdt (44–53 % lavere) |
| Nov. 2024–sep. 2025, observert / modell | 5 / 11 % | 5 / 8 % | 7 / 17 % | **ikke holdt** | holdt |

2024 er allerede sett og teller ikke som ren test. Bruk mars–desember 2022, der modellen ikke er prøvd. NSL var under opptrapping da, så kapasiteten må settes per uke. **For scenarioer om dagens marked må kravene også holde etter oktober 2024.** Gjør de ikke det, kan siden bare vise beregningen for markedet slik det var før.

## Antakelser
- **Noder:** NO2 modelleres. DE, NL og DK1 er faste timepriser. GB er 1 400 MW eksport hver time.
- **Tid:** timer uten kobling mellom dem, aggregert til uke. Magasinet er ikke med i prototypen.
- **Kabler:** NordLink 1 400 MW, NSL 1 400 MW og NorNed 700 MW ([Stortinget](https://www.stortinget.no/globalassets/pdf/utredningsseksjonen/utredningsnotater/2022/norges-behov-for-utenlandskabler-og-utbygging-av-kraftnettet-2021251.pdf)). Skagerrak 1 700 MW er bare funnet i søketreff, ikke kontrollert i kilden.
- **Last 4 200 MW, flat:** 703 GWh i uke 44 2024 ([NVE](https://nve.no/media/17714/2024_44_kraftsituasjonen.pdf), som oppgir ENTSO-E som kilde; gjenbruksvilkår ikke sjekket). Én høstuke er brukt for hele året.
- **Vannkraft 10 000 MW:** ren antakelse. Tap på NordLink (3,1 %) er lest av prisdataene.
- **Lisens:** bare åpne priser (CC BY 4.0) er brukt.

## Spørsmål til August
1. Er kabelspørsmålet riktig første scenario?
2. Skal kabeltapet inn i v4s koblingsmål før flere koblingstall publiseres?
3. Kan `fit.py` lagre et utvalg av posteriortrekkene?
