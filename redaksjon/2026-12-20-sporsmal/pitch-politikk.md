# Spørsmål fra politisk og samfunnsperspektiv

*Journalist: politikk. Redaksjonsmøte 2026-12-20, andre møte (spørsmål, ikke sideendringer).*

## Hva jeg har lest
- `redaksjon/2026-12-20-sporsmal/oppdrag.md` (først og i sin helhet)
- `docs/redaksjonelle-prinsipper.md` (hele)
- `data/events.yaml` (hele, 4 hendelser)
- `models/price_regimes/README.md` (hele)
- `library/summaries/`: alle fire sammendrag, i sin helhet (NVE 2025–2030, NVE Q3 2026, Statnett langsiktig markedsanalyse 2026–2060, Statnett om NSL-kapasitet)
- Ikke lest: `docs/bibliotekprinsipper.md`, skjermbilder og sidetekster, tidligere `beslutning.md`, rådata i `data/` og `results/`. Alt jeg skriver om hva dataene viser, kommer fra README-en og sammendragene, ikke fra egne uttrekk. Ingenting under er testet mot dataene ennå.

## Utgangspunkt: hvilke påstander i debatten kan testes mot data over tid?

| Påstand i debatten | Kan testes mot data? | Hva som trengs |
|---|---|---|
| «Kablene gjør strømmen i Sør-Norge dyr» | Delvis. Vi kan måle om NO2 har blitt mer lik Tyskland etter kablene. Vi kan ikke isolere kabelen fra gassprisen og energikrisen uten gassdata. | Gass- og CO2-pris |
| «Norge eksporterer for mye» | Ikke nå. Det krever nettoeksport. | ENTSO-E |
| «Det er vannet/været som bestemmer prisen» | Ja, over hele 2015–2026 for NO2. | Finnes |
| «Det er Europa/gassen som bestemmer prisen» | Ja, med samme data. Gassprisen mangler for den rene gass-versjonen. | Finnes (delvis) |
| «Prisområdene har splittet landet» | Bare for NO2 nå. Nord–sør-gapet krever NO3–NO5. | ENTSO-E |
| «Kablene eksporterer prissvingninger» | Ja, med timedata. | Finnes |
| «Kablene gir staten/Statnett store inntekter» | Ikke nå. Flaskehalsinntekter krever flyt per kabel. | ENTSO-E |
| «Havvind er bedre enn kjernekraft» og lignende | Nei. Ingen historiske data kan teste det. Statnetts scenarioer er forutsetninger, ikke observasjoner. | Ikke aktuelt |
| Norgespris/strømstøtte | Utsatt etter Augusts beslutning. | – |

Reglene jeg følger: ingen spørsmål har «hvorfor»-svar som går lenger enn modellen tåler. Der datagrunnlaget bare gir samvariasjon, sier jeg det. Der partene har ulike påstander, står begge med egne tall.

---

# A. Spørsmål vi kan svare på nå

