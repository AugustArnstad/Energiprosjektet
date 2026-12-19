# Plan for portalen

*Foreløpig plan, desember 2026. Oppdateres etter hvert som data og modeller kommer på plass.*

## Mål og prinsipp

Portalen skal samle kilder om det norske kraftmarkedet og sette dem i sammenheng.
**Konteksten skal komme fra visualisering av data, ikke fra tekst.** Teksten forklarer kort
hva man ser på. Sammenhengene skal man se selv, ved at grafene deler tidsakse, har de
samme hendelsesmarkørene og bruker de samme visuelle konvensjonene.

## Arkitektur: sider ordnet etter spørsmål

| Side | Spørsmål | Innhold nå | Innhold senere |
|---|---|---|---|
| **Situasjonen nå** (forside) | Hvordan står det til akkurat nå? | Små grafer: pris NO2 og Tyskland, fyllingsgrad, vind på kontinentet, temperatur | Pris per område, regimesannsynlighet, netto eksport |
| **Vann** | Hvor mye vann har vi, og hvor kommer det fra? | Fyllingsgrad | Tilsig og snø mot normalen, massebalanse og prognose for fyllingsgraden |
| **Pris og regimer** | Hva forklarer prisen, og er vi i et stresset regime? | NO2 og naboland (DE, NL, DK1, SE4) fra Energy-Charts: siste 30 dager, døgnprofil, sesong, siden 2015, forskjell NO2–Tyskland, pris mot fyllingsgrad | Priser NO1, NO3–NO5, regimestripe, bidrag til prisen, hva-om-verktøy |
| **Kontinentet** | Hva skjer der vi er koblet til? | Vind i Nord-Tyskland og Nordsjøen, tysk pris mot vind | Vindproduksjon, gass- og CO₂-pris |
| **Hendelser** | Hva har skjedd som kan ha betydning? | Hendelseslogg (`data/events.yaml`) | Forslag fra agentene (`innsamler` → `kildeleser` → PR) |
| **Om prosjektet** | Hva er dette, og hvordan er det laget? | Prinsipper, kilder, plan | Metodesider per modell |

### Felles visuelle byggeklosser

- **Sesongbånd:** i år og i fjor mot median og spennet fra laveste til høyeste de siste N
  årene. Brukes for fyllingsgrad, vind, temperatur, tilsig og snø, slik at alle «mot
  normalen»-grafer leses på samme måte.
- **Felles tidsakse og hendelsesmarkører:** alle tidsserier kan vise hendelsene fra
  `data/events.yaml` som vertikale markører.
- **Regimestripe** (når modellen er på ekte data): et smalt bånd under tidsseriene som
  viser sannsynligheten for stresset regime.
- **Faste farger:** i år er blå og i fjor oransje. Normalen er grå og stiplet, og spennet
  er et lysegrått bånd. Samme område har samme farge overalt.

## 1. Kobling mellom prismodellen og fyllingsgraden

- **I dag (utkast v1):** avvik fra normal fyllingsgrad er en forklaringsvariabel i
  prisregresjonen, med egen koeffisient per regime.
- **Mer naturlig:** fyllingsgraden påvirker sannsynligheten for å *bytte* regime (Markov-
  switching med tidsvarierende overgangssannsynligheter, der overgangsmatrisen avhenger
  av fyllingsavviket gjennom en logit). Økonomisk begrunnelse: *vannverdien*. Lave
  magasiner gir høyere vannverdi og tettere kobling til kontinentet.
- **Forbehold:** fyllingsgraden er ikke eksogen. Produsentenes valg påvirker den, og
  prisene påvirker produsentenes valg. Netto eksport har samme problem. Tilsig og snø er
  nærmere eksogene (vær), og bør inn som forklaringsvariabler eller instrumenter.
- **Litteratur** (sjekkes før bruk): Janczura og Weron (2010) og Huisman og Mahieu (2003)
  om regimeskift i strømpriser; Weron (2014) om prisprognoser; Diebold, Lee og Weinbach
  (1994) om tidsvarierende overgangssannsynligheter; Førsund, *Hydropower Economics*, om
  vannverdier.
- Modellvalgene tas når ekte data er på plass. Se `models/price_regimes/README.md`.

## 2. Videre bruk av modellen og fyllingsgraden

1. **Massebalanse som state-space-modell:** fylling(t+1) = fylling(t) + tilsig − produksjon
   − flomtap. Skiller vær fra produsentenes valg, og gir prognose med usikkerhetsvifte for
   hvor lavt magasinene kan komme før snøsmeltingen.
