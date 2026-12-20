---
status: godkjent
---

## Augusts beslutning (2026-12-20)

**Alle fem vedtakene er godkjent.** Svar på spørsmålene:

1. **Nytt spørsmål i prinsippene og som forsidens spørsmål:** Ja, grovt sett.
2. **Modellspørsmål:** Bare kjør på. Ting fra modellen kan tas med allerede nå, så lenge teksten skiller tydelig mellom hva som er **modell** og hva som er **data**. Det som kommer fra modellen, endres etter hvert som modellen blir bedre.
3. **Datomerknader på grafene** (flytbasert, energikrisen): Ja.
4. **Lisenssjekk og ingest av gass, CO2, HICP og SMARD-produksjon:** Ja.
5. **Grove års- eller kvartalstall før 2015:** Ja.
6. **Normal fylling:** Normalen skal kunne bevege seg i tid, i et vindu rundt året, f.eks. 2012–2020 for 2016 (±4 år). Ikke bare tidligere år.
7. **Retningen for forsiden:** Ja. Mye bedre spørsmål nå.
8. **`analysis/<navn>.py` → `results/<navn>/`:** Ja.

**Føring for figurene:** Vi skal ikke lage én figur per vedtak. Vedtakene ligger tett, så de skal samles i så få og så gode figurer som mulig. Figurene skal være interaktive og vise mest mulig informasjon på en ryddig måte. Ingen figurer for én enkelt dag, fordi de kaster bort informasjon. Neste steg er en plan for den nye forsiden.


# Redaksjonsmøte 2026-12-20 (andre møte: spørsmål)

*Grunnlag: `oppdrag.md`, de fire pitchene, morgenens `redaksjon/2026-12-20/beslutning.md` (bare som kontekst, ikke bygget videre på), `models/price_regimes/README.md`, `data/events.yaml`, filoversikten i `data/processed/` og `results/`, forsidebildet (desktop) og `tekst/index.md`. Jeg har kontrollert sidetallene pitchene bruker mot `library/summaries/`. Jeg har ikke regnet på dataene. Ingen av tallene under er funn. De er det analysen skal finne.*

*Føring fra August, gitt under møtet: Modellen skal ikke brukes som orakel. Regimemodellen er lite utviklet og kan neppe gi svar alene. Hovedsporet er spørsmål som besvares fra **data**: vi setter sammen flere temaer (pris, fylling, partnerland, vær, senere flyt, gass og CO2) og viser sammenhengene godt. Modellen kan støtte. Hvert vedtak er derfor merket med type: **data**, **data + modellstøtte** eller **modell**. Ingen vedtak er av typen «modell». Modellspørsmålene står i egen seksjon.*

## Hovedinntrykk
Forsiden viser fire rådataserier (pris siste 30 dager, fylling, vind i Tyskland og temperatur) uten et eneste utsagn om hva de betyr. Det gir ingen svar på det leseren lurer på: hvorfor er strømmen i Sør-Norge så mye dyrere enn før? Pitchene er gode og ærlige. Alle fire sier uoppfordret at NordLink, NSL og energikrisen ligger innenfor ti måneder og ikke kan skilles fra hverandre med prisdata fra ett område. De lander også på de samme fem spørsmålene: kobling til Tyskland, hvor mye økningen henger sammen med hva, vannet, gassen og døgnet. Det viktigste problemet nå er at pitchene lener seg for tungt på regimemodellen og på dekomponeringer som skal gi «X % av økningen». Etter Augusts føring snur jeg rekkefølgen. Vi starter med det dataene viser direkte og kan tegnes godt: regnestykker som er identiteter, andeler, betingede sammenligninger og felles tidsakser. Modellene kommer etterpå, som støtte. Én ting går igjen i alle pitchene og må stå på siden: «Tyskland ble dyrere» er ikke en forklaring, men et nytt spørsmål. Derfor er gass og CO2 det viktigste datahullet.

## Vedtatt: spørsmål vi skal undersøke (i prioritert rekkefølge)