### 1. Har NO2 blitt mer lik Tyskland, og når skjedde det?
- **Spørsmålet:** «Henger strømprisen i Sør-Norge nå sammen med Tyskland på en måte den ikke gjorde før 2020?»
- **Innsikten vi håper å finne:** Et utsagn av typen «Fra og med [tidspunkt] følger endringer i NO2-prisen endringer i tysk pris omtrent [x] ganger sterkere enn før, når vi holder magasinfyllingen konstant», med usikkerhetsbånd rundt tidspunktet og styrken. Ikke forhåndsbestemt: svaret kan også bli at koblingen kom gradvis, eller at den kom før kablene.
- **Tidshorisont:** 2015-01 → i dag. Helst lenger tilbake for å dekke NorNed (2008) og Skagerrak 4 (2014), men det er ikke nødvendig for svaret.
- **Data:** Finnes: NO2, DE, NL, DK1 og SE4 daglig og per time; NVE-fylling; hendelseslogg (NordLink 2020-12, NSL 2021-10). Mangler: gass- og CO2-pris (se spørsmål 5). Kontrollserier DK1, NL og SE4 finnes allerede og er viktige (se under).
- **Analyse/modell:** Augusts regimemodell (v2, K = 3) finner allerede at «følger Tyskland»-regimet dominerer fra 2021. Det nye er å la koeffisienten på tysk pris variere i tid (state-space med tidsvarierende koeffisient), og å sammenligne med kontrollområder: hvis SE4 og DK1, som ikke fikk NordLink/NSL, endrer seg likt, peker det mot energikrisen. Hvis bare NO2 endrer seg, peker det mot kablene. Metoden kan skille «NO2 endret seg annerledes enn kontrollområdene» fra «ingen forskjell». Den kan ikke skille NordLink fra NSL fra gassprisen, fordi de skjer tett i tid (2020-12, 2021-10, krisen fra høsten 2021). Det må stå på siden.
- **Hvorfor viktig:** Dette er kjernen i den mest omstridte påstanden. De som mener kablene har dratt prisene opp, og de som mener kablene bare viser at Norge er en del av et felles marked og at nytten er stor (Statnetts egen vurdering: ca. 10 mrd. NOK per år i modellert samfunnsøkonomisk nytte, men Statnett skriver selv at modellene overdriver flaskehalsinntektene), får begge samme figur å argumentere ut fra.
- **Balanse:** Siden viser både det kabelkritikere peker på (kobling og prisnivå etter 2020) og det forsvarere peker på (koblingen finnes også i områder uten nye kabler, og kobling betyr også lavere priser i tørre år hvis Norge ellers ville hatt knapphet, jf. Statnett s. 86 om at virkningen er motsatt i våtår).
- **Gjennomførbarhet:** Nå. Middels (modellvariant må skrives; August eier modellen, så dette er et forslag til hans vurdering).

### 2. Samme magasinfylling, forskjellig pris: hva er det som har flyttet seg?
- **Spørsmålet:** «Da magasinene var like lave som i år, hva kostet strømmen den gangen?»
- **Innsikten vi håper å finne:** En tidsserie av «prisen NO2 ville hatt i et år med gitt fylling og gitt tysk pris», med bånd. Utsagn: «En like lav fylling som i 2026 hang i 2018 sammen med en NO2-pris på [x], i 2022 på [y]. Av forskjellen mellom 2018 og 2026 følger [andel] med tysk pris, resten er uforklart i modellen.»
- **Tidshorisont:** 2015 → i dag (fylling helt tilbake til 1995 finnes, og kan brukes til å vise at dagens lave fylling ikke er uvanlig i et historisk perspektiv).
- **Data:** Finnes: NO2-pris, tysk pris, NVE-fylling per område. Valgfritt: egen rullerende «normal» fylling (README, åpent punkt 1: NVEs 20-årsmedian ser inn i fremtiden for tidlige år).
- **Analyse/modell:** Samme modell som spørsmål 1, men presentert som betinget sammenligning: hold fylling fast, la tysk pris og periode variere. Kan vise hvor mye av prisforskjellen mellom år som følger med tysk pris, og hvor mye som er igjen. Kan ikke si hva som ligger i resten (nettbegrensninger, vind, forbruk, kabelkapasitet), siden de dataene mangler.
- **Hvorfor viktig:** To lag i debatten møtes her. Den ene siden sier at strømprisen i sør er et vannspørsmål, den andre at den er et Europa-spørsmål. NVE Q3 2026 beskriver at prisene i sør «nærmet seg prisnivået på kontinentet» med lav fylling. Dataene kan vise hvor mye av dette som er nytt etter 2020 og hvor mye som alltid har vært slik i tørre perioder.
- **Balanse:** Begge forklaringene får sitt eget tall. Siden skal ikke gi ett tall for «vann» og ett for «Europa» som summerer til 100 %, fordi de samvarierer (lav fylling gir mer import og tettere kobling).
- **Gjennomførbarhet:** Nå. Liten til middels (bygger på modellen; grafen er hovedarbeidet).

