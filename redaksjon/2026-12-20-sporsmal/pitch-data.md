# Pitch: datajournalist og metodekritiker (spørsmålsmøtet 2026-12-20)

## Hva jeg har lest

- `redaksjon/2026-12-20-sporsmal/oppdrag.md` (fullt)
- `docs/redaksjonelle-prinsipper.md` og `docs/bibliotekprinsipper.md` (fullt)
- `data/events.yaml` (fullt, 4 hendelser: NordLink 2020-12-09, NSL 2021-10-01, Norgespris 2025-10-01, NSL-begrensning 2026-12-13)
- `models/price_regimes/README.md` (fullt)
- `library/summaries/statnett-2026-10-19-langsiktig-markedsanalyse-2026-2060.md` og `nve-2026-10-26-kraftsituasjonen-2026q3.md` (fullt)
- Jeg har bare sett filnavnene i `data/processed/` (daglige og timesvise priser 2015–2026, `nve_reservoir.parquet`, vær 1991–2026). Jeg har ikke åpnet parquet-filene, så alt jeg sier om dataene bygger på `oppdrag.md` og modell-README. Alle tall under som «modellen fant» er hentet fra README, ikke regnet av meg.
- Jeg har ikke lest skjermbilder, sidetekster eller de to andre sammendragene (NVE 2025–2030, Statnett NSL-kapasitet). Jeg har ikke lest noen `beslutning.md`. Møtet ber ikke om endringer av sider, så det er ikke et problem her.

## Det jeg mener er ærlig besvarbart, før spørsmålene

August spør «hvorfor har prisene endret seg». Med dataene vi har, må jeg være tydelig på hva en modell kan og ikke kan skille.

1. **Tre forklaringer faller sammen i tid.** NordLink (des. 2020), NSL (okt. 2021) og gasskrisen (høsten 2021 → 2022) ligger innenfor ca. ti måneder. Én tidsserie for NO2 gir da ikke nok variasjon til å skille effekten av kabler fra effekten av gasspris. Det hjelper ikke å ha en bedre modell, fordi designet mangler variasjon. Det vi kan estimere er *når* koblingen mellom NO2 og Tyskland endret seg, og *hvor mye* av prisnivået som henger sammen med tysk pris. Hvorfor tysk pris ble høy, er et eget spørsmål.
2. **Ingen kontrollgruppe.** Alle naboer (DK1, SE4, NL, DE) er koblet til Europa fra før. NO3/NO4 er det nærmeste vi har til «ukoblet Norge», men prisene for dem kan ikke publiseres fra Energy-Charts og venter på ENTSO-E. Uten dem blir kontrafaktisk «NO2 uten kablene» i praksis en modellantakelse, ikke en måling.
3. **Tysk pris er en mediator, ikke en uavhengig forklaring.** «Tysk pris forklarer X % av NO2» sier at NO2 følger Tyskland. Det sier ikke hvorfor Tyskland ble dyrt, og det sier heller ikke at kablene er årsaken til koblingen. Dette må stå eksplisitt i all tekst.
4. **Små utvalg.** Det er ett regimeskifte, to kabler og én gasskrise. Alt som ligner «effekt av kabel» har effektivt n = 2. Posterior-intervallene må vise det, og regimemodellen alene viser det ikke (K = 3 ble valgt på prediksjon, og README rapporterer at kjeder sitter fast i lokale moduser).
5. **Regimene er etiketter fra modellen, ikke observasjoner.** README sier at regime 0 → 1 faller i 2020–21, men at modellen ikke sier hvilken av hendelsene som forklarer det. Vi bør ikke bygge en historie på regimenavn («rolig», «stresset») uten en enklere, modellfri bekreftelse. Flere av pitchene under er derfor laget slik at de har en modellfri versjon først.

Siden Statnett-sammendraget (s. 86) sier at kapasitet mot utlandet gir høyere priser i snitt men lavere i våtår, er heterogenitet etter hydrologi den mest interessante testen vi kan gjøre mot en kildepåstand. Det er styrke B-materiale, ikke A.

---

## Spørsmål vi kan svare på nå

### 1. Hvor ofte har Sør-Norge hatt samme pris som utlandet?