Felles for alle:
- **Periode:** 2015-01 → i dag. Fylling og vær så langt tilbake som de finnes (1995 og 1991).
- **Tysk pris før 30.09.2018 er DE-AT.** Bruddet skal stå som markør i alle grafer der tysk pris inngår.
- **Kvarterspriser fra okt. 2025** aggregeres til timesnitt i alle timebaserte mål, slik at årene kan sammenlignes. Det skal stå i metodeteksten.
- **«Normal» fylling** i skriptene regnes som en rullerende median av *bare tidligere år*, ikke NVEs 20-årsmedian, som ser inn i fremtiden for tidlige år (README, åpen beslutning 1). Hvis du vil, kan NVE-medianen vises som sensitivitet.
- **Analysene er skript utenfor `models/`** og skriver til `results/<navn>/`. Forslag til plassering: `analysis/<navn>.py`. Samme løsning som du godkjente for den rullerende korrelasjonen i morges.
- **Markører:** Bare hendelsene som allerede ligger i `events.yaml` (NordLink, NSL), pluss DE-AT-bruddet som datamerknad. Andre datoer venter på svar fra August (se spørsmål 3).
- **Språk:** Ingen «skyldes», «førte til» eller «på grunn av». Hver graf har én linje om hva den *ikke* kan skille.

### 1. «Er strømmen dyrere fordi Tyskland ble dyrere, eller fordi vi ble likere Tyskland?»
- **Type:** data
- **Spørsmålet slik leseren stiller det:** «Hvorfor er strømmen i Sør-Norge så mye dyrere enn før 2020?»
- **Mulig innsikt:** En oppdeling av prisøkningen i NO2 i to ledd som til sammen gir hele økningen, uten modell: (a) endringen i tysk prisnivå og (b) endringen i hvor stor andel av tysk pris NO2 ligger på. Mulig utsagn: «Fra 2015–2019 til 2023–2026 steg NO2-snittet med faktor X. Tysk pris steg med faktor Y. Resten, faktor X/Y, er at NO2 nå ligger på Z % av tysk pris, mot W % før.» Det kan også bli omvendt: at nesten hele økningen er tysk nivå og at forholdstallet er uendret. Begge svarene er nyttige.
- **Analyse:** En regnskapsidentitet: snitt(NO2) = snitt(DE) × R, der R = snitt(NO2)/snitt(DE) per periode. På logaritmisk skala blir de to leddene additive: ln(NO2_b/NO2_a) = ln(DE_b/DE_a) + ln(R_b/R_a). Bruk snitt per periode og år, ikke daglige forhold, så lave tyske dager ikke gir eksploderende forhold (datajournalistens poeng). Usikkerheten tas fra blokk-bootstrap over uker. Regn hvert år for seg, ikke bare to perioder, slik at valget av perioder ikke styrer svaret, og vis 2020 (våtår, svært lave priser) og 2022 (krise) eksplisitt. Ta med politikkjournalistens enkle tall: andelen dager NO2 var billigere enn Tyskland, per år.
- **Hva den IKKE kan skille:** *Hvorfor* R endret seg. Kabler, energikrisen, tørrår og flytbasert kobling henger alle sammen med R, og identiteten sier ingenting om hvilken av dem. Tysk prisnivå inneholder gass, CO2, vind, sol, utfasing av kjernekraft og generell prisstigning i euro, og er derfor et nytt spørsmål (vedtak 4). Leddene er nominelle. Prisstigningen i euro ligger i leddet for tysk pris, til HICP-deflator er på plass (se datalista).
- **Graf som bærer innsikten:** Øverst to linjer med årssnitt for NO2 og Tyskland, felles akse, null på y-aksen og direkte etiketter. Under, med samme tidsakse, R per år med bootstrapbånd, en stiplet linje ved 1 («lik Tyskland») og markørene NordLink, NSL og DE-AT-bruddet. Til høyre en trappegraf som går fra NO2-snittet 2015–2019 via «tysk nivå endret seg» og «NO2 nærmere/fjernere Tyskland» til NO2-snittet 2023–2026. Ingen dobbel y-akse.
- **Data:** Har alt (pris NO2 og DE, dag og time).
- **Ferdig når:** Et skript skriver årstall, R per år med bånd og trappeleddene til `results/`. Utsagnet over genereres fra resultatene, uten tall skrevet for hånd. Teksten nevner perioden, DE-AT-bruddet og at alt er nominelt.
- **Omfang:** liten. **Kan gjøres nå.**
- **Fra:** egen vurdering (identiteten som første steg). Bygger på forbruker (2), økonomi (A3) og politikk (2 og 4), som foreslo modellbaserte dekomponeringer av det samme. Den modellbaserte versjonen er flyttet til modellspørsmålene.

