# Pitch fra økonomi- og markedsjournalisten: spørsmål over lang tid

Perspektiv: økonomi/marked (kabler, priskobling, vannverdi, gass, CO2, strukturbrudd).
Datoer jeg bruker som mulige brudd: NordLink 2020-12-09, NSL 2021-10-01 (begge i `data/events.yaml`),
energikrisen 2021–22 (Statnett s. 19, NVE), flytbasert kobling okt. 2024 (NVE 2025–2030, s. 2, 11, 37),
15-minuttspriser okt. 2025 (CLAUDE.md), samt Aurland–Sogndal høsten 2025 (NVE Q3 2026, s. 4).

## Hva som er sentralt for alle spørsmålene (ærlig forbehold først)

Alle kabelhendelsene og energikrisen ligger tett i tid: NordLink des. 2020, NSL okt. 2021, gassprisen
som tar av høsten 2021. I de ti månedene mellom NordLink og NSL er det praktisk talt ikke noe rent
«bare NordLink»-vindu, og NordLink var dessuten ikke fullt utnyttbart de første driftsårene
(`nordlink-provedrift`). Ingen statistisk metode på daglige priser fra ett prisområde kan derfor
skille «kablene», «gassprisen» og «Tyskland ble dyrere» fullt fra hverandre. Det vi kan gjøre er:

1. **Datere** når koblingen endret seg (strukturbruddsmetoder, tidsvarierende koeffisienter).
2. **Beskrive** hvordan sammenhengen ser ut under ulike forhold (fylling, tysk prisnivå).
3. **Regne hva-om** med modellen: «hvis koblingen hadde vært som før, men Tyskland som i dag».
   Det er et modellutsagn, ikke et årsaksbevis.
4. Bruke **kontrollsoner** (DK1, NL, SE4 hadde kabel til Tyskland/kontinentet lenge før) som
   sammenligning, og være tydelig på at de ikke er perfekte kontroller.

Alt over er målt i EUR/MWh i dataene. Valutakurs og inflasjon er ikke noe hovedpoeng, men for
spørsmål som går før 2015 må priser deflateres (KPI fra SSB, åpen, antakelse om lisens: NLOD, ikke sjekket).

---

## A. Spørsmål vi kan svare på NÅ (data finnes)

### A1. Hvordan følger NO2 egentlig Tyskland, og har formen på sammenhengen endret seg?

- **Spørsmålet:** «Når Tyskland blir dyrere eller billigere, hva skjer da med prisen hos oss, og er det likt i dag som i 2016?»
- **Innsikt vi håper å finne:** En «smittekurve»: forventet og typisk (kvantiler) NO2-pris gitt tysk dagspris, tegnet for fire perioder (2015–19, 2020–21, 2022–23, 2024–26). Utsagn av typen: «Før 2020 lå NO2 flatt uansett tysk pris; i dag følger NO2 Tyskland opp til omtrent X EUR/MWh, men flater ut under/over». Og: «Andelen timer der NO2 og DE har lik pris gikk fra X % til Y %.» Vi vil ikke forhåndsbestemme om kurven har knekk.
- **Tidshorisont:** 2015-01 → i dag (hele det vi har). Kontrollpar: NO2–NL og NO2–DK1, som hadde kabel (NorNed, Skagerrak) før 2015. Det er viktig: om NO2 allerede var koblet til NL/DK1 i 2016, men ikke til DE, sier det noe om hva som er nytt.
- **Data:** Finnes: time- og dagspriser NO2, DE, NL, DK1, SE4 (CC BY 4.0). Merk at DE før 30.09.2018 er DE-AT, som er et brudd i seg selv (andre soner, ingen flaskehals Tyskland–Østerrike), og må merkes i grafen.
- **Analyse/modell:**
  - Binning/GAM eller kvantilregresjon (q10, q50, q90) av NO2 på tysk pris, separat per periode. Viser hvor kurven flater ut.
  - Andel timer med |NO2 − X| < 0,01 per år og per partner («priskobling»). Dette er et direkte mål på at kablene ikke er fulle, uten at vi har flytdata.
  - Hvem er over/under: andel timer NO2 < DE versus NO2 > DE (kabel full i eksportretning vs. importretning, med forbehold).
  - **Kan skille:** form og endring i sammenhengen, og om endringen kom brått eller gradvis (se A2).
  - **Kan ikke skille:** *hvorfor* kurven flater ut. Samme form kan komme fra full kabel, fra vannverdi (produsentene holder igjen vann), eller fra begge. Uten flyt (ENTSO-E) og vannverdi kan vi bare si «samsvarer med».