- **Spørsmålet:** «Hvor ofte følger strømprisen her prisen i Tyskland, England og Danmark, og har det endret seg?»
- **Innsikten vi håper å finne:** «I 2016–2019 hadde NO2 samme pris som DE i X % av timene. I 2023–2026 er andelen Y %.» Kan også splittes per nabo (DE, NL, DK1, SE4) og gi et mål på hvilke naboer NO2 faktisk deler pris med.
- **Tidshorisont:** 2015–2026 (alt vi har). Årlig og rullerende 90 dager.
- **Data:** Finnes. Timepriser for NO2, DE, NL, DK1, SE4. Aggregér kvartersverdier fra okt. 2025 til time, ellers blir andelene ikke sammenlignbare over strukturbruddet. Husk at DE før 30.09.2018 er DE-AT, og at det kan løfte andelen kunstig på den siden av skillet.
- **Analyse:** Ren telling, ingen modell. «Lik pris» defineres som |ΔP| < 0,01 EUR/MWh (eller 0,5 for å tåle avrunding), og følsomheten for terskelen rapporteres. Usikkerhet: binomialintervall per år, eller bootstrap over uker for å ta hensyn til autokorrelasjon (timer innen samme døgn er ikke uavhengige).
- **Hva den kan og ikke kan:** Lik pris betyr at kabelen ikke er flaskehals i den timen, og at prisområdene oppfører seg som ett marked. Det betyr ikke at kablene *forårsaker* høye priser, og det forteller ikke hvilken vei strømmen går (det krever ENTSO-E). Måler kobling, ikke effekt.
- **Hvorfor viktig:** Det mest konkrete og etterprøvbare svaret på «hvor tett er vi koblet til Europa, og har det endret seg?» (spørsmål 3 i prinsippene). Ingen modellantakelser, og bør derfor stå først for lesere som ikke stoler på modeller.
- **Gjennomførbarhet:** Nå. Liten (under en time å regne, en kveld å publisere pent).
- **Graf:** Stablet område per år (andel timer lik pris med hver nabo) med hendelsesmarkører, og under det én rad per nabo som små multipler med felles x-akse. Ikke en 12-årig timeserie. Direkte etiketter på båndene.

### 2. Når ble Sør-Norge en del av det europeiske prisbildet, og hang det sammen med kablene?

- **Spørsmålet:** «Hvorfor følger strømprisen i Sør-Norge plutselig Tyskland?»
- **Innsikten vi håper å finne:** «Koblingen mellom NO2 og DE (målt som hvor mye en prisendring i Tyskland slår gjennom på samme dag) var ca. a i 2015–2019 og ca. b fra 2022. Overgangen er plassert i tid til [dato, 90 % intervall], som ligger [før/mellom/etter] kabelåpningene.» Usikkerheten i overgangsdatoen er selve innsikten.
- **Tidshorisont:** 2015–2026. Helst også 2010–2014 (se spørsmål 7).
- **Data:** Finnes (pris NO2, DE, fyllingsgrad). Hendelsesdatoer fra `events.yaml`. Kapasitet over tid (MW per kabel) mangler som tidsserie, bare åpningsdatoer og kapasitetstall fra Statnett (NSL 700 → 1400 MW i prøveperioden). Gasspris er en konfunderende variabel som mangler (se 6).
- **Analyse:** To nivåer, i den rekkefølgen.
  1. Modellfritt: rullerende regresjon av Δasinh(P_NO2) på Δasinh(P_DE) i 180-dagers vinduer, kontrollert for fyllingsgrad og ukedag, med bånd.
  2. Modell: state-space med tidsvarierende gjennomslagskoeffisient (random walk), og et eksplisitt endringspunkt-alternativ. Det gir en posterior for *når* og *hvor brått*. Det passer med AR(1)-formen i v2 og med README sin åpne beslutning 4 (feilkorreksjon). Dette er Augusts domene, så jeg foreslår det som en spesifikasjon å diskutere, ikke noe som skal endres i `models/`.
