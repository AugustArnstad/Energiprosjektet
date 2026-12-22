# Forslag fra validering, forskningsmøte 2026-12-21

Lite møte: to forslag, begge under ca. 1 time, bare data vi har, ingen modelltilpasning. Begge bruker `models/trends/check.py` som den er (kjørt med `--target` og `--skip variants`) og endrer ikke `models/`.

## Forslag 1 (lite): Placebotest for alle ni v4-mål, kjørt på nytt etter de fem nye hendelsene

**Hvorfor.** `checks_*.json` finnes bare for nivå NO2 og kobling NO2-DK1, og ble laget før hendelsene ble lagt til. Den observerte raten på 13,7 % (16 av 117 intervaller utelukker 0) har derfor ingen sammenligningsgrunnlag på de øvrige syv målene. Uten placebo vet vi ikke om kobling (19 %) ligger over det modellen gir av seg selv, og det er koblingstrinnene (flytbasert, Nord Stream) som er mest aktuelle å vise frem.

**Hva.** Kjør `uv run python -m models.trends.check --target "<mål>" --skip variants` for alle ni mål (nivå NO2, DE, NL, DK1, SE4; kobling NO2 mot DE, NL, DK1, SE4). Bruk faste seeds og logg kjøretid. Skriv nye `results/trends/checks_<mål>.json` (lokalt, ikke i `models/`). Tell andel placebointervaller (5 %–95 %) som utelukker 0, per mål og samlet.

**Suksesskriterium (avgjøres av tall).**
- Alle ni mål har en `checks_*.json` med dato nyere enn siste `events.csv`.
- Samlet placeborate (placebodatoer der intervallet utelukker 0) er høyst 15 %. For et 90 %-intervall er forventet rate ca. 10 %. Over 25 % samlet, eller over 25 % for ett enkelt mål med minst 8 placebodatoer, regnes som at målets trinn ikke kan publiseres.
- For hvert av de 16 trinnene som utelukker 0: trinnets |median| er større enn placebofordelingens 95-persentil for samme mål. Rapporter «ja/nei» per trinn (16 rader).

**Hvis kriteriet ikke nås:** trinnene for det målet merkes «ikke bestått placebo» i `forskning/`, og de publiseres ikke. Ikke juster intervallbredden for å redde dem.

**Tid:** ca. 30–45 min (9 mål × 10–18 s per tilpasning × antall placebodatoer; kjør i bakgrunn).

## Forslag 2 (lite): Er trinnet ved Viking Link (nivå NO2, −0,45) et testperiode-artefakt?

**Hvorfor.** Viking Link-trinnet (2023-12-29, median −0,45 [−0,72, −0,11]) er det eneste nye nivåtrinnet med intervall helt under 0 for NO2, og er ikke prøvd mot publiseringsregelen. Testperioden starter 2024-01-01, tre dager etter, så trinnet sitter helt i kanten av tilpasningsdata. Slike trinn er identifisert av få uker etter datoen og kan like gjerne være en nivåendring i trenden (status.md, «overattribusjon»). Det samme gjelder at NordLink-trinnet med gass falt fra +0,32 til +0,26 [0,02, 0,44].

**Hva.** Tre varianter av nivå NO2, med `check.py` og ellers lik konfigurasjon:
1. Som i dag (referanse).
2. Trening til 2023-12-31 (standard i `check.py`) mot trening til 2024-12-31, for å se om trinnet flytter seg når det kommer 52 uker med data etter datoen.
3. Samme som 1, men med hendelsesdatoen forskjøvet ±8 uker (to ekstra placebodatoer rundt Viking Link, i tillegg til det vanlige placebosettet).
Gass (lokalt, `pink_sheet.parquet`) som ekstra variant kjøres bare lokalt og ikke committes.

**Suksesskriterium (avgjøres av tall).** Viking Link-trinnet regnes som robust (kan gå videre til publiseringsvurdering) bare hvis alle tre holder:
- (a) Med trening til 2024-12-31 er 5 %–95 %-intervallet fortsatt helt under 0, og medianen ligger innen ±0,15 av −0,45.
- (b) Begge forskjøvne placebodatoer (±8 uker) har intervall som inkluderer 0.
- (c) Med gass som driver (lokalt) er intervallet fortsatt helt under 0.
Ellers merkes trinnet «ikke robust» og omtales ikke på nettsiden. Selv hvis alle holder, skrives det «samtidig med», ikke «effekten av».

**Tid:** ca. 20–30 min (tre tilpasninger à 10–18 s pluss placebo).

## Rangering

Hvis PI bare velger ett, bør det være nr. 1, fordi det lukker det største hullet i kontrollene (7 av 9 mål har aldri hatt placebotest) og gir grunnlaget for å dømme alle trinnene, inkludert Viking Link, etter publiseringsregelen.