- **Hvorfor viktig:** Det er mekanismen leseren spør om («hvorfor følger NO2 Tyskland noen ganger og ikke andre?») som en enkel figur, med tall som kan sjekkes. Det er også grunnlaget for alle de andre spørsmålene.
- **Gjennomførbarhet:** Nå. **Liten** (kveld; en liten del, andel lik pris per år, under en time).

### A2. Når skjedde skiftet fra «NO2 for seg selv» til «NO2 følger Tyskland», og var det ett brudd eller flere?

- **Spørsmålet:** «Hvorfor er strømmen i Sør-Norge så mye dyrere enn før 2020, og når begynte det?»
- **Innsikt vi håper å finne:** En dato (med usikkerhetsintervall) for når koblingen NO2–DE endret seg, og om det er ett brudd eller trappetrinn (f.eks. des. 2020, okt. 2021, 2022, 2024). Utsagn: «Koblingskoeffisienten steg fra ca. X til ca. Y mellom [dato] og [dato] (90 % intervall), og endret seg lite etter.»
- **Tidshorisont:** 2015 → i dag. Jo lenger før 2020, jo bedre «før»-baseline, så all tilgjengelig historikk.
- **Data:** Finnes (som A1) pluss fyllingsgrad (NVE, 1995 →). Regimemodellen i `models/price_regimes/` er allerede et utgangspunkt: README sier at skiftet fra regime 0 til 1 faller i 2020–21, men at modellen ikke sier hva som forklarer det.
- **Analyse/modell:**
  - State-space/Kalman med **tidsvarierende koeffisient** på tysk pris (random walk i β_t) i en modell av dagsendring i asinh(pris), med fyllingsavvik og kalender som kontroller. Gir en kurve β_t med bånd, som er lett å lese og kan merkes med hendelser.
  - Alternativt/supplerende: bruddtester (Bai–Perron, flere ukjente brudd; CUSUM på residual) og sammenligning mot Markov-switching-modellen (kryssjekk at to metoder gir samme datoer).
  - Placebo: kjør det samme på NL–DE og DK1–DE. Brudd i NO2–DE som *ikke* finnes i placebo-parene er mer spesifikt for Norge.
  - **Kan skille:** tidspunkt og form (gradvis/brått). Kan også vise at brudd *ikke* faller på en gitt dato (f.eks. at NSL-dagen ikke er synlig).
  - **Kan ikke skille:** NordLink vs. NSL vs. energikrisen, siden de ligger innenfor ~12 måneder. Vi kan si «bruddet ligger nærmest X», aldri «X forårsaket det». Konfidensintervallet på bruddatoen vil trolig dekke flere av hendelsene.
- **Hvorfor viktig:** Det er hovedspørsmålet i oppdraget (hva har endret seg). Selv et «vi kan ikke datere det nærmere enn til høsten 2020–våren 2022» er et ærlig og nyttig funn.
- **Gjennomførbarhet:** Nå. **Middels** (en kveld for TVP-modell, flere økter om vi vil kryssjekke mot regimemodellen). **Krever Augusts godkjenning** siden det er en modellspesifikasjon; jeg foreslår bare, jeg har ikke endret noe i `models/`.

### A3. Hvor mye av prisøkningen i NO2 «henger sammen med» Tyskland, vannet og endret kobling? (hva-om-regnestykket)

- **Spørsmålet:** «Av prisøkningen i sør siden 2015–19: hvor mye skyldes at Tyskland ble dyrere, hvor mye at magasinene var lave, og hvor mye at vi ble tettere koblet?» (Merk: «skyldes» er leserens ord; vi formulerer svaret som «henger sammen med i modellen».)
- **Innsikt vi håper å finne:** En 2×2- eller tre-leddsdekomponering av endringen i gjennomsnittlig NO2-pris mellom 2015–19 og 2022–26:
  1. endring i tysk pris (med gammel kobling),
  2. endring i fyllingsavvik (med gammel kobling),
  3. endring i koblingen selv (nye koeffisienter, gammel input).
  Utsagn: «I modellen henger X % av økningen sammen med at Tyskland ble dyrere, Y % med koblingen, Z % med fyllingen; usikkerhetsbåndet er [a, b]».