- **Hva den kan og ikke kan:** Kan datere bruddet og si om det er brått (kabeltrinn) eller gradvis (marked/gass). Kan *ikke* skille NordLink, NSL og gasskrisen fra hverandre hvis de overlapper i posterioren. Hvis posterioren peker på et tidspunkt *før* 2020-12, er det et reelt funn mot kabelhistorien. Hvis den overlapper alle tre, er ærlig svar at dataene ikke avgjør. Pass på at lav kobling i 2015–2019 kan skyldes at tysk pris var stabil og lav (lite signal i x), ikke at koblingen var svak. Test dette ved å sammenligne med dager der DE faktisk beveget seg mye. Dette er en identifikasjonsfelle jeg vil at modellen eksplisitt adresserer.
- **Hvorfor viktig:** Hovedspørsmålet i oppdraget. Gir en lesbar historie med usikkerhet: «koblingen økte rundt dette tidspunktet, og tre ting skjedde samtidig».
- **Gjennomførbarhet:** Nå for steg 1 (middels, en kveld). Steg 2 er middels til stor og krever Augusts beslutning om spesifikasjon.
- **Graf:** Stablede paneler med felles tidsakse: øverst DE- og NO2-pris (glattet, to linjer), midten koblingskoeffisient med 90 % bånd, nederst posterior for endringsdato som en tett fordeling med hendelsesmarkørene tegnet gjennom alle tre. Ikke en dobbel y-akse.

### 3. Er det vannet eller Tyskland som bestemmer prisen, og skifter det med fyllingsgraden?

- **Spørsmålet:** «Når magasinene er tomme, følger prisen Europa. Stemmer det, og gjaldt det også før kablene?»
- **Innsikten vi håper å finne:** «Når fyllingsgraden ligger under normalen, slår en prisendring i Tyskland gjennom med ca. a. Når den ligger over, ca. b. Forskjellen var mindre/større før 2021.» Et vilkårsbetinget svar er mer informativt enn et snitt.
- **Tidshorisont:** 2015–2026. Fyllingsgrad finnes fra 1995, så vi kan beregne normalen fra bare tidligere år (README åpen beslutning 1: NVEs median kikker fremover for tidlige år, og det må rettes før vi sammenligner perioder).
- **Data:** Finnes. NVE-fylling, pris NO2/DE. Tilsig (NVE, åpen, antatt NLOD) ville bedre skilt «lite vann nå» fra «lite vann i vente» og er en mulig utvidelse.
- **Analyse:** Interaksjon DE × fyllingsavvik i den tidsvarierende modellen fra 2, og også per sesong, siden fylling er sterkt sesongstyrt og lett konfunderes med vinter (høyt forbruk, høy DE-pris). Modellfri sjekk: del dagene i terciler av fyllingsavvik og estimer gjennomslaget per tercil og per periode. Kan sammenlignes mot Statnett s. 86 (kapasitetsreduksjon gir høyere pris i snitt, men lavere i våtår): vi tester om *våtårsmønsteret* finnes i historien, uten å teste kapasiteten.
- **Hva den kan og ikke kan:** Kan vise at kobling er ujevn og avhenger av hydrologisk tilstand. Kan ikke gi en årsakssetning om kabler, siden vi ikke observerer kapasitet eller flyt. Fylling og sesong er sterkt korrelert, så uten sesongkontroll er resultatet misvisende. Fyllingsavvik er også i seg selv en konsekvens av tidligere eksport og pris (omvendt kausalitet over uker), så koeffisienten er en betinget sammenheng.
- **Hvorfor viktig:** Prinsippenes spørsmål 2 og 4 (hvor mye betyr vannet, hva betyr kablene) med ett og samme utsagn. Kan også gi leseren en forklaring på hvorfor 2026, med lav fylling, ser annerledes ut enn 2019.
- **Gjennomførbarhet:** Nå. Middels (bygger på 2).
- **Graf:** Små multipler: ett panel per periodeblokk (f.eks. 2015–2019, 2020–2022, 2023–2026), x = tysk prisendring, y = NO2-prisendring, tre farger for fylling i terciler, med regresjonslinje og bånd. Forklaringen sitter på selve linjene. Alternativ: slope chart av gjennomslaget (lav mot høy fylling) per periode.

### 4. Når er Sør-Norge billig selv om Tyskland er dyrt?

