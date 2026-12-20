# Oppdrag – redaksjonsmøte 2026-12-20

## Fokus fra August

Ingen spesielt fokus oppgitt. Vurder hele siden.

## Kilde for skjermbildene

**Lokalt bygg** (`quarto render site/`, servert fra `site/_site/` på localhost). Bygget gikk uten feil.

## Sider

| Side | Fil | Grafer tegnet |
|---|---|---|
| Situasjonen nå | `index` | 4 av 4 |
| Fyllingsgrad | `fyllingsgrad` | 2 av 2 |
| Pris og regimer | `pris` | 6 av 6 |
| Kontinentet | `kontinentet` | 2 av 2 |
| Hendelser | `hendelser` | 1 av 1 |
| Om prosjektet | `om` | ingen grafer |

For hver side:

- `skjermbilder/<side>-desktop.png` (1440 px bred, full høyde)
- `skjermbilder/<side>-mobil.png` (390 px bred, full høyde)
- `tekst/<side>.md` (synlig tekst i hovedinnholdet; inkluderer akseetiketter og forklaringer fra grafene)

## Sider som ikke kunne fanges

Ingen. Alle sider og grafer ble fanget.

## Tekniske merknader fra fangsten

Disse påvirket ikke det som vises i skjermbildene, men er nevnt i tilfelle de er relevante:

- Nettleserkonsollen viser en 403-feil fra `https://cdn.plot.ly/plotly-4.1.1.min` på sider med grafer. Grafene tegnes likevel.
- Sider med grafer gir `TypeError: Cannot set property Package ...` fra MathJax (`tex-svg.min.js`), sannsynligvis fordi Plotly laster MathJax mens siden bruker KaTeX. Ikke sjekket om dette påvirker formlene; se skjermbildene.
- `favicon.ico` mangler (404).

## Journalistene

Alle fire leverte på første forsøk. Ingen måtte kjøres på nytt.

| Journalist | Fil | Skjermbilder de oppga å ha sett |
|---|---|---|
| Forbruker | `pitch-forbruker.md` | bare mobilbildene av forsiden og prissiden (pluss tekst) |
| Økonomi | `pitch-okonomi.md` | bare desktopbildene av pris og kontinentet (resten fra tekst) |
| Politikk | `pitch-politikk.md` | ingen. Bygger på tekstfilene og biblioteket |
| Data | `pitch-data.md` | skjermbilder og tekst |

Rettet etter levering (bare språk, ikke innhold): en ødelagt setning i siste avsnitt av `pitch-data.md` og «ttommelfingerregel» i `pitch-okonomi.md`. Journalistene meldte selv fra om begge feilene.

Merk: Påstander om hvordan sidene ser ut på mobil bør sjekkes mot skjermbildene, siden ingen journalist gikk gjennom alle bildene.
