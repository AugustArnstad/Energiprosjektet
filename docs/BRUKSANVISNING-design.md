# Bruksanvisning: designteamet

Tre agenter som sørger for at figurene på nettsiden er moderne, fine og informative.
De leser alltid repoet slik det er nå, så du slipper å lime inn planer som blir utdatert.

## Teamet

| Agent | Modell | Gjør | Skriver i |
|---|---|---|---|
| `dataspeider` | sonnet | Holder `docs/datakatalog.md` sann: hvilke data som finnes, lisens, hvem som bruker dem, og hva som ikke er vist ennå | `docs/datakatalog.md` |
| `designsjef` | opus | Vurderer figurene, velger høyst 3 endringer, vurderer prototyper | `design/` |
| `figurbygger` | sonnet | Bygger prototyper med ekte data på en utkastside | `site/_<id>.py`, `site/utkast/`, `analysis/`, `tests/`, `design/figurer/<id>/notater.md` |

Redaksjonen bestemmer **hva** siden skal svare på. Designteamet bestemmer **hvordan** det vises.

## Kommandoer

### `/designmote [fokus]`
Når: når du vil ha en gjennomgang av figurene, eller når nye data er kommet inn.
1. `dataspeider` oppdaterer datakatalogen.
2. Skjermbilder av hver figur (lys, mørk, mobil) og en figurliste.
3. `designsjef` skriver `design/<dato>/beslutning.md` med dom per figur og høyst 3 vedtak.
4. Du godkjenner, endrer eller avviser. Godkjente vedtak får en `brief.md`.

Eksempel: `/designmote Strømprisen`

### `/ny-figur <id>` eller `/ny-figur "fri idé"`
Når: når et vedtak er godkjent, eller du har en idé du vil se.
1. `figurbygger` lager figuren på `site/utkast/<id>.qmd` (publiseres ikke).
2. Skjermbilder.
3. `designsjef` vurderer, høyst to runder.
4. Utkast-PR med skjermbilder. PR-en sier hvordan du ser figuren lokalt, og du bestemmer om den skal inn og hva den erstatter.

Eksempel: `/ny-figur prisfingeravtrykk`

## Gangen

```
/designmote ──▶ beslutning.md ──▶ du godkjenner ──▶ brief.md
                                                        │
/ny-figur <id> ──▶ prototype ──▶ designsjef ──▶ utkast-PR ──▶ du sier ja ──▶ egen PR bytter på nettsiden
```

## Filstruktur

```
.claude/
  agents/design/
    designsjef.md
    dataspeider.md
    figurbygger.md
  commands/
    designmote.md
    ny-figur.md
docs/
  designprinsipper.md        ← du eier denne
  datakatalog.md             ← dataspeider holder den oppdatert (Lisens-delen eier du)
  BRUKSANVISNING-design.md   ← denne fila
  figurplan-strompris.md     ← bakgrunn for de første fire figurene
design/
  backlog.md                 ← alle figurideer og status
  <dato>/                    ← ett designmøte
    oppdrag.md
    figurliste.md
    skjermbilder/
    beslutning.md
  figurer/<id>/              ← én prototype
    brief.md
    notater.md
    vurdering.md
    *.png
site/
  _<id>.py                   ← figurmodulen
  utkast/<id>.qmd            ← utkastside (draft: true)
```

## Det du må gjøre én gang

- Legg filene inn i repoet som over.
- Playwright MCP brukes til skjermbilder (samme oppsett som redaksjonsmøtet).
- Sjekk at `draft: true` holder utkastsidene unna den publiserte siden: kjør
  `quarto render site/` og se at `site/_site/utkast/` ikke finnes, eller er tom.
- Les `docs/designprinsipper.md` og endre det du er uenig i. Det er grunnlaget for alt teamet gjør.

## Regler alle agentene følger

- Ingenting byttes på nettsiden før du har sett prototypen og sagt ja.
- Bare data med «Ja» i lisenstabellen vises.
- `models/` røres aldri.
- Høyst 4 figurer per side.
