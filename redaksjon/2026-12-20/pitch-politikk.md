# Pitcher fra politikk-journalisten, 2026-12-20

Grunnlag: oppdrag.md (ingen spesielt fokus), tekst og skjermbilder for alle seks sider, `docs/redaksjonelle-prinsipper.md` og de fire sammendragene i `library/summaries/`. Det finnes ingen tidligere `beslutning.md`, så ingenting her er allerede vedtatt eller avvist.

Kort vurdering: Siden har ingen tekst eller graf som utfordrer leseren på de omstridte spørsmålene (kabler/eksport, Norgespris, Statnetts vedtak). Hendelsesloggen har bare fire oppføringer, og to av dem (NordLink, NSL) er fra 2020–21. Biblioteket har allerede kildebelagte tall og sitater fra Statnett og NVE som ikke er brukt på siden. Dataene på siden (NO2, Tyskland, fyllingsgrad, vind) kan belyse «kablene og prisen» bare delvis. Prisområder utenom NO2, import/eksport, havvind mot kjernekraft og effekten av Norgespris kan de ikke belyse ennå (se «Hva dataene ikke kan svare på» nederst).

---

### Fire manglende vedtak i hendelsesloggen
- **Perspektiv:** politikk
- **Side:** Hendelser (og dermed ▾-markørene i tidsseriene)
- **Spørsmålet en leser stiller:** "Hva er det egentlig som har skjedd i nettet og i reglene siden 2020, og når?"
- **Forslag:** Legg til oppføringer i `data/events.yaml`, hver med dato, område, kategori (Kabler/Politikk) og kilde, og med beskrivelse som bare gjengir kilden. Alle finnes i sammendragene i biblioteket:
  1. Oktober 2024: flytbasert kapasitetsberegning innført i Norden (NVE-rapport 17/2026, s. 2, 11, 37). NVE skriver at «det er grunn til å tro» at den har økt handelskapasiteten (s. 38). Det skal gjengis som NVEs vurdering, ikke som fakta.
  2. Høsten 2025: Aurland–Sogndal satt i drift (NVE 17/2026 s. 30, 35; NVE Q3 2026 s. 4). Gjelder NO3/NO5, så den får områdemerket «NO3, NO5» og vises ikke på NO2-grafen.
  3. Slutten av april 2026: Statnett stanser reservasjoner til stort industriforbruk nord for Svartisen (NVE 17/2026 s. 31).
  4. 2026: Skagerrak 1 og 2 når teknisk levealder, og reinvestering vurderes (NVE 17/2026 s. 35; Statnett LMA s. 62).
  Hold utenfor loggen det som bare er antakelser eller scenarioer (for eksempel Skagerrak 3 rundt 2040).
- **Hvorfor:** Prinsippene ber om at viktige punkter står på grafen («flytbasert kobling» er nevnt som eksempel). I dag viser grafene fire markører, og leseren kan få inntrykk av at det bare har skjedd to ting siden 2021. Loggen blir mer nyttig både for dem som mener kablene betyr mye og for dem som mener nettkapasitet internt i Norge betyr mer, fordi begge typer vedtak er med.
- **Data som trengs:** finnes allerede (kilder står i biblioteket). Dagen for flytbasert (oktober 2024) og Aurland–Sogndal (høsten 2025) er ikke oppgitt nøyaktig i sammendragene. Hent eksakt dato fra Statnett eller NVE før oppføringen lages, ellers skriv bare måned.
- **Omfang:** liten (< 1 t)
- **Risiko:** Når flere markører kommer på grafene, kan leseren lese dem som forklaringer på prisbevegelser. Teksten «Om loggen» på Hendelser-siden sier allerede at en hendelse ikke betyr at den har påvirket prisen. Den setningen bør også stå under prisgrafene som har markører.

---

