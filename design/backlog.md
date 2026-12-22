# Design-backlog

Designsjefen holder denne oppdatert. Status: `idé` → `vedtatt` → `godkjent` (August) →
`prototype` → `på nettsiden` | `forkastet`.

Sist oppdatert: designmøte 2026-12-22 (`design/2026-12-22/beslutning.md`). `vedtatt` betyr at
designsjefen foreslår det. `plan (bølge n)` betyr at det er med i bølgeplanen og vedtas i detalj på et
senere møte. Bygging venter på at August godkjenner beslutningen. Ingen figur byttes på nettstedet
før August har sett prototypen.

## Strømprisen

| Id | Figur | Side | Erstatter | Status | Mappe |
|---|---|---|---|---|---|
| spotpris | Spotpris NO1–NO5 og Norge (vektet med forbruk). Valg: område (knapper med dagens pris), periode 24 t / uke / måned / år / 5 år / alle år, enhet. Nytt mønster for hendelsesetiketter. OJS | Hva koster strømmen? (ny landingsside) | pris-1, pris-2, pris-5, tabellen på pris.qmd, prispanelet i index-1, hendelser-1 | på nettsiden (bølge 1) | `design/figurer/spotpris/` |
| regningen | Regningen per fylke: strøm, nettleie, avgifter, strek for 2015–2019 og endring. Årsslider 2008–2025 med ▶ | Hva koster strømmen? | fylker-2, fylker-3 | revidert 22.12 (runde 2): prikk per fylke, 2015–19 mot siste år | `design/figurer/regningen/` |
| scenario-design | Samme verktøy i nytt oppsett: fast panel med snarveier, «Juster selv» lukket, fem resultatkort, større månedsgraf, tekst i faner | Hva om året hadde vært annerledes? | oppsettet i scenario-1 og scenario-2 | på nettsiden (PR, venter på August) | `design/figurer/scenario-design/` |
| meny-struktur | Menyen fra sju til fem punkter, navn som spørsmål, `aliases` for gamle adresser | (meny) | | plan (bølge 1, bytte-PR) | |
| landet-delte-seg | fylker-1 flyttet. Farger etter prisområde og hendelser | Hva har endret seg? | fylker-1 (på fylker.qmd) | revidert 22.12 (runde 2): Oslo lilla, diskrete hendelser | |
| hendelseslogg | Hendelser ut av menyen, tidslinjen fjernes, lista beholdes som oppslag | Hendelsesloggen | hendelser-1 | plan (bølge 1) | |
| prisfingeravtrykk | To varmekart, uke × time siden 2015: % av ukesnittet og EUR/MWh. Valg: område (nå NO1–NO5 og naboene), periode | Hva har endret seg? | index-2, pris-3 | revidert 22.12 (runde 2): bare øverste panel | `design/figurer/prisfingeravtrykk/` |
| prisfordeling | Andel timer per måned i prisbånd (under 0 … over 200), stablet areal. Valg: område | Hva har endret seg? | plassen etter index-1 | fjernet 22.12 (runde 2), tallet står under døgnfiguren | |
| underliggende-pris | **Modell:** underliggende prisnivå med bånd fra `results/trends/`. Valg: område, nivå eller bidrag | Hva har endret seg? | regimestripen i index-1 | skjult 22.12 (runde 2): for mye årsaksspråk | |
| vannaar | Varmekart uke × år (1995 →), avvik fra glidende normal. Valg: område, magasin / snø / begge | Hvor mye vann har vi? | fyllingsgrad-1, fyllingsgrad-2, fyllingspanelet i index-1 | revidert 22.12 (runde 2): måned × år, ett kart | |
| vannet-og-prisen | index-3 flyttet. y-akse: NO2 minus snittet av DE, NL, DK1, SE4 | Hvor mye vann har vi? | index-3 | revidert 22.12 (runde 2): to paneler over tid, alle soner | |
| sammenkobling | To paneler: netto flyt per nabo per måned, og andel tid med samme pris eller prisforskjell per nabo | Hvordan henger vi sammen med Europa? (flyttet fra Hva har endret seg?) | panelet «% av tysk pris» i index-1, pris-6, kontinentet-3 | revidert 22.12 (runde 2): prisforskjell i øre med fortegn | `design/figurer/sammenkobling/` |
| produksjon-naboer | Små multipler per land, andel per kilde per måned | Hvordan henger vi sammen med Europa? | kontinentet-1, kontinentet-2 | revidert 22.12 (runde 2): Tyskland, Norge i boks | `design/figurer/produksjon-naboer/` |
| prissiden | Opprydding på pris.qmd | Prisen i fem områder | | forkastet (pris.qmd fjernes) | |
| fylkesregning | Regningen per fylke 2008–2025 med valg | Strømprisen der du bor | | forkastet (erstattet av regningen) | |
| egen-tidslinje | Paneler på felles tidsakse som leseren slår av og på. OJS | Hva har endret seg? | | parkert (spotpris dekker mye) | |
| fylling-normal | Avvik med glidende normal | Fyllingsgrad | | slått sammen med vannaar | |
| vind-og-pris | Vind mot pris siden 2015 | Kontinentet | | forkastet (August: vind gir lite) | |
| vaer-samlet | Vind og temperatur i én figur | Kontinentet | | forkastet | |
| temperatur-og-pris | Temperatur mot pris per område | (ikke bestemt) | | parkert (mulig hover i spotpris) | |

## Kraftbalansen

| Id | Figur | Side | Erstatter | Status | Mappe |
|---|---|---|---|---|---|
| flyt-og-prisforskjell | Flyt mellom norske områder mot prisforskjellen samme time | Er nettet flaskehalsen? | (ikke bestemt) | idé (lisens for NO1–NO5 nå avklart, fra des. 2021) | |
| flytkart-aar | Slider for år i flytkartet på `kablene.qmd` | Hva bruker vi kablene til? | Dagens kart med to faste år | idé | |
| flytkart | Skjematisk kart med piler per grense på forsiden | Hva har endret seg? | | forkastet, dekket av `kablene.qmd` | |

Bakgrunn for `prisfingeravtrykk`, `sammenkobling`, `flytkart` og `egen-tidslinje`:
`docs/figurplan-strompris.md` (2026-12-21). Bølgeplanen for Strømprisen: `design/2026-12-22/beslutning.md`.
