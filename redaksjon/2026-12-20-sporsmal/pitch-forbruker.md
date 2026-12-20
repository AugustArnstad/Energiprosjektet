# Spørsmål fra forbrukerperspektivet – redaksjonsmøte 2026-12-20 (spørsmål)

*Journalist: forbruker. Perspektiv: en husholdning med strømregning, varmepumpe og elbil.*

## Hva jeg har lest

- `redaksjon/2026-12-20-sporsmal/oppdrag.md` (hele)
- `docs/redaksjonelle-prinsipper.md` og `docs/bibliotekprinsipper.md` (hele)
- `data/events.yaml` (hele, 4 hendelser)
- `models/price_regimes/README.md` (hele)
- `library/summaries/`: NVE Q3 2026, NVE status 2025–2030, Statnett langsiktig markedsanalyse 2026–2060, Statnett om NSL-kapasitet (alle fire, hele)

**Ikke lest:** skjermbilder og sidetekster (oppdraget sier de bare er bakgrunn), selve dataene i `data/`, modellkoden og resultatfilene i `results/`. Jeg har derfor ikke sett faktiske tall fra våre egne serier. Der jeg skriver «X» under, er det et tall analysen skal finne, ikke noe jeg vet. Tall jeg siterer, kommer fra bibliotekets sammendrag og er merket med kilde.

## Hvordan jeg tenker som forbruker

Leseren ser at regningen er høyere enn «før», og lurer på hvorfor og om det blir sånn fremover. Tre ting gjør spørsmålene vanskeligere enn de ser ut:

1. **Nesten alle våre priser er spotpris i EUR og NO2.** NO1, NO3–NO5 kan ikke publiseres før ENTSO-E-nøkkelen kommer. Alle spørsmål om «Sør mot Nord» må derfor vente, eller bruke NVE-tall som tekst, ikke som serie.
2. **Det som treffer lommeboken, er spot pluss nettleie og avgifter, minus strømstøtte/Norgespris.** Vi har bare spot. Kroneregnestykkene under er «spotandelen», og det må stå på siden.
3. **Hendelsesloggen er tynn før 2020.** For en lang horisont mangler det markører vi kan sette i modellene (flytbasert kobling okt. 2024 og Aurland–Sogndal høsten 2025 står i NVE-sammendragene, men ikke i `events.yaml`).

Spørsmålene er delt i **kan besvares nå** (1–5) og **krever ny data** (6–7).

---

# A. Kan besvares nå

## 1. Når ble norsk strøm «tysk»?

- **Spørsmålet:** «Hvorfor følger strømprisen i Sør-Norge nesten Tyskland nå, når det ikke var slik før?»
- **Innsikten vi håper å finne:** Et utsagn om *når* og *hvor mye* koblingen mellom NO2 og Tyskland har endret seg, med usikkerhet. For eksempel: «Andelen dager der NO2 lå innenfor 20 % av tysk pris var X % i 2015–2019 og Y % i 2023–2026», og «et prisfall i Tyskland på 10 % henger i modellen sammen med Z % [Z–Z′] fall i NO2, mot W % før 2020». Ikke forhåndsbestemt.
- **Tidshorisont:** 2015-01 → i dag (alt vi har). Lenger tilbake er ikke mulig med åpne data nå, se «Data».
- **Data:**
  - Har: NO2 og DE dagspris (og time), NL, DK1, SE4, fylling NO2 (NVE), hendelsesloggen. Merk: DE før 30.09.2018 er DE-AT.
  - Mangler: nettoeksport og flyt (ENTSO-E, planlagt). Priser før 2015 mangler. Åpen kilde er ikke sjekket, antagelse: ENTSO-E har day-ahead fra ca. 2015 og ikke før, og Nord Pool-historikk er ikke åpen.