- **Tidshorisont:** 2015–2026, to-tre perioder definert ut fra A2.
- **Data:** Finnes (pris NO2 og DE, fyllingsgrad). Bedre med nettoeksport og gasspris (se B1, B2), men ikke nødvendig for første versjon.
- **Analyse/modell:** Oaxaca–Blinder-lignende dekomponering på posterior fra regimemodellen (eller TVP-modellen fra A2): regn prisbanen om med koeffisienter fra periode 1 og input fra periode 2, og omvendt. Bruk posterior-trekk slik at hvert ledd får et bånd. Rekkefølgen på leddene påvirker fordelingen (Shapley-lignende gjennomsnitt over rekkefølger løser det).
  - **Kan skille:** hvor mye av endringen som er «samme sammenheng, andre input» og hvor mye som er «annen sammenheng».
  - **Kan ikke skille:** at «annen sammenheng» kan være kabler, vannverdi-oppførsel, gassregime eller flytbasert uten flere data. Tysk pris er heller ikke uavhengig av norsk eksport (liten effekt, men ikke null). Tysk pris er en blackbox uten gass (B1): «Tyskland ble dyrere» er ikke en forklaring, bare et skritt tilbake.
  - Modellen er ikke et naturlig eksperiment. Resultatet er et *regnestykke*, ikke en kausal effekt. Det må stå.
- **Hvorfor viktig:** Det er det nærmeste vi kommer et tall på «hvorfor har prisene endret seg så mye», og det er et tall leseren kan huske. Det er også en direkte bruk av det August allerede har bygget.
- **Gjennomførbarhet:** Nå, men avhenger av A2 og av at modellen er modent nok (README: åpne beslutninger om «normal» fylling, priser, stuck chains). **Middels–stor.**

### A4. Har kablene gjort Sør-Norge dyrere i tørre år og billigere i våte, og har det endret seg?

- **Spørsmålet:** «Er det dyrt fordi vi har kabler? Hjelper kablene oss når det er lite vann, eller gjør de det verre?»
- **Innsikt vi håper å finne:** Spreaden NO2 − DE som funksjon av fyllingsavvik, per periode. Hypotese å teste, ikke anta: *før* kablene var NO2 lite følsom for Tyskland og spreaden mest et spørsmål om norsk vann; *etter* er NO2 nær DE når magasinene er lave, men holdes under Tyskland (av kabelkapasitet og vannverdi) når de er høye. Utsagn: «Når magasinene er under normalen, er NO2 i gjennomsnitt X EUR/MWh under Tyskland, i dag mot Y før 2020; når de er over, er spreaden Z.» Statnetts egne simuleringer sier at lavere kabelkapasitet gir høyere norske snittpriser, men motsatt i våtår (s. 86), og Statnett skriver selv at modellene overdriver prisforskjeller (s. 90). Vi kan sjekke om *historiske data* viser samme asymmetri. Det er en uavhengig kontroll, og kilden må vises likt med oss (styrke B: «kan sees i sammenheng med»).
- **Tidshorisont:** 2015 → i dag; delt i perioder.
- **Data:** Finnes: priser, NVE fyllingsgrad (uke; interpoleres, README). Kontroll: temperatur (Open-Meteo, 1991 →).
- **Analyse/modell:** Interaksjonsmodell/GAM `spread ~ s(fyllingsavvik) × periode`, kvantilregresjon for halene (høye prisspiss-dager). Alternativt: en terskelmodell (TAR) med fylling som terskelvariabel.
  - **Kan skille:** at forholdet mellom fylling og spread har endret form, i hvilken retning, og for hvilke deler av fordelingen.
  - **Kan ikke skille:** fylling er ikke tilfeldig: lav fylling kommer av lite tilsig, men også av at produsentene *valgte* å eksportere mye tidligere (NVE s. 26: «økt utvekslingskapasitet gjør også at produsentene kan øke verdien av vannet ved å produsere mer andre tider av året»). Samme observasjon kan derfor være årsak og virkning. Uten nettoeksport og tilsigsdata kan vi ikke skille ut hva som er «vær» og hva som er «valg». Også «normal»-fylling er NVEs 20-årsmedian som ser inn i fremtiden for tidlige år (README, åpen beslutning 1).
