# Pitcher fra datajournalisten, 2026-12-20

Grunnlag: oppdrag.md (ingen spesielt fokus), alle seks sider (desktop og mobil), tekstfilene og `docs/redaksjonelle-prinsipper.md`. Det finnes ingen tidligere `beslutning.md`, så ingenting her er vedtatt eller avvist fra før. Jeg har ikke sett modellkoden og foreslår ingen endring i `models/`.

### Rullerende korrelasjon i stedet for to hardt avgrensede perioder
- **Perspektiv:** data
- **Side:** Pris og regimer (seksjonen «Pris og fyllingsgrad»)
- **Spørsmålet en leser stiller:** "Betyr vannet mindre for prisen nå enn før kablene kom, eller er det tilfeldig hvor man trekker streken?"
- **Forslag:** Behold prikkdiagrammet, men legg et lite panel under det: korrelasjonen mellom fyllingsgradavvik og prisforskjell NO2 minus Tyskland i et rullerende vindu på 104 uker (to år), med et 95 %-bånd fra blokk-bootstrap (blokker på 8–12 uker). Merk NordLink (des 2020), North Sea Link (okt 2021) og 2022-krisen på tidsaksen. Skriv under grafen hva grafen ikke viser: «−0,39 mot −0,06 avhenger av at 2021 er valgt som skille; kabler, gasskrisen og været endret seg samtidig». Fjern eller dempe formuleringen «Før kablene / Etter kablene» i forklaringen. Den leser som en årsak, mens 2021 egentlig er to hendelser og én krise.
- **Hvorfor:** Dagens to tall er følsomme for valg av skille. Ukedata er sesongautokorrelerte, så effektivt antall observasjoner er mye lavere enn antall prikker, og i dag vises ingen usikkerhet. Et rullerende vindu viser om svekkelsen kom brått (kabel), gradvis eller bare i 2022. Det er det ærligste svaret på spørsmål 3 og 4 i prinsippene.
- **Data som trengs:** finnes allerede (de samme ukeseriene som prikkdiagrammet bruker).
- **Omfang:** middels (en kveld)
- **Risiko:** Bredt bånd kan gjøre at «ingenting kan sies». Det er likevel riktig. Kan misforstås som en kabeleffekt, så teksten må si «sammenheng». Beregningen bør ligge i `results/` og ikke i Quarto-koden.

### Stablede paneler med felles tidsakse: vann, pris og prisforskjell
- **Perspektiv:** data
- **Side:** Pris og regimer (erstatter «Prisforskjellen mellom NO2 og Tyskland» og kobler til fyllingsgrad)
- **Spørsmålet en leser stiller:** "Når vannet var lavt, ble strømmen i Sørvest-Norge da dyrere enn i Tyskland?"
- **Forslag:** Tre paneler over hverandre med delt x-akse (2016–nå) og felles hendelsesmarkører med korte etiketter på selve grafen. Øverst: NO2 og Tyskland, månedssnitt, med direkte etiketter på linjene. Midten: NO2 minus Tyskland som i dag. Nederst: fyllingsgradavvik NO2, med −20 pp-linjen markert. Zoom og hover synkroniseres (Plotly `shared_xaxes`). I dag står de to månedsgrafene og fyllingsgradavviket på ulike sider med ulik tidsakse (fyllingsgrad 1995–, pris 2015–). Det bryter «felles tidsakse» i prinsippene. NO2 er nå 29,8 prosentpoeng under normalen (under laveste i 20 år) og prisen er 174 EUR/MWh, og den situasjonen bør kunne sammenlignes med forrige gang.
- **Hvorfor:** Leseren ser selv at to serier beveger seg sammen eller ikke, uten å tolke et spredningsplott. Det svarer direkte på spørsmål 2.
- **Data som trengs:** finnes allerede (priser fra Energy-Charts, fyllingsgrad fra NVE).
- **Omfang:** middels (en kveld)
- **Risiko:** To akser i ett bilde kan lese som årsak, så hold panelene adskilt, ikke overlagt. Normalen for eldre år bruker i dag 20-årsvinduet (står i «Om tallene»), og det må gjentas under panelet. Kun NO2 er åpent lisensiert, så teksten må ikke love landsdekkende svar.