- **Analyse/modell:** Dette er i bunn og grunn det regimemodellen allerede antyder (regime 0 «kalm» dominerer 2015–2019, regime 1 «følger Tyskland» dominerer fra 2021, README). Jeg foreslår å løfte det ut til et enklere, lesbart format:
  - (a) Regresjon av NO2 på DE med **tidsvarierende koeffisient** (state-space, koeffisienten følger en random walk), kontrollert for fylling og ukedag. Gir en kurve for «hvor tett koblet» med bånd.
  - (b) **Strukturbrudd-test** (ukjent bruddpunkt) som sjekk på at bruddet er der modellen sier.
  - (c) **Placebo:** samme analyse for NL, DK1 og SE4 mot DE. Hvis alle skifter samtidig, er det et europeisk skifte. Hvis bare NO2 skifter, er det noe norsk.
  - **Kan skille:** *når* koblingen skjedde og om den er norsk eller felles.
  - **Kan ikke skille:** NordLink (des. 2020), NSL (okt. 2021) og gasskrisen (2021–2022) faller i samme to år. Modellen sier ikke *hvorfor*. README sier det samme. Siden må si det tydelig og bruke «kan sees i sammenheng med», ikke «skyldes».
- **Hvorfor viktig:** Det er kjernen i «hvorfor er strømmen dyrere enn før». Leseren som husker at strøm i Sør var billig, får et presist svar på *når* det snudde.
- **Gjennomførbarhet:** Kan besvares nå. Middels (en kveld til én økt), siden (a) og (c) er standard.

## 2. Hva ville strømregningen vært med 2015-priser? (spot, i kroner)

- **Spørsmålet:** «Hvor mye mer betaler jeg for strøm enn i 2015, og hvor mye av det er Europa, vannet, eller noe annet?»
- **Innsikten vi håper å finne:** En **dekomponering av endringen i årlig spotkostnad** for en referansehusholdning (NVE bruker 20 000 kWh, Q3-rapporten s. 29, så vi kan sitere samme husholdning) i tre biter: (i) endring i tysk prisnivå, (ii) endring i hvor tett NO2 følger Tyskland (spørsmål 1), (iii) fyllingsgrad ulik normalen. For eksempel: «Av økningen fra 2015–2019-snittet til 2025 på X kr/år henger omtrent A % sammen med tysk prisnivå, B % med at NO2 følger Tyskland tettere, og C % med magasinene [intervaller]».
- **Tidshorisont:** 2015 → i dag, år for år, realpriser.
- **Data:**
  - Har: NO2 time/dag, DE dag, fylling.
  - Mangler: KPI (SSB, åpen, antagelse om CC BY, ikke sjekket) og EUR/NOK (Norges Bank er åpen, men August sa Euro er greit inntil videre, så valutaen kan vente: vi kan vise øre/kWh med fast kurs som tydelig forutsetning). Forbruksprofil for timevekting: bruk NVE sin JIP, hvis den er publisert åpent (antagelse, ikke funnet i sammendragene), ellers en enkel flat profil og en timevektet profil som sensitivitet.
- **Analyse/modell:** Kontrafaktisk simulering fra regimemodellen: sett inn «2015–2019-koblingen» i stedet for dagens, behold dagens tyske pris, og se hva NO2 hadde vært. Så en **Shapley-lignende rekkefølge-uavhengig** fordeling på de tre bitene, siden de ikke er additive. Bånd fra posterioren.
  - **Kan:** si hvor mye av endringen modellen knytter til hver komponent.
  - **Kan ikke:** gi årsak. «Tysk pris» inneholder gass, CO2, vind og sol, og vi har ikke gass i åpne data (se 3). Fyllingsgrad er endogen: produsentene styrer magasinene etter pris.
- **Hvorfor viktig:** Leseren får **kroner**, ikke indekser. Det er også det som svarer best på «hva er det som har endret seg».
- **Gjennomførbarhet:** Kan besvares nå for NO2, uten kroneomregning og KPI på dagens data. Middels til stor. Må stå på siden: «Bare spotandelen, ikke nettleie, avgifter, strømstøtte eller Norgespris».
- **Risiko:** Kontrafaktum kan leses som «hva strømmen burde kostet». Må formuleres som «hva modellen gir hvis koblingen var som før».

## 3. Hvor mye har et tørt år å si for prisen, og er det mer eller mindre enn før?