- **Spørsmålet:** «Hvilke dager slipper vi unna de tyske prisene?»
- **Innsikten vi håper å finne:** «Av dagene med tysk pris over X, var NO2 under halvparten i Y % i 2019 og Z % i 2025. Dagene kjennetegnes av [helg / høy fylling / mye vind i Nord-Tyskland / varme].»
- **Tidshorisont:** 2015–2026.
- **Data:** Finnes (pris NO2, DE, fyllingsgrad, kalender, vind i Nord-Tyskland og temperatur fra Open-Meteo). Merk: vinddata er forklaringsvariabel her, ikke en graf på forsiden. Dette er det eneste stedet jeg ville brukt den.
- **Analyse:** Definér «avkobling» modellfritt som forholdet NO2/DE under en terskel (README: regime 2 har median 0,54, så terskel 0,6 ligner). Logistisk regresjon med år-faste effekter, eller en Bayesiansk hierarkisk variant med årsvarierende koeffisienter. Regime 2 sin glatte sannsynlighet kan brukes som sjekk, men ikke som definisjon (modellavhengig, kjedene sitter fast). Rapportér sannsynlighetsendring, ikke «årsak».
- **Hva den kan og ikke kan:** Kan beskrive hva som henger sammen med avkobling og hvor stor variasjonen er. Kan ikke si at vind *skaper* avkobling (vind i Nord-Tyskland senker DE-prisen og *reduserer* forholdet NO2/DE ved fast NO2). Pass på at forholdet er mekanisk avhengig av nevneren, så en dag med lav DE gir lett «høy ratio» uten at noe skjer i Norge. Bruk differansen i øre og forholdet side om side.
- **Hvorfor viktig:** «Når er strømmen billig hos oss?» er et leserspørsmål med praktisk verdi. Svaret er også en test av om Norge fortsatt har en egen prisdynamikk eller er helt integrert.
- **Gjennomførbarhet:** Nå. Middels.
- **Graf:** Kalendervarmekart: én rad per år, én kolonne per dag i året, farge = NO2/DE-forholdet (divergerende palett med 1 som midtpunkt). Lar leseren se 12 år på en skjerm og lese ut at avkoblingsdagene endrer mønster. Under det en liten søylegraf med andelen avkoblingsdager per år. Ikke gjør dette til et linjediagram.

### 5. Har døgnet endret seg: er det billigere midt på dagen og dyrere om kvelden enn før?

- **Spørsmålet:** «Når på dagen er strømmen dyrest, og har det endret seg siden 2015?»
- **Innsikten vi håper å finne:** «Forskjellen mellom dagens dyreste og billigste time i NO2 har økt fra X til Y EUR/MWh, og økningen er konsentrert til [sommer/vinter].» Og: «Antall timer med negativ pris i DE/NL/DK1 økte fra a til b, og i NO2 fra c til d.»
- **Tidshorisont:** 2015–2026.
- **Data:** Finnes (timepriser, kvarter fra okt. 2025 aggregeres til time). For å si noe om *hvorfor* (sol, vind, magasinstyring) trengs produksjon per type og flyt fra ENTSO-E (mangler, venter på nøkkel). Solproduksjon kan i mellomtiden komme fra Open-Meteo straling (CC BY 4.0, ikke sjekket om vi allerede har den hentet).
- **Analyse:** Beskrivende først: gjennomsnittlig døgnprofil per år og måned, mål på intradagspenn. Så en enkel regresjon av spennet på år, måned og DE-nivå, slik at økt spenn ikke bare er økt prisnivå. Spennet skaleres med dagsnitt (relativt spenn) i tillegg til absolutt.
- **Hva den kan og ikke kan:** Kan vise at profilen har endret seg og sammenligne NO2 mot naboer. Kan ikke tilskrive endringen til sol, batterier eller vannkraftstyring uten produksjons- og flytdata. Pass på at overgangen til 15-minutters oppløsning kan endre målene hvis man ikke aggregerer likt.
- **Hvorfor viktig:** Handler om *når* man bruker strøm, ikke bare hva den koster i snitt. Kobler til Statnetts påstand (s. 66) om vedvarende høye prisforskjeller time for time, uten å teste den.
- **Gjennomførbarhet:** Nå for beskrivelsen (middels), ny data for forklaringen.
- **Graf:** Varmekart med time på y og år på x (farge = timens avvik fra døgnsnittet), ett panel for NO2 og ett for DE, felles fargeskala. Ikke 24 linjer.

---

## Spørsmål som krever nye data

### 6. Hvor mye av prisnivået følger gassprisen, i Tyskland og i Sør-Norge?

