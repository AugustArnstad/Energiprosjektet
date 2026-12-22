# Oppdrag, designmøte 2026-12-22

**Bygger på:** `main`, commit d8dac55 (`git pull --ff-only`, «Already up to date»).
**Sidefil:** `docs/sider/stromprisen.md` (flaggskipet Strømprisen, én modul). Alle sju sidene i
nedtrekksmenyen: `index`, `fylker`, `pris`, `fyllingsgrad`, `kontinentet`, `scenario`, `hendelser`.

Siden er bygget lokalt med `quarto render site/` (etter at det ignorerte
`results/daily_profile/` ble generert på nytt, se figurlista).

## Fokuset fra August (ordrett, delt opp per side)

**Strømprisen (ny landingsside).** «Når man trykker på Strømprisen ønsker jeg at man får opp
spotpriser på strøm. Man bør kunne velge mellom å se siste 24 timer, siste uke, siste måned, siste år,
siste 5 år og alle år. Bare spotpris, med hendelser. Sørg for at labelsa for hendelsene blir bedre enn i
dag. I tillegg bør det være mulig å filtrere på regioner i Norge og generelt. Det var liksom den første
siden som møter deg.»

**Nedtrekksmenyen.** «Jeg ønsker å beholde nedtrekksmenyen, men det må gi litt mer mening.»

**Hva har endret seg?** «… trenger ikke strømpris grafen nå som den er på hovedmenyen. Figuren med
"prosent av tysk pris" er litt overflødig etter min mening. Fyllingsgraden er fin, men modellfiguren
med regimer er vanskelig å lese og gir ikke mening her. Derfor tenker jeg at vi her må finne noen
figurer som baserer seg mer på trender enn det gjør på nåværende tidspunkt. Foreslå figurer her.»

**Strømprisen der du bor.** «… blir også litt overflødig nå med den første siden. Figuren på at landet
delte seg hører heller hjemme i "Hva har endret seg" enn på denne siden. Hva regningen består av bør
flyttes til Strømprisen siden, og figuren er grei nok men gjør den litt mer clean. Kanskje den kan slås
sammen med "Hvem betaler mer enn før?"? Man kunne nok brukt mindre plass på informasjonen i de to
grafene.»

**Prisen i fem områder.** «… er nå nesten totalt overflødig. Fjern denne siden.»

**Fyllingsgrad.** «… gir per nå ingen viktig eller interessant info. Om det skal være en egen side,
eller være på Strømpris siden får du bestemme, men per nå er Fyllingsgrad siden altfor dårlig.
Figurene er for enkle, statiske og uinteressante. Enten slå dette sammen med Strømprisen, bruk
informasjonen fra denne siden i de andre sidene som ledd i figurer, eller fiks siden.»

**Kontinentet.** «Inneholder nå kun rådata. Dette vil vi ikke ha. Vinddataen er sykt random og
usikker, og vil variere naturlig, så det gir liksom ingenting. Her må det mer frem kanskje hva som
produserer strømmen, hvor mye strøm og hvordan Norge henger sammen med kontinentet. Dette er
spørsmålene som er relevante. Helrenovering av siden.»

**Hva om året hadde vært annerledes?** «… er kanskje den beste siden i hva som ligger bak siden.
Problemet er at designet er klumpete og stygt. Fresh opp siden, gjør det enklere å navigere, og jeg
synes kanskje den modellfiguren er litt for lite. Det er liksom bare prisendring, men tar fremdeles opp
hele siden. Hold det bak siden det samme, men fiks designet.»

**Hendelser.** «Denne er litt tynn foreløpig. Mulig det kanskje heller er en fotnote et annet sted,
enn en egen side. Ta en vurdering og fiks.»

**Arbeidsflyt.** «Kan jeg få screenshots og forslag, før du går videre med det? Så kan jeg løpende gi
tilbakemeldinger på om jeg synes den og den siden er god nok, før du starter å lage PR'er?»

## Hva dette betyr for møtet

- August har allerede tatt flere beslutninger (ny landingsside, fjern `pris.qmd`, flytt fylker-1,
  slå sammen fylker-2 og fylker-3, helrenover Kontinentet, nytt design på scenario). Designsjefen skal
  **utforme** dem, ikke vurdere om de skal skje.
- Grensen på **høyst 3 vedtak** gjelder fortsatt per møte. Her er det mer arbeid enn tre vedtak. Ordne
  alt arbeidet i en rekkefølge (bølger), vedta de tre første i detalj og legg resten som plan.
- August vil se **skisser og skjermbilder side for side** før PR. Hvert vedtak bør derfor være én side
  (eller én figur) som kan bygges som prototype med `/ny-figur`, vises og godkjennes alene.
- Vedtakene fra 21.12 (`prissiden`, `prisfingeravtrykk`, `sammenkobling`) er ikke godkjent ennå.
  `prissiden` faller bort når `pris.qmd` fjernes. Vurder om de to andre fortsatt passer.

## Data å vite om (fra `docs/datakatalog.md`, oppdatert i dag)

- Åpne timepriser for NO1–NO5 fra 2021-12-01 til i morgen (hvakosterstrommen.no). **Før des. 2021
  finnes åpen pris bare for NO2** (Energy-Charts, fra 2015). «Alle år» og «siste 5 år» kan derfor bare
  vise alle fem områder fra des. 2021. Det finnes ingen samlet pris for Norge. Den må lages, for
  eksempel vektet med forbruk fra Elhub. Det valget er ikke tatt.
- Hendelsene (`data/events.yaml`, 11 stk., 3 skjult) har bare `tittel` og `prisområder`. Det finnes ikke noe
  kortfelt for etiketter.
- Kontinentet: åpen flyt per grense per time siden 2015 (15 grenser), årlig produksjon per kilde (SSB),
  månedlig produksjon og forbruk per område (Elhub), priser DE, NL, DK1, SE4. Norsk produksjon per
  kilde **per time** er bare ENTSO-E og kan ikke publiseres. Elhub kan gi produksjon per kilde og
  område hvis ingesten beholder gruppen (kodeendring).
- Ferdige trendmodeller i `results/trends/` brukes ikke av noen side.

## Det August allerede har sagt (minne og tidligere møter)

- Data først. Modellen er bare et supplement. Trender knyttet til hendelser, ikke daglige priser.
  Ikke Tyskland-sentrert.
- Desktop først, men mobil skal ikke knekke. Ingen forklaring av enheter.
- `kablene.qmd` har flytkart og døgnrytme per kabel, og `nettet.qmd` har prisforskjell mellom norske
  områder. Kontinentet-siden må ikke bygge det samme to ganger. Den kan lenke dit eller ta over.

## Figurer som ikke kunne fanges

Ingen. Scenarioverktøyet er ikke Plotly fra Python, så det er fanget som fire utsnitt (hele verktøyet,
områdene, månedsgrafen, utvekslingsgrafen). Bildene viser standardvalget. Andre menyvalg er ikke
fotografert.
