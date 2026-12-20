# Pitcher fra forbrukerjournalisten, 2026-12-20

Grunnlag: oppdrag.md, tekstfilene og skjermbildene (desktop og mobil) for alle seks sider, pluss `docs/redaksjonelle-prinsipper.md`. Det finnes ingen tidligere `beslutning.md` i `redaksjon/`, så ingenting her er vedtatt eller avvist fra før. Jeg har ikke sett mobilbildene for fyllingsgrad, kontinentet, hendelser og om. Mobilfunnene under bygger på forsiden og prissiden.

Hovedinntrykk: Forsiden åpner med «174,2 EUR/MWh», og en vanlig leser vet ikke hva det er. Kroner og øre står ingen steder. Det mest interessante funnet, at NO2 ligger under laveste nivå på 20 år, ligger i en tabell på en underside.

### Øre per kilowattime ved siden av euro per megawattime
- **Perspektiv:** forbruker
- **Side:** index og pris (tekstlinjene over grafene)
- **Spørsmålet en leser stiller:** "Hva er 174 euro per megawattime i vanlige penger? Er det mye?"
- **Forslag:** Legg «(ca. X øre/kWh)» etter hvert EUR/MWh-tall i de to tekstlinjene «Snitt i dag» og «Siste dag med priser». Eksempel: «Snitt i dag i NO2: ca. 200 øre/kWh (174,2 EUR/MWh), før nettleie, avgifter og mva.» Under linja står én setning med kursen og datoen den er hentet. Ordet «MWh» forklares første gang som «1 MWh = 1 000 kWh». Enhetsforklaringen som i dag ligger helt nederst på prissiden («Om tallene»), flyttes opp ved første tall.
- **Hvorfor:** Dette er hindringen som gjør at en leser gir opp på 10 sekunder. Sjekklista krever at enheter forklares én gang på et folkelig nivå. Øre/kWh er det som står på strømavtalen.
- **Data som trengs:** Prisene finnes. Valutakursen EUR/NOK trengs fra Norges Bank (åpne data). Alternativt brukes én fast, oppgitt kurs (den siste månedlige) for å holde det enkelt. Tallet må da merkes som omtrentlig. Mitt overslag ca. 200 øre bygger på en antatt kurs rundt 11,5 NOK per euro, som jeg ikke har sjekket.
- **Omfang:** liten (< 1 t) med fast oppgitt kurs. Middels hvis daglig kurs hentes inn i ingest.
- **Risiko:** Leseren kan tro at tallet er det hen betaler. Setningen «før nettleie, avgifter og Norgespris» må stå rett ved tallet, ikke bare nederst på siden.

### Hva koster det meg? Spotpris mot Norgespris for en vanlig husholdning
- **Perspektiv:** forbruker
- **Side:** ny side («Hva betyr det for meg?») eller et nytt kort på forsiden. Kortet bør ligge på forsiden fordi det er den første siden leseren møter.
- **Spørsmålet en leser stiller:** "Hadde jeg spart penger på Norgespris eller spotpris den siste måneden? Blir det dyrt i vinter?"
- **Forslag:** Ett kort med to tall for de siste 30 dagene, regnet for en eksempelhusholdning på 1 225 kWh per måned (14 700 kWh per år, tallet fra SSB som allerede står på fyllingsgradsiden):
  1. Spotpris i NO2 uten mva og uten nettleie, i kroner per måned. Nettleie og avgifter er like for begge alternativene og utelates.
  2. Norgespris, 40 øre/kWh uten mva, i kroner per måned.
  Differansen står som én setning: «Siste 30 dager hadde spotpris vært X kr dyrere/billigere enn Norgespris for denne husholdningen.» En tabell lar leseren velge forbruk (500 / 1 225 / 2 000 kWh). Eksempelet er et gjennomsnitt som ikke tar hensyn til når på døgnet leseren bruker strøm. Det må stå i klartekst. Kortet omtaler Norgespris etter loggen i `data/events.yaml`: gjelder til 31. desember 2026. Jeg foreslår ingen tekst om hva som skjer etterpå, siden vi ikke har en kilde på det.