- **Hvorfor viktig:** Det er kjernen i kabeldebatten, og en journalistisk historie hvis mønsteret er klart: «kablene betyr ulikt i tørre og våte år». Det er også en gyldig bruk av vannverdi-ideen uten at vi har vannverdi som data.
- **Gjennomførbarhet:** Nå, **liten–middels**.

### A5. Hvorfor er prisene i Sør-Norge mer ustabile i løpet av døgnet enn før?

- **Spørsmålet:** «Hvorfor svinger strømprisen så mye gjennom dagen nå?»
- **Innsikt vi håper å finne:** Døgnvariasjon (maks − min per dag, eller standardavvik av timepris) i NO2 og DE per år, og om NO2 sin variasjon har *nærmet seg* Tysklands. NVE sier at økt variasjon i Europa påvirker Norge (s. 5), og at høy andel regulerbar vannkraft gjør at norske priser sjeldnere når ytterpunktene (s. 10); dette er påstander vi kan sjekke mot 10 år med data. Utsagn: «Døgnvariasjonen i NO2 har økt fra X til Y; forholdet til Tysklands er gått fra A til B.»
- **Tidshorisont:** 2015 →; 15-minuttspriser fra okt. 2025 gir en ekstra mulighet (men må aggregeres til timer for sammenligning).
- **Data:** Finnes (timespriser). Mangler: solproduksjon i Tyskland og NO2 for å knytte variasjonen til sol (Open-Meteo har stråling; kan brukes som proxy, antakelse). Bedre med ENTSO-E produksjon per type.
- **Analyse/modell:** Regresjon av NO2-døgnspredning på DE-døgnspredning med strukturbrudd; telling av timer med negativ/lav pris i DE per år.
  - **Kan skille:** at NO2 følger Tysklands døgnmønster mer enn før, og når.
  - **Kan ikke skille:** om det skyldes sol, batterier, flytbasert kobling eller kabler. Det er et beskrivende, ikke forklarende, funn.
- **Hvorfor viktig:** Døgnprofilen er det forbrukere med timepris faktisk kjenner, og den passer med flytbasert/15-minutters-historien uten å love mer enn data tåler.
- **Gjennomførbarhet:** Nå. **Liten–middels.**

---

## B. Spørsmål som krever NYE DATA

### B1. Hvor mye av tysk (og dermed norsk) pris er gass og CO2, og har smitten fra gass til NO2 endret seg?