### «Kablene gjør strømmen dyr» – hva sier dataene, og hva sier partene?
- **Perspektiv:** politikk
- **Side:** Pris og regimer, ny seksjon under grafen «Prisforskjellen mellom NO2 og Tyskland» og scatterplottet «Pris og fyllingsgrad». Kort lenke fra Kontinentet.
- **Spørsmålet en leser stiller:** "Er det kablene som gjør at strømmen er dyr hos oss?"
- **Forslag:** Legg en toradet boks «Påstand og data» under de to eksisterende grafene. Raden for hver påstand har tre deler: påstanden, hva siden kan vise, og hva siden ikke kan vise.
  - **Påstand A: «Kablene har koblet oss til europeiske priser».** Siden kan vise grafen NO2 minus Tyskland (månedssnitt, 2016–) og scatterplottet der korrelasjonen mellom fyllingsgrad og prisforskjell er −0,39 før kablene (2015–2020) og −0,06 etter (2021–). Det kan leses som at NO2-prisen i mindre grad enn før henger sammen med fyllingsgraden relativt til Tyskland. Siden kan ikke vise hva prisen hadde vært uten kablene, og endringen i korrelasjon er ikke en effekt av kablene (siden sier allerede at begge kan påvirkes av været).
  - **Påstand B: «Kablene gir inntekter og forsyningssikkerhet».** Statnett LMA oppgir flaskehalsinntekter på rundt 150 mrd. NOK i nåverdi til 2060 og samfunnsøkonomisk nytte på rundt 10 mrd. NOK per år (s. 88, Medium-Basis). Statnett (11.12.) skriver at utveksling er nødvendig for forsyningssikkerhet i tørre år. Dette er modellresultater og påstander fra Statnett, ikke målinger.
  - **Til begge:** Statnett LMA (s. 86): norske snittpriser stiger i simuleringene når kapasiteten mot utlandet reduseres, men i våtår er virkningen motsatt. Statnett oppgir selv at modellene overdriver prisforskjeller og flaskehalsinntekter (s. 90). NVE Q3 2026 (s. 4) beskriver at prisnivået i sør nærmet seg kontinentet med svakere ressurssituasjon og lavere nettoeksport. Siden skal gjengi dette med sidetall og styrke (A/B/C etter `bibliotekprinsipper.md`), uten «skyldes».
  Vis også tallene fra de to eksisterende grafene i tall: for eksempel hvor mange måneder i 2021– NO2 lå over Tyskland, og hvor mange under (regnes ut fra prisdataene vi allerede har).
- **Hvorfor:** Dette er den mest brukte påstanden i debatten, og siden har allerede datagrunnlaget for halve svaret. Leseren får se at begge sider har egne tall, og at ingen av dem er målt mot et scenario uten kabler.
- **Data som trengs:** finnes allerede (NO2 og DE-priser, fyllingsgrad, sammendragene). Ukentlig flytdata og kapasitet per kabel krever ENTSO-E, og ville gjort svaret skarpere (planlagt).
- **Omfang:** middels (en kveld)
- **Risiko:** Høy. Boksen kan oppfattes som at siden vurderer hvilken side som har rett. Hold den til strukturen «påstand, hva vi kan vise, hva vi ikke kan vise», og legg Statnetts modellforbehold like synlig som tallene. Teksten skal gå gjennom kildeleseren og kobleren for sitatene, og August må godkjenne den før publisering. Dataene dekker kun NO2, og bør ikke generaliseres til alle prisområder.

---

### Kabelkapasitet: hva er vedtatt og hva er målt
- **Perspektiv:** data
- **Side:** Kontinentet (ny liten boks øverst), og forsiden som lenke
- **Spørsmålet en leser stiller:** "Hvor mye strøm kan faktisk gå ut og inn, og har det endret seg?"
- **Forslag:** En liten tabell «Kabler fra Sør-Norge», med kolonnene kabel, teknisk kapasitet (MW), dagens begrensning, kilde. Innholdet starter med det biblioteket allerede har: samlet 5 300 MW likestrøm mot Danmark, Tyskland, Nederland og Storbritannia (Statnett LMA s. 62), NordLink 1 400 MW (events.yaml), North Sea Link teknisk 1 400 MW og eksport begrenset til 1 100 MW fra 13. desember (Statnett 11.12.2026). Under tabellen to avsnitt med Statnetts begrunnelse og NVEs tall side om side:
  - Statnett: begrensningen følger lisensens krav om symmetri, og Statnett viser til britiske restriksjoner gjennom høsten.
  - Statnett om hensikten: best mulig utnyttelse av kablene og dialog med NESO.
  - NVE Q3: kabelen mot Nederland var ute store deler av kvartalet, og vedlikehold ga redusert kapasitet mot Danmark, Tyskland og Storbritannia. Dokumentet oppgir ikke MW.
  Skriv eksplisitt hva siden ikke viser: effekten på pris eller flyt av 1 100 MW-vedtaket. Statnett sier selv at størrelsen vurderes månedlig, så oppføringen må ha «sist sjekket»-dato.
