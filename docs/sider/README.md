# Sidene, én fil per flaggskip

Hvert flaggskip i menyen har én fil her. Fila er **modulen** møtene jobber med: hva siden skal
svare på, hva som ligger ute nå, hva som er vedtatt, og hva som venter. Erstatter
`flaggskip-utkast.md` (21.12.2026), som er fordelt på filene under.

| Fil | Meny | Flaggskip i biblioteket | Sider i `site/` |
|---|---|---|---|
| [stromprisen.md](stromprisen.md) | Strømprisen | `strømpris` | `index`, `fylker`, `pris`, `fyllingsgrad`, `kontinentet`, `scenario`, `hendelser` |
| [kjernekraft-havvind.md](kjernekraft-havvind.md) | Kjernekraft eller havvind | `kjernekraft-havvind` | `kjernekraft-havvind` |
| [kraftbalansen.md](kraftbalansen.md) | Kraftbalansen | `kraftbalanse` | `kraftbalansen`, `forbruk`, `nettet`, `kablene` |
| [verden.md](verden.md) | Verden | `verden` | `verden` |
| [politikk.md](politikk.md) | Politikk og vedtak | `politikk` | `politikk` |

«Om og metode» (`om.qmd`) er ikke et flaggskip og har ingen fil.

## Felles for alle sidene
Hver side følger samme mal (og sjekklisten i `docs/redaksjonelle-prinsipper.md`):

1. **Spørsmål og ingress** (3–4 setninger, folkelig).
2. **Hovedgraf som viser utvikling over tid**, med flere variabler på felles tidsakse og
   hendelsesmarkører. Ingen øyeblikksbilder som hovedgraf.
3. **«Hva sier partene»**: hver aktør med *sine egne tall* og lenke til kilden (side/avsnitt),
   fra tallradene i `library/tall/`.
4. **Ett lite, åpent analyseelement** (kalkulator, scenariobånd, prognose mot fasit osv.).
5. **Utforsk dataene** nederst.
6. **Kilder og sist oppdatert**, fra biblioteket.

**Regel mot overlapp:** hvert faktum har én hjemmeside, de andre lenker dit. Vedtaket om
Norgespris bor i Politikk, virkningen på forbruket i Kraftbalansen.

## Mal for en sidefil
```markdown
---
flaggskip: <slug fra bibliotekprinsippene>
meny: <navn i menyen>
sider: [<qmd-filer>]
sist_oppdatert: ÅÅÅÅ-MM-DD (<møte eller PR>)
---
# <Meny>
## Hovedspørsmål
## Spørsmål leseren har
## Status nå            # hva som faktisk ligger ute, per underside
## Plan                 # neste versjon (v0, v1 ...)
## Figurer              # id-er fra design/backlog.md
## Data og kilder
## Åpne spørsmål til August
## Logg                 # én linje per møte eller PR som endret siden
```

## Hvem oppdaterer hva
- **Redaktøren** (`/redaksjonsmote`) og **designsjefen** (`/designmote`) leser fila for siden i
  fokus før de vurderer den. I beslutningen foreslår de endringer i *Plan* og *Figurer*.
- **Når August godkjenner** et vedtak, oppdaterer den som leder møtet *Plan*, *Figurer* og
  *Logg* i sidefila, i samme PR som beslutningen.
- **Når en endring er bygget og merget**, oppdaterer kodeagenten *Status nå* og *Logg* i samme
  PR som endringen.
- August eier *Hovedspørsmål* og *Åpne spørsmål*. Agenter foreslår, men endrer dem ikke selv.