- **Spørsmålet:** «Hvor mye av strømprisen er egentlig gass? Hvorfor ble strømmen så dyr i 2022, og hvorfor ble den ikke like dyr hos oss som i Tyskland?»
- **Innsikt vi håper å finne:** (1) Hvor stor del av variasjonen i tysk pris som henger sammen med en «gassdrevet pris» (gasspris/virkningsgrad + CO2 × utslippsfaktor) over tid. Statnett sier gasskraft prissetter i rundt 40 % av tiden i fremtiden (s. 4); vi kan se hvor stor andel det var 2015–26 med et enkelt mål (timer der DE-pris ligger nær gasskraftkostnaden). (2) Gjennomslag til NO2: hvor mye en euro på gass endrer NO2, og om det er forskjellig med høy og lav fylling. Utsagn: «En økning på 10 EUR/MWh i gassdrevet pris henger sammen med X EUR i NO2 før 2020, Y i 2022–26; i tørre år Z.»
- **Tidshorisont:** 2015 → i dag (gass og CO2 må dekke hele perioden; det er hele poenget med krisen 2021–22).
- **Data som mangler:** gass (TTF) og CO2 (EU ETS) fra åpen kilde. ICE TTF er ikke åpen. Forslag (**antakelser, lisens ikke sjekket**): Verdensbankens «Pink Sheet» har månedlig europeisk naturgasspris (CC BY 4.0, så vidt jeg vet); Ember har publisert EU ETS-priser (daglig/månedlig, CC BY 4.0, så vidt jeg vet); ECB/Eurostat har enkelte energipriser. Månedlig oppløsning holder til det langsiktige bildet, men ikke til dag-til-dag-smitte. Daglige gass/CO2 fra EEX eller ICE er ikke åpne. NVE Q3 2026 oppgir terminpriser (s. 27), men det er kvartalsvise punkter, ikke en serie.
- **Analyse/modell:** Tidsvarierende regresjon `ΔDE ~ Δgassdrevet pris + Δvind + kalender`, deretter `ΔNO2 ~ ΔDE`-leddet fra A2 delt i «gassdrevet» og «resten av Tyskland». Alternativ: kointegrasjon/feilkorreksjonsmodell mellom gass- og kraftpris, og mellom DE og NO2 (README åpen beslutning 4 peker mot en feilkorreksjonsform).
  - **Kan skille:** hvor mye av tysk pris som samvarierer med gass og CO2, og om NO2 samvarierer likt.
  - **Kan ikke skille:** gass og CO2 fra generelt «mer knapphet i Europa» (vind, fransk kjernekraft, hetebølger; NVE Q3 2026 s. 3–4 nevner flere av dem samtidig). Med månedsdata ser vi lite av rask dynamikk. Vi kan heller ikke tallfeste at gass «forårsaket» det, selv om kilder (NVE) beskriver gass som en drivkraft for prisnivået (styrke B).
- **Hvorfor viktig:** Uten gass er «Tyskland ble dyrere» en tilsynelatende forklaring som egentlig er et nytt spørsmål. Dette er det som lar oss si noe om energikrisen på en måte som holder.
- **Gjennomførbarhet:** Etter ny data. Henting av månedlige gass- og CO2-serier er **liten–middels** (en ingest-modul, lisenssjekk). Selve analysen er middels.

### B2. Hvor ofte er kablene fulle, og betyr det noe for hvilken pris NO2 får?

- **Spørsmålet:** «Hvor ofte er kablene fulle, og hva skjer med prisen når de er det?»
- **Innsikt vi håper å finne:** Andel timer med full kabel per kabel (NordLink, NSL, NorNed, Skagerrak) per år, og prisforskjell mellom NO2 og partner *betinget* på full/ikke full. Utsagn: «NSL var full i X % av timene i 2023 og Y % i 2025; NO2–DE-spreaden var Z når NordLink var full, og nær null ellers.» Statnett-vedtaket 13. desember (NSL eksport begrenset til 1 100 MW av 1 400 MW, `nsl-eksport-1100mw`) gir en pågående sak å vise mekanismen på: hva skjer med utnyttelsesgraden når tak senkes (men én måned er for kort til noe statistisk, så bare som overvåking).
- **Tidshorisont:** 2015 → (NorNed og Skagerrak finnes fra før og gir en «før»-baseline for prisforskjell ved full kabel).
- **Data som mangler:** ENTSO-E: fysisk flyt og handelskapasitet (NTC/ATC, og under flytbasert: marginale flaskehalser) per grense, timer; nøkkel er søkt om, ikke mottatt. Åpen (Transparency Platform, vilkår må sjekkes).
- **Analyse/modell:** Beskrivende utnyttelse (flyt/kapasitet) og betinget spread; deretter regimemodellen med utnyttelse som kovariat (README åpen beslutning 6). Under flytbasert (fra okt. 2024) finnes ikke lenger én kapasitet per kabel, så «full» må defineres med flaskehalsrenter eller skyggepriser; usikkerhet der må stå i teksten.
  - **Kan skille:** full vs. ikke full kabel, og konsekvens for prisforskjell, *dersom* flyt og kapasitet er pålitelige.
  - **Kan ikke skille:** full kabel fordi *vi* ville eksportere eller fordi *de* ville; om flytbasert i seg selv endret utnyttelsen (NVE s. 11 sier erfaringene «tyder på» høyere utnyttelse; det er 15 måneder med data og ingen kontrollgruppe). Før/etter-sammenligning rundt okt. 2024 er forstyrret av at gassprisen og fyllingen også endret seg.