- **Hvorfor:** Statnetts kapasitetsvedtak er ferskt (11. desember), og leseren ser det i dag bare som én linje i hendelsesloggen. Tabellen svarer på spørsmål 3 og 4 i prinsippene (hvor tett koblet er vi, hva skjer når kapasiteten endres) uten å påstå noe om pris.
- **Data som trengs:** finnes allerede for MW og begrunnelse. Faktisk flyt og utnyttelse per kabel krever ENTSO-E (planlagt). Britiske priser mangler åpen kilde, som siden allerede opplyser om.
- **Omfang:** liten (< 1 t) for tabellen. Må oppdateres manuelt når Statnett gjør den månedlige vurderingen.
- **Risiko:** MW-tallene må ha dato og kilde, ellers blir tabellen gammel og misvisende. Unngå å sette «1 100 MW» og pris i samme graf før vi har flytdata.

---

### Norgespris og spot: hva kostet det, og hva skjer ved nyttår?
- **Perspektiv:** forbruker / politikk
- **Side:** Ny side eller seksjon under Pris og regimer («Norgespris og strømstøtte»)
- **Spørsmålet en leser stiller:** "Lønte det seg å velge Norgespris, og hva skjer etter 31. desember?"
- **Forslag:** En enkel sammenligning med to tall per område, ikke noe vurderende: estimert strømkostnad for en husholdning på 20 000 kWh per kvartal med spotavtale (inkl. strømstøtte) mot med Norgespris. NVE Q3 2026 (s. 5, 29) gir for NO2 5 182 kr mot 3 750 kr, NO1 5 166 mot 3 744, NO5 5 208 mot 3 739, NO3 5 002 mot 3 725 og NO4 2 217 mot 2 747. Norgespris ga lavere kostnad i alle områder unntatt NO4. Legg til linjen fra hendelsesloggen: 40 øre/kWh uten mva, innført 1. oktober 2025, gjelder til 31. desember 2026. Vis så NO2 dagspris omregnet til øre/kWh sammen med 40-øresnivået som en horisontal referanselinje på prisgrafen «Siste 30 dager», slik at leseren ser avstanden. Omregningen trenger kurs EUR/NOK (Norges Bank) og mva-regel; forklar omregningen én gang.
  Under: «Dette kan ikke dataene svare på»: hva som skjer etter 31. desember (ingen kilde i biblioteket, må hentes fra Regjeringen/OED før noe skrives), om Norgespris har endret forbruket (NVE 17/2026 s. 22 sier at virkningen ikke er tatt hensyn til i framskrivningene), og hva ordningen koster staten. Tall for den siste delen krever en kilde fra Regjeringen eller Finansdepartementet.
- **Hvorfor:** Norgespris er en av de mest omdiskuterte ordningene, og utløper om elleve dager. Leseren kan sammenligne eget valg mot et kjent beløp i kroner, som prinsippene ber om. Siden tar ikke stilling til om ordningen er god politikk, bare hva et fast tilbud ville kostet mot spot i en kvartalsperiode.
- **Data som trengs:** NVE-tallene finnes i biblioteket (Q3 2026 er det som er publisert). Egen utregning for Q4 for NO2 kan gjøres fra prisdataene vi har, men for NO1 og NO3–NO5 må vi vente på ENTSO-E (lisens). Status etter nyttår: trenger kilde fra Regjeringen.
- **Omfang:** middels (en kveld). Tallsammenligningen alene er liten (< 1 t) hvis den lages som en tabell uten graf.
- **Risiko:** Høy. Estimatene bygger på en forbruksprofil og er ikke faktiske kostnader (NVE s. 29), og Q3 er sommerkvartalet. Et enkelt kvartal viser ikke hva som lønner seg over et helt år. Det må stå i klartekst. Ikke bruk ordet «tap» eller «spart». Hvis det legges inn for Q4 senere, må forbruksprofilen forklares.