### 2. «Når ble strømmen i Sør-Norge koblet til Tyskland, og skjedde det bare her?»
- **Type:** data + modellstøtte
- **Spørsmålet slik leseren stiller det:** «Følger strømprisen her Tyskland nå, når den ikke gjorde det før? Når begynte det?»
- **Mulig innsikt:** En datering med usikkerhet, og et svar på om endringen gjelder bare Norge. Mulige utsagn: «NO2 hadde samme pris som Tyskland i X % av timene i 2016–2019 og Y % i 2023–2026», og «en prisendring i Tyskland slo gjennom med ca. a i 2015–2019 og ca. b fra 2022. Overgangen ligger mellom [dato] og [dato].» Svaret kan bli at endringen var gradvis, at den startet før kablene, eller at DK1 og SE4 endret seg på samme tid.
- **Analyse (data):** Tre deler, i denne rekkefølgen.
  1. **Andel timer med lik pris** (|ΔP| < 0,01 EUR/MWh, med følsomhet for 0,5) mellom NO2 og hver nabo (DE, NL, DK1, SE4) per år og som rullerende 90 dager. Intervallet tas fra bootstrap over uker, fordi timene i et døgn ikke er uavhengige.
  2. **Rullerende gjennomslag:** regresjon av Δasinh(NO2) på Δasinh(DE) i vinduer på 180 dager, med fyllingsavvik og ukedag som kontroll og med bånd. Vis også variansen i tyske prisendringer per vindu. Lav kobling før 2020 kan komme av at tysk pris beveget seg lite, ikke av at koblingen var svak (identifikasjonsfellen datajournalisten peker på).
  3. **«Smittekurven»:** median og kvantiler (q10 og q90) av NO2 gitt tysk dagspris, i fire perioder (2015–2019, 2020–2021, 2022–2023, 2024–). Den viser hvor NO2 slutter å følge Tyskland.
  - Samme mål for DK1–DE, NL–DE og SE4–DE, som **sammenligning, ikke kontroll**.
- **Modellstøtte:** Regimesannsynlighetene fra `models/price_regimes/` (v2, K = 3) kan vises som en tynn stripe under gjennomslagspanelet, merket «modellens anslag». De er en kryssjekk på dateringen fra dataene, ikke selve svaret.
- **Hva den IKKE kan skille:** NordLink (des. 2020), NSL (okt. 2021) og energikrisen (fra høsten 2021). Vi kan si «overgangen ligger nærmest X», aldri «X førte til det». Vi avviser tolkningsregelen i politikkpitchen («endrer bare NO2 seg, peker det mot kablene»). DK1 og SE4 er selv koblet til NO2, og NO2 startet fra et annet utgangspunkt (regulerbar vannkraft), så den samme krisen kan gi ulik respons uten at kablene er forklaringen. Lik pris betyr at det ikke var flaskehals mellom områdene den timen, ikke hvilken vei kraften gikk. Fra oktober 2024 (flytbasert) blir tolkningen av «lik pris» noe annerledes, og det skal stå i metodeteksten.
- **Graf som bærer innsikten:** Stablede paneler med felles tidsakse 2015 → i dag. (a) Andel timer med lik pris per år, som små multipler med én rad per nabo og direkte etiketter. Ikke et stablet areal, fordi andelene ikke summerer. (b) Rullerende gjennomslag NO2–DE med bånd, og som tynne grå linjer samme mål for DK1–DE og SE4–DE. (c) Regimestripen (modellstøtte). Markører for NordLink, NSL og DE-AT gjennom alle panelene. Smittekurven er en egen graf ved siden av: fire kurver, én per periode, direkte etiketter og 45-gradslinjen stiplet.
- **Data:** Har alt (timepriser for NO2, DE, NL, DK1 og SE4, fylling og kalender).
- **Ferdig når:** Ett skript skriver de tre målene, med bånd, til `results/`. Grafen har felles tidsakse og markører. Teksten sier hva den ikke kan skille, og bruker ikke ordet «kablene» som forklaring.
- **Omfang:** del 1 liten, del 2 og 3 middels. **Kan gjøres nå.**
- **Fra:** alle fire. Forbruker (1), økonomi (A1, A2), politikk (1) og data (1, 2). Placebo- og sammenligningsideen kommer fra forbruker, økonomi og politikk, identifikasjonsfellen fra data.