- **Spørsmålet:** «Er det gassen som har gjort strømmen dyr, og følger Sør-Norge gassen eller bare Tyskland?»
- **Innsikten vi håper å finne:** «Variasjonen i månedlig DE-pris forklares til X % av gassprisen i 2015–2019 og Y % i 2021–2026. For NO2 er tilsvarende tall a og b.» Og: «I Z % av månedene lå NO2 nær det en gasskraftverk-kostnad ville gitt.»
- **Tidshorisont:** 2015–2026, månedlig.
- **Data:** **Mangler.** TTF er ikke åpen (ICE). Åpne alternativer jeg *antar* finnes, uten å ha sjekket lisens eller dekning: Verdensbankens «Pink Sheet» har månedlig europeisk naturgasspris (anta CC BY 4.0, må sjekkes) og Eurostats månedlige gasspriser. For CO2: Embers karbonpris-tracker (anta CC BY 4.0, må sjekkes) eller ECB/Eurostat-serier. NVE-sammendraget har termin- og kvotepriser i kr for Q3 2026, men bare ett kvartal, ikke en historie. Dagsoppløsning er ikke åpent tilgjengelig, så analysen blir månedlig (ca. 140 punkter).
- **Analyse:** Regresjon av asinh(pris) på log gasspris og CO2-pris med tidsvarierende koeffisient, og «marginalkostnad»-referanse (gass / virkningsgrad + CO2 × utslippsfaktor, der NVE oppgir 50 % virkningsgrad). Denne må kontrolleres for sesong og for at DE-prisen også styres av vind/sol, så bruk residualen mot gass, ikke «gass forklarer alt». Den eneste sammenligningen som hører hjemme ved siden av NVE og Statnett (A/B-språk): NVE s. 2–4 sier at gasspris og hetebølger løftet prisnivået, og Statnett s. 4 sier at gasskraft setter pris omtrent 40 % av tiden i Basis. Vi kan sjekke dem mot historiske data.
- **Hva den kan og ikke kan:** Kan si hvor stor del av *variasjonen* i månedspris som følger gass. Kan ikke skille gass fra CO2 når de beveger seg sammen (2021–22), og med bare ~140 månedspunkter og to regimer blir intervallene brede. Gass og strømpris påvirker hverandre via etterspørsel, så koeffisienten er ikke «effekt av gass».
- **Hvorfor viktig:** Uten gass er «hvorfor ble prisene så høye» ubesvart. Dette er den viktigste manglende variabelen i hele historien, og det mest konkrete datahullet å lukke.
- **Gjennomførbarhet:** Etter ny data. Middels å hente (en lisensavklaring og en ingest-modul), middels å analysere.
- **Graf:** Spredningsplott (gass × DE-pris, månedlig) med punktene fargelagt etter år, og en linje per periode, eller en indeksert linjegraf der gass, DE-pris og NO2-pris står på samme basis (2019 = 100) i tre stablede paneler med felles tidsakse. Ingen dobbel y-akse.

### 7. Hvordan ser dagens tørrår ut mot tidligere tørrår, før kablene?

- **Spørsmålet:** «Er et tørt år like dyrt nå som i 2003 og 2010, eller er noe annerledes?»
- **Innsikten vi håper å finne:** «Ved samme fyllingsgrad 1. oktober var gjennomsnittlig vinterpris i Sør-Norge X i 2003, Y i 2010 og Z i 2026, justert for [prisnivå].» Dette er den eneste måten vi får et reelt «før kablene»-sammenligningsgrunnlag.
- **Tidshorisont:** 2000–2026 (eller lengre).
- **Data:** Fylling finnes fra 1995. **Priser før 2015 mangler.** Åpne kilder jeg antar finnes og ikke har sjekket: SSBs månedlige/kvartalsvise kraftpriser (anta NLOD), NVEs egne historiske prisserier, Nord Pool-historikk (ikke bruk, lisens). Prisen er ikke prisområdeoppdelt før 2010-ish, så sammenligningen gjelder «Sør-Norge» grovt. Mulig tilleggsdata: tilsig fra NVE.
- **Analyse:** Én observasjon per år: fyllingsgrad ved start av vinter mot vinterpris, og et konfidensbånd rundt en enkel regresjon. Hierarkisk modell med år som enhet hvis vi får flere prisområder. Må kontrollere for at kontinentale priser og brensel har endret seg mellom 2003 og 2026 (ellers tolkes alt som kabelstruktur).
- **Hva den kan og ikke kan:** Kan vise at relasjonen fylling → pris har flyttet seg. n er ca. 25 år, så vi kan bare snakke om mønster, ikke effekter, og vi må vise alle punktene. Kan ikke skille kabler fra gass fra CO2-handel (innført 2005) fra at forbruk og produksjon har endret seg.
- **Hvorfor viktig:** Gir leseren et før/etter som er forståelig uten statistikk, og bygger det lange perspektivet August ber om. Passer med spørsmål 2 i prinsippene.
- **Gjennomførbarhet:** Etter ny data (SSB/NVE-priser). Middels. Lavt risikonivå hvis vi holder oss til beskrivelse.
- **Graf:** Spredningsplott med ett punkt per år, etiketter på punktene (2003, 2010, 2022, 2026), farge etter periode (før 2010 / 2010–2020 / etter 2020). Pilene mellom to nøkkelår er et alternativ til en slope chart. Ingen glatting, siden punktene er få.