2. **Prognosekjede:** fyllingsprognose → sannsynlighet for stresset regime → prisfordeling.
3. **Visualiseringer:**
   - regimestripe under alle tidsserier
   - bidrag til forventet pris per uke (fylling, tysk pris, eksport, sesong), som stablede
     bidrag
   - hva-om-glidebrytere for fyllingsavvik og tysk pris, med modellens prediktive fordeling
   - hendelser som markører

## 3. Datakilder

| Tema | Kilde | Tilgang | Status |
|---|---|---|---|
| Fyllingsgrad | NVE magasinstatistikk | Åpent | **Ferdig**, ukentlig |
| Vind og temperatur | Open-Meteo (ERA5 og værmodeller) | Åpent, ikke-kommersiell bruk, krever kreditering | **Nå** |
| Hendelser | Manuell YAML, senere forslag fra agentene | | **Nå** |
| Tilsig og snø | NVE HydAPI | Gratis nøkkel | Venter på at August registrerer seg |
| Priser NO2, DE, NL, DK1, SE4 | Energy-Charts (data fra Bundesnetzagentur / SMARD.de) | Åpent, CC BY 4.0, krever kreditering | **Ferdig**, daglig, fra 2015 |
| Priser NO1, NO3, NO4, NO5 | ENTSO-E (Energy-Charts har dem, men bare til privat bruk) | Gratis token | Venter på token |
| Pris Storbritannia (NSL) | Ingen åpen kilde funnet ennå | | Uavklart |
| Flyt per kabel mot kapasitet | ENTSO-E | Gratis token | Venter på token |
| Produksjon per type og forbruk | ENTSO-E | Gratis token | Venter på token |
| Gasspris (TTF) | Ingen gratis daglig offisiell kilde funnet | Månedlig gratis via IMF/Verdensbanken (FRED). Daglig koster penger. | Uavklart |
| CO₂-pris (EUA) | Ingen gratis daglig sekundærmarkedspris funnet | EEX auksjonspriser er offentlige | Uavklart |

## Rekkefølge

1. **Nå, uten nøkler:** sidearkitektur, Open-Meteo (vind på kontinentet, temperatur i
   Norge), hendelseslogg med side og markører, priser for NO2 og naboland fra
   Energy-Charts.
2. **Når August har HydAPI-nøkkel:** tilsig og snø på Vann-siden.
3. **Når ENTSO-E-token kommer:** priser for resten av Norge, flyt og produksjon; daglig
   datasett for modellen;
   modellen på ekte data; Pris og regimer-siden.
4. **Etter det:** massebalanse og prognose; prognosekjede; hva-om-verktøy.
5. **Uavklart:** gass- og CO₂-pris (krever en beslutning om kilde og eventuell kostnad).

## Kjente tekniske forhold

- **Datafiler i git vokser.** Parquet-filer skrives om ved hver oppdatering, og git lagrer
  hele den nye filen hver gang. Nye kilder deles derfor opp i én fil per år, slik at bare
  inneværende år skrives om. Priser oppdateres daglig med kvartersoppløsning og deles
  derfor opp per måned. Blir repoet for stort, flytter vi data til billig
  objektlagring (planen i `START.md`).
- **Open-Meteo:** de siste dagene er delvis prognose og kan bli revidert. Vi henter frem
  til to døgn før i dag og lagrer revisjoner. Kreditering kreves (CC BY 4.0).
- **Energy-Charts:** bare noen prisområder er åpent lisensiert (blant de norske bare
  NO2). Ingest-koden avviser et område hvis lisensen i svaret ikke er CC BY 4.0. API-et
  begrenser mange kall på kort tid (HTTP 429), så vi venter mellom kallene.

## Koblingen til biblioteket

Agentene `innsamler`, `kildeleser` og `kobler` (i `.claude/agents/`) bygger et bibliotek av
rapporter i `library/`. Hendelsesloggen `data/events.yaml` er felles grunnlag. Hendelser
vises i grafene, og `kobler` bruker dem når den skriver bakgrunn til endringer i dataene.

## Åpne spørsmål for August

1. Gass og CO₂: holder månedstall, eller er det verdt å betale for daglige data?
2. Hvilke punkter skal representere «vind på kontinentet»? Utkastet bruker fem punkter i
   Nord-Tyskland og Nordsjøen.
3. Skal temperatur vektes etter befolkning, eller vises per prisområde?
4. Hvor mye av hendelsesloggen skal kurateres manuelt, og hvor mye skal agentene foreslå?
