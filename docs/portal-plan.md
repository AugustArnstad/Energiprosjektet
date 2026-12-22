# Plan for portalen

*Foreløpig plan, desember 2026. Oppdateres etter hvert som data og modeller kommer på plass.*

## Mål og prinsipp

Portalen skal samle kilder om det norske kraftmarkedet og sette dem i sammenheng.
**Konteksten skal komme fra visualisering av data, ikke fra tekst.** Teksten forklarer kort
hva man ser på. Sammenhengene skal man se selv, ved at grafene deler tidsakse, har de
samme hendelsesmarkørene og bruker de samme visuelle konvensjonene.

## Arkitektur: fem temaer

Menyen har ett kort navn per tema. Selve siden har spørsmålet som overskrift.

| Tema | Spørsmål | Første versjon | Status |
|---|---|---|---|
| **Strømprisen** | Hva har endret seg i strømmarkedet? | Forsiden, med undersidene Pris og regimer, Fyllingsgrad, Kontinentet og Hendelser | På plass |
| **Kjernekraft eller havvind** | Hva koster det, og hvorfor er ekspertene uenige? | Partenes tall i en tabell og kostnadsanslagene over tid | Bare innledning |
| **Kraftbalansen** | Har Norge fortsatt strøm til overs? | Produksjon og forbruk per år (SSB), fremskrivinger (NVE og Statnett) og hvor ofte været gir underskudd | Tre sider: overskuddet, hvem som bruker strømmen (med datasentre og Norgespris) og nettet som flaskehals |
| **Verden** | Hva bygger verden av energi, og hvor går pengene? | Strømproduksjon per kilde (Ember) og prognose mot fasit for sol | Bare innledning |
| **Politikk og vedtak** | Hvilken retning har politikerne satt? | Retningskart med 15–20 vedtak og 5–8 voteringer | Bare innledning |

Status, plan og figurer for hvert tema står i én fil per flaggskip i `docs/sider/`.

Temasidene følger samme mal:

1. Spørsmål og ingress.
2. Hovedgraf som viser utvikling over tid, med hendelsesmarkører.
3. «Hva sier partene»: hver aktør med egne tall og lenke til kilden.
4. Ett lite, åpent analyseelement.
5. Utforsk dataene.
6. Kilder og når siden sist ble oppdatert.

**Hvert faktum har én hjemmeside, og de andre lenker dit.** Vedtaket om Norgespris hører for
eksempel til Politikk og vedtak, og virkningen på forbruket til Kraftbalansen.

### Videre innhold under Strømprisen

- **Forsiden:** netto eksport.
- **Fyllingsgrad:** tilsig og snø mot normalen, massebalanse og prognose.
- **Prisen i fem områder:** regimestripe, bidrag til prisen.
- **Kontinentet:** vindproduksjon, gass- og CO₂-pris.
- **Hendelser:** forslag fra agentene (`innsamler` → `kildeleser` → PR).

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
| Produksjon, forbruk og handel per år | SSB, tabell 08307 | Åpent, CC BY 4.0 | **Ferdig**, sjekkes månedlig |
| Strømpris, nettleie og avgifter per fylke | SSB, tabell 11011 | Åpent, CC BY 4.0 | **Ferdig**, årlig fra 2008 |
| Forbruk per gruppe | SSB, tabell 14489 | Åpent, CC BY 4.0 | **Ferdig**, sjekkes månedlig |
| Datasentre og antall med Norgespris | Elhub, åpne data | Åpent, CC BY 4.0 | **Ferdig**, månedlig |
| Forbruk med og uten Norgespris | Elhub, åpne data | Åpent, CC BY 4.0 | **Ferdig**, engangsuttrekk til april 2026 |
| Produksjon, forbruk og nettap per område | Elhub, åpne data | Åpent, CC BY 4.0 | **Ferdig**, månedlig, fra 2021 |
| Vind og temperatur | Open-Meteo (ERA5 og værmodeller) | Åpent, ikke-kommersiell bruk, krever kreditering | **Nå** |
| Hendelser | Manuell YAML, senere forslag fra agentene | | **Nå** |
| Tilsig og snø | NVE HydAPI | Gratis nøkkel | Nøkkelen er på plass |
| Priser NO2, DE, NL, DK1, SE4 | Energy-Charts (data fra Bundesnetzagentur / SMARD.de) | Åpent, CC BY 4.0, krever kreditering | **Ferdig**, daglig, fra 2015 |
| Priser NO1–NO5 | [Hva koster strømmen.no](https://www.hvakosterstrommen.no/strompris-api) | Åpent uten nøkkel, «til hva som helst». De ber om kreditering | **Ferdig**, daglig, fra desember 2021 |
| Priser NO1, NO3, NO4, NO5 før desember 2021 | ENTSO-E og Energy-Charts har dem | Kan **ikke** publiseres: spotpriser (12.1.D) står ikke på ENTSO-Es [liste over data til fri gjenbruk](https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961-Legal-Terms-and-Conditions) | Bare lokalt, til modellene |
| Pris Storbritannia (NSL) | Ingen åpen kilde funnet ennå | | Uavklart |
| Flyt over grensene og mellom prisområdene | ENTSO-E (12.1.G) | Åpent, CC BY 4.0, gratis nøkkel | **Ferdig**, ukentlig, fra 2015 |
| Produksjon per type og forbruk i andre land | ENTSO-E | Kan **ikke** publiseres (6.1.A og 16.1 står ikke på lista) | Bare lokalt |
| Gasspris (TTF) | Ingen gratis daglig offisiell kilde funnet | Månedlig gratis via IMF/Verdensbanken (FRED). Daglig koster penger. | Uavklart |
| CO₂-pris (EUA) | Ingen gratis daglig sekundærmarkedspris funnet | EEX auksjonspriser er offentlige | Uavklart |

## Rekkefølge

1. **Nå, uten nøkler:** sidearkitektur, Open-Meteo (vind på kontinentet, temperatur i
   Norge), hendelseslogg med side og markører, priser for NO2 og naboland fra
   Energy-Charts.
2. **Når August har HydAPI-nøkkel:** tilsig og snø på siden om fyllingsgrad.
3. **Nå som ENTSO-E-nøkkelen er her:** flyten på siden; områdeprisene fra 2015 bare
   lokalt, i datasettet til modellen;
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

- **Hva koster strømmen.no:** henter prisene fra ENTSO-E og regner om til kroner. Vilkårene er
  en setning på API-siden, ikke en navngitt lisens. Trekker de den tilbake, må figurene ned.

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