### 3. Har NO2 blitt mer volatilt gjennom døgnet, slik som Tyskland?
- **Spørsmålet:** «Svinger strømprisen i Sør-Norge mer gjennom døgnet nå enn før kablene?»
- **Innsikten vi håper å finne:** Utsagn av typen «Den gjennomsnittlige forskjellen mellom dagens dyreste og billigste time i NO2 var [x] i 2015–2019 og [y] i 2025, mot [a] og [b] i Tyskland», og om NO2 sin døgnprofil har fått tysk form (solkurve midt på dagen, topper morgen og kveld). Svaret kan også bli at NO2 fortsatt er mer stabil enn Tyskland (NVE s. 10 sier at vannkraften stabiliserer), men mindre stabil enn før.
- **Tidshorisont:** 2015 → i dag, per time. Fra okt. 2025 er oppløsningen 15 minutter og må aggregeres til timer for sammenlignbarhet.
- **Data:** Finnes: timepris for NO2, DE, NL, DK1, SE4. Kvartersopplosning fra okt. 2025 må håndteres.
- **Analyse/modell:** Beskrivende statistikk per år (daglig maks–min, standardavvik innen dagen, andel timer under 0 og over en terskel) og korrelasjon mellom NO2 og tyske timeprofiler per år. Kan vise at svingningene har blitt mer like. Kan ikke vise om det er kablene, solkraft i Europa eller flytbasert kobling (okt. 2024) som gjør det, uten flyt- og produksjonsdata. Vi nevner flytbasert-datoen som en kjent endring, uten å tilskrive den effekten.
- **Hvorfor viktig:** Det handler om to ting folk faktisk merker: at prisen midt på dagen og om kvelden er veldig forskjellig, og at prisene noen ganger er negative. Her har både «kablene eksporterer volatilitet»-siden og «vannkraft kan utnytte svingningene»-siden et poeng, og tallene kan vise begge: høyere svingning er et problem for forbrukere med timepris, og en inntektsmulighet for vannkraft som kan flytte produksjon.
- **Gjennomførbarhet:** Nå. Liten til middels. Ingen modell kreves.

### 4. (Liten, under en time) Hvor ofte er Sør-Norge billigere enn Tyskland, og har andelen endret seg?
- **Spørsmålet:** «Er strømmen hos oss egentlig billigere enn i Tyskland?»
- **Innsikten vi håper å finne:** Et enkelt utsagn per år: «I [år] var NO2 billigere enn Tyskland på [x] % av dagene, og prisen var i snitt [y] % av den tyske.» Kan vise at gapet var stort og stabilt før 2020, smalt inn og ble volatilt etter. README nevner et mediant NO2/DE-forhold på 0,54 i sjokkregimet, som antyder at gapet fortsatt kan være stort i enkelte perioder.
- **Tidshorisont:** 2015 → i dag, dagssnitt. Merk at DE før 30.09.2018 er DE-AT.
- **Data:** Finnes.
- **Analyse/modell:** Ingen modell. Andel dager og forholdstall per år, med fordeling (ikke bare snitt). Kan ikke si noe om årsaker. Kan vise om «billigere enn Tyskland» fortsatt stemmer, og for hvilke år det har gjort det.
- **Hvorfor viktig:** Både de som sier «vi har billig strøm å by på» og de som sier «vi har importert europeiske priser» kan lese av svaret direkte. Det er også det enkleste tallet å huske.
- **Balanse:** Samme figur støtter begge lesninger. Teksten skal ikke velge.
- **Gjennomførbarhet:** Nå. Liten (< 1 t).

# B. Spørsmål som krever nye data