### 3. «Betyr vannet i magasinene mer eller mindre for prisen enn før?»
- **Type:** data
- **Spørsmålet slik leseren stiller det:** «Når magasinene er lave, blir strømmen da dyr? Og var det slik før også?»
- **Mulig innsikt:** En betinget sammenligning. Mulig utsagn: «Når fyllingen i NO2 lå godt under normalen, var NO2 i snitt X % av tysk pris i 2015–2019, mot Y % fra 2022. Når den lå over normalen, var tallene Z og W.» Hypotesen som skal testes og ikke antas (økonomi A4): før var prisen mest et spørsmål om norsk vann, mens den nå ligger nær Tyskland når magasinene er lave og under Tyskland når de er høye.
- **Analyse:** Del dagene i terciler av fyllingsavvik (normal fra bare tidligere år) og i sesong (vinter okt–mar og sommer apr–sep, fordi fylling og sesong ellers blandes sammen). For hver periode, tercil og sesong regnes median og kvantiler av (a) forholdet NO2/DE, (b) differansen NO2 − DE og (c) gjennomslaget fra vedtak 2, med bootstrapbånd. Det er ren gruppering, ingen modell. **Lang horisont (trinn 2, når data finnes):** et punkt per år fra så langt tilbake som åpne priser finnes, med fylling ved vinterstart på x-aksen og vinterpris (deflatert) på y-aksen. Det er den eneste måten å få et «før kablene til Tyskland»-sammenligningsgrunnlag (data 7, økonomi B4).
- **Hva den IKKE kan skille:** Fyllingen er både årsak og følge. Lav fylling kan komme av lite tilsig, men også av at produsentene valgte å produsere og eksportere mer tidligere (NVE 2025–2030, s. 26). Uten tilsig og nettoeksport skiller vi ikke vær fra valg. Tørrårene etter 2021 falt sammen med høy gasspris, så «vann teller mer nå» kan ikke skilles fra «gassen var dyr akkurat da». **Statnetts simulering (s. 86) testes ikke her.** Den gjelder 2050 og 2060 med 1,9 GW mindre kabelkapasitet, og vi varierer ikke kapasitet. Den kan stå i «Les mer» (styrke C), ikke som noe dataene bekrefter eller avkrefter.
- **Graf som bærer innsikten:** Små multipler, ett panel per periode (2015–2019, 2020–2021, 2022–2023, 2024–) og to rader (vinter og sommer). x = fyllingsavvik i tre grupper, y = NO2 som andel av tysk pris, punkt med median og bånd, linje mellom gruppene, felles y-akse og en stiplet linje ved 1. Leseren skal se med én gang om helningen har endret seg. Det lange perspektivet blir en egen punktgraf med årstall som etiketter (2003, 2010, 2018, 2022, 2026) og ingen glatting.
- **Data:** Trinn 1 har alt (fylling fra 1995, pris fra 2015). Trinn 2 mangler åpne priser før 2015 (se datalista).
- **Ferdig når:** Trinn 1: Skriptet skriver gruppetallene med bånd til `results/`. Grafen har felles y-akse og sesongrader. Teksten nevner at fyllingen er endogen og at gass og tørrår faller sammen.
- **Omfang:** trinn 1 middels. **Kan gjøres nå.** Trinn 2 middels, **senere** (avhenger av en åpen priskilde).
- **Fra:** forbruker (3), økonomi (A4, B4), politikk (2) og data (3, 7).

