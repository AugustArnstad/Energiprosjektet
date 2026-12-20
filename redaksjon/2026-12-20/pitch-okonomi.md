# Pitcher fra økonomijournalisten, 2026-12-20

Utgangspunkt: skjermbilder og tekst for alle seks sider. Det fantes ingen tidligere `beslutning.md` i `redaksjon/`, så jeg har ikke noe vedtatt eller avvist å forholde meg til. Jeg har lest prinsippene. Tallene under er hentet fra sidene slik de ser ut i dag.

Det viktigste jeg ser: NO2-fyllingsgraden er 45,0 %, 29,8 prosentpoeng under normalen og under laveste verdi på 20 år. Likevel er NO2-prisen (174,2 EUR/MWh) bare 8 EUR under Tyskland (182,1). Siden viser begge tallene, men aldri sammen. Mekanismen (kabler fulle eller ikke) står ikke noe sted, selv om to av grafene nesten viser den.

---

### Når følger NO2 Tyskland? Vis det i døgnkurven og 30-dagersgrafen
- **Perspektiv:** økonomi
- **Side:** Pris og regimer (to grafer: «Siste 30 dager» og «Gjennom døgnet»)
- **Spørsmålet en leser stiller:** "Hvorfor er strømprisen i Sørvest-Norge av og til lik den tyske og av og til mye lavere?"
- **Forslag:**
  1. I «Gjennom døgnet» ligger NO2 og Tyskland nesten oppå hverandre om natta (kl. 00–05) og skiller seg med rundt 50 EUR/MWh ved morgen- og kveldstoppen. Det er mekanismen, og den ligger der uten å bli sagt. Skraver området mellom linjene lysegrått, og skriv direkte på grafen: «Natt: lik pris» og «Topptimer: NO2 lavere». Fjern forklaringen for de to linjene som er synlige og sett etikettene på linjene.
  2. Legg et smalt panel under «Siste 30 dager» med differansen NO2 minus Tyskland per dag (felles tidsakse, null på y-aksen). Marker dagene i slutten av november der Tyskland gikk til rundt 550 og NO2 til rundt 380.
  3. Én setning i teksten: «Når prisene er like, er det i tråd med at kablene ikke er fulle. Når de skilles, er det i tråd med at de er fulle.» Skriv «i tråd med», ikke «fordi». Kapasitet og flyt har vi ikke ennå, og NO2 kan også følge andre land enn Tyskland.
- **Hvorfor:** Leseren ser selv at prisene blir like og skilles, og at det skjer på bestemte tider av døgnet. Det er svaret på spørsmål 4 i prinsippene, og det er en sammenheng i én graf med felles tidsakse.
- **Data som trengs:** finnes allerede (Energy-Charts, timer og kvarter). For å teste «kablene er fulle» trengs ENTSO-E (forbindelsesflyt og NTC for NO2–DE, NO2–NL, NO2–DK1, NO2–GB), som allerede er planlagt.
- **Omfang:** middels (en kveld)
- **Risiko:** Lik pris mellom to områder beviser ikke at kabelen ikke er full, for eksempel kan flyt via andre ruter gi samme pris. Det må stå i teksten. Døgnkurven er et 30-dagers snitt, og forskjellen vokser kanskje også av andre grunner som Tysklands solkraft midt på dagen. Grafen sier ikke noe om årsak.

---

