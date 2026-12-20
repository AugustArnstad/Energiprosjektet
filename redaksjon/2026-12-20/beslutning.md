---
status: godkjent
---

# Redaksjonsmøte 2026-12-20

## Augusts beslutning (2026-12-20)

**Godkjent:** vedtak 2, 3 og 4. **På vent:** vedtak 5. **Ikke vedtatt:** vedtak 1 i denne formen.

- **Vedtak 1:** Enhetene skal *ikke* forklares (ingen «1 MWh = 1 000 kWh»-forklaring). Leseren kan forventes å kjenne øre/kWh og EUR/MWh. EUR er greit inntil videre. Øre/kWh med Norges Bank-kurs kan legges til hvis det går raskt. Persentilsetningen og den nye ingressen (punkt 4 og 5) er ikke tatt stilling til.
- **Vedtak 3:** Den rullerende korrelasjonen lages som et vanlig skript utenfor `models/`, ikke som en modell. 104 uker og blokker på ca. 10 uker er godtatt som utgangspunkt.
- **Vedtak 4:** Godkjent. Tolkning (ikke bekreftet av August): siden han vil «tenke mer på hendelseslogg senere», venter nettvedtak internt i Norge (Aurland–Sogndal, Svartisen) og energikrise-markøren. Flytbasert, kvartpriser (med offentlig kilde) og etikettene på markørene bygges nå.
- **Vedtak 5:** På vent. Fokuset er desktopversjonen, ikke mobil. Ærlighetsrettingen på Om-siden (punkt 6) er også på vent sammen med resten.

Svar på spørsmålene:
1. **Norgespris:** Vent. Ikke relevant akkurat nå.
2. **Valutakurs:** Norges Bank hvis det tar kort tid, ellers holder EUR inntil videre.
3. **Rullerende korrelasjon:** Et skript, ikke en modell.
4. **Regimemodellen:** Neste skritt er å publisere modellen, med gode visualiseringer fra den.
5. **«Påstand og data»:** August liker ideen. Påstandene må kunne knyttes ganske direkte til data.
6. **Hendelsesloggen:** Tenkes mer på senere.
7. **Journalistene:** Fokus på PC-versjonen, ikke mobil. Journalistene skal komme med forslag til hva vi vil ha på siden.
8. **Tekniske feil** (Plotly-CDN 403, MathJax/KaTeX-konflikt, favicon): Skal fikses.

*Første redaksjonsmøte. Ingen tidligere beslutninger. August har ikke oppgitt noe fokus. Grunnlag: `oppdrag.md`, fire pitcher, tekstfilene og alle tolv skjermbildene (desktop og mobil for seks sider), som jeg har sett gjennom selv. Jeg har også kontrollert påstander i pitchene mot `library/summaries/`.*

## Hovedinntrykk
Siden er ærlig og ryddig. Kildene og lisensene er forklart, forbeholdene er gode («en beskrivelse av dataene, ikke en forklaring», «Om loggen»), og fargene følger reglene. Det største problemet er at siden viser tall uten å oversette dem. Forsiden åpner med «174,2 EUR/MWh» uten kroner eller noe å sammenligne med, og ingen side har et spørsmål i ingressen bortsett fra fyllingsgrad og kontinentet. De to mest interessante funnene ligger gjemt. Det ene er at NO2 har mindre vann enn noen gang de siste 20 årene for uka, og det står bare i en tabellrad. Det andre er at sammenhengen mellom vann og prisforskjell mot Tyskland er svakere etter 2021, og det står i en bisetning under et punktdiagram. Der er funnet i tillegg merket «Før kablene / Etter kablene», som leses som en årsak siden ikke kan begrunne. På mobil dekker nedtrekksmenyer forklaringene, og aksetitler er kuttet.