### 4. «Er det gassen? Følger strømprisen gassen, i Tyskland og hos oss?»
- **Type:** data (når kildene er på plass)
- **Spørsmålet slik leseren stiller det:** «Er det gassen som har gjort strømmen dyr, og hvorfor ble den ikke like dyr hos oss som i Tyskland i 2022?»
- **Mulig innsikt:** Hvor tett tysk og norsk månedspris har ligget på kostnaden for gasskraft, og om det har endret seg. Mulig utsagn: «I X % av månedene 2015–2019 og Y % av månedene 2021–2026 lå tysk pris innenfor ±15 % av gasskraftkostnaden. For NO2 var andelene a og b.»
- **Analyse:** Steg 1 er lisenssjekk og innhenting av en åpen månedlig gasspris og CO2-pris (se datalista). Steg 2: Regn en **gasskraftkostnad** per måned = gasspris / virkningsgrad + CO2-pris × utslippsfaktor. Bruk 50 % virkningsgrad som NVE (Q3 2026, s. 3) og en kildebelagt utslippsfaktor. Sammenlign med månedssnitt for DE og NO2. Det er beskrivende og har samme enhet på alle seriene. En enkel regresjon per periode kan stå som tillegg, ikke som hovedsvar.
- **Hva den IKKE kan skille:** Gass fra CO2 når de beveger seg likt (2021–2022). Gass fra annen knapphet i Europa (lite vind, fransk kjernekraft, hetebølger. NVE Q3 2026 s. 3–4 nevner flere samtidig). Månedsdata viser ikke rask dynamikk, og det blir ca. 140 punkter. Gass og strøm påvirker hverandre. Kilder som sier at gass løftet prisnivået (NVE Q3 2026, s. 2 og 4) kan siteres som kildens forklaring (styrke A der NVE selv omtaler perioden).
- **Graf som bærer innsikten:** Én tidsserie med tre linjer på samme akse, alle i EUR/MWh: gasskraftkostnad (grå, stiplet), tysk pris og NO2-pris (fast farge per område), med direkte etiketter. Under, på samme tidsakse, avstanden mellom DE og gasskraftkostnaden og mellom NO2 og gasskraftkostnaden. Ingen dobbel y-akse, fordi alt har samme enhet.
- **Data:** Mangler gass og CO2 fra en åpen kilde. Ingen lisens er sjekket.
- **Ferdig når:** Steg 1: Lisensen for minst én gasskilde og én CO2-kilde er dokumentert, og en ingest-modul med test (skjema, ingen manglende måneder, plausible verdier) er laget etter at du har godkjent kilden. Steg 2: Grafen og andelen måneder er generert fra data.
- **Omfang:** steg 1 liten til middels. Steg 2 middels. **Lisenssjekken kan gjøres nå. Analysen kommer senere.**
- **Fra:** økonomi (B1), politikk (5) og data (6). Alle tre hadde den blant sine tre viktigste.

### 5. «Har døgnet endret seg? Er forskjellen mellom billige og dyre timer større enn før?»
- **Type:** data
- **Spørsmålet slik leseren stiller det:** «Hvor mye sparer jeg på å lade bilen når strømmen er billigst, og er det mer å hente nå enn før?»
- **Mulig innsikt:** Mulige utsagn: «I NO2 var de fire billigste timene i døgnet i snitt X EUR/MWh under døgnsnittet i 2015 og Y i 2025. I Tyskland var tallene a og b», og «Av prisvariasjonen i NO2 ligger A % mellom dager og B % innen samme døgn.» Svaret kan bli at NO2 fortsatt er langt jevnere enn Tyskland (NVE 2025–2030, s. 10), men mindre jevn enn før.
- **Analyse:** Beskrivende per år og sesong: døgnprofil (timens avvik fra døgnsnittet), spennet mellom maks og min, «snitt minus de fire billigste timene» både absolutt og relativt til døgnsnittet, slik at økt spenn ikke bare er høyere prisnivå. Variansen deles i mellom-dag og innen-dag. Bootstrap over dager gir båndene. Samme mål for DE, NL, DK1 og SE4.
- **Hva den IKKE kan skille:** Om endringen henger sammen med sol i Europa, kablene, flytbasert kobling eller hvordan vannkraften kjøres. NVE knytter flere lavpristimer *i Tyskland* til solkraft (2025–2030, s. 9). Det kan nevnes som NVEs forklaring for Tyskland, ikke for NO2. Fra okt. 2025 kan kvartersoppløsningen endre målene hvis de ikke aggregeres likt.
- **Graf som bærer innsikten:** To varmekart side om side, NO2 og Tyskland, med felles fargeskala: x = år, y = time i døgnet, farge = timens avvik fra døgnsnittet. Under, på samme x-akse: «snitt minus fire billigste timer» per år for NO2 og DE med bånd og direkte etiketter. Ikke 24 linjer.
- **Data:** Har alt.
- **Ferdig når:** Skriptet skriver profiler og spennmål med bånd til `results/`. Varmekartene har felles skala, og teksten sier hva som ikke kan skilles.
- **Omfang:** liten til middels. **Kan gjøres nå.**
- **Fra:** alle fire. Forbruker (4), økonomi (A5), politikk (3) og data (5).

## Spørsmål som må modelleres (ikke vedtak, til August)
Dette er spørsmål som dataene alene ikke besvarer. Alle hører hjemme i `models/` og venter på din vurdering. Ingen av dem skal love et svar før modellen er god nok.