- **Hvorfor:** Dette er det mest praktiske spørsmålet for en leser som har eller vurderer Norgespris. Ordningen står bare som en hendelse i loggen i dag, uten tall som viser hva den betyr.
- **Data som trengs:** NO2-priser finnes (Energy-Charts, CC BY 4.0). Kursen EUR/NOK trengs fra Norges Bank. Norgespris-satsen finnes i events.yaml (kilde: Regjeringen). Mva-reglene, og at de er ulike i Nord-Norge, må bekreftes mot regjeringens side. Bare NO2 kan vises nå. For NO1, NO3, NO4 og NO5 trengs ENTSO-E.
- **Omfang:** middels (en kveld)
- **Risiko:** Politisk ladet, siden Norgespris er omstridt. Prinsippene krever at partene presenteres likt, så kortet skal bare regne og ikke mene noe. Det viser ett område (NO2) og må merkes tydelig slik. En 30-dagers sammenligning sier ingenting om neste måned, og teksten må ikke lese ut en prognose. Jeg anbefaler at redaktøren og August godkjenner formuleringen før bygging.

### «Når er det billigst?» Én setning over grafen «Gjennom døgnet»
- **Perspektiv:** forbruker
- **Side:** pris
- **Spørsmålet en leser stiller:** "Når på døgnet bør jeg lade bilen og kjøre vaskemaskinen?"
- **Forslag:** Over grafen «Gjennom døgnet» legges en dynamisk setning generert fra de samme tallene som grafen: «De siste 30 dagene var NO2 billigst mellom kl. 02 og 04 (ca. X øre/kWh) og dyrest rundt kl. 08 og kl. 17–18 (ca. Y øre/kWh).» Grafen viser dette tydelig for NO2: laveste punkt på natten, to topper morgen og ettermiddag. Fargene for Nederland, DK1 og SE4 er så lyse på mobil at de nesten ikke kan leses. Foreslår at NO2 fremheves (tykk linje) og at de andre vises svakere, med navn direkte på linjene. Ett tillegg: «Gjelder bare hvis du har spotpris. Med Norgespris eller fastpris merker du ingen forskjell.»
- **Hvorfor:** Svarer direkte på et av spørsmålene folk stiller. Svaret ligger i grafen allerede, men leseren må lese det ut selv.
- **Data som trengs:** finnes allerede (timesnitt siste 30 dager).
- **Omfang:** liten (< 1 t)
- **Risiko:** 30 dager er vinter og gir ikke et sesongløst bilde. Det må stå «siste 30 dager». Prisforskjellen mellom natt og dag sier ikke hvor mye en enkelt husholdning sparer, så jeg foreslår ikke et kronebeløp her. Setningen må ikke love besparelse.