- **Spørsmålet:** «Hvis magasinene er lave, blir det da dyrt? Og er det mer slik nå enn før kablene kom?»
- **Innsikten vi håper å finne:** «Ti prosentpoeng lavere fylling enn normalt henger sammen med X % [intervall] høyere NO2-pris i 2015–2019, og Y % [intervall] i 2022–2026.» Pluss en rangering av hvor uvanlig i dag er på lang sikt: «Fyllingen i uke N er lavere enn i X av 30 år», fra NVE-serien tilbake til 1995.
- **Tidshorisont:** Fylling 1995 → i dag (for «hvor uvanlig»). Pris 2015 → i dag (for effekten).
- **Data:** Har alt. Fylling NO2 uke fra 1995, pris NO2 fra 2015. Prisen før 2015 mangler, så effekt-delen kan ikke gå lenger tilbake. Bibliotek: NVE Q3 2026 s. 2 (lav fylling, lite tilsig) og NVE-rapporten s. 10 («Når fyllingsgraden er lav, vil produsentene verdsette vannet høyere») er bakgrunn med styrke B.
- **Analyse/modell:**
  - Regresjon av NO2 på fyllingsavvik der koeffisienten **får lov å skifte** mellom perioder (før/etter NordLink og NSL) eller følge en tidsvarierende sti.
  - Bruk **egen rullerende median fra bare tidligere år**, ikke NVEs 20-årsmedian. README (åpent punkt 1) påpeker at NVE-medianen «ser inn i fremtiden» for tidlige år, og det ville skjevt favorisert dagens år.
  - Kan: si om følsomheten for fylling har endret seg.
  - Kan ikke: skille «tørrår koster mer fordi vi eksporterer mer» fra «tørrår koster mer fordi gassen var dyr akkurat disse årene». Dårligere identifisert enn det ser ut. Siden må si det.
- **Hvorfor viktig:** «Blir det dyrt i vinter?» er det vanligste spørsmålet. Svaret «avhenger av vannet, og vannet teller mer/mindre enn før» er konkret og handlingsrelevant.
- **Gjennomførbarhet:** Kan besvares nå. Liten til middels. «Hvor uvanlig er fyllingen i dag» er en liten ting (en time) som kan lages først.

## 4. Når på døgnet er strømmen billig, og har det blitt viktigere å velge?

- **Spørsmålet:** «Hvor mye kan jeg spare på å lade bilen og kjøre vaskemaskinen når strømmen er billig, og er det mer å hente nå enn før?»
- **Innsikten vi håper å finne:** «Å legge fire timer av forbruket i døgnets billigste timer i stedet for gjennomsnittet sparte X øre/kWh i 2015 og Y øre/kWh i 2025 [intervall over dager], i NO2.» Og: «Av prisvariasjonen i NO2 er A % *mellom* dager og B % *innen* samme døgn.» Det andre sier om det lønner seg å planlegge dag for dag eller time for time.
- **Tidshorisont:** 2015 → i dag, per år og per sesong.
- **Data:** Har: NO2 og DE på timer (kvarter fra okt. 2025: aggreger til time, og dokumenter at serien blir kvartsoppløst). Intet nytt trengs.
- **Analyse/modell:** Dekomponering av varians (mellom/innen døgn), døgnprofil per år og sesong, og spredningen «gjennomsnitt minus de N billigste timene» med bootstrap over dager for usikkerhet. Ingen avansert modell nødvendig.
  - Kan: vise om døgnprofilen i NO2 har endret seg, og i så fall når.
  - Kan ikke: forklare *hvorfor*. NVE-sammendraget (s. 9) sier at økningen i lavpristimer *i Tyskland* i hovedsak var drevet av rekordhøy solkraft i 2. kvartal 2025 (styrke B for NO2 hvis profilen følger den). Vi har ikke sol i våre data, så vi kan bare si at mønsteret sammenfaller, ikke at sol er årsaken.
- **Hvorfor viktig:** Det er det mest handlingsrettede spørsmålet for en husholdning med elbil og varmepumpe, og det eneste i denne listen leseren kan gjøre noe med i morgen.
- **Gjennomførbarhet:** Kan besvares nå. **Liten** (under en time for første versjon: én tabell og én graf). Kroner per år for en elbil på 15 000 km er enkelt regnestykke som ekstra, men husk: nettleiens tidsdifferensiering og Norgespris-avtalen endrer gevinsten. Norgespris er satt på vent, så jeg nevner det kun som forbehold.

