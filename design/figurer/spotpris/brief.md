# Brief: spotpris

Fra `design/2026-12-22/beslutning.md`, vedtak 1, godkjent av August 2026-12-22.
Svarene hans på spørsmålene står nederst i beslutningen og gjelder her.

## 1. Spotprisen: hva koster strømmen nå, og hvordan har den vært?
- **Id:** spotpris
- **Side:** ny landingsside for Strømprisen (flaggskip: `docs/sider/stromprisen.md`). Filnavn: se spørsmål 1.
- **Leserspørsmål:** «Hva koster strømmen der jeg bor nå, og er det mye eller lite sammenlignet med før?»
- **Figur:** én linjefigur for spotprisen, med tre valg over figuren og et eget felt for hendelser øverst.

  ```
  Strømprisen
  Hva koster strømmen nå, og hvordan har den vært?
  ┌────────────────────────────────────────────────────────────────────────────┐
  │ I dag, snitt uten mva. Klikk for å vise eller skjule.                      │
  │ [■ NO1 Øst 187] [■ NO2 Sørvest 188] [■ NO3 Midt 172] [■ NO4 Nord 62]       │
  │ [■ NO5 Vest 187] [┅ Norge 171]                                     øre/kWh │
  │                                                                            │
  │ [24 t] [Uke●] [Måned] [År] [5 år] [Alle år]          [øre/kWh | EUR/MWh]   │
  ├────────────────────────────────────────────────────────────────────────────┤
  │ hendelser │  (ingen i perioden: feltet krymper til en tynn linje)          │
  │      300 ┤                                              │ i morgen         │
  │          ┤   ╱╲      ╱╲      ╱╲      ╱╲      ╱╲      ╱╲ │╱╲   NO2 188      │
  │      200 ┤__╱  ╲____╱  ╲____╱  ╲____╱  ╲____╱  ╲____╱  ││  ╲  NO1 187      │
  │          ┤                                              │     NO5 187      │
  │      100 ┤~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~│~~~~ NO3 172      │
  │          ┤______________________________________________│____ NO4  62      │
  │        0 ┼──────────────────────────────────────────────┼──────────────────│
  │           ons 16.   tor     fre     lør     søn     man   nå  tir 23.      │
  └────────────────────────────────────────────────────────────────────────────┘
   Priser fra Hva koster strømmen.no og Energy-Charts (CC BY 4.0). Markørene viser
   når noe skjedde, ikke at det påvirket prisen. Alle hendelser: [Hendelsesloggen]
  ```

  Samme figur med «Alle år»:

  ```
  │ hendelser  ◆ NordLink  ◆ NSL     ▲ Ukraina   ▲ Nord Stream  ■ Flytbasert   │
  │                        ● Strømstøtte* ● Tysk kjernekraft   ● Norgespris ◆ NSL 1 100 MW
  │            ┆           ┆         ┆           ┆              ┆      ┆       │
  │      400 ┤ ┆           ┆         ┆          ╱╲              ┆      ┆       │
  │      200 ┤ ┆           ┆      __╱╲___╱╲___╱  ╲___           ┆    ╱╲┆       │
  │        0 ┼─────────────────────────────────────────────────────────────────│
  │          2015     2017     2019     2021     2023     2025                 │
  │ ░░░░░░ Bare NO2 har åpne priser før des. 2021 ░░░░░░│ alle fem områder ──▶ │
   * bare hvis vis: true. Symbol = kategori: ◆ kabel ● politikk ■ marked ▲ annet
  ```

  | Valg (én rad over figuren) | Alternativer |
  |---|---|
  | Område (knapper med dagens snittpris, flervalg) | NO1 Øst · NO2 Sørvest · NO3 Midt · NO4 Nord · NO5 Vest (alle fem på som standard) · Norge (av som standard, stiplet mørk grå) |
  | Periode (knapper) | 24 t · **Uke** (standard, se spørsmål 4) · Måned · År · 5 år · Alle år |
  | Enhet (bryter) | **øre/kWh** (standard, uten mva) · EUR/MWh |

  **Oppløsning per periode:** 24 t og uke: time (trappelinje). Måned: time. År og 5 år: døgnsnitt. Alle år: ukesnitt. Er bare ett område valgt, vises et lyst bånd med laveste og høyeste time innenfor hvert døgn eller hver uke. Ved flere områder står navn og siste verdi direkte ved enden av linjene, ikke i en forklaring.

  **Hendelsesetiketter (nytt mønster, skal brukes i alle figurer med tidsakse):**
  1. Et eget felt på ca. 40 px over plottet, med felles tidsakse. Hver hendelse er et lite symbol med kort etikett ved siden av. Symbolet viser kategori (◆ kabel, ● politikk, ■ marked, ▲ annet), i nøytral grå. Farger er forbeholdt områdene.
  2. Etikettene legges i inntil to rader, slik at de ikke overlapper. Ingen etikett ligger under forklaring eller knapper, fordi forklaringen er flyttet til linjeendene.
  3. En svak, stiplet linje går fra symbolet ned gjennom plottet, så leseren ser hvilken linje etiketten hører til.
  4. Hover på symbolet gir full tittel, dato, beskrivelse og lenke til kilden fra `events.yaml`.
  5. Bare hendelser med `vis: true` og innenfor perioden vises. Er det ingen, krymper feltet.
  6. Områdefilter: hendelser merket NO1–NO5 vises bare når det området er valgt. Hendelser merket `"NO"` og europeiske hendelser (DE, EU, GB) vises alltid.
  7. Etikettene er korte (høyst ca. 14 tegn): «NordLink», «NSL åpner», «Ukraina», «Nord Stream», «Tysk kjernekraft», «Flytbasert», «Norgespris», «NSL 1 100 MW». De bør ligge i et nytt felt `kort` i `events.yaml` (spørsmål 5). Til det er bestemt, kan prototypen bruke `_overview.SHORT_EVENT_LABELS`.
  8. På mobil vises bare symbolene. Etiketten kommer ved trykk.

  **Hover:** felles for alle linjer på samme tidspunkt: «tirsdag 22. des. kl. 18–19», pris per valgt område med enhet og desimalkomma. For År, 5 år og Alle år også samme tid i fjor.

  **Verktøy:** Observable JS (`{ojs}`) som leser én liten JSON, fordi tre valg skal styre samme figur samtidig (designprinsippene, «Verktøy»). Med Plotly-knapper nullstilles områdevalget hver gang perioden byttes. JSON-en lages i bygget fra `prices_no` og `prices/hourly`: timer for siste 35 dager, døgn fra 2015 og uker fra 2015. Anslått under 1 MB.
