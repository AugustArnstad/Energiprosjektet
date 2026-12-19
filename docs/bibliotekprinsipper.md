# Bibliotekprinsipper

*Felles grunnlag for `innsamler`, `kildeleser` og `kobler`. Redaktøren og journalistene bruker også styrkeskalaen. August eier dokumentet, og bare han endrer det.*

## Hva biblioteket er til for
Biblioteket gir **bakgrunn** til tallene på siden. Det skal vise hva myndigheter, fagmiljøer, bransje og andre stemmer i debatten har sagt, presist og etterprøvbart. Biblioteket forklarer ikke dataene. Det gjør modellene. Biblioteket viser hva andre har sagt om dem.

## Mappestruktur
```
library/
├── sources.yaml      # kildelista (innsamler leser, August godkjenner endringer)
├── seen.csv          # alle URL-er innsamler har vurdert
├── queue/            # køfiler fra innsamler, én per kjøring
├── raw/              # originaldokumenter (i .gitignore)
└── summaries/        # sammendrag fra kildeleser (i git)
reports/kontekst/     # utkast fra kobler
data/events.yaml      # hendelsesloggen
```

## Hva som regnes som en kilde
**Med:** rapporter, analyser, statistikkmeldinger, prognoser, offentlige vedtak, høringssvar og pressemeldinger om vedtak og hendelser fra kildene i `sources.yaml`.
**Ikke med:** meningsinnlegg, kommentarer og nyhetssaker. Unntaket er innlegg fra en person eller organisasjon som selv står i kildelista, og som legger frem egne tall eller regnestykker (f.eks. en forsker som publiserer en kostnadsberegning).

## Balanse i kildelista
Kildelista skal over tid dekke alle disse gruppene. Innsamler sier fra når en gruppe mangler.
- **Myndigheter og systemoperatører:** NVE, Statnett, Energidepartementet, ENTSO-E, ACER
- **Bransje:** Statkraft, Fornybar Norge, Norsk Industri, kraftselskaper
- **Forskning og uavhengige:** NTNU, SINTEF, IFE, DNV, Ember, Agora, Fraunhofer
- **Utvalg og offentlige utredninger:** NOU-er, Kjernekraftutvalget, Energikommisjonen
- **Ulike sider i debatten:** organisasjoner som er kritiske til henholdsvis kabler, havvind, kjernekraft og vindkraft på land, når de legger frem egne tall

Endringer i `sources.yaml` foreslås av agentene og godkjennes av August.

## Id og filnavn
`<utgiver>-<ÅÅÅÅ-MM-DD>-<kort-slug>`, med små bokstaver og bindestrek, uten æøå (`æ→ae`, `ø→o`, `å→a`).
Eksempel: `nve-2026-10-15-kvartalsrapport-q3`. Datoen er publiseringsdatoen.

## Frontmatter for sammendrag
| Felt | Type | Merknad |
|---|---|---|
| `id` | tekst | som over |
| `tittel` | tekst | som i dokumentet |
| `utgiver` | tekst | kort navn: NVE, Statnett, DNV, ... |
| `publisert` | dato | ÅÅÅÅ-MM-DD |
| `url` | tekst | originalen |
| `dokumenttype` | én av | `rapport`, `kvartalsrapport`, `ukerapport`, `prognose`, `vedtak`, `høring`, `pressemelding`, `utredning`, `annet` |
| `periode_dekket` | to datoer | perioden dokumentet handler om |
| `prisområder` | liste | bare de som faktisk omtales: `NO1`–`NO5`, `DE`, `GB`, `NL`, `DK1`, `SE3`, ... |
| `temaer` | liste | bare fra listen under |
| `lest_av`, `lest_dato` | tekst, dato | |

## Faste temaer
`spotpris`, `prisområder`, `fyllingsgrad`, `tilsig`, `snø`, `import-eksport`, `utenlandskabler`, `nett-kapasitet`, `flytbasert`, `kraftbalanse`, `forbruk`, `vindkraft`, `havvind`, `solkraft`, `kjernekraft`, `vannkraft`, `gass`, `co2`, `kontinentet`, `politikk`, `strømstøtte`, `kostnader`, `prognose`.
Nye temaer foreslås til August, og legges ikke til fritt.

## Sitering
- Hver påstand og hvert tall i et sammendrag har **sidetall eller seksjon**. Uten kilde i dokumentet skal det ikke med.
- Sitater er ordrette og på originalspråket.
- Agentene bruker ikke egen bakgrunnskunnskap til å fylle hull.
- Det skilles alltid mellom hva en kilde **observerer**, **forklarer**, **forventer**, **anbefaler** og **vedtar**.

## Styrkeskala for koblinger
Brukes av `kobler`, og av redaktøren og journalistene når de vurderer tekst som knytter data til kilder.
| Styrke | Betydning | Lov formulering på siden |
|---|---|---|
| **A** | Kilden omtaler selv denne endringen og gir en forklaring | «NVE forklarer økningen med …» |
| **B** | Kilden beskriver en mekanisme som kan henge sammen med endringen, i samme tidsrom, uten å nevne endringen | «Endringen kan sees i sammenheng med … som NVE beskrev i …» |
| **C** | Generell bakgrunn uten direkte tidsmessig sammenheng | Bare i «Les mer», ikke i forklaringen av grafen |
| **Uenighet** | Kilder forklarer det samme ulikt | Begge sider vises likt, med egne tall |

Aldri «skyldes», «førte til» eller «på grunn av» med mindre kilden selv sier det, og da som kildens påstand.

## Godkjenning
Ingenting fra biblioteket eller kobleren publiseres uten at August har godkjent det i en PR. Status i utkast er alltid `utkast` til August endrer den til `godkjent`.