### 5. Hvor mye av prisøkningen er gass og CO2, og hvor mye er alt annet?
- **Spørsmålet:** «Hvor mye av det som skjedde med strømprisen i 2021–2022 kom fra gassen, og hvor mye fra at Norge var koblet til?»
- **Innsikten vi håper å finne:** «Når vi tar hensyn til gass- og CO2-pris, forklarer tysk pris [x] % mindre av endringene i NO2 enn uten.» Dette er den spørsmålet som kan løsne opp i spørsmål 1: Hvis kontrollert for gass er koblingen like sterk etter 2021 som før, peker det mot en ny struktur. Hvis koblingen blir svakere, handler mye om gass.
- **Tidshorisont:** 2015 → i dag, helst månedlig eller daglig.
- **Data:** Mangler. Åpne kilder jeg foreslår, **ikke sjekket for lisens (antagelse)**: Verdensbankens månedlige «Pink Sheet» (europeisk naturgasspris, trolig CC BY 4.0), IMFs månedlige råvarepriser (lisens uklar), Ember for CO2-pris og europeisk elektrisitet (CC BY 4.0, men dekker kanskje ikke daglig kvotepris). Fra Open-Meteo har vi allerede tysk vind. Månedlige data er grove, men nok til en første beregning. NVE Q3 2026 oppgir terminpriser for gass og CO2, men bare for ett kvartal.
- **Analyse/modell:** Legg gass- og CO2-pris som kovariat i regimemodellen (August, README åpent punkt 6) eller en enkel regresjon på månedlige data. Kan skille «tysk pris» fra «gass» bare i den grad de ikke beveger seg likt, og gjør det ikke i 2022 da alt beveger seg likt. Svaret får derfor bred usikkerhet.
- **Hvorfor viktig:** Dette er forskjellen mellom «strømmen er dyr fordi vi er koblet til Europa» og «strømmen er dyr fordi gassen ble dyr». Uten gass kan siden ikke si noe ærlig om hvorfor. Både Statnett (s. 4: gass setter prisen i ca. 40 % av tiden i Basis, og er hovedusikkerheten) og NVE (s. 3 og 4 i Q3: gassprisen hevet nivået) peker selv på gass.
- **Gjennomførbarhet:** Etter ny data. Middels. Selve kilden er det første steget.

### 6. Har eksporten gått opp mens magasinene har gått ned?
- **Spørsmålet:** «Eksporterer vi mer kraft enn vi har råd til?»
- **Innsikten vi håper å finne:** To separate utsagn, uten å blande dem. (a) Hvordan har nettoeksport per år utviklet seg 2015–2026 mot fylling og tilsig, og har «eksport ved lav fylling» blitt mer eller mindre vanlig? (b) Hva sier modellen om hvordan prisen i NO2 endrer seg med nettoeksport, gitt fylling og tysk pris? NVE oppgir at 2025 hadde rekordhøyt overskudd (23 TWh), mens nettoeksporten i Q3 2026 falt med 3,2 TWh fra året før, og at flere uker hadde nettoimport. Begge deler passer inn.
- **Tidshorisont:** 2015 → i dag, uke eller måned. Årsdata (SSB/NVE) går langt tilbake og kan brukes til lang horisont (1990-tallet) på årsnivå.
- **Data:** Mangler: nettoeksport og flyt per kabel (ENTSO-E Transparency, nøkkel søkt om, ikke mottatt). Til årsnivå: SSB/NVE kraftbalanse (lisens ikke sjekket, **antagelse** om at den er åpen). Fylling finnes.
- **Analyse/modell:** Regresjon eller regimemodellen med nettoeksport som kovariat (allerede planlagt, README). Kan vise samvariasjon mellom eksport, fylling og pris. Kan ikke avgjøre hva «for mye» er: det er et politisk verdispørsmål. Vi viser bare hva som skjedde da eksporten var høy: hva fyllingen og prisen gjorde. Statnetts modell sier at eksporten tilpasses ressurssituasjonen fortløpende (s. 9), og at kapasitet er viktig for forsyningssikkerhet i tørre år. Det er en påstand om hvordan systemet er tenkt, ikke et funn, og må merkes slik.
- **Hvorfor viktig:** «Vi eksporterer for mye» er trolig den mest gjentatte påstanden i debatten. Den kan ikke besvares uten nettoeksport, men når den er på plass, kan siden vise hva som faktisk skjedde med fylling og pris i perioder med høy og lav eksport.
- **Balanse:** De som mener eksporten er for høy får sin tidsserie. De som mener eksport er rasjonell vannforvaltning (høy eksport når det er overskudd, import når det er knapphet) får sin: andel timer med import ved lav fylling, og andel med eksport ved høy.
- **Gjennomførbarhet:** Etter ny data (ENTSO-E). Middels. Årsdata kan gi en første versjon nå hvis kilden er åpen.

