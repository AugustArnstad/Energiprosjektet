---
flaggskip: kraftbalanse
meny: Kraftbalansen
sider: [kraftbalansen.qmd, forbruk.qmd, nettet.qmd, kablene.qmd]
sist_oppdatert: 2026-12-22 (flyttet fra flaggskip-utkast.md, 21.12)
---
# Kraftbalansen

## Hovedspørsmål
Har Norge fortsatt strøm til overs, og hvem skal bruke den? Type: data og scenarier.

## Spørsmål leseren har
- Har Norge fortsatt et kraftoverskudd, og når kan det forsvinne?
- Hvem bruker strømmen: husholdninger, industri, datasentre, sokkelen?
- Har Norgespris endret hvor mye vi bruker?
- Er nettet flaskehalsen?
- Hva bruker vi kablene til?

## Status nå
| Underside | Fil | Innhold |
|---|---|---|
| Har vi strøm til overs? | `kraftbalansen.qmd` | Produksjon og forbruk per år (SSB 08307) |
| Hvem bruker strømmen? | `forbruk.qmd` | Forbruk per gruppe (SSB 14489), datasentre og Norgespris (Elhub) |
| Er nettet flaskehalsen? | `nettet.qmd` | Produksjon, forbruk og flyt per område (Elhub, ENTSO-E) |
| Hva bruker vi kablene til? | `kablene.qmd` | Flyt over grensene, flytkart |

## Plan
**v0:** hovedgrafen med historikk (SSB) og én fremskriving (Statnett).
**v1:** Norgespris-analysen, når vi har én hel vinter med data.

1. **Hovedgraf:** produksjon og forbruk per år fra ca. 2010, nettoeksport som skravert felt
   mellom linjene. Forlenges med fremskrivingsbånd fra Statnett (LMA 2026–2060) og NVE, side
   om side. Hydrologisk variasjon som bånd, fordi ett vått år kan skjule en trend.
2. **Forbruk per gruppe over tid.** Datasentre er vanskelig å skille ut i offisiell
   statistikk. Det skal stå tydelig, og vi bruker det beste proxy-tallet vi har.
3. **Køen:** tilknytningsforespørsler mot det som faktisk er bygd. Forespørsler er ikke forbruk.
4. **Norgespris (analyseelementet):** var husholdningsforbruket etter oktober 2025 høyere enn
   forventet ut fra temperatur og årstid? Temperaturkorrigert regresjon på Elhub-data før og
   etter, med usikkerhetsbånd. Vi viser hva vår modell sier, og at det er korrelasjon og en
   kort vinter.

## Figurer
Fra `design/backlog.md`: `flyt-og-prisforskjell` (venter på lisens), `flytkart-aar` (idé).

## Data og kilder
Elhub, SSB (08307, 14489), Statnett LMA 2026–2060 og kortsiktige analyser, NVE
kraftmarkedsanalyse 2026, Statnett driftsdata, regjeringens Norgespris-sider, TU/NHH/DN om
Norgespris, DNV. Tallrader: `kraftbalanse`, `produksjon`, `forbruk`, `forbruk datasentre`,
`reservert nettkapasitet`, `kapasitetskø`.

## Åpne spørsmål til August
- Ingen nå.

## Logg
- 2026-12-21: plan i flaggskip-utkast.md. Fire undersider ute.