- **Hvorfor viktig:** Dette er spørsmål 3 og 4 i de redaksjonelle prinsippene i sin reneste form, og det er det som til slutt viser mekanismen (like priser når ikke fulle, ulike når fulle) som faktisk observasjon i stedet for forklaring.
- **Gjennomførbarhet:** Etter ENTSO-E-tilgang. **Stor** (flere kilder, definisjon under flytbasert, tester). A1s «andel lik pris» er en rimelig stand-in inntil da.

### B3. Eksporterer vi bort vannet, eller er det været som bestemmer?

- **Spørsmålet:** «Er det kablene som tømmer magasinene, eller er det været?»
- **Innsikt vi håper å finne:** Hvor mye av variasjonen i fyllingsavvik som henger sammen med netto eksport, gitt tilsig. Utsagn: «Av nedgangen i fyllingsgrad i NO2 [periode] henger X % sammen med høyere nettoeksport og Y % med lavere tilsig, med usikkerhet.»
- **Tidshorisont:** 2015 →, gjerne tilbake til 1995 for fylling og tilsig for å ha «før-kabel»-referanse.
- **Data som mangler:** Nettoeksport per område (ENTSO-E, se B2) og **tilsig** per område. NVE publiserer tilsig i Kraftsituasjonen (Q3 2026 s. 10), og ukentlige hydrologiske data (antakelse: åpen under NLOD; ikke sjekket). Nedbør og temperatur finnes allerede (Open-Meteo), men er et svakt proxy for tilsig (snø, magasinregulering).
- **Analyse/modell:** Vannbalanse som regnestykke: Δfylling ≈ tilsig − produksjon − overløp (og pumping); så VAR eller strukturell modell med tilsig som «instrument» for eksterne sjokk (tilsig er vær, eksporten responderer, ikke omvendt). Dette er identifisert bare i den grad tilsig ikke påvirkes av eksport, noe som er rimelig, men tilsig må måles godt.
  - **Kan skille:** vær-drevet fra beslutningsdrevet (delvis), via vannbalansen.
  - **Kan ikke skille:** *hvorfor* produsentene valgte som de gjorde (vannverdi er ikke observert; Statnett s. 84 forklarer at underskudd i energibalansen hever vannverdiene, men det er en antakelse, ikke en måling). Vi kan ikke si om det var «rett» å eksportere.
- **Hvorfor viktig:** Det er den mest politisk ladede delen av kabeldebatten. Partene må vises likt (prinsippene), og et tall som skiller vær fra valg er det som mangler i debatten.
- **Gjennomførbarhet:** Etter ENTSO-E og tilsigsdata. **Stor.**

### B4. Hvordan var kraftprisene før kablene til kontinentet, og hva sier det om hva som egentlig er endret?

- **Spørsmålet:** «Hvordan var det egentlig før 2015, og var strøm i Norge alltid så avhengig av været?»
- **Innsikt vi håper å finne:** Hvor mye av prisvariasjonen mellom år 1995–2014 som kan «forklares» av fyllingsgrad og temperatur alene. Utsagn: «Før kablene til Tyskland forklarte fyllingsgraden X % av variasjonen i årspris; i 2022–26 forklarer den Y %.» Det gir en historisk baseline for hva «normalt» var.
- **Tidshorisont:** 1995–2014 (ny), koblet til 2015–26. Det er den eneste måten å komme lenger tilbake enn 2015 på.
- **Data som mangler:** norske priser før 2015 i åpen form. Nord Pool-data er ikke tillatt på siden (CLAUDE.md). Forslag (**antakelser, ikke sjekket**): SSB har kvartals- og årsstatistikk for kraftpris (NLOD?); NVE har egne årlige oppsummeringer; Energi Norge. Oppløsningen blir år/kvartal, ikke dag, så dette er en *årsnivå*-analyse (14–20 observasjoner; lav statistisk styrke, og det må stå).
- **Analyse/modell:** Enkel regresjon av årspris (deflatert) på fylling ved årsslutt og vintertemperatur; sammenlign R² og koeffisient før/etter. Med få observasjoner brukes kun bayesiansk modell med brede intervaller.
  - **Kan skille:** grov skala på hvor mye mer eller mindre været betydde.
  - **Kan ikke skille:** alt annet som endret seg 1995–2014 (CO2-markedet fra 2005, Nordisk kraftbørs, nye kabler som Skagerrak 4 i 2014). For få år og for mange samtidige endringer til noe mer enn en illustrasjon.