### Si hvor uvanlig prisen er: persentil og kroner (liten)
- **Perspektiv:** forbruker
- **Side:** Situasjonen nå og Pris og regimer (ingressen)
- **Spørsmålet en leser stiller:** "174 EUR/MWh, er det mye? Hva betyr det for meg?"
- **Forslag:** Bytt «Snitt i dag: 174,2 EUR/MWh i NO2» med «174,2 EUR/MWh (ca. X øre/kWh før nettleie og avgifter). Det er høyere enn i N av 10 år for siste sju dager». Persentilen regnes fra 7-dagerssnittet mot samme uke i 2016–2025. Det samme kan gjøres for fyllingsgrad («lavere enn i 20 av 20 år» for NO2). Prinsippene krever begge deler, og forsidekortene har bare tallet. Kurs EUR/NOK må fastsettes og oppgis med dato, helst månedssnitt fra Norges Bank, og vises som en avrundet «ca.».
- **Hvorfor:** Leseren får vite hva tallet betyr, ikke bare hva det er. Det er også det mest siterbare for en journalist.
- **Data som trengs:** persentil finnes allerede. Valutakurs trenger Norges Bank (åpne data), og det må sjekkes at lisensen tillater publisering.
- **Omfang:** liten (< 1 t) for persentil og tekst. Kroner kan komme senere hvis kursen ikke er på plass.
- **Risiko:** Persentilen sammenligner mot en periode med 2022-krisen, så det må stå hvilket år vi sammenligner mot. Ikke bruk ordet «unormalt» uten at det står hva det er normalt mot. Norgespris og støtte gjør at øre/kWh ikke er det husholdningen betaler, så teksten må si «før avgifter og støtteordninger».

### Kontinentet: vind og pris uten at sesong og mobil ødelegger lesningen
- **Perspektiv:** data
- **Side:** Kontinentet (og vindkortet på Situasjonen nå)
- **Spørsmålet en leser stiller:** "Blir strømmen billigere når det blåser i Tyskland, og hvor mye?"
- **Forslag:** (a) Erstatt det daglige spredningsplottet med binnede medianer: vindstyrke i 1 m/s-intervaller, median og 10–90-prosentilbånd for tysk dagspris, vist separat for vinter og sommer (to små multipler side om side på desktop, stablet på mobil). Hold punktskyen som lys bakgrunn. De to ekstremene på 500+ EUR/MWh i dag styrer inntrykket og sesongen er en åpenbar tredje variabel (blå og oransje prikker ligger i ulike høyder). (b) Fiks mobil: x-tittelen er avkuttet («(n»), månedsetikettene er rotert, og forklaringen tar en fjerdedel av grafhøyden. Legg etikettene direkte på linjene («2026», «2025», «Normalt») og bruk bare begynnelsesbokstav for måned. (c) Gjenta r = −0,40 bare sammen med r innen sesong (beregn begge). (d) Vindlinjene som 7-dagerssnitt er rotete på mobil, så vurder 14-dagers glatting der.
- **Hvorfor:** Sammenhengen er svak og delvis sesong og gass. Binnede medianer viser formen uten å love en effekt. Mobilfiksen gjør grafen lesbar for flertallet av lesere.
- **Data som trengs:** finnes allerede (Open-Meteo vind, Energy-Charts pris). Faktisk vindproduksjon og gasspris, som siden selv varsler, trengs for å gå videre (ENTSO-E og en åpen gasskilde, ikke avklart).
- **Omfang:** middels (en kveld). Mobildelen (b) alene er liten.
- **Risiko:** «Vind gir lavere pris» er et årsaksspråk som ikke tåles. Skriv «dager med mer vind har i snitt lavere pris, men gass og forbruk er ikke kontrollert». Vind i et utvalg punkter i Nord-Tyskland er ikke produksjon.

### Fyllingsgrad: gjør avviksgrafen lesbar og vis NO2 først
- **Perspektiv:** data
- **Side:** Fyllingsgrad
- **Spørsmålet en leser stiller:** "Har det vært så lite vann før, og hva skjedde da?"
- **Forslag:** Dagens «Avvik fra normalen siden 1995» er en tett tidsserie over 30 år der meldingen forsvinner og hendelsesmarkørene (2020–2026) bare dekker høyre kant. Standardvisningen settes til «10 år» og velger NO2 (området som er under laveste). Underskuddsperioder under −20 pp skygges, med små etiketter (årstall og dybde) på de tre–fire dypeste. Legg en slope chart eller liten tabell ved siden av: «Sammenlignbare underskudd: år, dybde, uker til normalen». Det støtter setningen i teksten om «opptil halvannet år». Også her bør siste verdi merkes direkte på linjen. Det er opplagt hva den kontrollerte forskjellen er (NVE regner om normalen etter 20-årsvinduet), så hold forbeholdet fra «Om tallene» nær grafen, ikke bare nederst.
- **Hvorfor:** Svarer på spørsmål 2 og 5 («hva skjer fremover») ved å vise hva som har skjedd i lignende situasjoner, uten å spå. Dagens graf viser støy, ikke mønster.
- **Data som trengs:** finnes allerede (NVE-serien tilbake til 1995). For hele landet er «halvannet år» et påstått tall i teksten, og det må beregnes fra data og ikke skrives for hånd.
- **Omfang:** middels (en kveld)
- **Risiko:** Små utvalg (kanskje 3–4 episoder), så skriv antall tydelig og ikke gi et gjennomsnitt som ser sikkert ut. Ikke antyd at NO2 «henter seg inn» i et bestemt tempo.

Hvis redaktøren bare velger én av mine, bør det være nr. 1, fordi påstanden «−0,39 mot −0,06» hviler på ett enkelt valg av skillepunkt uten usikkerhet, og en leser vil lese den som at kablene fjernet vannets betydning.
