---
status: godkjent   # August, 2026-12-21. Delt i A (nå) og B (når koblingsmålet er rettet for kabeltap)
kilde: forskning/2026-12-21/beslutning.md
---
# E2026-12-21-1: Holder hendelsestrinnene publiseringsregelen?
- **Spørsmål i agendaen:** A7, A4
- **Modul:** M7, M8
- **Hypotese:** Trinnet ved flytbasert markedskobling holder placebo og stabilitet for minst 3 av 4 naboer. Nord Stream-trinnet (kobling) og Viking Link-trinnet (nivå NO2) gjør det ikke.
- **Trinn som dømmes (9, alle i nivå, δ):** flytbasert for kobling NO2 mot DE, NL, DK1 og SE4; Nord Stream for kobling mot DE, DK1 og SE4; NordLink og Viking Link for nivå NO2.
- **Eksperiment:** Fem mål (kobling NO2 mot DE, NL, DK1, SE4 og nivå NO2), alle uker, alle ekte hendelser med, 4 × (1000 + 1000) trekk som i `fit.py`. Egen løkke rundt `run_nuts` i eksperimentmappa, siden `check.py` har ugyldige datoer og ikke lagrer medianen.
  1. *Referanse:* ny tilpasning per mål. Den skal gjengi `events.csv` (median innen 0,05 for nivå NO2 og 0,15 for kobling). Ellers stopp og finn årsaken.
  2. *Placebo:* 20 datoer, én om gangen:
     - 2015-10-01
     - 1. januar, 1. april, 1. juli og 1. oktober i 2016, 2017, 2018 og 2019 (16 datoer)
     - 2020-01-01 og 2020-04-01
     - 2026-04-15
  3. *Stabilitet:* samme modell med gass (`gas=True`). Tallene er **lokale**: lagres i `.cache/` i eksperimentmappa, og rapporten sier bare «holdt» eller «holdt ikke».
  4. *Datering:* et konkurrerende trinn 13 uker før og 13 uker etter, ett om gangen, sammen med det ekte: flytbasert 2024-07-31 / 2025-01-29, Nord Stream 2022-06-01 / 2022-11-30, NordLink 2020-09-09 / 2021-03-10, Viking Link 2023-09-29 / 2024-03-29.
  5. *Urolig periode (bare beskrivende):* 2021-05-06, 2024-05-30 og 2025-04-16. De ligger 148–168 dager fra nærmeste hendelse og bryter halvårsregelen, så de rapporteres for seg og avgjør ingenting.
- **Suksesskriterium (bestemt nå), per trinn:**
  - (a) Høyst 2 av de 20 placebointervallene (δ, 5 %–95 %) for målet utelukker null.
  - (b) Trinnets eget intervall utelukker null i referansen.
  - (c) Trinnets |median| er større enn |median| for alle 20 placebodatoene.
  - (d) Med gass utelukker intervallet fortsatt null, med samme fortegn, og |median| er minst halvparten av referansen.
  - **Holder** = (a)–(d) alle oppfylt. **Holder ikke** = minst én feiler. En hendelse holder for koblingen samlet hvis den holder for minst 3 av de 4 naboene, ellers omtales bare parene som holdt.
  - *Datering avgjør ordlyden, ikke om trinnet holder:* utelukker det ekte trinnet null i begge kjøringene mens det konkurrerende ikke gjør det i noen av dem, kan vi skrive «samtidig med». Ellers bare «i løpet av halvåret rundt».
  - *Diagnostikk:* R-hat ≤ 1,01, ESS ≥ 400 og 0 divergenser. Feiler en kjøring, kjøres den én gang til med seed 1 og dobbelt så mange trekk. Feiler den igjen, regnes en placebokjøring som treff og en kjøring av et ekte trinn som «holder ikke».
  - κ (β-trinn) for nivå NO2 rapporteres, men dømmes ikke.
- **Ansvarlig:** forsker-validering
- **Omfang:** liten. Ca. 143 tilpasninger à 10–18 s, altså ca. 25–45 min kjøretid.
- **Fra:** dynamikk 1 + validering 1 + validering 2, slått sammen og med rettede kriterier.
- **Forbehold (skal stå i rapporten):**
  - Er den sanne raten nøyaktig 10 %, feiler (a) likevel i ca. 32 % av tilfellene, og nabodatoer er korrelerte. «Holder ikke» betyr «ikke vist», ikke «tilbakevist».
  - 19 av 20 datoer ligger i 2015–2020. Bare perioden 2026-04-02 til 2026-06-13 er gyldig etter NordLink.
  - Placebo avslører ikke at et ekte regimeskifte havner på nærmeste hendelse.
  - Vi vet allerede at kobling NO2-DK1 ga treff for 2016-06-01 i den gamle testen. Nabodatoen 2016-07-01 beholdes likevel.

## Augusts svar
- Den urolige perioden testes bare beskrivende. Rapporten skal si tydelig at placebodatoene nesten bare dekker 2015–2020.
- Rapporter for hvert trinn hva krav (c) («større enn alle placebotrinnene») avgjør alene: hvilke trinn ville holdt uten det? August bestemmer etterpå om kravet skal inn i publiseringsregelen.
- `models/` endres ikke i eksperimentet. `PLACEBO_DATES` i `check.py` rettes etterpå.
- Gasstall forblir lokale.

## Endring godkjent av August 2026-12-21: delt i to
- **Del A (kjøres nå):** bare nivå NO2 (NordLink og Viking Link). Datoer, kriterier og alt annet er uendret. Ingen koblingsmål kjøres.
- **Del B (senere):** de sju koblingstrinnene, når «samme pris» er rettet for kabeltap. Kjøres på det rettede målet.
