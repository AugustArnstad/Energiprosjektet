# Oppdrag, designmøte 2026-12-21

**Fokus fra August:** Strømprisen. Det betyr alle seks sidene i Strømpris-menyen: Hva har endret
seg? (`index`), Strømprisen der du bor (`fylker`), Prisen i fem områder (`pris`), Fyllingsgrad,
Kontinentet og Hendelser.

## Hvilken versjon møtet ser på

Arbeidsgrenen `forskningsmote-2026-12-21` ligger 31 commits bak `origin/main`, og siden der er
eldre enn den som er publisert. Møtet vurderer derfor **`origin/main`, commit 60e0794**.

- Hele den versjonen (kode, data og sider) ligger i
  `/private/tmp/claude-501/s/433469676180/scratchpad/main/`. Les sider og figurkode der, ikke i
  `site/` i arbeidskopien.
- Designdokumentene (`docs/designprinsipper.md`, `docs/datakatalog.md`,
  `docs/figurplan-strompris.md`, `design/`) finnes bare i arbeidskopien, ikke i `main` ennå.
- Siden ble bygget lokalt uten feil, med `python -m analysis` og `quarto render site`.

## Figurer som ikke kunne fanges

Ingen. Alle 19 figurene er fanget i lys og mørk modus på 1440 px, og alle seks sidene på 390 px.
Skjermbildene viser standardvalget i hver figur. Andre menyvalg er ikke fotografert.

## Det August allerede har sagt

- `docs/figurplan-strompris.md` er godkjent som **retning** (2026-12-21): få figurer, mange valg i
  hver, hele systemet i stedet for NO2 mot Tyskland. De fire ideene derfra ligger i
  `design/backlog.md`. Planen ble skrevet før flere av dagens sider kom, så sjekk hva som er dekket.
- `kablene.qmd` (Kraftbalansen-menyen) har allerede et flytkart (`_flows.flow_map`) og døgnrytme per
  kabel (`_flows.rhythm_chart`). `nettet.qmd` har prisforskjeller mellom norske områder
  (`_grid.gap_chart`). Unngå å bygge det samme to ganger.
- Data først. Modellen er bare et supplement. PC først, men mobil skal ikke knekke.

## Uavklart lisens

Lisenstabellen i datakatalogen sier nei til priser for NO1, NO3, NO4 og NO5. Den publiserte siden
viser dem likevel, fra hvakosterstrommen.no (fra desember 2021). Vilkårene der åpner for fri bruk
med et ønske om kreditering, ifølge `ingest/hvakosterstrommen.py`. August eier tabellen og må
avklare. Et vedtak som trenger disse prisene, skal si det tydelig.

Snø- og tilsigsdataene fra NVE (`nve_hydrology`, brukt i fyllingsgrad-1) har ingen lisens oppgitt i
koden. Datakatalogen setter dem til **uklar**. Et vedtak skal ikke bygge på dem før August har svart.