| Spørsmål | Fra | Hva modellen trenger før den kan svare | Hva den heller ikke da kan si |
|---|---|---|---|
| Hvor mye av økningen henger sammen med tysk pris, fylling og endret kobling («X % av økningen»)? Hva-om-beregning med gammel kobling og ny input | forbruker (2), økonomi (A3), politikk (2) | En modell som er validert for nivåer, ikke bare ett steg fram. I dag er φ nær 1 og α svakt identifisert (README, punkt 4), og noen kjeder sitter fast. Gass og CO2 som kovariat. Rekkefølgeuavhengig fordeling (Shapley), fordi leddene samvarierer | Årsak. Det er et regnestykke i modellen. Vedtak 1 gir den modellfrie versjonen nå |
| Når kom bruddet, med posterior for tidspunkt? Tidsvarierende gjennomslag (random walk) eller eksplisitt endringspunkt | økonomi (A2), politikk (1), data (2) | Spesifikasjon godkjent av deg. Kjøres mot den modellfrie dateringen i vedtak 2 | Hvilken av NordLink, NSL og krisen |
| Hvor dyrt blir det i vinter? Prediksjonsintervall fra regimemodellen med tyske scenarioer | forbruker (5) | Evaluering på 30–90 dagers horisont (i dag bare ett steg fram). Terminpriser er ikke åpne | En prognose som er bedre enn NVEs og markedets |
| Har sammenhengen med gass endret seg (feilkorreksjon og kointegrasjon mellom gass, DE og NO2)? | økonomi (B1) | Gass- og CO2-data (vedtak 4) og et valg om feilkorreksjonsform (README, punkt 4) | Gass fra CO2 i 2021–2022 |

## Rekkefølge og første resultat
1. **Først (kodeagenten, skript, nå):** vedtak 1 (identiteten) og del 1 av vedtak 2 (andel timer med lik pris). Begge er små, modellfrie og svarer direkte på «hva har endret seg».
   **Det første konkrete resultatet** er én graf og én generert setning: «NO2 steg med faktor X fra 2015–2019 til 2023–2026. Tysk pris steg med faktor Y, og NO2 ligger nå på Z % av tysk pris mot W % før. Samtidig gikk andelen timer med lik pris fra A % til B %.» Dette blir grunnmuren i den nye forsiden.
2. **Parallelt (liten jobb):** lisenssjekk av gass, CO2 og HICP (vedtak 4, steg 1, og datalista). Ingen ingest før du har godkjent kilden.
3. **Deretter:** vedtak 2, del 2 og 3, så vedtak 3 trinn 1, så vedtak 5.
4. **Når data er på plass:** vedtak 4 steg 2 og vedtak 3 trinn 2.
5. **Modellene:** når du vil. De kan legges inn som modellstøtte i grafene som allerede finnes (for eksempel regimestripen i vedtak 2), uten at teksten må skrives om.

## Data vi trenger
| Data | Til | Kilde (forslag) | Lisens | Status |
|---|---|---|---|---|
| Månedlig europeisk gasspris 2015 → | 4 | Verdensbanken, «Pink Sheet» | Antatt CC BY 4.0. **Ikke sjekket.** Må også sjekke om underliggende TTF-data har egne vilkår | Mangler |
| CO2-pris (EU ETS), månedlig 2015 → | 4 | Ember (karbonpris), alternativt EEXs auksjonsresultater | Ember antatt CC BY 4.0, men serien kan være tredjepartsdata. EEX ukjent. **Ikke sjekket** | Mangler |
| Prisindeks for euroområdet (HICP), månedlig | 1, 3 (realpriser) | Eurostat | Antatt fri gjenbruk med kildeangivelse. **Ikke sjekket** | Mangler, ikke kritisk (identiteten virker nominelt) |
| Tysk produksjon per type (sol, vind, kjernekraft, gass, kull) 2015 → | 4, 5 (sammenheng på tvers av temaer: hva skjedde i Tyskland) | SMARD (Bundesnetzagentur) | Prisene fra SMARD er CC BY 4.0. **Produksjonsseriene er ikke sjekket** | Mangler. Mitt forslag, ikke fra journalistene |
| Priser for Sør-Norge før 2015 (år eller kvartal) | 3 trinn 2 | NVE (kvartalsrapporter og statistikk), SSB | **Ikke sjekket.** SSBs serier kan gjelde sluttbrukerpris, ikke spot, og det er ikke det samme. Nord Pool-historikk er ikke tillatt | Mangler. Kan vise seg å ikke finnes åpent |
| Tilsig per område, uke | 3 (skille vær fra valg) | NVE | Antatt NLOD. **Ikke sjekket** | Mangler |
| Pris NO1, NO3–NO5, flyt, nettoeksport, kapasitet, produksjon i Norge | parkerte spørsmål | ENTSO-E Transparency | Planlagt. Vilkårene er **ikke sjekket i dette møtet** | Nøkkel søkt, ikke mottatt |
| Pris NO2, DE, NL, DK1, SE4 | alle | Energy-Charts/SMARD | CC BY 4.0, **sjekket** (CLAUDE.md) | Har |
| Fylling NO og NO1–NO5, 1995 → | 2, 3 | NVE | I bruk på siden | Har |
| Temperatur og vind, 1991 → | (forklaringsvariabel ved behov) | Open-Meteo | CC BY 4.0, **sjekket** | Har |
| EUR/NOK | ikke nå | Norges Bank | Ikke sjekket | Ikke nødvendig, EUR holder |

