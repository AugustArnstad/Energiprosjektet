---
description: Kjør et designmøte. Oppdaterer datakatalogen, tar skjermbilder av figurene og lar designsjefen bestemme høyst 3 figurendringer.
argument-hint: "[valgfritt: flaggskip eller side, f.eks. 'Strømprisen', 'Kraftbalansen' eller 'forsiden']"
---

Du leder et designmøte for Energiprosjektet. Fokus fra August (kan være tomt): $ARGUMENTS

Ikke endre kode, sider, data eller modeller i dette møtet.

## 0. Er mappen oppdatert?
Kjør `git branch --show-current` og `git pull --ff-only`. Møtet skal se på siden slik den er på `main` nå. Står mappen på en annen gren, eller stopper `git pull`, så rett det etter «Git workflow» i `CLAUDE.md` før du går videre. Skriv commiten møtet bygger på i `oppdrag.md`.

## 1. Datakatalogen
Start subagenten `dataspeider`. Vent til den har oppdatert `docs/datakatalog.md`.

## 2. Forbered
- Sett `DATO` til dagens dato (ÅÅÅÅ-MM-DD) og lag `design/DATO/skjermbilder/`.
- Bygg siden lokalt (`quarto render site/`). Feiler det, bruk https://augustarnstad.github.io/Energiprosjektet/ og skriv det i `oppdrag.md`.
- Med Playwright MCP: ta skjermbilde av **hver figur for seg** på sidene i fokus (alle Strømpris-sidene hvis fokuset er tomt), i desktop 1440 px lys og mørk modus, og ett av hele siden i mobil 390 px. Vent til grafene er ferdig tegnet. Navn: `<side>-<nr>-desktop-lys.png` osv.
- Skriv `design/DATO/figurliste.md`: én rad per figur med side, figurtittel, modul og funksjon i `site/`, datafiler den bruker, og hvilke valg (menyer, knapper) den har.
- Skriv `design/DATO/oppdrag.md` med fokuset, hvilke sidefiler i `docs/sider/` møtet gjelder (ett flaggskip er én modul, se `docs/sider/README.md`), og eventuelle figurer som ikke kunne fanges.

## 3. Designsjefen
Start subagenten `designsjef` med beskjed om å gjøre *Oppgave 1* i `design/DATO/`. Den skriver `beslutning.md` og oppdaterer `design/backlog.md`.

## 4. Rapporter til August
Vis August:
- hovedinntrykket og tabellen «Figur for figur»
- de vedtatte endringene (tittel, side, hva de erstatter, omfang)
- de ubrukte dataene og spørsmålene til ham

Spør om han godkjenner, endrer eller avviser. **Ikke bygg noe før han har sagt ja.** Når han godkjenner et vedtak, sett `status: godkjent` i `beslutning.md`, lag `design/figurer/<id>/brief.md` fra vedtaket, og oppdater *Figurer*, *Plan* og *Logg* i sidefila (`docs/sider/<side>.md`) etter «Endringer i sidefilene». Sidefila går i samme PR som beslutningen. Da kan han kjøre `/ny-figur <id>`.