## 5. Hvordan har det gått i tidligere år med fylling som i år? (vinter-spørsmålet)

- **Spørsmålet:** «Blir det dyrt i vinter?»
- **Innsikten vi håper å finne:** Et **betinget prisspenn**: «I tidligere år der fyllingen i uke N lå på nivå med i år (±5 poeng), lå NO2-prisen i januar–mars mellom X og Y (90 %-intervall), og tysk pris i snitt Z.» Dette er historiske analogier, ikke en prognose, og skal hete det.
- **Tidshorisont:** Fylling 1995 → (for å finne analoger), pris 2015 → (for å si noe om prisen). Det gir bare ca. 11 vintre med pris. Det er få, og siden må si det.
- **Data:** Har. Mangler terminpriser for strøm og gass (ikke åpne, jf. oppdraget), som er det som faktisk ville gitt en prognose. NVE Q3 s. 3 siterer terminpriser og sier «stor usikkerhet»: det kan vises som tekst, ikke som serie.
- **Analyse/modell:** Nærmeste-nabo-analoger på fylling + prediksjonsintervall fra regimemodellen (v2, K = 3) med fremtidige tyske priser som scenario (lav/middels/høy fra tidligere år). Modellen er evaluert ett-dagsfrem, ikke 90 dager frem (README), så langtidsintervallene er ikke validert. Det må stå. Ikke bruk modellen som prognose før den er testet for den horisonten.
- **Hvorfor viktig:** Svarer direkte på det folk spør om.
- **Gjennomførbarhet:** Analogidelen kan gjøres nå (liten til middels). Den modellbaserte prognosen krever at horisont-evaluering lages først (stor). Jeg foreslår bare analogidelen først.
- **Risiko:** Folk leser et intervall som et løfte. Presenter som «slik gikk det i år som lignet», med antall år synlig.

---

# B. Krever ny data

## 6. Hvorfor er strømmen så mye dyrere i sør enn i nord?

- **Spørsmålet:** «Hvorfor betaler jeg dobbelt så mye som folk i Nord-Norge, og har det alltid vært slik?»
- **Innsikten vi håper å finne:** «Prisforskjellen mellom NO2 og NO4 var X øre i 2015–2019 og Y i 2025. Av endringen henger A % sammen med at nord hadde mer overskudd, B % med flaskehalser, C % med at sør ble tettere koblet til Europa.» NVE gir allerede et start-anslag for 2025 (NVE-rapporten s. 40: bidrag fra flaskehalser i svensk nett ut av NO4 «rundt 50 øre»), så vi kan sammenligne vår modell med deres.
- **Tidshorisont:** 2015 → i dag.
- **Data:**
  - Mangler: **NO1, NO3, NO4, NO5 day-ahead fra ENTSO-E** (nøkkel søkt, ikke mottatt). Energy-Charts-prisene for disse er bare til privat bruk, så de kan brukes til å *teste* analysen lokalt, men ikke vises.
  - Bonus: flyt NO4→SE, NO4→NO3 og kapasiteter (ENTSO-E).
  - Nå mulig på tekstnivå: NVE-tallene 2025 (NO3 25, NO4 10, sør 55–77 øre) og Q3 2026 (NO4 23, sør 123–133), som sitat, ikke serie.
- **Analyse/modell:** Panel av prisområder med et felles «europeisk nivå» og områdespesifikke avvik. State-space med tidsvarierende koeffisient mot Tyskland per område. Dekomponering av avstand mellom to områder til: fyllingsforskjell, kapasitet mellom dem og felles europeisk komponent. Kan skille «samme europeiske nivå, ulik lokal situasjon». Kan ikke skille flaskehals fra overskudd uten flyt.
- **Hvorfor viktig:** Det er sannsynligvis det spørsmålet som skaper mest politisk irritasjon og mest forvirring. Leseren i Sør vil vite om nord faktisk er «snyltet på».
- **Gjennomførbarhet:** Etter ny data. Middels til stor. Politisk ladet: bruk NVE/Statnett sine egne tall for hver side, jf. prinsippet om å vise partene likt.