## Hvordan dette kan bli en side med innsikt (kort)
- **Forsiden blir «Hva har endret seg?»**, med spørsmålet «Hvorfor er strømmen i Sør-Norge dyrere enn før?» øverst. Under står tre til fem innsiktskort, ett per vedtak, når resultatene finnes. Hvert kort har ett generert utsagn med usikkerhet, én liten bevisgraf og en lenke til en side med full graf, metode og «hva dette ikke viser». Dette passer med «påstander vi ganske direkte kan knytte til data».
- **Rådata går bort fra forsiden.** Vind og temperatur flyttes til «Utforsk dataene» og vises bare der de inngår som forklaringsvariabel. «Situasjonen nå» blir én tekstlinje eller en egen side.
- **Ingen plassholdere.** Forsiden bygges om først når vedtak 1 og vedtak 2 del 1 har gitt resultater. Ingen kort med tekst skrevet for hånd.
- Desktop først. Enhetene forklares ikke.

## Parkert (god idé, men ikke nå)
| Forslag | Fra | Grunn |
|---|---|---|
| Hvor ofte er kablene fulle, og hva skjer med prisen da? | økonomi (B2) | Det beste spørsmålet om mekanismen, men krever flyt og kapasitet fra ENTSO-E. Andelen timer med lik pris (vedtak 2) er en rimelig erstatning til da. Under flytbasert (fra okt. 2024) må «full» defineres på nytt |
| Hvorfor er strømmen dyrere i sør enn i nord, og når økte forskjellen? | forbruker (6), politikk (7) | Krever NO1 og NO3–NO5 fra ENTSO-E. Vi bygger ikke analyse på Energy-Charts-prisene for disse områdene, selv lokalt, så vi ikke risikerer at avledede tall havner i `results/`. Politisk ladet: NVEs egne tall (2025–2030, s. 40) kan vises som kildens |
| Har eksporten gått opp mens magasinene har gått ned? (Er det vær eller valg?) | økonomi (B3), politikk (6) | Krever nettoeksport (ENTSO-E) og tilsig. Spørsmålet skal stilles beskrivende (hva skjedde med fylling og pris når eksporten var høy), ikke som «for mye» |
| Hvilke dager slipper vi unna de tyske prisene? (kalendervarmekart over avkoblingsdager) | data (4) | God graf. Overlapper delvis med smittekurven (vedtak 2) og fyllingsgruppene (vedtak 3). Tas når de er ferdige, med differanse og forhold side om side, slik journalisten foreslår |
| Hvordan gikk det i tidligere år med fylling som i år? (historiske analoger) | forbruker (5, analogidelen) | Svarer på «fremover» (spørsmål 5 i prinsippene). Med bare ca. 11 vintre med pris blir det få analoger. Tas etter vedtak 3, og presenteres som «slik gikk det i år som lignet», med antall år synlig |
| Strømregningen i kroner for en husholdning | forbruker (2) | Trenger kurs, forbruksprofil og forbehold om nettleie og avgifter. EUR holder inntil videre. Kan komme som presentasjon av vedtak 1 senere |
| Flere hendelser i loggen (flytbasert okt. 2024, Aurland–Sogndal, energikrisen, Skagerrak 4) | forbruker, politikk | August vil tenke på hendelsesloggen senere. Vedtakene klarer seg med NordLink, NSL og DE-AT-bruddet (se spørsmål 3) |

