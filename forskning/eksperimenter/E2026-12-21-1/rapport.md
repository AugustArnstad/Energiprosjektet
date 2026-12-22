# Rapport E2026-12-21-1 (del A): Holder NordLink- og Viking Link-trinnene publiseringsregelen?

Gjelder bare nivå NO2, steg δ (asinh-skala, grovt «log-pris»). Koblingsmålene (del B) er ikke kjørt.

## Konklusjon i tre setninger
Begge trinnene, NordLink (2020-12-09) og Viking Link (2023-12-29), holder alle fire krav (a)–(d). Hypotesen om at Viking Link-trinnet ikke holder, ble dermed ikke bekreftet. Dateringen støtter «samtidig med» bare for Viking Link; for NordLink kan vi bare skrive «i løpet av halvåret rundt».

## Suksesskriteriet
Fra plan.md: (a) høyst 2 av 20 placebo-intervaller utelukker 0, (b) eget intervall utelukker 0, (c) |median| større enn alle 20 placebo-medianer, (d) med gass utelukker intervallet fortsatt 0, samme fortegn, |median| ≥ halvparten av referansen. Intervall = 5–95 %.

| | NordLink | Viking Link |
|---|---|---|
| Referanse δ, median [5 %, 95 %] | 0,32 [0,12, 0,50] | −0,45 [−0,72, −0,11] |
| (a) placebo-treff | 0 av 20: nådd | 0 av 20: nådd |
| (b) utelukker 0 | ja: nådd | ja: nådd |
| (c) størst placebo-|median| 0,22 | 0,32 > 0,22: nådd | 0,45 > 0,22: nådd |
| (d) gass | holdt: nådd | holdt: nådd |
| **Dom** | **holder** | **holder** |

Krav (c) avgjorde ingenting alene: begge trinn ville holdt også uten det. Marginen er likevel liten for NordLink (0,32 mot 0,22). Største placebo-medianer: 2020-04-01 (−0,22) og 2016-04-01 (−0,20). κ (β-trinn, rapportert, ikke dømt): NordLink 0,11 [−0,17, 0,38], Viking Link 0,16 [−0,08, 0,41]; begge inkluderer 0. Gasstall er lokale (`.cache/`); rapporten sier bare «holdt».

## Modellen
Uendret v4 `level NO2` med alle ekte hendelser (`data/events.yaml`), 4 × (1000 + 1000) trekk, seed 0. Hver placebo, beskrivende dato og dateringsdato er lagt til som ett ekstra steg om gangen. Gass: `gas=True`.

## Tester
Referansen gjenga `results/trends/level_NO2/events.csv`: største avvik i median 0,01 (grense 0,05); R-hat 1,003, ESS 2090, 0 divergenser.

## Resultater på ekte data
- **Placebo (20 datoer):** ingen intervaller utelukker 0 (fire ligger nær: kanten er 0,04 til 0,07 fra 0 for 2016-04-01, 2016-07-01, 2018-10-01 og 2020-04-01).
- **Datering (±13 uker, ett konkurrerende steg om gangen):**
  - Viking Link: ekte steg utelukker 0 i begge kjøringene (−0,39 og −0,45), konkurrerende steg utelukker 0 i ingen (0,01 og 0,15). Kriteriet for «samtidig med» er oppfylt.
  - NordLink: kjøringen med konkurrerende steg 2020-09-09 feilet diagnostikken to ganger (R-hat 1,05/1,04, ESS 71/166, 181 divergenser i omkjøringen). Der inkluderer det ekte intervallet 0 (−0,08 til 0,47) og det konkurrerende er uidentifisert (−0,25 til 0,99). Kjøringen med 2021-03-10 er ren: ekte steg 0,31 [0,10, 0,49] utelukker 0, konkurrerende 0,15 [−0,05, 0,33] gjør ikke. Kriteriet er ikke oppfylt, så bare «i løpet av halvåret rundt».
- **Urolig periode (bare beskrivende, avgjør ingenting):** 2021-05-06: 0,06 [−0,12, 0,24]; 2025-04-16: 0,00 [−0,18, 0,21]; 2024-05-30: 0,22 [0,01, 0,41], altså ett av tre utelukker 0.
- **Diagnostikk:** alle 28 øvrige kjøringer R-hat ≤ 1,01, ESS ≥ 400, 0 divergenser. Total kjøretid ca. 26 min summert (to kjøringer samtidig, maskinen delt med et annet eksperiment).

## Tolkning
I modellen er et nivåskifte for NO2 samtidig med NordLink (opp) og med Viking Link (ned), og begge er tydeligere enn det modellen finner på 20 vilkårlige datoer. Det er sammenheng i modellen, ikke en effekt av kablene. Viking Link går mellom Danmark og Storbritannia, og et NO2-trinn der er uforklart: en annen hendelse i halvåret rundt kan ligge bak.

## Avvik fra planen
- Ingen endringer i kriterier eller datoer. Del B ikke kjørt (som godkjent).
- NordLink-dateringen med 2020-09-09 feilet diagnostikken to ganger. Planen sier ikke hva som skjer med dateringskjøringer; jeg brukte ikke kjøringen som støtte for «samtidig med». Dommen over trinnet påvirkes ikke.
- Kjørt med `PYTHONPATH` satt til repo-roten; `run.py` ligger i eksperimentmappen, `models/` er urørt.

## Hva dette ikke viser
- «Holder» betyr bestått test, ikke bevist effekt. Med sann rate 10 % feiler (a) i ca. 32 % av tilfellene, og nabodatoer er korrelerte; 0 av 20 er derfor ikke sterk støtte for kalibrering.
- 19 av 20 placebodatoer ligger i 2015–2020; bare 2026-04-02 til 2026-06-13 er gyldig etter NordLink. Placebo fanger ikke at et ekte regimeskifte havner på nærmeste hendelse. Viking Link-trinnet har få uker etter seg (ca. 2 år) og ingen placebo fra nær tid (2021–2025 er bare dekket av de tre beskrivende datoene, ett treff).
- Gass-stabiliteten sier bare at trinnet står seg mot én gassserie (månedlig, lisens uavklart).

## Neste steg
August avgjør om (c) skal inn i regelen; her ville det ikke endret noen dom. Rett `PLACEBO_DATES` i `check.py`. Kjør del B når koblingsmålet er rettet for kabeltap.
