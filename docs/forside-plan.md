# Plan: ny forside, «Hva har endret seg?»

Status: **utkast til August** (2026-12-20). Bygger på `redaksjon/2026-12-20-sporsmal/beslutning.md`
(godkjent, vedtak 1–5) og Augusts føringer:

- Innsikt, ikke rådata. Forsiden svarer på «Hva har endret seg i strømmarkedet, og hvorfor er
  strømmen dyrere enn før?».
- **Få, rike figurer** i stedet for én figur per vedtak. De skal være interaktive og vise mye informasjon
  på en ryddig måte. Ingen figurer for én dag.
- **Data først, modellen som støtte.** Alt fra modellen merkes «Modell» i teksten og kan endres
  etter hvert som modellen blir bedre.
- Fokus på PC-versjonen. Enheter forklares ikke.

## Forsiden, ovenfra og ned

1. **Tittel og ingress som spørsmål.** «Hva har endret seg i strømmarkedet siden 2015?»
2. **Tre til fire innsiktskort.** Hvert kort har ett generert utsagn med tall og en merkelapp
   (**Data** eller **Modell**), og lenker til figuren som viser det. Eksempler på form (tallene
   regnes ut, ingenting skrives for hånd):
   - *Data:* «NO2 har kostet Z % av tysk pris i 2026, mot W % i snitt i 2015–2020.»
   - *Data:* «I 2015 hadde NO2 samme pris som Vest-Danmark i A % av timene. I 2024 var andelen B %.»
   - *Data:* «Prisforskjellen mellom dag og natt i NO2 er X ganger så stor som før 2021.»
   - *Modell:* «Regimemodellen plasserer NO2 i det mest urolige regimet Y % av dagene i 2026.»
3. **Figur 1: «Tolv år i kraftmarkedet»** (hovedfiguren, se under).
4. **Figur 2: «Betyr vannet mindre enn før?»**
5. **Figur 3: «Har døgnet endret seg?»**
6. **«Hva dataene ikke kan si».** En kort boks om at NordLink, NSL og energikrisen kom innenfor
   omtrent ti måneder, og at prisdata derfor ikke kan skille dem fra hverandre (vedtak 1 og 2).
7. **Utforsk dataene.** Lenker til de eksisterende sidene (fyllingsgrad, pris, kontinentet,
   hendelser). Vind, temperatur, «siste 30 dager» og «gjennom døgnet» flyttes ut av forsiden.

## Figurene

### Figur 1: «Tolv år i kraftmarkedet» (vedtak 1 og 2, regimemodellen)

Stablede paneler med **felles tidsakse 2015 → i dag, i ukeoppløsning**, og felles hover over alle
panelene. Hendelsesmarkører med etiketter går gjennom alle panelene (NordLink, NSL, energikrisen,
flytbasert, kvartpriser, Norgespris). Knapper for «Alle år» og «Siste 5 år».

| Panel | Innhold | Type |
|---|---|---|
| a | Ukesnitt for NO2 og DE, med valg av log-akse. NL, DK1 og SE4 kan slås på. *Fase 2:* gasskraftkostnad (gass/virkningsgrad + CO2) som egen linje | Data |
| b | NO2 i % av tysk pris, rullerende 52 uker, med bootstrap-bånd. Referanselinje for snittet 2015–2020 | Data (vedtak 1) |
| c | Andel timer med lik pris som DE, DK1, NL og SE4, rullerende 13 uker, én linje per nabo | Data (vedtak 2) |
| d | Fyllingsavvik i NO2 mot glidende normal (se under) | Data |
| e | Regimestripe: sannsynligheten for hvert regime per uke, med tydelig merket **Modell** | Modell |

Oppdelingen i vedtak 1 (endring i tysk pris + endring i forholdet NO2/DE = hele endringen i NO2)
står i innsiktskortene og i hover på panel b. Referanseperioden (2015–2020) oppgis.

### Figur 2: «Betyr vannet mindre enn før?» (vedtak 3)