### Løft NO2-fyllingsgraden: under laveste nivå på 20 år
- **Perspektiv:** forbruker
- **Side:** index (nytt kort eller utvidelse av «Fyllingsgrad, hele landet») og toppen av fyllingsgrad
- **Spørsmålet en leser stiller:** "Er det lite vann i magasinene hos oss? Hva betyr det for vinteren?"
- **Forslag:** Forsiden viser bare landstallet (59,5 %, −13,5 poeng fra normalen). Tabellen på fyllingsgradsiden viser at NO2 Sørvest-Norge ligger på 45,0 %, mot normalt 74,8 %, og at den er markert «Under laveste» av de siste 20 årene. Det er det eneste området som er det. Foreslår at forsiden får overskriften «Sørvest-Norge: mindre vann enn noen gang de siste 20 årene for uka» (ordlyd som tåler at tallet endres) med en NO2-versjon av fyllingsgradsgrafen eller et lite kort. På fyllingsgradsiden flyttes denne raden ut av tabellen og opp i ingressen. Gjør størrelsen forståelig: 29,8 prosentpoeng i NO2 tilsvarer 0,34 TWh × 29,8 ≈ 10 TWh, omtrent årsforbruket til ca. 690 000 husholdninger (regnet med tallene siden allerede bruker). Utregningen må kontrolleres før publisering.
- **Hvorfor:** Dette er det mest interessante funnet på hele siden, og det er gjemt. Sjekklista krever at funnet løftes frem. Sammenligningen med husholdninger gjør «TWh» forståelig.
- **Data som trengs:** finnes allerede (NVE).
- **Omfang:** middels (en kveld)
- **Risiko:** Faren er at leseren tolker «lite vann» som «dyr strøm». Siden vår egen punktgraf viser at sammenhengen mellom fyllingsgrad og prisforskjell mot Tyskland er svak etter 2021 (korrelasjon −0,06). Teksten må derfor ikke si at lav fyllingsgrad gir høyere pris. Anbefalt formulering: «Prisene vises ved siden av, men grafene viser ikke at det ene forklarer det andre.» Foreslår heller ikke prognoser for vinteren, siden vi ikke har en modell som gir dem.

### Mobil og sjargong: opprydding på forsiden og prissiden
- **Perspektiv:** forbruker
- **Side:** index, pris
- **Spørsmålet en leser stiller:** "Hva er det jeg ser på? Jeg kan ikke lese dette på telefonen."
- **Forslag:** En liste med små rettinger:
  1. Mobil, pris: aksetittelen under «Pris og fyllingsgrad» er avkuttet («…prosentpoeng fra norm»). Kort den ned eller bryt linja.
  2. Mobil, pris: forklaringen med fem land tar mye plass øverst i flere grafer, og tre av fargene er nesten usynlige. Bruk direkte etiketter på linjene, slik prinsippene sier, og la NO2 og Tyskland være standard, med resten bak en knapp.
  3. Mobil: månedsnavn på x-aksen står loddrett og er vanskelige å lese. Bruk hver andre måned eller forkortelser på tvers.
  4. Pris, ingress: «day-ahead», «prisområder» og «regime» er ikke forklart. «Day-ahead» kan byttes med «prisen settes dagen før», og «regime» bør ikke stå i teksten før modellen er på plass. Boksen «Regimemodellen kommer» kan stå, men uten ordet i overskriften.
  5. Forsiden: kortene «Vind på kontinentet» og «Temperatur» sier hva tallet er («8,1 m/s … normalt 8,2»). De sier ikke hva det betyr. Legg til én setning hver: «Vanlig vind, så ingen uvanlig mye eller lite vindkraft å vente på kontinentet» og «Kaldere enn normalt, noe som typisk betyr mer strøm til oppvarming». Sjekk at begge setningene er beskrivende og ikke kausale. Den siste er forbrukslogikk og ikke noe data på siden viser.
  6. Sjekk også de mobilbildene jeg ikke har gjennomgått.
- **Hvorfor:** De fleste leser på mobil. Hver av rettingene er liten, men sammen avgjør de om siden forstås på 10 sekunder.
- **Data som trengs:** finnes allerede
- **Omfang:** middels (en kveld), men punktene kan tas hver for seg, og punkt 1, 3 og 4 er under en time.
- **Risiko:** Lav. Punkt 5 må formuleres uten årsaksspråk. Jeg har ikke testet på en ekte telefon, bare sett på skjermbildene.

Hvis redaktøren bare velger én av mine, bør det være nr. 2 («Hva koster det meg?»), fordi det er den eneste som svarer på det leseren faktisk lurer på, kroner i måneden, og som gjør at en vanlig person med Norgespris eller spotpris har en grunn til å komme tilbake. Nr. 1 er en forutsetning for den og kan bygges først.