### 7. Har prisområdene gitt større forskjeller mellom nord og sør, og når?
- **Spørsmålet:** «Hvorfor betaler vi så forskjellig i NO1 og NO4?»
- **Innsikten vi håper å finne:** «Prisforskjellen mellom nord og sør var i gjennomsnitt [x] øre/kWh i 2015–2019 og [y] i 2025.» NVE oppgir 30–66 øre/kWh i 2025 mot 15–31 i 2024 (usikker avgrensning, se NVE-sammendragets lesernotater). Spørsmålet er om dette er et brudd eller en lang trend, og om gapet henger sammen med kraftoverskudd i nord, nettbegrensninger eller fylling. NVE gir selv disse forklaringene (s. 8 og 40); vi kan sjekke hvor mye av dem som kan sees i data.
- **Tidshorisont:** 2015 → i dag. Flytbasert kobling (okt. 2024) og oppgraderingen Sogndal–Aurland (høsten 2025) bør merkes som kjente endringer, uten tolkning.
- **Data:** Mangler for NO1 og NO3–NO5: ENTSO-E day-ahead (Energy-Charts kan ikke publiseres for disse). Fylling per område finnes.
- **Analyse/modell:** Beskrivende gap-statistikk per år, og en modell for gapet som funksjon av fylling i nord og sør (regresjon med strukturbrudd). Kan vise når gapet økte og hvor stort det er. Kan ikke skille nettbegrensninger fra kraftoverskudd uten flyt og kapasitet. NVEs tall for bidrag fra flaskehalser (s. 40) kan vises som kildens egne, ikke som vår beregning.
- **Hvorfor viktig:** Prisområder er en av de mest politiske sakene. Siden kan vise om forskjellene alltid har vært der eller har vokst, uten å ta stilling til om prisområdene bør beholdes.
- **Gjennomførbarhet:** Etter ny data (ENTSO-E). Middels.

---

## Hva dataene ikke kan svare på (bør stå på siden når vi publiserer)
- **Hva prisene hadde vært uten kablene.** Vi har ingen observasjon av Norge uten kabler i perioden. Det finnes bare en sammenligning med områder som ikke fikk dem, og den har sine egne forbehold.
- **Om eksporten er «riktig».** Det er et verdispørsmål. Data viser hva som skjedde, ikke hva som burde skjedd.
- **Havvind mot kjernekraft, og alle fremtidsspørsmål.** Statnetts og NVEs fremskrivinger er scenarioer med forutsetninger (f.eks. at kapasitet mot utlandet holder seg på dagens nivå, Statnett s. 62). De bør vises som kildens påstander, ikke som funn.
- **Hendelser som ikke er i loggen.** Loggen har bare fire hendelser, og mangler flere som en leser trenger for å tolke 2015–2026 (for eksempel flytbasert kobling okt. 2024, Skagerrak 4, russisk gass 2022 som NVE/Statnett nevner). Dette er utsatt etter Augusts beslutning. Jeg nevner det bare fordi spørsmål 1 og 7 avhenger av kjente datoer; kilder må finnes og sjekkes før de legges inn.

## Prioritering
1. **Spørsmål 1** (kobling NO2–Tyskland over tid). Det er kjernespørsmålet i debatten om kablene, kan svares nå, og modellen finnes allerede.
2. **Spørsmål 5** (gass og CO2 inn i bildet). Uten det kan siden ikke si noe ærlig om «hvorfor». Dette er den viktigste datakilden å skaffe, og den kan skaffes uten ENTSO-E.
3. **Spørsmål 4** (liten, rask) som første konkrete funn mens de andre bygges, fordi det gir et tall folk husker og kan brukes av begge sider.

Hvis redaktøren bare velger én av mine, bør det være nr. 1, fordi det er det eneste som tester den mest omstridte påstanden i debatten (kablene og prisene) mot data fra før og etter, kan besvares med data og modell vi allerede har, og med riktig kontrollgruppe gir et svar som kritikere og forsvarere av kablene begge må forholde seg til.