## 7. Har kablene gjort strømmen dyrere for meg?

- **Spørsmålet:** «Har utenlandskablene gjort strømmen dyrere, eller hadde det vært like dyrt uten dem?»
- **Innsikten vi håper å finne:** Ikke et ja/nei, men et utsagn av typen: «NO2s kobling til Tyskland endret seg i [periode]. Det er [ikke] mulig å skille kabeleffekten fra gasskrisen i våre data, fordi …». Det ærligste utfallet kan være å vise *hvor lite* data kan si. Og, med flyt: «I år med høy nettoeksport fra NO2 var prisene i snitt X høyere enn i år med lav, gitt fylling.»
- **Tidshorisont:** 2015 → i dag.
- **Data:** Har priser. Mangler **nettoeksport og flyt per kabel** (ENTSO-E). Mangler gass og CO2 fra åpen kilde (det som skiller kabler fra gasskrisen). Forslag til åpne kilder, **ikke sjekket lisens**: Verdensbankens månedlige råvaredata for europeisk gass (antagelse: CC BY 4.0), Ember for CO2-pris (antagelse: CC BY 4.0). Begge månedlige, så de gir bare grov kontroll.
- **Analyse/modell:** Samme som spørsmål 1, utvidet med nettoeksport og gass som forklaringsvariabler, og placebo mot NL, DK1 og SE4. En enkel **hendelsesstudie** rundt 2020-12-09 og 2021-10-01 (events.yaml). Statnett sin egen modell (s. 86) sier norske snittpriser i simuleringen *øker* med lavere kapasitet, bortsett fra i våtår, der virkningen er motsatt. Statnett sier selv at modellen overdriver prisforskjeller. Det er en kilde å stille opp mot vår egen analyse, ikke en fasit.
  - **Kan ikke:** gi kontrafaktisk «uten kabler». Det trengs en markedsmodell, ikke regresjon.
- **Hvorfor viktig:** Det er spørsmålet mange faktisk stiller, og det er derfor siden risikerer å bli brukt i debatten.
- **Gjennomførbarhet:** Etter ny data. Stor. **Høyest risiko** i listen for å si mer enn data tåler. Jeg anbefaler å ta det sist og kreve at redaktøren ser formuleringene før publisering.

---

## Små forslag som ikke er egne spørsmål

- Legg «flytbasert kobling (okt. 2024)» og «Aurland–Sogndal i drift (høsten 2025)» i `data/events.yaml`. De står i NVE-sammendragene og er relevante markører for spørsmål 1, 3 og 6. (Kilde for datoer må hentes fra originaldokumentene. Sammendragene oppgir bare «oktober 2024» og «høsten 2025».)
- Noter at NVE-sammendraget for Q3 oppgir at NO2 Q3 var 132,5 øre mot 79,1 øre i Q3 2025 (s. 22). Dette er et godt eksempel på at «strømmen har blitt dyrere» *også* året før, og kan brukes til å teste om modellen fanger bevegelsen.

## Mine prioriteringer

1. **Spørsmål 2 (regningen i kroner, dekomponert).** Det eneste som svarer på «hva har endret seg og hvor mye betyr det for meg». Har bare svar i kroner, ikke i indekser. Kan gjøres nå for NO2, og spørsmål 1 er en del av det.
2. **Spørsmål 1 (når ble norsk strøm «tysk»).** Det er grunnlaget for 2, og det som regimemodellen allerede peker mot. Lang horisont gir det August ber om. Ærlig begrensning (kan ikke skille kabler fra gasskrisen) kan sies høyt.
3. **Spørsmål 4 (billigste timer).** Liten, kan bygges raskt, og er det eneste leseren kan *bruke*. Bra som første synlige innsikt mens de store analysene bygges.

(Spørsmål 3 og 5 er sterke «blir det dyrt i vinter»-spørsmål, men er avhengige av at fyllingsmedianen rettes først. Spørsmål 6 er det leserne vil ha mest, men venter på ENTSO-E.)