- **Hvorfor viktig:** Lang tidshorisont var ønsket i oppdraget. Å vise at «været bestemte» er et gammelt bilde som er endret, gir leseren rammen for alt annet.
- **Gjennomførbarhet:** Etter ny data (kilde må finnes og lisens sjekkes). **Middels** hvis en åpen kilde finnes; ellers ikke gjennomførbar.

---

## C. Det jeg ikke foreslår (og hvorfor)

- **«Hva ville prisen vært uten kablene?»** som tall. Det finnes ingen troverdig kontrollsone (alle soner med lignende hydrologi har også kabler), og et slikt tall ville gå lenger enn data og modell tåler. A3 og A4 gir den modellbaserte versjonen («med gammel kobling»), og må kalles hva-om.
- **Egne prognoser** for gass eller strømpris. NVE (Q3 2026, s. 3) og Statnett (s. 4) understreker selv usikkerhet; vi har ingen grunn til å vite bedre.
- **Norgespris og øre/kWh-oversettelser.** Utenfor oppdraget.

---

## D. Hvordan dette kan bli innsikter på forsiden (kort, ikke en endring av siden)

Hvert spørsmål over kan bli ett utsagn med bånd, bevist av én figur:
A1 = smittekurven med fire perioder; A2 = β_t med hendelsesmarkører; A3 = tre stolper (Tyskland, kobling, fylling) med bånd; A4 = spread mot fylling, to perioder.

## Prioritering

1. **A2 (datere skiftet i koblingen) sammen med A1 (smittekurven).** De er de to som direkte beskriver mekanismen leseren spør om, kan gjøres nå, og bruker det August allerede har bygget. A1 er liten og kan komme først som en «rask test» før A2.
2. **A3 (dekomponering/hva-om).** Det er den ene tallfestingen som svarer på «hvorfor har prisene endret seg så mye», forutsatt at A2 er gjort og at August godkjenner modellvalget. Må leveres med tydelig «hva-om, ikke årsak».
3. **B1 (gass og CO2).** Uten den er «Tyskland ble dyrere» uforklart, og energikrisen er det største enkeltskiftet i hele perioden. Den krever ny kilde, så den bør startes parallelt (lisenssjekk av Pink Sheet og Ember kan gjøres nå).

Rekkefølge jeg ville tatt: A1 → A2 → (B1 i bakgrunnen) → A3 → A4. B2 og B3 når ENTSO-E kommer.

## Hva jeg har lest

Lest i sin helhet: `redaksjon/2026-12-20-sporsmal/oppdrag.md`, `docs/redaksjonelle-prinsipper.md`, `docs/bibliotekprinsipper.md`,
`data/events.yaml`, `models/price_regimes/README.md`, og alle fire sammendrag i `library/summaries/`
(`nve-2026-05-19-status-kraftsystemet-2025-2030`, `nve-2026-10-26-kraftsituasjonen-2026q3`,
`statnett-2026-10-19-langsiktig-markedsanalyse-2026-2060`, `statnett-2026-12-11-reduces-export-capacity-nsl`).
Jeg har bare lest sammendragene, ikke originaldokumentene, så sidehenvisninger over er fra sammendragene
(de oppgir selv sidetall; flere NVE- og Statnett-tall er merket «lest fra gjengivelse»). Jeg har *ikke* lest
skjermbilder, `tekst/*.md`, selve dataene (`data/`), `results/`, koden, eller morgenens `beslutning.md`. Jeg har ikke kjørt noe.
Forslagene til åpne kilder (Pink Sheet, Ember, SSB) er fra egen kunnskap, ikke sjekket her; lisenser og dekning må verifiseres.
Påstander om at NorNed og Skagerrak fantes før 2015 er også fra egen kunnskap, ikke fra filene.

Hvis redaktøren bare velger én av mine, bør det være nr. A2, fordi det er den som dateres når og hvor brått koblingen mellom NO2 og Tyskland endret seg, kan gjøres med data vi har, og gir enten et tydelig funn eller et ærlig «vi kan ikke skille hendelsene».