### Funnet: koblingen mellom vann og prisforskjell er borte, men er den det?
- **Perspektiv:** data
- **Side:** Pris og regimer («Pris og fyllingsgrad»). Kort løfte på forsiden.
- **Spørsmålet en leser stiller:** "Hjelper det at magasinene er fulle, eller er prisen bare tysk nå?"
- **Forslag:**
  1. Gjør funnet til overskrift: korrelasjonen mellom fyllingsgrad og prisforskjell var −0,39 i 2015–2020 og er −0,06 fra 2021. I dag står det i en liten setning under grafen.
  2. Erstatt den ene punktskyen med to rader av små grafer (samme akser): før og etter kablene, hver med en enkel regresjonslinje og et usikkerhetsbånd. Det blå «etter»-skyen ser bredere ut enn den grå «før»-skyen, og det er også synlig i dag. Skriv det som beskrivelse: «Etter 2021 er spredningen større og hellingen flatere.»
  3. Legg til en rullende 52-ukers korrelasjon som en egen linje med markørene for NordLink (des. 2020) og NSL (okt. 2021). Da ser leseren *når* koblingen endret seg, ikke bare at den har gjort det.
  4. Fortsett å si at begge kan påvirkes av været. Legg til: «Før 2021 hadde NO2 også færre kabler, og perioden 2021– inneholder energikrisen.» Det er to forklaringer som ikke kan skilles med disse dataene.
- **Hvorfor:** Dette er det mest interessante funnet på siden, og det er gjemt. Det er også et spørsmål leseren stiller selv.
- **Data som trengs:** finnes allerede (ukesnitt av pris og NVE-fyllingsgrad). Kvantifisering av usikkerhet i korrelasjonen (bootstrap eller Bayesiansk regresjon) kan August gjøre senere i `models/`. Jeg ber ikke om at modellen endres.
- **Omfang:** middels (en kveld)
- **Risiko:** Faller lett i «kablene fjernet effekten»-fella. 2021–2026 mikser flere strukturbrudd (energikrise, flytbasert kobling, kvartspriser), så man kan ikke tilskrive endringen NordLink og NSL. Korrelasjon på ukesnivå med autokorrelasjon gir for trangt usikkerhetsbånd, noe som må forklares eller håndteres.

---

### Hvor er vi akkurat nå? Marker de siste ukene i punktskyen
- **Perspektiv:** økonomi
- **Side:** Pris og regimer («Pris og fyllingsgrad»), og et kort på forsiden
- **Spørsmålet en leser stiller:** "NO2 har nesten aldri hatt så lite vann. Hvorfor er ikke strømmen dyrere enn i Tyskland?"
- **Forslag:** Tegn de siste 8 ukene som store punkter med mørk kant og en etikett «de siste 8 ukene» i den eksisterende punktskyen. Fyllingsgraden ligger ved −30 på x-aksen (utenfor 2016–2020-skyen, i kanten av etter-skyen) og prisforskjellen nær 0 til −10. Én setning under: «NO2 har mindre vann enn noen gang de siste 20 årene, og prisen er likevel omtrent som i Tyskland.» Forsidekortet «Fyllingsgrad» kan få en lenke hit.
- **Hvorfor:** Leseren får det som er uvanlig akkurat nå satt inn i historien, og forsidekortet sier hva tallet betyr og ikke bare hva det er.
- **Data som trengs:** finnes allerede
- **Omfang:** liten (< 1 t)
- **Risiko:** Ingen påstand om hvorfor. Sjekk at de siste ukene faktisk ligger der jeg leser dem av bildet (jeg har bare avlest grafen visuelt). Tallet «45,0 %, under laveste» kommer fra NVE-tabellen på fyllingsgradssiden. Ikke skriv «lav fyllingsgrad gir høye priser»: grafen sier det motsatte om koblingen etter 2021.

---

### Strukturbruddene mangler i hendelseslogg og grafer
- **Perspektiv:** økonomi
- **Side:** Hendelser og alle tidsseriene (markører ▾)
- **Spørsmålet en leser stiller:** "Hva er det som skjedde i 2022 og 2024, og er det derfor grafene ser annerledes ut?"
- **Forslag:** Hendelseslogga viser i dag NordLink (des. 2020), NSL (okt. 2021), Norgespris (okt. 2025) og NSL-begrensningen (des. 2026). Graf-markørene viser fire. Legg til (hver med kilde i `data/events.yaml`):
  - Flytbasert kobling i Norden (2024): dato og kilde fra Statnett eller Nordic RCC må hentes, jeg har ikke bekreftet datoen her.
  - Overgang til 15-minuttspriser i day-ahead (1. oktober 2025, slik prisesiden allerede skriver).
  - Energikrisen: velg en datert, kildebelagt hendelse (for eksempel full invasjon i Ukraina 24. februar 2022, eller en dato for stans av russisk gass) i stedet for en uklar «krise»-markør. Beskrivelsen gjengir kilden og sier ikke at den forklarte prisene.
  Legg også til en liten linje i «Om loggen»: markørene er tidspunkter, ikke forklaringer.