### 8. Hva har kablene betydd for prisen? (Streng versjon)

- **Spørsmålet:** «Ville strømmen vært billigere uten kablene?»
- **Innsikten vi håper å finne:** Ikke et tall på kroner, men et *intervall* som er ærlig bredt: «Under antakelse A er effekten mellom a og b, under antakelse B mellom c og d.» Alternativt: «Dataene kan ikke avgjøre dette, og her er hvorfor.» Begge er gyldige utfall, og det andre er et funn.
- **Tidshorisont:** 2015–2026, helst fra 2010.
- **Data:** **Mangler.** Flyt og nettoeksport per kabel (ENTSO-E, nøkkel søkt, ikke mottatt). Priser for NO1, NO3–NO5 (ENTSO-E) som kontrollområder. Kapasitet per kabel over tid (Statnett, ENTSO-E). Gasspris (se 6).
- **Analyse:** To komplementære, med uttalte forutsetninger. (a) Dose-respons: pris NO2 mot nettoeksport og kapasitet, med instrumenter som tilsig, vind og temperatur (som flytter flyten uten å flytte prisen direkte, hvilket er et sterkt og sjekkbart krav). (b) Differanse-i-differanse mot NO3/NO4 (mindre kablet nord) rundt NordLink og NSL. (b) bryter sammen hvis NO3/NO4 også påvirkes av kablene via nettkoblingen sørover, noe NVE s. 4 tyder på (Aurland–Sogndal har gjort Midt-Norge likere sør). Statnetts egne simuleringer (s. 62, 86) kan stå som ekstern referanse, ikke som vår estimat, og de oppgir selv at de overdriver prisforskjeller (s. 90).
- **Hva den kan og ikke kan:** Selv med ENTSO-E kan den kanskje gi en intervallestimering. Den kan ikke gi en entydig kontrafaktisk uten at hydrologi og gasspris er håndtert, og designet har effektivt to kabler å lære av. Jeg anbefaler at vi *ikke* lover svar før vi har sett om instrumentene faktisk er sterke.
- **Hvorfor viktig:** Dette er det politisk ladede spørsmålet. Derfor bør vi vite på forhånd hva vi tåler å si, og vise Statnett-simuleringen og kritikere av kabler likt (bibliotekprinsippene: «Uenighet»).
- **Gjennomførbarhet:** Etter ENTSO-E-nøkkel. Stor. Ikke start før 6 og 2 er gjort.
- **Graf:** Tidslinje med nettoeksport og NO2/NO3-prisgap i to stablede paneler med felles akse og hendelsesmarkører, og et eget panel som viser *hele* intervallet av estimater under ulike antakelser (en «forest plot»: én rad per antakelse, med bånd). Ikke et enkelt tall med en pil.

---

## Prioritering

Alle tre bør bygges i denne rekkefølgen, siden hver gir grunnlag for neste:

1. **Nr. 2 (når ble Sør-Norge en del av europeisk pris).** Det mest direkte svaret på «hva har endret seg», og det er der en Bayesiansk modell faktisk gir noe en teller ikke: en posterior for endringstidspunktet. Og hvis den ikke avgjør mellom kabler og gass, er det et ærlig og interessant funn.
2. **Nr. 1 (andel timer med lik pris).** Billig, robust og modellfri. Gir leseren et konkret tall som står uten at man stoler på en modell, og gir en sjekk på nr. 2.
3. **Nr. 6 (gass).** Uten gass kan vi ikke si noe om *hvorfor*. Det trenger en åpen kilde (Verdensbanken eller Eurostat, lisens må sjekkes), og er det dataprosjektet som gir mest for innsatsen. Nr. 4 (avkoblingsdager) er neste valg hvis 6 stopper på lisens.

Hvis redaktøren bare velger én av mine, bør det være nr. 2, fordi det er det eneste spørsmålet som samtidig svarer på «hva har endret seg» med en tidsplassering og ærlig usikkerhet, og fordi det viser at tre forklaringer faller sammen i tid, uten at vi later som vi kan skille dem.