---

### «Vi eksporterer for mye?» – nettoeksport satt ved siden av ressurssituasjonen
- **Perspektiv:** politikk / data
- **Side:** Fyllingsgrad, ny seksjon under hovedgrafen (eller egen side «Eksport», når ENTSO-E er på plass)
- **Spørsmålet en leser stiller:** "Sender vi for mye kraft ut av landet, særlig når magasinene er lave?"
- **Forslag:** Fase 1, uten nye data: en liten tabell med publiserte kvartalstall fra NVE: nettoeksport Norge Q3 2026 2,2 TWh mot 5,4 TWh Q3 2025, og per område Q3 2026 (NO1 −3,0, NO2 +1,0, NO3 −1,3, NO4 +2,8, NO5 +2,8 TWh), samt 2025: 23 TWh overskudd (NVE 17/2026). Ved siden av ligger fyllingsgraden (siden viser 59,5 % i uke 50, −13,5 pp fra normalen). Fase 2 (ENTSO-E): ukentlig nettoeksport som linje under fyllingsgradgrafen, med samme tidsakse.
  Vis begge sidene med egne tall og sitater:
  - Bekymringen: Lav fylling og lite tilsig i sør gjennom 2026, og at norske priser da nærmer seg kontinentet (NVE Q3 s. 2–4).
  - Motargumentet: NVE og Statnett skriver at nettoutvekslingen tilpasses ressurssituasjonen (Statnett LMA s. 9) og at nettoeksporten gikk ned 3,2 TWh i Q3 sammenlignet med året før, med flere uker nær balansert utveksling eller nettoimport (NVE Q3 s. 3). Det er forskjellig fra påstanden om at eksporten holder uendret.
  Under: hva grafen ikke viser: om eksporten er «for mye» er et verdispørsmål, og dataene sier ikke hva som hadde skjedd ved lavere eksport. Statnett LMA (s. 86) gir et simulert svar, men med forbehold fra Statnett selv.
- **Hvorfor:** «Vi eksporterer for mye» er en påstand som kan sjekkes mot tall om volum, ikke bare priser. Siden forklarer at magasinene og eksporten henger sammen, uten å si at ene fører til det andre.
- **Data som trengs:** Fase 1 finnes allerede i sammendragene (foreløpige tall fra ENTSO-E via NVE). Fase 2 trenger nettoutveksling per prisområde fra ENTSO-E Transparency Platform (planlagt, ligger bak «kommer»-notene på siden).
- **Omfang:** liten for fase 1 (tabell), stor for fase 2 (ny datakilde, test, graf)
- **Risiko:** NVE-tallene er foreløpige og kan avvike fra SSB (NVE s. 2–5). NO1 og NO3 hadde nettoimport i Q3, som kan overraske, og må forklares som «sum over kvartalet». Ikke bruk tall for 2025 og 2026 i samme graf uten å si at de er fra ulike publikasjoner.

---

## Hva dataene ikke kan svare på (for redaktøren)
- **Prisområder:** NO1 og NO3–NO5 er ikke publiserbare før ENTSO-E er på plass. Alt om «nord mot sør» må vente, selv om NVE gir tall (NO4 23 øre mot 124–133 i sør i Q3) som kan siteres med kilde.
- **Havvind mot kjernekraft:** Det finnes ingen kostnads- eller produksjonsdata på siden, og NVE 17/2026 (s. 28) sier lite ny vindkraft er ventet frem mot 2030. Vi har ikke data til en balansert pitch om dette nå. Det trengs minst en kilde på kostnader og scenarioer (for eksempel NVE Langsiktig kraftmarkedsanalyse eller en kjernekraftutredning) i biblioteket.
- **Effekten av 1 100 MW-vedtaket:** Det kan ikke måles før flytdata (ENTSO-E) og britiske priser finnes.

Hvis redaktøren bare velger én av mine, bør det være nr. 2, fordi «kablene gjør strømmen dyr» er den mest sentrale påstanden i debatten, siden allerede har halve datagrunnlaget i NO2-grafene, og en boks som viser både hva dataene kan og ikke kan si, gir leseren mest uten at siden tar parti.