## Avvist
| Forslag | Fra | Grunn |
|---|---|---|
| «Har kablene gjort strømmen dyrere?» / «Ville strømmen vært billigere uten kablene?» som årsaksspørsmål | forbruker (7), data (8) | Vi har ingen observasjon av Norge uten kabler, ingen ren kontrollsone og i praksis to kabler å lære av, som faller sammen med en energikrise. Data tåler det ikke, og risikoen for å bli brukt ensidig i debatten er høy. Det ærlige svaret, «dette kan dataene ikke avgjøre, og her er hvorfor», skal stå som tekst ved vedtak 1 og 2. Begge journalistene antydet selv at dette kan bli utfallet |
| Instrumentvariabler (tilsig, vind, temperatur) for nettoeksport | data (8a) | Instrumentene virker trolig direkte på prisen. Temperatur påvirker forbruket, tilsig påvirker fyllingen og vind påvirker tysk pris. Eksklusjonskravet holder derfor ikke |
| Differanse-i-differanse mot NO3 og NO4 rundt kabelåpningene | data (8b) | Nord er koblet til sør (journalisten peker selv på Aurland–Sogndal), og prisene mangler. Kan tas opp igjen som beskrivelse når ENTSO-E kommer, ikke som effektmål |
| Tolkningsregelen «endrer bare NO2 seg, peker det mot kablene; endrer alle seg, peker det mot krisen» | politikk (1) | Sammenligningen er god, og den er med i vedtak 2. Slutningen er for sterk, siden områdene påvirker hverandre og startet fra ulike utgangspunkt |
| Bruke historiske data som test av Statnetts kapasitetssimulering (s. 86) | økonomi (A4), data (3) | Simuleringen gjelder 2050 og 2060 med 1,9 GW mindre kapasitet. Vi varierer ikke kapasiteten. Den kan stå i «Les mer» (styrke C) |
| «Hva er riktig eksport?» og havvind mot kjernekraft | politikk (selv avgrenset) | Verdispørsmål og scenarioer, ikke noe historiske data kan svare på |

## Spørsmål til August
1. **Et nytt spørsmål i prinsippene?** Ingen av de fem spørsmålene i `docs/redaksjonelle-prinsipper.md` sier rett ut «Hva har endret seg, og hvorfor er strømmen dyrere enn før?». Vedtakene strekker spørsmål 2 og 3. Vil du legge det til som spørsmål 6 (eller 0) og gjøre det til forsidens spørsmål?
2. **Modellene.** Hvilke av modellspørsmålene vil du ta, og i hvilken rekkefølge? Mitt forslag: først tidsvarierende gjennomslag eller endringspunkt, kryssjekket mot dateringen fra data i vedtak 2. Hva-om-dekomponeringen tidligst når modellen er validert for nivåer og har gass. Skal regimestripen vises som modellstøtte i vedtak 2 allerede nå, eller først når du har publisert modellen?
3. **Markører og brudd.** Analysene trenger datoer for flere skifter enn NordLink og NSL: flytbasert (okt. 2024) og en dato for energikrisen. Kan grafene ha datomerknader som ikke ligger i hendelsesloggen, eller skal vi vente til du har tenkt på loggen? Energikrisen har ingen naturlig dato som ikke er ladet.
4. **Nye datakilder.** Godtar du at kodeagenten sjekker lisens for gass (Verdensbanken), CO2 (Ember eller EEX), HICP (Eurostat) og tysk produksjon (SMARD), og at den lager ingest-moduler for dem du godkjenner? Ingen av dem koster penger.
5. **Priser før 2015.** Godtar du grove års- eller kvartalstall (sitert fra NVE eller SSB) for det lange perspektivet, eller dropper vi trinn 2 i vedtak 3 hvis det ikke finnes en åpen serie?
6. **«Normal» fylling.** Skriptene bruker en median av bare tidligere år. Vil du at regimemodellen tar i bruk det samme (README, åpen beslutning 1)?
7. **Forsiden.** Er du enig i retningen: «Hva har endret seg?» med innsiktskort, rådata ut av forsiden, og ombygging først når de første resultatene finnes?
8. **Plassering av skriptene.** Jeg har foreslått `analysis/<navn>.py`, som skriver til `results/<navn>/`. Er det greit, eller vil du ha en annen mappe?
