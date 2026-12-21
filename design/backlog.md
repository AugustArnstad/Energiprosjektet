# Design-backlog

Designsjefen holder denne oppdatert. Status: `idé` → `vedtatt` → `godkjent` (August) →
`prototype` → `på nettsiden` | `forkastet`.

Sist oppdatert: designmøte 2026-12-21 (`design/2026-12-21/beslutning.md`). `vedtatt` betyr at
designsjefen foreslår det. Bygging venter på at August godkjenner beslutningen.

| Id | Figur | Side | Erstatter | Status | Mappe |
|---|---|---|---|---|---|
| prissiden | Opprydding: tre figurer ut, og «I år mot tidligere år» får alle fem områdene med åpen pris | Prisen i fem områder | pris-2, pris-5, pris-7 | vedtatt (1) | `design/figurer/prissiden/` |
| prisfingeravtrykk | To varmekart, uke × time siden 2015: pris i % av ukesnittet og pris i EUR/MWh. Valg: område, periode | Hva har endret seg? | index-2 (døgnprofilen), pris-3 | vedtatt (2) | `design/figurer/prisfingeravtrykk/` |
| sammenkobling | Fire rader, én per nabo: andel av tiden med samme pris, eller NO2 minus naboen. Valg: mål, periode | Hva har endret seg? | Panelet «NO2 i % av tysk pris» i index-1, pris-6 | vedtatt (3) | `design/figurer/sammenkobling/` |
| fylkesregning | Regningen per fylke 2008–2025. Valg: strøm / nettleie / avgifter / hele regningen / endring mot 2015–2019 | Strømprisen der du bor | fylker-1, fylker-2, fylker-3 | idé (første kandidat neste møte) | |
| egen-tidslinje | Paneler på felles tidsakse som leseren slår av og på (pris, fylling, eksport, sammenkobling, temperatur, vind, Modell: regimer). OJS | Hva har endret seg? | index-1, index-3, det meste av Kontinentet | idé (etter vedtak 2 og 3) | |
| fylling-normal | Avvik siden 1995 med samme glidende normal som forsiden | Fyllingsgrad | fyllingsgrad-2 | idé (venter på August) | |
| vind-og-pris | Vind mot pris siden 2015, per periode, for alle områdene med åpen pris | Kontinentet | kontinentet-1, kontinentet-3 | idé | |
| vaer-samlet | Vind og temperatur i én figur med meny | Kontinentet | kontinentet-1, kontinentet-2 | idé | |
| temperatur-og-pris | Temperatur mot pris i NO2, per periode. Andre områder venter på lisens | (ikke bestemt) | (ikke bestemt) | idé | |
| flyt-og-prisforskjell | Flyt mellom norske områder mot prisforskjellen samme time | Er nettet flaskehalsen? | (ikke bestemt) | idé (venter på lisens for NO1, NO3–NO5) | |
| flytkart-aar | Slider for år i det flytkartet som finnes på `kablene.qmd` | Hva bruker vi kablene til? | Dagens kart med to faste år | idé | |
| flytkart | Skjematisk kart med piler for flyt per grense på forsiden | Hva har endret seg? | (ny) | forkastet som ny figur, dekket av `kablene.qmd` | |

Bakgrunn for `prisfingeravtrykk`, `sammenkobling`, `flytkart` og `egen-tidslinje`:
`docs/figurplan-strompris.md` (2026-12-21).