- **Hvorfor:** Prinsippene ber om at viktige punkter er notert på selve grafen. Uten 2022 og 2024 står den høyeste toppen og den største prisforskjellen uten noe å lese dem mot. Leseren kan trekke egne slutninger uten at vi gjør det.
- **Data som trengs:** finnes (kilder må skaffes: Statnett/ACER/Nord Pool-meldinger for datoene; Nord Pool-data er ikke til nettsiden, men en offentlig melding om datoen kan siteres).
- **Omfang:** liten (< 1 t) per hendelse når datoen og kilden er funnet; to til tre hendelser er i underkant av en kveld.
- **Risiko:** Energikrisen er politisk og faglig ladet. Hold beskrivelsen til én kilde og ett faktum. Og igjen: markørene innbyr til årsakstolkning, og teksten under må si at de ikke er det.

---

### Plan for regimemodellen: stripe, bidrag og hva-om (til den kommer)
- **Perspektiv:** data
- **Side:** Pris og regimer (erstatter «Regimemodellen kommer»-boksen), eventuelt ny side «Modellen»
- **Spørsmålet en leser stiller:** "Er prisen normal nå, eller er vi i en stresset periode, og hva er det som driver det?"
- **Forslag:** Tre elementer som bygger på hverandre, i denne rekkefølgen:
  1. **Regimestripe** rett under månedsprisgrafen på felles tidsakse: en tynn stripe der fargen viser sannsynligheten for stresset regime (lys til mørk), med de samme hendelsesmarkørene. Hold over stripa for å se prosent og et 90 %-intervall.
  2. **Bidrag:** for en valgt dato, en enkel horisontal stolpe med hva fyllingsgrad, import/eksport, gasspris og vind «bidrar» med til regimesannsynligheten i modellen, med intervall. Språk: «i modellen bidrar X med Y», aldri «skyldes».
  3. **Hva-om:** én glidebryter (fyllingsgrad i NO2, f.eks. −30 til +10 pp fra normalen) med resten holdt fast på siste observerte verdier, og en fordeling av prisforskjellen mot Tyskland. Skriv tydelig «gitt modellen, og alt annet likt».
  Før modellen er klar kan stripa lages som en plassholder med antatt regime fra enkel terskel på prisforskjell, merket som «enkel tommelfingerregel, ikke modellen». Det er bedre å vente enn å vise noe som ligner modellen.
- **Hvorfor:** Gjør modellen forståelig for den som ikke leser likningene, og viser usikkerheten slik Om-siden lover.
- **Data som trengs:** ENTSO-E (flyt og import/eksport, produksjon, forbruk), gasspris (TTF) og CO2-pris, og NO2-resultatene i `results/`. Gass og CO2 står allerede som «Kommer» på kontinentsiden. Lisens må sjekkes: ICE TTF er ikke åpen, så en åpen kilde må finnes først (jeg har ikke funnet ut hvilken, og sier det ærlig).
- **Omfang:** stor (flere økter)
- **Risiko:** Krever modell som ikke finnes ennå, og `models/` er Augusts. Hva-om-glidebryteren er mest utsatt for å bli lest som årsak. Hvis den tas med, må den ha forbehold rett ved siden av. Prioriter stripa og bidrag først, og ta hva-om sist eller skip den.

---

Hvis redaktøren bare velger én av mine, bør det være nr. 1, fordi den gjør mekanismen (like priser når kablene ikke er fulle, ulike når de er det) synlig for leseren med data vi allerede har, og den skaper grunnlaget for resten.
