---
description: Kjør et redaksjonsmøte. Tar skjermbilder av nettsiden, lar fire journalister pitche parallelt, og lar redaktøren bestemme hva som skal bygges.
argument-hint: "[valgfritt: flaggskip eller side, f.eks. 'Kraftbalansen', 'pris-siden' eller 'forsiden på mobil']"
---

Du leder et redaksjonsmøte for Energiprosjektet. Fokus fra August (kan være tomt): $ARGUMENTS

Følg stegene i rekkefølge. Ikke endre kode, data eller modeller i dette møtet.

## 1. Forbered
- Sett `DATO` til dagens dato (ÅÅÅÅ-MM-DD) og lag `redaksjon/DATO/` med undermappene `skjermbilder/` og `tekst/`.
- Bygg siden lokalt (`quarto render site/`), eller bruk den publiserte siden på https://augustarnstad.github.io/Energiprosjektet/ hvis det lokale bygget feiler. Skriv i `oppdrag.md` hvilken av dem som ble brukt.
- Bruk Playwright MCP til å ta skjermbilder av hver side i full høyde, både i desktop (1440 px bred) og mobil (390 px bred): `skjermbilder/<side>-desktop.png` og `skjermbilder/<side>-mobil.png`. Vent til grafene er ferdig tegnet før du tar bildet.
- Lagre den synlige teksten på hver side i `tekst/<side>.md`.
- Skriv `oppdrag.md` med fokuset over, lista av sider, hvilke sidefiler i `docs/sider/` møtet gjelder (ett flaggskip er én modul, se `docs/sider/README.md`), og eventuelle sider som ikke kunne fanges.

## 2. Journalistene (parallelt)
Start disse fire subagentene **samtidig**, hver med beskjed om å jobbe i `redaksjon/DATO/`:
`journalist-forbruker`, `journalist-okonomi`, `journalist-politikk`, `journalist-data`.
Vent til alle fire har skrevet pitch-filen sin. Feiler én, kjør den på nytt én gang og gå videre uten den hvis det feiler igjen. Skriv det i `oppdrag.md`.

## 3. Redaktøren
Start subagenten `redaktor` med beskjed om å jobbe i `redaksjon/DATO/`. Den skriver `beslutning.md`.

## 4. Rapporter til August
Vis August:
- hovedinntrykket fra redaktøren
- de vedtatte endringene, med tittel, side, omfang og hvem forslaget kom fra
- spørsmålene til August

Spør deretter om han vil godkjenne, endre eller avvise vedtakene. **Ikke start på noen av endringene før August har sagt ja.** Når han godkjenner, oppdater `status: godkjent` øverst i `beslutning.md`, og oppdater *Plan*, *Åpne spørsmål* og *Logg* i de berørte sidefilene (`docs/sider/<side>.md`) etter «Endringer i sidefilene». Sidefilene går i samme PR som beslutningen.