- **Data:**
  - `data/processed/prices_no/` (NO1–NO5, time, 2021-12-01 til i morgen, hvakosterstrommen.no, fri bruk, krediteres). Lisens OK.
  - `data/processed/prices/hourly/` og `daily/` for NO2 før desember 2021 (Energy-Charts, CC BY 4.0). Lisens OK.
  - «Norge»: forbruksvektet snitt av NO1–NO5, med månedlige vekter fra `elhub/balance.parquet` (CC BY 4.0). Vises fra desember 2021. Venter på spørsmål 3. Blir svaret nei, droppes knappen i prototypen.
  - `data/events.yaml`.
  - **Databegrensninger som skal stå på figuren, ikke gjemmes:** åpne priser for NO1, NO3, NO4 og NO5 finnes bare fra desember 2021. For disse er «5 år» og «Alle år» det samme. Før desember 2021 er bare NO2 med, og det står i et grått felt på tidsaksen. Norsk samlepris finnes ikke i noen kilde. Den regnes ut her og merkes «vektet med forbruk».
  - øre/kWh før desember 2021 krever en valutakurs (spørsmål 6). Uten kurs viser «Alle år» EUR/MWh, og figuren sier hvorfor.
  - To kilder for NO2: Energy-Charts til og med 2021-11-30 og hvakosterstrommen fra 2021-12-01, slik at alle fem områdene kommer fra samme kilde der de overlapper (spørsmål 7).
- **Erstatter:** pris-1, pris-2, pris-5, tabellen og «Kort fortalt» på `pris.qmd`, prispanelet i index-1 (fjernes i bølge 2) og tidslinjen hendelser-1.
- **Ferdig når:**
  - [ ] Prototypen ligger på `site/utkast/spotpris.qmd` med `draft: true`. Ingen side på nettstedet er endret.
  - [ ] Alle seks periodene viser riktig vindu i norsk tid. «24 t» og «Uke» har en «nå»-linje, og morgendagens priser står til høyre for den når de er publisert.
  - [ ] Områdeknappene viser dagens snittpris og slår linjer av og på. Minst ett område er alltid valgt. Fargene følger `_zones.ZONES`.
  - [ ] «Alle år» viser NO2 fra 2015 og de andre fra desember 2021, med teksten på tidsaksen. Overgangen mellom de to NO2-kildene er testet i overlappsperioden (des. 2021 →): døgnsnittene skal skille mindre enn 0,5 EUR/MWh. Hvis ikke, brukes én kilde for NO2, og det står i «Om tallene».
  - [ ] Hendelsene følger de åtte punktene over. Ingen etiketter overlapper ved 1440 og 1024 px bredde, og ingen ligger under knapper. Hendelser med `vis: false` vises ikke.
  - [ ] Hover viser dato og klokkeslett i norsk tid, verdi med enhet og desimalkomma, og samme tid i fjor for år og lenger.
  - [ ] Siden er under 2 MB HTML og JSON-en under 1 MB.
  - [ ] Test for databehandlingen: 24 timer per døgn og område (23 og 25 ved overgang til og fra sommertid), ingen hull, vektene for «Norge» summerer til 1 hver måned.
  - [ ] Kreditering av Hva koster strømmen.no og Energy-Charts står rett under figuren.
  - [ ] Skjermbilder i lys, mørk og 390 px ligger i `design/figurer/spotpris/`, ett per periode.
  - [ ] August har sett prototypen og sagt ja. Ingen figur på nettstedet byttes før det.
- **Omfang:** middels til stor (OJS og hendelsesmønsteret er nytt. Mønsteret gjenbrukes senere.)