Spredningsplott med én prikk per uke.
- **x-akse:** fyllingsavvik i NO2 mot glidende normal.
- **y-akse:** NO2 i % av tysk pris. En meny bytter til NO2 minus DE.
- **Farge:** periode (2015–2020, 2021–2022, 2023 →).
- **Linjer:** median per periode, i intervaller av fyllingsavvik (binnede medianer).
- **To kolonner:** vinter og sommer.
- **Markering:** de siste 8 ukene er tydelig merket.
- **Hover:** uke, pris og fylling.
- **Fase 2:** ett punkt per år før 2015 (grove årstall).

### Figur 3: «Har døgnet endret seg?» (vedtak 5)

Varmekart med time på døgnet mot måned, fra 2015 til i dag.
- **Farge:** pris i forhold til døgnsnittet, så 2022 ikke drukner resten.
- **Meny:** NO2 eller DE, med felles fargeskala.
- **Panel under, samme tidsakse:** «snitt minus de fire billigste timene» per måned og andel
  negative timer.

## Data og analyse

**Glidende normal for fylling** (Augusts svar 6): Normalen for en uke i år *t* er medianen for
samme uke i årene *t−4 … t+4*, altså 2012–2020 for 2016. De siste årene har ikke fire år etter seg,
så vinduet blir kortere bakover i tid. Det oppgis i teksten. NVE-dataene går tilbake til 1995, så
vinduet er fullt fra 1999.

**Skript** (Augusts svar 8): `analysis/<navn>.py` skriver til `results/<navn>/`.
- `analysis/filling_normal.py`: glidende normal og avvik per område og uke.
- `analysis/coupling.py`: ukesnitt, forholdet NO2/DE, andel timer med lik pris per nabo,
  oppdelingen i vedtak 1, bootstrap-bånd.
- `analysis/daily_profile.py`: døgnprofil per måned, besparelse og negative timer.

Alle skriptene får tester (skjema, ingen hull, plausible verdier, og at oppdelingen summerer).
Analysene tar sekunder. Jeg foreslår derfor at Pages-workflowen kjører dem før `quarto render`,
og at resultatene ikke committes. Lokalt holder én kommando.

**Kjente fallgruver:**
- *Lik pris etter 1.10.2025:* Timesnitt av kvarterspriser er sjeldnere helt like. Andelen skal
  regnes på kvartersnivå fra oktober 2025, ellers ser det ut som om koblingen brøt sammen
  akkurat da. Rådataene har kvartersverdiene (sjekket: fire verdier per time fra oktober 2025).
- *Toleranse for «lik pris»:* Jeg foreslår 0,5 EUR/MWh. Figuren viser at resultatet ikke
  endrer seg vesentlig med 0,1 og 1,0.
- *DE før 30.09.2018 er DE-AT.* Merkes i figuren.

**Hendelser** (Augusts svar 3): Flytbasert (oktober 2024) og energikrisen legges i
`data/events.yaml` med kilde. Datoene hentes fra primærkildene.

**Nye data** (Augusts svar 4 og 5, fase 2): Lisensen for hver kilde sjekkes før ingest.
- Gass: Verdensbankens Pink Sheet.
- CO2: Ember.
- HICP: Eurostat.
- Produksjon per type i Tyskland: SMARD.
- Årspriser før 2015: NVE eller SSB.

## Rekkefølge (én PR hver)

1. `analysis/`: glidende normal og koblingsmål, med tester. Workflow-steget som kjører dem.
2. Ny `index.qmd`: innsiktskort, Figur 1 og «Hva dataene ikke kan si». Gamle forsidepaneler
   flyttes ut. Hendelsene legges til.
3. Figur 2.
4. Figur 3.
5. Lisenssjekk og ingest av gass og CO2. Gasskraftkostnaden legges inn i Figur 1, panel a.
6. Utkast til det nye spørsmålet i `docs/redaksjonelle-prinsipper.md`, som August godkjenner
   (dokumentet er hans).

Etter steg 2 tar jeg skjermbilder (desktop) og viser deg forsiden før vi går videre.

## Åpne spørsmål til August

1. **Glidende normal i regimemodellen:** En sentrert normal bruker framtidige år. Det er greit for
   å beskrive, men i `evaluate.py` (log score ett steg fram) lekker det framtidig informasjon. Mitt
   forslag er at figurene bruker den sentrerte normalen, og at modellens evaluering beholder en
   normal som bare ser bakover. Er du enig?
2. **Resultater fra analysene:** Er det greit at de regnes ut under bygget og ikke committes?