### Mine egne funn per side (de viktigste)
- **Situasjonen nå:** (1) Prisen står bare i EUR/MWh, uten øre/kWh og uten noe å sammenligne med. (2) Kortene sier hva tallet er, ikke hva det betyr. NO2-funnet nevnes ikke. (3) Mobil: månedsnavnene står loddrett i vind- og temperaturgrafen.
- **Fyllingsgrad:** (1) «Under laveste» for NO2 står bare i tabellen. (2) Tabellen står foran hovedgrafen, og sjekklista sier at hovedgrafen skal stå øverst. (3) «Opptil halvannet år» er en påstand skrevet for hånd, ikke beregnet. Mobil: nedtrekksmenyen dekker «Normalt (median)» i forklaringen og «Alt»-knappen i avviksgrafen, og områdenavnene i tabellen brytes over tre linjer.
- **Pris og regimer:** (1) Mangler et spørsmål i ingressen, og «day-ahead» og «regimer» er ikke forklart. Enheten forklares først nederst. (2) «Før kablene / Etter kablene» antyder en årsak. Korrelasjonen har ingen usikkerhet og avhenger av hvor skillet settes. (3) Hendelsesmarkørene har ingen etiketter på grafen, så de vises bare ved hover. Mobil: nedtrekksmenyen ligger over forklaringen i «I år mot tidligere år», aksetittelen i punktdiagrammet er kuttet, og månedsnavnene står loddrett.
- **Kontinentet:** Fungerer greit, og forbeholdene er gode. Mobil: x-tittelen i punktdiagrammet er kuttet («(n»), og månedsnavnene står loddrett. Ellers ingen store problemer nå.
- **Hendelser:** Fire hendelser, og bare to av dem fra perioden 2022–2025, selv om biblioteket har kildebelagte datoer for flere. Ellers bra.
- **Om prosjektet:** ENTSO-E står som datakilde for «spotpriser, flyt mellom land, forbruk og produksjon» som om den var i bruk, og prinsippet om «den fullstendige modellen … lenger ned» stemmer ikke ennå, fordi ingen side har en modell. Dette er små, men reelle ærlighetsfeil.

### Kontroll av pitchene
- **Forbruker:** Skriver i innledningen at hen har sett mobilbildene for alle seks sider, og to linjer senere at hen ikke har sett fire av dem. Påstanden om at fargene for Nederland, DK1 og SE4 er «nesten usynlige» er en feillesing. De tre landene er skjult som standard (gråe i forklaringen), ikke svake. Regnestykkene (ca. 200 øre/kWh ved kurs 11,5, og 29,8 pp × 0,34 TWh ≈ 10 TWh ≈ 690 000 husholdninger) stemmer aritmetisk. Kursen er ikke sjekket.
- **Økonomi:** Den foreslåtte setningen «prisen er likevel omtrent som i Tyskland» holder ikke for de siste 8 ukene. 30-dagersgrafen viser Tyskland rundt 550 og NO2 rundt 380 i begynnelsen av desember, og stolpen for desember i prisforskjellsgrafen er rundt −30 EUR/MWh. Bare de siste sju dagene er omtrent like. Ideen om å markere de siste ukene er god, men teksten må lages fra data.
- **Politikk:** Oppgir å ha sett skjermbilder av alle seks sider, men `oppdrag.md` sier at hen ikke så noen. Norgespris-tallene er gjengitt som «20 000 kWh per kvartal». Kilden (NVE Q3 2026, s. 5) sier «årlig kraftforbruk på 20 000 kWh», og kostnaden gjelder kvartalet. Det må rettes før tallene brukes noe sted. Datoene for flytbasert (oktober 2024), Aurland–Sogndal (høsten 2025) og Svartisen (slutten av april 2026) stemmer med sammendragene.
- **Data:** Påstandene om mobilvisningen stemmer med skjermbildene. Det er pitchen som best har sjekket det den skriver om.

## Vedtatt (i prioritert rekkefølge)

### 1. Prisen i øre/kWh, med enheten forklart og noe å sammenligne med
- **Side:** Situasjonen nå (prisoverskriften) og Pris og regimer (ingress og tekstlinja over «Siste 30 dager»)
- **Hva:**
  1. Alle EUR/MWh-tall i tekstlinjene («Snitt i dag …», «Siste dag med priser …», «De siste sju dagene …») får øre/kWh først og EUR/MWh i parentes: «Snitt i dag i NO2: ca. 200 øre/kWh (174,2 EUR/MWh), før mva., nettleie og avgifter.» Formel: øre/kWh = EUR/MWh × (NOK per EUR) / 10. Avrund til hele øre og skriv «ca.».
  2. Valutakurs: Hent EUR/NOK fra Norges Banks åpne valutakurs-API i en ny `ingest/norgesbank.py`, med test som i de andre kildene. Bruk siste publiserte dagskurs. Under linja står én liten setning: «Omregnet med Norges Banks kurs X,XX kr per euro (dato).» Hvis ingest tar for lang tid, er første versjon en fast, oppgitt månedskurs med dato, merket «omtrentlig». Lisensen må sjekkes før publisering (se spørsmål til August).
  3. Én forklaring første gang enheten brukes på prissiden (flytt den opp fra «Om tallene»): «1 MWh = 1 000 kWh. Prisen her er engrosprisen. Det du betaler, avhenger av avtalen din (spot, fastpris eller Norgespris), nettleie, avgifter og mva.»
  4. Sammenligning på forsidekortet og i prissidens ingress: «Snittet de siste sju dagene er høyere enn samme uke i N av 9 år (2016–2024).» Beregnes fra samme 7-dagerssnitt og samme årsspenn som båndet i «I år mot tidligere år», slik at tallet og grafen stemmer. Årene skal nevnes, fordi 2022 er med.
  5. Ingressen på prissiden skrives om til et spørsmål og forklarer «day-ahead» uten fagord, f.eks.: «Hva koster strømmen i Sørvest-Norge nå, og hvordan følger den nabolandene? Prisen for hvert kvarter neste døgn settes dagen før, rundt kl. 13 (day-ahead-markedet).» Ordet «regimer» tas ut av sidetittelen og menyen til modellen er på plass (forslag: «Strømpris»). Notisboksen om regimemodellen kan stå.
- **Hvorfor:** Spørsmål 1 («Hvorfor er strømmen dyr eller billig akkurat nå?»). Ingen kan svare på det uten å vite om tallet er høyt. Sjekklista krever at enheten forklares på et folkelig nivå og at tallet sammenlignes med noe kjent. Dette er den største hindringen for en vanlig leser.
- **Ferdig når:**
  - Alle EUR/MWh-tall i tekstlinjene på forsiden og prissiden har øre/kWh ved siden av, med kurs og dato oppgitt.
  - «Før mva., nettleie og avgifter» står i samme setning som øretallet, ikke bare nederst.
  - Persentilsetningen genereres fra data (ingen tall skrevet for hånd) og oppgir hvilke år den sammenligner med.
  - Ingressen på prissiden er et spørsmål, og «day-ahead» er forklart der det først brukes.
  - Hvis Norges Bank-ingest er med: test for skjema, ingen manglende virkedager og plausibel kurs (f.eks. 8–15).
- **Fra:** journalist (forbruker), pluss persentilideen fra journalist (data). Ingressen er egen vurdering.
- **Omfang:** middels (liten med fast kurs)

### 2. Løft NO2-funnet: mindre vann enn noen gang de siste 20 årene for uka
- **Side:** Situasjonen nå (fyllingsgradkortet) og Fyllingsgrad (ingress og rekkefølge)
- **Hva:**
  1. Forsidekortet beholder landstallet og får én generert linje til: «Sørvest-Norge (NO2): 45,0 %, lavere enn noen gang for denne uka de siste 20 årene (normalt 74,8 %).» Linja lages fra kolonnen «Mot de siste 20 årene» i NVE-tabellen. Den vises for hvert område som er «Under laveste» eller «Over høyeste». Er ingen områder utenfor spennet, vises området med størst avvik, med vanlig formulering. Grafen på kortet er uendret (hele landet).
  2. Fyllingsgradsiden: ingressen får samme setning rett etter landstallet. I tillegg står størrelsen i kjente mål: «Underskuddet i NO2 er rundt 10 TWh, omtrent årsforbruket til X husholdninger.» Tallet regnes ut fra magasinkapasiteten og SSB-tallet siden allerede bruker, og er ikke skrevet for hånd. Ingressen avsluttes med «Velg NO2 i menyen under for å se det».
  3. Flytt grafen «I år mot de siste 20 årene» opp over tabellen «Status per område», slik at hovedgrafen står øverst.
  4. Setningen «opptil halvannet år» under avviksgrafen beregnes fra NVE-serien (lengste periode fra avviket først var under −20 pp til det var tilbake innenfor f.eks. −5 pp), og antall episoder oppgis. Hvis det ikke kan beregnes denne runden, fjernes setningen.
  5. Ingen tekst om hva dette betyr for prisen. Prissiden viser at sammenhengen er svak etter 2021 (se vedtak 3).
- **Hvorfor:** Spørsmål 2 («Hvor mye betyr vannet i magasinene?»). Sjekklista sier at det mest interessante funnet skal løftes frem og at hovedgrafen skal stå øverst. Husholdningstallet gjør TWh forståelig.
- **Ferdig når:**
  - Forsiden nevner NO2-funnet med en setning som genereres og fortsatt er riktig når tallene endres.
  - Fyllingsgradsiden har grafen over tabellen, og NO2-setningen og TWh/husholdning-omregningen står i ingressen.
  - «Halvannet år» er enten beregnet og oppgitt med antall episoder, eller fjernet.
  - Ingen tekst på forsiden eller fyllingsgradsiden kobler lav fyllingsgrad til høyere pris.
- **Fra:** journalist (forbruker). Punkt 3 og 4 er egen vurdering og fra journalist (data).
- **Omfang:** middels

### 3. «Pris og fyllingsgrad»: fjern årsaksmerkingen, vis usikkerhet og hvor vi er nå
- **Side:** Pris og regimer, seksjonen «Pris og fyllingsgrad»
- **Hva:**
  1. *(Kan leveres alene, først.)* Endre forklaringen fra «Før kablene, 2015–2020 / Etter kablene, 2021–» til «2015–2020» / «2021–». Under grafen legges til: «Fra 2021 endret flere ting seg samtidig: to nye kabler (NordLink og North Sea Link), energikrisen, flytbasert kapasitetsberegning (2024) og kvartpriser (2025). Disse dataene kan ikke skille dem fra hverandre.»
  2. Gi seksjonen en overskrift som er et spørsmål, f.eks. «Betyr vannet mindre for prisforskjellen mot Tyskland enn før?». Flytt korrelasjonssetningen fra bisetning under grafen opp i teksten over grafen.
  3. Marker de siste 8 ukene i punktdiagrammet: større punkter med mørk kant og direkte etikett «siste 8 uker». Teksten om hvor de ligger, genereres fra data (gjennomsnittlig avvik og prisforskjell for de 8 ukene). Ingen setning skrevet for hånd om at prisen «er omtrent som i Tyskland».
  4. Nytt panel under punktdiagrammet: korrelasjonen mellom fyllingsgradavvik i NO2 og prisforskjellen NO2 minus Tyskland i et rullerende vindu på 104 uker. Vis den som linje med et 95 %-bånd fra blokk-bootstrap (blokker på ca. 10 uker, og valget oppgis i «Om tallene»). Bruk samme hendelsesmarkører som tidsseriene, med korte etiketter. Linja for null er tydelig. Beregningen gjøres i et eget skript som skriver til `results/` (ikke i Quarto-koden og ikke i `models/`, se spørsmål til August).
  5. Teksten under panelet beskriver bare: når korrelasjonen var nærmest null, og hvor bredt båndet er. Ingen «fordi».
- **Hvorfor:** Spørsmål 2 og 3. Dette er det mest interessante funnet på prissiden, og akkurat nå presenteres det med en merking som antyder årsak (sjekklista: «Korrelasjon presenteres som korrelasjon», «Usikkerhet vises»). Rullerende vindu viser *når* endringen kom, og om den henger på valget av 2021 som skille. Markeringen av de siste ukene setter dagens uvanlige situasjon inn i historien.
- **Ferdig når:**
  - Ordet «kablene» står ikke i forklaringen til punktdiagrammet.
  - Seksjonen har en spørsmålsoverskrift, og funnet står over grafen.
  - De siste 8 ukene er markert med direkte etikett, og eventuell tekst om dem er generert.
  - Det rullerende panelet har usikkerhetsbånd, null-linje og hendelsesmarkører på samme tidsakse, og vindu og blokklengde står i «Om tallene».
  - Teksten sier hva grafen ikke kan skille (kabler, krise, flytbasert, kvartpriser).
- **Fra:** journalist (data), sammen med journalist (økonomi), «Funnet» og «Hvor er vi akkurat nå?»
- **Omfang:** middels (punkt 1 alene er liten)

### 4. Flere kildebelagte hendelser, og etiketter på markørene
- **Side:** Hendelser (`data/events.yaml`) og alle tidsserier med markører
- **Hva:**
  1. Legg til i `data/events.yaml`, med beskrivelser som bare gjengir kilden og ikke sier noe om virkning:
     - **Oktober 2024: Flytbasert kapasitetsberegning innført i Norden.** Kilde: NVE, «Status for kraftsystemet 2025–2030» (s. 2, 11, 37). Hent eksakt dato fra Statnett eller Nordic RCC. Uten primærkilde skrives bare måned. NVEs vurdering («grunn til å tro» at den har økt handelskapasiteten, s. 38) skal *ikke* stå i loggen.
     - **1. oktober 2025: Day-ahead-prisene går over fra time til kvarter.** Trenger en offentlig kilde (melding fra Statnett, ENTSO-E eller Nord Pool. En offentlig melding kan siteres, men Nord Pool-data skal ikke brukes). Uten kilde skal hendelsen ikke legges inn.
     - **Høsten 2025: Ledningen Aurland–Sogndal satt i drift** (NO3, NO5). Kilde: NVE Q3 2026 (s. 4) og NVE 2025–2030 (s. 30, 35). Bare måned, hvis ikke eksakt dato finnes.
     - **Slutten av april 2026: Statnett stanser reservasjoner til stort nytt industriforbruk nord for Svartisen** (NO4). Kilde: NVE 2025–2030 (s. 31).
  2. Hendelser med områdemerke som ikke er NO2 (Aurland–Sogndal, Svartisen) vises bare i loggen og på grafer for de områdene, ikke på NO2-prisgrafene. Hvis markørkoden ikke kan filtrere på område, vises de bare i loggen inntil videre.
  3. Markørene på tidsseriene («Siden 2015», «Prisforskjellen», «Avvik fra normalen» og panelet i vedtak 3) får korte etiketter direkte på grafen på desktop: «NordLink», «NSL», «Flytbasert», «Kvartpriser», «Norgespris», «NSL 1 100 MW». På mobil vises bare markøren, med hover.
  4. Under hver graf med markører står én linje: «Markørene viser når noe skjedde, ikke at det påvirket prisen.»
- **Hvorfor:** Spørsmål 3 og 4. Sjekklista nevner «flytbasert kobling» som eksempel på noe som skal stå på grafen. I dag står de største bevegelsene (2022–2024) uten noe å lese dem mot, og markørene vises bare ved hover.
- **Ferdig når:**
  - Minst flytbasert og Aurland–Sogndal er i loggen med kilde og sidetall. Kvartpriser er med hvis en offentlig kilde er funnet.
  - Ingen beskrivelse inneholder virkningsspråk.
  - Markørene har etiketter på desktop, og linja «ikke at det påvirket prisen» står under hver graf med markører.
  - Testen for `events.yaml` (hvis den finnes) består.
- **Fra:** journalist (politikk) og journalist (økonomi)
- **Omfang:** liten

### 5. Mobilfeil og to små ærlighetsrettinger
- **Side:** Alle med grafer, pluss Om prosjektet
- **Hva:**
  1. Nedtrekksmenyen dekker forklaringen i «I år mot de siste 20 årene» (fyllingsgrad), «Avvik fra normalen» (dekker «Alt»-knappen) og «I år mot tidligere år» (pris). Plasser menyen over grafområdet eller over forklaringen, slik at ingenting overlapper ved 390 px bredde. Løses helst én gang i `site/_charts.py`.
  2. Månedsnavn på x-aksen: vannrett tekst på mobil (forkortelser eller annenhver måned) i alle sesonggrafer (forsiden, pris, kontinentet).
  3. Avkuttede aksetitler: «Fyllingsgrad i NO2, prosentpoeng fra normalen» (pris) og «Vindstyrke i 100 m høyde, Nord-Tyskland (m/s)» (kontinentet). Kort ned eller bryt linja på mobil.
  4. Forklaringen med fem land tar mye av grafhøyden på mobil i tre prisgrafer. Legg den vannrett under grafen eller i to kolonner. (De tre skjulte landene er allerede skjult som standard. Det er ikke en fargefeil.)
  5. Tabellen «Status per område» på mobil: bruk korte områdenavn («NO2 Sørvest») og «pp» i stedet for «prosentpoeng», slik at radene ikke brytes over tre linjer. «Prosentpoeng (pp)» forklares én gang under tabellen.
  6. *(Egen commit.)* Om prosjektet: Merk ENTSO-E som «kommer» i lista over datakilder. Endre «den fullstendige modellen … lenger ned» til en formulering som stemmer i dag, f.eks. «Når modellene er klare, står den fullstendige modellen lenger ned på siden.»
- **Hvorfor:** Sjekklista: «Grafen fungerer på mobil». Mange leser på telefon, og i dag er deler av forklaringene skjult. Om-siden skal ikke love mer enn siden leverer (ærlighet).
- **Ferdig når:**
  - Ved 390 px bredde overlapper ingen meny forklaring eller knapper, ingen aksetitler er kuttet, og ingen månedsnavn står loddrett. Sjekkes med nye skjermbilder.
  - Tabellen på fyllingsgradsiden har høyst to linjer per rad på mobil.
  - Om-siden sier ikke at ENTSO-E eller modellene er i bruk.
- **Fra:** egen vurdering, delvis journalist (forbruker) og journalist (data), punkt (b) i kontinent-pitchen
- **Omfang:** middels (hvert punkt er lite)

## Parkert (god idé, men ikke nå)
| Forslag | Fra | Grunn |
|---|---|---|
| «Når er det billigst?», en generert setning over «Gjennom døgnet» | forbruker | God, liten og praktisk. Bør komme etter vedtak 1, slik at den kan bruke øre/kWh. Først i køen neste møte. |
| «Hva koster det meg?», spotpris mot Norgespris | forbruker | Norgespris gjelder til 31.12.2026, altså om elleve dager. Biblioteket har ingen kilde på hva som skjer etterpå, og temaet er politisk ladet. Venter på avklaring fra August (se spørsmål) og på øre/kWh fra vedtak 1. |
| Norgespris og spot, NVEs kvartalstall | politikk | Samme grunn som over. I tillegg er forbruket feil gjengitt i pitchen («20 000 kWh per kvartal», men kilden sier årlig). Q3 er sommerkvartalet og sier lite om et helt år. |
| Når følger NO2 Tyskland? Skravering og etiketter i døgnkurven, panel med differanse | økonomi | God mekanisme å vise. Setningen «i tråd med at kablene (ikke) er fulle» bør vente til vi har flyt og kapasitet fra ENTSO-E og kan vise det med data, ikke bare antyde det. Differansepanelet kan da komme sammen med flytdata. |
| «Påstand og data» om kablene | politikk | Sterk idé, men risikoen er høy, og den trenger sitater gjennom kobleren og godkjenning fra August. Bør bygge på resultatet fra vedtak 3 (rullerende korrelasjon) og helst flytdata. Formatet er i praksis et nytt redaksjonelt prinsipp (se spørsmål). |
| Tabell over kabelkapasitet (vedtatt og målt) | politikk | Svarer godt på spørsmål 3 og 4, og dataene finnes. Krever månedlig manuell oppdatering til ENTSO-E gir kapasitetsdata. Kandidat neste møte hvis August godtar en manuelt vedlikeholdt faktatabell med «sist sjekket»-dato. |
| Nettoeksport ved siden av ressurssituasjonen | politikk | Fase 1 er sitater fra biblioteket (krever godkjent kontekst). Fase 2 trenger ENTSO-E. Vent til ENTSO-E er på plass. |
| Stablede paneler: pris, prisforskjell og fyllingsgradavvik på felles tidsakse | data | Riktig retning (felles tidsakse). Overlapper med vedtak 3, og vi bør se resultatet av det først. Neste kandidat for prissiden. |
| Kontinentet: binnede medianer per sesong og korrelasjon innen sesong | data | God metodisk forbedring, men lavere gevinst for leseren enn vedtakene over. Mobildelen er tatt med i vedtak 5. |
| Avviksgrafen for fyllingsgrad: 10 år som standard, skraverte underskudd, tabell over sammenlignbare år | data | Bra, men vedtak 2 tar det viktigste nå (beregne eller fjerne «halvannet år»). Tas senere. |
| Markør for energikrisen | økonomi | Faglig og politisk ladet. Trenger én datert, kildebelagt hendelse i biblioteket først. Se spørsmål til August. |
| Regimestripe og bidrag fra modellen | økonomi | Krever regimemodellen og nye data (ENTSO-E og en åpen gass- og CO2-kilde). `models/` er Augusts. Se spørsmål. |

## Avvist
| Forslag | Fra | Grunn |
|---|---|---|
| Tolkende setninger på vind- og temperaturkortene slik de er foreslått («ingen uvanlig mye eller lite vindkraft å vente», «typisk mer strøm til oppvarming») | forbruker | Den første setningen spår fremover ut fra vind de siste 7 dagene. Den andre er en påstand om forbruket som ingen data på siden viser. En ren beskrivelse («omtrent som normalt for årstiden», «2,4 grader kaldere enn normalt») er greit og kan tas med vedtak 1 hvis det er enkelt. |
| Setningen «NO2 har mindre vann enn noen gang …, og prisen er likevel omtrent som i Tyskland» | økonomi | Stemmer ikke for de siste 8 ukene: Tyskland lå godt over NO2 i begynnelsen av desember, og stolpen for desember er rundt −30 EUR/MWh. Selve markeringen er vedtatt (vedtak 3, punkt 3), men med tekst generert fra data. |
| Skagerrak 1 og 2 når teknisk levealder, som hendelse i loggen | politikk | Ingen dato og ikke et vedtak, men en tilstand og en vurdering. Hører hjemme i en eventuell kabeltabell, ikke som markør på grafene. |
| Hva-om-glidebryter for fyllingsgrad i regimemodellen | økonomi | Inviterer til årsakstolkning («alt annet likt»), noe en regimemodell ikke kan bære. Journalisten flagget selv denne risikoen. Kan tas opp igjen hvis August mener modellen tåler det. |

## Spørsmål til August
1. **Norgespris etter nyttår.** Biblioteket har ingen kilde på hva som skjer etter 31.12.2026. Vil du at siden skal ha en sammenligning mellom spot og Norgespris i det hele tatt? Temaet er politisk omstridt. Skal innsamleren i så fall prioritere en kilde fra Regjeringen eller Energidepartementet om videreføringen?
2. **Valutakurs fra Norges Bank.** Vedtak 1 legger til en ny datakilde (gratis API, ingen nøkkel). Godtar du det, eller vil du starte med en fast månedskurs? Lisensen må bekreftes før publisering (jeg har ikke sjekket den), og kilden bør inn på Om-siden og i `sources`-oversikten.
3. **Hvor skal den rullerende korrelasjonen ligge?** Vedtak 3 er beskrivende statistikk (rullerende korrelasjon med blokk-bootstrap), ikke en modell. Jeg har foreslått et eget skript utenfor `models/` som skriver til `results/`. Vil du heller eie den selv i `models/`, eller gjøre den Bayesiansk? Godtar du 104 uker og blokker på ca. 10 uker som utgangspunkt?
4. **Regimemodellen (økonomi, «Plan for regimemodellen»).** Forslaget om regimestripe og bidrag er godt tenkt, men krever modellen, ENTSO-E og en åpen gasspriskilde. Det er din beslutning om, og når, dette skal bygges. Hva-om-glidebryteren har jeg avvist inntil videre.
5. **Et format for omstridte påstander.** Politikkjournalistens «Påstand og data» (påstand, hva vi kan vise, hva vi ikke kan vise) kan bli en fast mal for omstridte spørsmål. Det er i praksis et nytt redaksjonelt prinsipp, så det er ditt valg.
6. **Hendelsesloggen.** Skal loggen også ha vedtak om nettet internt i Norge (Aurland–Sogndal, Svartisen), selv om de ikke vises på NO2-grafene? Jeg har sagt ja i vedtak 4. Og vil du ha en markør for energikrisen? I så fall trengs en kilde, og en avgjørelse om hvilken dato som er minst ladet.
7. **Journalistene og grunnlaget deres.** To pitcher oppgir et annet grunnlag enn `oppdrag.md` sier (politikk sier hen har sett alle skjermbilder, `oppdrag.md` sier ingen. Forbruker motsier seg selv). Det ga minst én feillesing (de «usynlige» fargene). Bør journalistene pålegges å se alle mobilbildene og oppgi grunnlaget presist?
8. **Teknisk (ikke et redaksjonelt vedtak, men til kodeagenten).** Fangsten viste en 403-feil fra `cdn.plot.ly/plotly-4.1.1.min`, en konflikt mellom MathJax og KaTeX, og manglende `favicon.ico`. Grafene tegnes, men MathJax-feilen kan ødelegge formlene når modellsidene kommer. Bør sjekkes før det.
