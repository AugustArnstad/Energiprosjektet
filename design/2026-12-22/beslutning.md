---
status: godkjent   # August 2026-12-22, alle tre vedtak og anbefalingene i spørsmålene
---
# Designmøte 2026-12-22: Strømprisen, hele nedtrekksmenyen

*Grunnlag: `oppdrag.md` (Augusts fokus ordrett), `figurliste.md`, skjermbildene i `skjermbilder/` (helside desktop for alle sju sidene, utsnitt i lys og mørk modus, mobil for scenario), `docs/sider/stromprisen.md`, `docs/datakatalog.md` (22.12), `design/backlog.md`, `design/2026-12-21/beslutning.md`, de to redaksjonsbeslutningene fra 20.12 og `site/kablene.qmd`, `nettet.qmd` og `kraftbalansen.qmd` (for å unngå dobbeltarbeid). August har allerede bestemt retningen. Her er den utformet. Jeg vurderer ikke om tingene skal skje.*

## Hovedinntrykk
Strømprisen har i dag sju sider og 22 figurer, men ingen side svarer på det de fleste lurer på først: hva koster strømmen nå, og hvordan har den vært? Prisen finnes på tre steder (index-1, pris-1, pris-5), Tyskland er referansen i sju figurer, og Fyllingsgrad og Kontinentet viser sesongkurver med rådata som ikke kobles til noe. Hendelsene er gode og kildebelagte, men på figurene står de som en tett rad med etiketter som kolliderer med forklaringen, og leseren ser ikke hvilken stiplet linje de hører til (index-1). Planen under tar delen fra sju sider til fem og fra 22 figurer til rundt elleve, pluss scenarioverktøyet. Hver figur viser utvikling over tid eller hele systemet. Arbeidet er delt i tre bølger. Hvert vedtak er én figur eller én side som August kan se som prototype og godkjenne alene.

## Figur for figur
| Side | Figur | Dom | Kort begrunnelse |
|---|---|---|---|
| Hva har endret seg? | index-1 Tolv år i kraftmarkedet | fjern (deles opp) | Prispanelet går til `spotpris`. Panelet «% av tysk pris» går ut (August). Fyllingspanelet går inn i `vannaar`. Regimestripen er vanskelig å lese og går ut (August). Etikettene kolliderer med forklaringen. |
| Hva har endret seg? | index-2 Når på døgnet er strømmen dyr? | slå sammen med pris-3 i `prisfingeravtrykk` | Vedtatt 21.12. Står til prototypen er minst like tydelig. |
| Hva har endret seg? | index-3 Betyr vannet mindre enn før? | flytt til vannsiden og forbedre (`vannet-og-prisen`) | Godt spørsmål, men y-aksen er «NO2 i % av tysk pris», som August mener er overflødig. Bytt til NO2 mot snittet av de fire naboene med åpen pris. |
| Strømprisen der du bor | fylker-1 Landet delte seg i 2021 | flytt til Hva har endret seg? og forbedre (`landet-delte-seg`) | August har bestemt flyttingen. Farger som prisområdene, hendelser og direkte etiketter. |
| Strømprisen der du bor | fylker-2 Hva regningen består av | slå sammen med fylker-3 i `regningen` | Søyler for ett år. Sammen med fylker-3 blir det én figur med årsslider. |
| Strømprisen der du bor | fylker-3 Hvem betaler mer enn før? | slå sammen med fylker-2 i `regningen` | Endringen blir en markør og et tall på samme rad som regningen. |
| Prisen i fem områder | pris-1 Fem prisområder | fjern | `spotpris` viser alle fem områdene i alle perioder. Tabellen blir raden med dagens pris over figuren. |
| Prisen i fem områder | pris-2 Siste 30 dager | fjern | Valget «Måned» i `spotpris`. |
| Prisen i fem områder | pris-3 Gjennom døgnet | fjern | `prisfingeravtrykk` og «24 t» i `spotpris`. |
| Prisen i fem områder | pris-4 I år mot tidligere år | fjern | Hover i `spotpris` viser samme tid i fjor. Sesongbåndet domineres uansett av 2022. |
| Prisen i fem områder | pris-5 Siden 2015 | fjern | Valget «Alle år» i `spotpris`. |
| Prisen i fem områder | pris-6 Prisforskjellen NO2 og Tyskland | fjern | Valget «Prisforskjell» i `sammenkobling`, med alle fire naboene. |
| Prisen i fem områder | pris-7 Pris og fyllingsgrad | fjern | Eldre versjon av index-3. |
| Fyllingsgrad | fyllingsgrad-1 Vannet og snøen | slå sammen med fyllingsgrad-2 i `vannaar` | Sesongkurve for to år. Varmekartet viser alle år på én gang. |
| Fyllingsgrad | fyllingsgrad-2 Avvik siden 1995 | slå sammen med fyllingsgrad-1 i `vannaar` | Samme data, men 30 år med sagtann er vanskelig å lese. Bruker NVE-normalen, ikke den glidende normalen fra forsiden. |
| Kontinentet | kontinentet-1 Vind i Nord-Tyskland | fjern | Rådata uten mønster (August). |
| Kontinentet | kontinentet-2 Temperatur i Norge | fjern | Rådata, og norsk temperatur hører ikke hjemme på en side om kontinentet. |
| Kontinentet | kontinentet-3 Vind og tysk strømpris | fjern | Bare ett år og ett land. Svarer ikke på spørsmålene August vil ha på siden. |
| Hva om året … | scenario-1 Hele verktøyet | forbedre (`scenario-design`) | Seks knappegrupper i et rutenett og seks snarveier over hverandre. To innganger til det samme. |
| Hva om året … | scenario-2 Pris per område | forbedre (`scenario-design`) | Fem rader i full bredde for fem tall (ca. 330 px). Blir fem kort (ca. 100 px). |
| Hva om året … | scenario-3 Måned for måned | behold, gjøres større | Den mest informative delen av verktøyet, men har bare halv bredde i dag. |
| Hva om året … | scenario-4 Hvem går strømmen til? | behold | God og kompakt. Står ved siden av månedsgrafen. |
| Hendelser | hendelser-1 Tidslinje | fjern | Prikker uten navn. «Alle år» i `spotpris` blir den nye tidslinjen, med hendelser på selve prisen. Lista med kilder blir stående (se plan, bølge 1). |

## Vedtatt (prioritert, høyst 3)

Alle tre er bølge 1. Etter vedtak 1 og 2 er den nye landingssiden ferdig og kan vises samlet.

### 1. Spotprisen: hva koster strømmen nå, og hvordan har den vært?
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

### 2. Regningen: hva betaler du, og hvor mye mer enn før?
- **Id:** regningen
- **Side:** landingssiden for Strømprisen, under `spotpris` (flaggskip: `docs/sider/stromprisen.md`)
- **Leserspørsmål:** «Hva består strømregningen av der jeg bor, og betaler jeg mer enn før?»
- **Figur:** liggende stablede søyler, én rad per fylke, med årsslider. Slår sammen fylker-2 og fylker-3 i én figur på under halve plassen.

  ```
  Hva betaler du, og hvor mye mer enn før?
  År  2008 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━● 2025   [▶]
      ■ strøm   ■ nettleie   ■ avgifter        │ = hele regningen i snitt 2015–2019
  NO1 Oslo        ██████████▓▓▓▓▓▓░░░░░░░    │           170 øre   +29 %
      Akershus    █████████▓▓▓▓▓▓░░░░░░░    │            163       +27 %
      ...
  NO2 Rogaland    ██████████▓▓▓▓▓▓░░░░░░░░    │          189       +43 %
      Telemark    ██████████▓▓▓▓▓▓▓░░░░░░░     │         192       +38 %
      ...
  NO5 Vestland    ████████▓▓▓▓▓▓▓░░░░░░░   │             161       +12 %
  NO3 Trøndelag   ████▓▓▓▓▓▓░░░░        │                124       −14 %
  NO4 Nordland    ██▓▓▓▓▓░░        │                      83       −30 %
      Troms       ██▓▓▓▓▓░          │                     73       −31 %
                  0        50       100      150      200  øre/kWh, 2025-kroner
  Før strømstøtte. Fylkene følger ikke prisområdene helt.
  ```

  - Fylkene grupperes etter det prisområdet de stort sett ligger i, med en liten fargebrikke i områdets farge foran navnet. Rekkefølgen står fast når slideren beveger seg, så leseren ser regningen vokse og krympe, ikke rader som bytter plass.
  - Søylene viser strøm, nettleie og avgifter i nøytrale farger: lilla for strøm og to gråtoner. Blått brukes ikke, fordi det er fargen til NO2.
  - En tynn, loddrett strek på hver rad viser hele regningen i snitt for 2015–2019, i faste kroner. Til høyre står totalen og endringen i prosent. Endringen er positiv i oransje og negativ i blått, som i dag.
  - ▶ spiller av årene 2008–2025 med myke overganger. 2021–2022 viser landet som deler seg.

  | Valg | Alternativer |
  |---|---|
  | År (slider med ▶) | 2008 … **2025** (standard) |

- **Data:** `data/processed/county_prices.parquet` (SSB 11011 og 14701, CC BY 4.0), 2008–2025, med KPI for faste kroner. Lisens OK.
- **Erstatter:** fylker-2 og fylker-3. Sammen med flyttingen av fylker-1 (bølge 1, punkt 5) gjør det `fylker.qmd` tom, og den kan fjernes.
- **Ferdig når:**
  - [ ] Prototypen ligger på `site/utkast/regningen.qmd`. `fylker.qmd` er urørt.
  - [ ] Figuren er høyst 450 px høy på desktop. I dag tar de to figurene rundt 1 000 px.
  - [ ] Slideren dekker 2008–2025, og ▶ spiller av med myke overganger. Rekkefølgen på radene er fast.
  - [ ] Hver rad har strek for 2015–2019, total og endring i prosent. Tallene for 2025 stemmer med dagens fylker-2 og fylker-3.
  - [ ] Hover viser fylke, år, hver del i øre, total, snittet for 2015–2019 og endringen.
  - [ ] «Før strømstøtte», «2025-kroner» og at fylker ikke følger prisområdene helt står i én linje under figuren.
  - [ ] Ser bra ut i lys, mørk og på 390 px. På mobil skjules tallene i søylene, og totalen og endringen står igjen.
  - [ ] August har sett prototypen og sagt ja. Ingen figur på nettstedet byttes før det.
- **Omfang:** liten til middels

### 3. Scenarioverktøyet: samme innhold, ryddigere design
- **Id:** scenario-design
- **Side:** Hva om året hadde vært annerledes? (`scenario.qmd`, flaggskip: `docs/sider/stromprisen.md`)
- **Leserspørsmål:** uendret. «Hva om vi hadde stengt en kabel, hatt mindre vann eller brukt mer strøm?»
- **Figur:** ingen ny beregning og ingen endring i `scenarios_*.json` eller modellen. Bare oppsett og rekkefølge.

  ```
  Hva om året hadde vært annerledes?
  Steng en kabel, tøm magasinene eller øk forbruket. Dette er en beregning, ikke en prognose.
  ┌─ Velg ──────────────────┐ ┌───────────────────────────────────────────────────┐
  │ År  [2025 | Siste 52 u] │ │ [Modell] Strømmen i Sørvest-Norge blir 10–17 %    │
  │                         │ │ billigere. I Midt-Norge er prisen nesten uendret. │
  │ ● Steng kabelen til DE  │ │ ┌────────┬────────┬────────┬────────┬────────┐    │
  │ ○ Steng begge nye kabler│ │ │NO2  ▣  │NO1     │NO5     │NO3     │NO4     │    │
  │ ○ Mindre vann           │ │ │76→63–69│68→59–63│55→48–50│24 ≈    │10 ≈    │    │
  │ ○ Mer forbruk           │ │ │−10–17 %│ −7–13 %│ −9–13 %│  0 %   │  0 %   │    │
  │ ○ Lite vind i Tyskland  │ │ └────────┴────────┴────────┴────────┴────────┘    │
  │ ○ Slik det var          │ │ ⓘ Hvorfor et spenn?                               │
  │                         │ │ Måned for måned, Sørvest (øre/kWh)  Hvem går      │
  │ ▸ Juster selv           │ │ 100┤╲    ╱‾╲          ╱╲            strømmen til? │
  │   Kabel DE  [Stengt|700|Som før]  60┤ ╲__╱   ╲__╱‾‾╲__╱ ╲_      DE ▏▇▇▇▇▇▇     │
  │   Kabel GB  [Stengt|700|1100|Som før]  20┤ - - - modell - - -   GB ▇▇▇▇▇▇▇▇▇▇  │
  │   Vann  [−10 … +10]     │ │   0┼──────────────────────        NL ▇▇▇         │
  │   Forbruk [−10 … +10]   │ │     jan            des            DK ▇▇▇▇▇▇▇     │
  │   Vind DE [−20|0|+20]   │ │                                   SE/FI ◀▇▇       │
  └─────────────────────────┘ └───────────────────────────────────────────────────┘
  [Slik virker den] [Hvor godt treffer den?] [Hva den ikke kan svare på] [Matematikken]
  ```

  1. **Én inngang til valgene.** Snarveiene blir en loddrett liste med radioknapper i et fast panel til venstre (ca. 280 px), som følger med når siden rulles. De seks bryterne ligger under «Juster selv», lukket som standard. Velger leseren noe der, blir snarveien «Egendefinert».
  2. **Resultatet tar mindre plass.** De fem radene med prikker (ca. 330 px) blir fem kort på én rad (ca. 100 px): før → modellens spenn og endring i prosent. Klikk på et kort velger område for månedsgrafen. «Hvorfor modellen gir et spenn» blir en ⓘ-tekst under kortene.
  3. **Månedsgrafen får plassen.** Rundt 60 % av bredden og ca. 320 px høy. Utvekslingsgrafen står ved siden av, uendret.
  4. **Teksten i faner.** «Slik virker den», «Hvor godt treffer den?», «Hva den ikke kan svare på» og «Matematikken» blir faner (Quarto `panel-tabset`). Ingenting fjernes. Statnett-sammenligningen blir under «Hva den ikke kan svare på».
  5. **Mobil:** panelet legger seg øverst. Snarveiene blir en rad med knapper som kan rulles sidelengs, og «Juster selv» er lukket.
- **Data:** `site/scenario/scenarios_2025.json` og `scenarios_siste52.json` (**Modell**), uendret. Svenske priser og forbruk inngår i beregningen men vises ikke, som i dag. Lisens OK slik siden er i dag.
- **Erstatter:** oppsettet i scenario-1 og scenario-2. scenario-3 og scenario-4 beholdes.
- **Ferdig når:**
  - [ ] Prototypen ligger på `site/utkast/scenario-design.qmd`, med kopi av `scenario.js` eller en ny CSS-fil. `scenario.qmd` er urørt.
  - [ ] Alle seks snarveiene og begge årene gir nøyaktig de samme tallene som i dag. Sjekkes med skjermbilder side om side.
  - [ ] På 1440 × 900 ser leseren valgene, overskriften, de fem kortene og toppen av månedsgrafen uten å rulle.
  - [ ] Resultatkortene tar høyst 120 px i høyden.
  - [ ] All tekst fra i dag finnes i fanene, og formlene i «Matematikken» vises riktig.
  - [ ] «Modell» står ved overskriften og på månedsgrafen.
  - [ ] Ingen sidelengs rulling på 390 px. Ser bra ut i lys og mørk modus.
  - [ ] August har sett prototypen og sagt ja. Siden byttes ikke før det.
- **Omfang:** middels (bare oppsett, men `scenario.js` er håndskrevet)

## Bølgeplan for resten (side for side)

Hver linje er én prototype som August ser alene. Neste designmøte vedtar de tre neste i detalj. Byttene på nettstedet (inn med ny, ut med gammel) er egne PR-er etter at prototypen er godkjent.

### Ny nedtrekksmeny (byttes sammen med bølge 1)
Fra sju punkter til fem. Menynavnene blir spørsmål, slik Kraftbalansen allerede har.

```
Strømprisen ▾          (klikk på «Strømprisen» = landingssiden, se spørsmål 2)
┌────────────────────────────────────────────┐
│ Hva koster strømmen?           ← spotpris  │
│ Hva har endret seg?                        │
│ ─────────────── Hvorfor? ───────────────── │
│ Hvor mye vann har vi?          ← Fyllingsgrad, bygget om
│ Hvordan henger vi sammen med Europa?  ← Kontinentet, bygget om
│ ─────────────── Hva om? ────────────────── │
│ Hva om året hadde vært annerledes?         │
└────────────────────────────────────────────┘
Ut av menyen: Strømprisen der du bor · Prisen i fem områder · Hendelser
```

Gamle adresser videresendes med `aliases:` i Quarto: `pris.html` til landingssiden og `fylker.html` til `#regningen`.

### Bølge 1 (dette møtet)
1. `spotpris` (vedtak 1).
2. `regningen` (vedtak 2).
3. `scenario-design` (vedtak 3).
4. **Bytte-PR 1:** landingssiden med `spotpris` og `regningen` legges ut, menyen byttes, og `pris.qmd` fjernes. Innholdet i «Om tallene» (lisens, kvarter, Østerrike før 2018) flyttes til landingssiden.
5. **Bytte-PR 2: fylker-1 flyttes til «Hva har endret seg?»** og blir `landet-delte-seg`. Fargene følger prisområdene (Rogaland NO2-blå, Oslo NO1, Vestland NO5, Nordland NO4, Trøndelag NO3), og hendelsene får det nye mønsteret. Ellers uendret, så det er en liten jobb og trenger ingen egen prototype. August ser skjermbilde i PR-en. Deretter fjernes `fylker.qmd`.
6. **Hendelser ut av menyen.** Min vurdering: lista med kilder og forbehold er god og bør være ett sted å slå opp, men tidslinjen gir ingenting. Siden blir «Hendelsesloggen», uten figur, lenket fra teksten under hver figur med hendelser og fra «Om og metode». Hendelsene vises der de betyr noe: på prisen i `spotpris`. Liten jobb.

### Bølge 2: «Hva har endret seg?» og vannet
**«Hva har endret seg?»**: August ba om trendfigurer. Siden får fire, alle med tidsakse fra 2008 eller 2015 og hendelser, og ingen øyeblikksbilder. index-1, index-2 og index-3 går ut. Kortene øverst blir stående, men kortet om regimemodellen (79 %) byttes mot andelen tid NO2 hadde samme pris som naboene, hentet fra `sammenkobling`.

```
Hva har endret seg i strømmarkedet?
[4,5 ×] [−18 %] [45 %] [x % av tiden lik pris som naboene]
1  Landet delte seg i 2021          (fylker-1 flyttet, 2008–2025)
2  Har døgnet endret seg?           (prisfingeravtrykk, varmekart uke × time)
3  Hvor ofte er strømmen svært dyr – eller gratis?   (prisfordeling)
4  Modell: Hva er prisnivået når sesong og vær er tatt ut?   (underliggende-pris)
```

7. **`prisfingeravtrykk`** (vedtatt 21.12, beholdes). Én endring: områdemenyen får NO1–NO5, siden prisene fra hvakosterstrommen er godkjent. NO1, NO3, NO4 og NO5 starter i desember 2021, og det står i figuren. Erstatter index-2.
   ```
   Område [NO2 ▾]   Periode [Alle år | 5 år | 2 år]
   hendelser  ◆NordLink ◆NSL ▲Ukraina ■Flytbasert ●Norgespris
   % av ukesnittet   23 ┤▒▒▒▒░░░░▓▓▓▓▓▓▓▓█████   (grå = 100 %)
                     12 ┤▒▒▒▒▒▒▒▒░░░░░░   ← bunnen midt på dagen kommer
                      0 ┤▒▒▒▒▒▒▒▒▒▒▒▒▒▒
   EUR/MWh           23 ┤░░░░░░░░▓▓▓███▓▓▓▓
                      0 ┤░░░░░░░░▓▓▓██▓▓▓▓
                        2015   2018   2021   2024
   ```
8. **`prisfordeling`** (ny): «Hvor ofte er strømmen svært dyr, og hvor ofte nesten gratis?» Stablet areal per måned, 0–100 % av timene, i prisbånd fra «under 0» til «over 200 EUR/MWh» i én sekvensiell fargeskala. Grått i midten er et vanlig nivå. Valg: område (NO1–NO5, NO2 fra 2015) og enhet. Viser at negative timer og ekstreme timer har kommet til, uten å bruke Tyskland som målestokk. Data: `prices/hourly`, `prices_no`. Lisens OK. Erstatter ingen enkeltfigur, men tar plassen etter index-1.
   ```
   Område [NO2 ▾]
   100 % ┤████████████████▓▓▓▓▓▓██████▓▓▓▓▓▓▓   over 200
         ┤▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▓▓▓▓▓▓▓▒▒▒▒▒▓▓▓▓▓▓▓   100–200
    50 % ┤░░░░░░░░░░░░░░░▒▒▒▒▒▒▒░░░░░▒▒▒▒▒▒▒   50–100
         ┤               ░░░░░░░     ░░░░░░░   0–50
     0 % ┼───────────────────────────────▔▔▔▔   under 0
         2015    2018    2021    2024
   ```
9. **`underliggende-pris`** (**Modell**, krever ja fra August, spørsmål 8): «Hva er prisnivået når sesong og tilfeldige svingninger er tatt ut?» Linje med usikkerhetsbånd for det underliggende nivået fra `results/trends/level_*`. Valg: NO2, DE, NL, DK1, SE4, og visning av nivå, bidrag fra fylling eller bidrag fra kontinentet. Hendelser i samme mønster. Den erstatter regimestripen som sidens ene modellfigur, og er en trend, som August ba om. Modellene finnes, men ingen side bruker dem. Merkes «Modell» i tittel og på aksen.
   ```
   [Modell]  Område [NO2 ▾]   Vis [Underliggende nivå | Bidrag fra vannet | Bidrag fra kontinentet]
   hendelser  ◆NordLink ◆NSL ▲Ukraina ■Flytbasert
   150 ┤                       ╭──╮
       ┤                  ░░░░╱    ╲░░░░░░░░░░░░╱  ← bånd = 90 %
    50 ┤░░░░░░░░░░░░░░░░░╱          ╲__________╱
     0 ┼──────────────────────────────────────────
       2015         2019         2023        2026
   ```

**«Hvor mye vann har vi?» (Fyllingsgrad, bygget om).** Min vurdering: siden får leve, men med et tydelig spørsmål og en kobling til prisen. Vannet er den lengste serien vi har (fylling fra 1995, snø fra 1958), og NO2 er nå lavere enn noen gang på 20 år. Ingen andre sider har plass til det. Siden får to figurer i stedet for to sesongkurver og to tabeller. Tabellen «Status per område» blir en rad med seks tall øverst, og «Hva betyr 1 prosentpoeng?» flyttes til «Om tallene».

10. **`vannaar`** (ny): «Er i år et tørt år, og hvor ofte har vi hatt slike?» Varmekart: x = uke i året (1–52), y = år (1995 → 2026, nyest øverst), farge = avvik fra den glidende normalen. Skalaen er divergerende: grå er normalt, brunt er tørt, blått er vått. Valg: område (Hele landet, NO1–NO5, NO2 som standard) og visning (magasin · snø · magasin og snø). Hover: uke, år, fylling, normal, avvik i prosentpoeng og TWh. Leseren ser på fem sekunder at 2026 er en av de mørkeste radene, og hvilke år som lignet. Erstatter fyllingsgrad-1, fyllingsgrad-2 og fyllingspanelet i index-1. Data: `nve_reservoir` (lisens OK) og `results/filling_normal` (glidende normal, som du valgte 20.12). Snø fra `nve_hydrology` bare hvis lisensen avklares (spørsmål 10). Uten den vises bare magasin.
    ```
    Område [NO2 ▾]   Vis [Magasin | Snø | Magasin og snø]
    2026 ┤░░▒▒▓▓████████████████████▓▓▓▓    ← tørreste rad
    2025 ┤░░░░░░░░▒▒▒▒░░░░░░░░░░░░░░░
     ...
    2010 ┤░░▓▓▓▓▓▓▓▒▒▒░░░░░▒▒▓▓▓▓████
     ...
    1996 ┤▓▓████████▓▓▓▓▒▒▒▒░░░░░░░░
    1995 ┤░░░░░░░░░░░░░░░░░░░░░░░░░░
         uke 1        13        26        39        52
         ■ tørt   ░ normalt   ■ vått   (prosentpoeng fra glidende normal)
    ```
11. **`vannet-og-prisen`** (index-3 flyttet og forbedret): samme punktfigur med vinter og sommer og tre perioder, men y-aksen blir NO2 minus snittet av DE, NL, DK1 og SE4 i stedet for NO2 i prosent av tysk pris. Grunnen er at August mener prosent av tysk pris er overflødig, og at prinsipp 3 sier hele systemet, ikke ett land. De siste 8 ukene markeres som i dag.

### Bølge 3: «Hvordan henger vi sammen med Europa?» (Kontinentet, helrenovert)
Spørsmålene August vil ha: hva produserer strømmen, hvor mye, og hvordan Norge henger sammen med kontinentet. Siden bygger ikke `kablene.qmd` (døgnrytme, inn billig og ut dyrt, flytkart, netto per år) eller `nettet.qmd` (overskudd per område, prisgap i Norge) på nytt. Den lenker dit i teksten. Alle tre figurene i dag går ut. Siden får to figurer.

```
Hvordan henger vi sammen med Europa?
1  Hva lager strømmen, hos oss og hos naboene?   (produksjon-naboer)
2  Hvor mye strøm går over grensene, og har vi samme pris?   (sammenkobling, utvidet)
   Les mer: Hva bruker vi kablene til? · Er nettet flaskehalsen?
```

12. **`sammenkobling`** (vedtatt 21.12, flyttes hit og utvides): to stablede paneler med felles tidsakse fra 2015. Øverst: netto flyt per måned over hver grense mot utlandet (DE, NL, DK1, GB, Sverige, Finland). Over null går ut av Norge og under null kommer inn, med farge per nabo. Nederst: de fire radene fra 21.12, med andel av timene NO2 hadde samme pris som DK1, NL, DE og SE4, eller NO2 minus naboen. Det viser fysisk og prismessig sammenheng i én figur. Ubrukt kombinasjon 1 i datakatalogen. Data: `flows` (CC BY 4.0) og `results/coupling` (Energy-Charts, CC BY 4.0). Lisens OK. Storbritannia har flyt, men ingen åpen pris, og det står i figuren. Erstatter panelet «% av tysk pris» (går ut med index-1), pris-6 og kontinentet-3.
    ```
    Vis nederst [Andel tid med samme pris | Prisforskjell]   Periode [Alle år | 5 år | 2 år]
    hendelser  ◆NordLink ◆NSL ▲Ukraina ■Flytbasert
    Netto flyt,  ut ┤      ▇▇▇▇  ▇▇▇▇▇▇▇▇▇▇▇▇  ▇▇▇▇▇     GB DE NL DK1
    TWh per mnd   0 ┼──▁▁──────────────────────▁▁▁──
                 inn┤   ▁▁                ▁▁▁           Sverige Finland
    Samme pris  DK1 ┤▁▁▂▂▃▃▅▅▆▆▆▆▇▇▇▆▆▆▇▇
    som NO2      NL ┤▁▁▁▂▂▃▃▄▅▅▆▆▆▆▆▆▆▇▇
                 DE ┤        ▁▂▃▅▆▆▆▆▇▇    (NO2–DE-kabel fra des. 2020)
                SE4 ┤▃▃▃▄▄▄▅▅▅▅▅▆▆▆▆▆▆▆
                    2015      2018      2021      2024
    ```
13. **`produksjon-naboer`** (ny, krever data): «Hva lager strømmen hos oss, og hva lager den hos naboene?» Små multipler med ett panel per land (Norge, Tyskland, og senere andre med åpne data) og felles tidsakse. Hvert panel er stablet areal med andel per kilde (vann, vind, sol, kjerne, kull, gass, annet) per måned. Kildene har faste farger på tvers av panelene, og de er ikke områdefarger. Valg: andel eller TWh, og for Norge hele landet eller ett prisområde. Leseren ser at Norge er nesten bare vann, og at Tyskland har gått fra kjerne og kull mot vind og sol. Erstatter ingen figur på `kraftbalansen.qmd`, som viser Norge per år fra 1990.
    **Data som mangler i dag (ærlig):** norsk produksjon per kilde per time fra ENTSO-E kan ikke publiseres. Den åpne veien er Elhub, men ingesten kaster produksjonsgruppen (spørsmål 9). Tysk produksjon per kilde finnes bare lokalt for 2024–26, og lisensen er ikke bekreftet. Redaksjonen fikk ja 20.12 til å sjekke lisensen for SMARD-produksjon fra 2015. Uten disse to dataendringene kan figuren bare vise Norge per år (SSB), og det finnes allerede på Kraftbalansen. Da venter den.

### Etter bølge 3
| Side | Figurer | Antall |
|---|---|---|
| Hva koster strømmen? | spotpris, regningen | 2 |
| Hva har endret seg? | landet-delte-seg, prisfingeravtrykk, prisfordeling, underliggende-pris (Modell) | 4 |
| Hvor mye vann har vi? | vannaar, vannet-og-prisen | 2 |
| Hvordan henger vi sammen med Europa? | sammenkobling, produksjon-naboer | 2 |
| Hva om året hadde vært annerledes? | scenarioverktøyet (tre deler) | 1 |
| Hendelsesloggen (ikke i menyen) | ingen | 0 |

Fra 22 figurer på sju sider til elleve på fem sider, pluss oppslagssiden.

## Vedtakene fra 21.12
| Id | Ny status | Grunn |
|---|---|---|
| `prissiden` | forkastet | `pris.qmd` fjernes (August). pris-4 går ut og dekkes av hover i `spotpris`. |
| `prisfingeravtrykk` | vedtatt, flyttet til bølge 2 (punkt 7) | Passer fortsatt og er en trendfigur. Får NO1–NO5 i menyen nå som prisene fra hvakosterstrommen er godkjent. |
| `sammenkobling` | vedtatt, flyttet til Kontinentet og utvidet med flytpanel (punkt 12) | Svarer bedre på «hvordan henger Norge sammen med kontinentet» enn på «hva har endret seg». Panelet den skulle erstatte, går ut uansett. |

## Endringer i sidefilene
Når August godkjenner, oppdateres `docs/sider/stromprisen.md` slik:
- **Frontmatter `sider`:** etter bølge 1: `[<landingsside>, index.qmd eller endret.qmd, fyllingsgrad.qmd, kontinentet.qmd, scenario.qmd, hendelser.qmd]`. `pris.qmd` og `fylker.qmd` går ut.
- **Status nå:** ny tabell med menynavnene fra planen (spørsmålsform).
- **Plan:** bølge 1, 2 og 3 som over, med id-ene. Punktet «Rydde prissiden og forsiden etter designmøtet 21.12» erstattes.
- **Figurer:** `spotpris`, `regningen`, `scenario-design` (vedtatt 22.12). `prisfingeravtrykk`, `sammenkobling` (vedtatt 21.12, endret 22.12). `landet-delte-seg`, `prisfordeling`, `underliggende-pris`, `vannaar`, `vannet-og-prisen`, `produksjon-naboer` (plan).
- **Spørsmål leseren har:** legg til «Hva koster strømmen nå der jeg bor?» øverst. «Hvorfor er prisen ulik i de fem prisområdene?» besvares nå av `spotpris` og `landet-delte-seg`, med lenke til `nettet.qmd`.
- **Åpne spørsmål:** spørsmålene under.
- **Logg:** «2026-12-22: designmøte, ny landingsside, menyen fra sju til fem sider, tre vedtak og plan i tre bølger.»

`docs/sider/kraftbalansen.md`: ingen endring nå. Kontinentet lenker til `kablene.qmd` og `nettet.qmd`, men tar ingenting derfra. Bør noteres i Logg når Kontinentet byttes.

## Ubrukte data verdt å se på
- **Produksjon per gruppe i Elhub** (time, per prisområde, CC BY 4.0). Ingesten henter dataene, men summerer bort gruppen. Med gruppen får vi åpen vind- og vannandel per område fra 2021. Grunnlag for `produksjon-naboer` (spørsmål 9).
- **Flyt per grense per måned** (`flows`) sammen med andel lik pris: brukes i `sammenkobling`.
- **Trendmodellene** (`results/trends/`, **Modell**): ferdige og committet, men ikke brukt. Brukes i `underliggende-pris`.
- **Fordelingen av timepriser** (`prices/hourly`, `prices_no`): ingen figur viser hvor ofte prisen er negativ eller ekstrem. Brukes i `prisfordeling`.
- **Snø fra 1958** (`nve_hydrology`): 69 år. Brukes i `vannaar` når lisensen er avklart.
- **Temperatur og pris per område** (`weather` × `prices_no`): «Blir strømmen dyrere når det er kaldt?» Kan bli et hover-tillegg i `spotpris` senere. Ikke en egen figur nå.

## Parkert / Avvist
| Forslag | Status | Grunn |
|---|---|---|
| `fylkesregning` (backlog) | erstattet | Blir `regningen`. Linjefiguren 2008–2025 dekkes av slideren og av `landet-delte-seg`. |
| `egen-tidslinje` | parkert | `spotpris` med «Alle år» og hendelser dekker mye av behovet. Tas opp igjen hvis August savner fylling og flyt på samme akse som prisen. |
| `fylling-normal` | slått sammen med `vannaar` | `vannaar` bruker den glidende normalen. |
| `vind-og-pris`, `vaer-samlet` | forkastet | August: vinddataene varierer naturlig og gir lite. Kontinentet blir bygget om uten vær. |
| `temperatur-og-pris` | parkert | Se ubrukte data. Mulig hover i `spotpris` senere. |
| «I år mot tidligere år» som eget valg i `spotpris` | avvist nå | Gjør landingssiden tyngre. Hover med samme tid i fjor og `vannaar` dekker spørsmålet. |
| Nabolandene (DE, NL, DK1, SE4) som knapper i `spotpris` | avvist nå | August: «bare spotpris». Nabolandene står i `sammenkobling`. |
| Regimestripen | fjernet fra Strømprisen | August: vanskelig å lese. Modellen vises heller som trend i `underliggende-pris`, eller på en egen modellside. |

## Spørsmål til August
1. **Forsiden for hele nettstedet.** I dag er `index.qmd` «Hva har endret seg?». Skal spotprissiden bli `index.qmd`, altså det første alle møter, og «Hva har endret seg?» flytte til `endret.qmd` (med videresending)? Jeg anbefaler ja. Det er derfor de fleste kommer.
2. **Klikk på «Strømprisen» i menyen.** Så vidt jeg vet kan et menypunkt i Quarto ikke både være lenke og nedtrekksmeny (antakelse, må testes). Alternativ a: et lite skript, der klikk på ordet åpner landingssiden og pilen eller hover åpner menyen. Alternativ b: landingssiden står øverst i menyen, og klikk på ordet åpner bare menyen. Hvilket vil du ha?
3. **«Norge samlet».** Jeg anbefaler snitt av NO1–NO5 vektet med forbruket per måned fra Elhub (åpent), merket «vektet med forbruk». Et enkelt snitt gir NO4 like stor vekt som NO1 og blir misvisende. Ja?
4. **Standardperiode.** Jeg anbefaler «Uke»: den viser i dag, i morgen og døgnrytmen på én gang. «24 t» er mer praktisk, men et øyeblikksbilde. Hvilken?
5. **Kort etikett for hendelsene.** Kan vi legge et felt `kort` (høyst ca. 14 tegn) til i `events.yaml`? Bare du kan endre skjemaet. Uten det må etikettene ligge i koden.
6. **øre/kWh før desember 2021.** «Alle år» i øre krever valutakurs. Du sa ja til Norges Bank 20.12 hvis det går raskt. Skal kodeagenten sjekke lisensen og lage `ingest/norgesbank.py`, eller holder det at «Alle år» vises i EUR/MWh?
7. **Kvarterspriser og NO2-kilde.** a) Skal «24 t» vise kvarter (rådata finnes, men ikke i `processed/`), eller holder time? b) Jeg foreslår hvakosterstrommen for NO2 fra desember 2021 og Energy-Charts før, slik at alle fem områdene har samme kilde der de overlapper. Greit?
8. **Trendmodellen på «Hva har endret seg?».** `underliggende-pris` viser `results/trends/` og merkes Modell. Er modellen klar til å vises, eller skal plassen gå til noe annet (for eksempel prisgapet mellom nord og sør fra 2021)? Spørsmål 5 fra 21.12 står fortsatt åpent.
9. **Data til Kontinentet.** `produksjon-naboer` krever to dataendringer: at Elhub-ingesten beholder produksjonsgruppen, og at tysk produksjon per kilde fra 2015 (SMARD/Energy-Charts) legges i `processed/` etter lisenssjekk. Godtar du begge? Uten dem venter figuren, og Kontinentet får bare `sammenkobling` i bølge 3.
10. **Snø fra NVE.** Lisensen for `nve_hydrology` er fortsatt uavklart (spørsmål 2 fra 21.12). Skal vi spørre NVE? `vannaar` bygges med bare magasin til det er avklart.
11. **Hendelser og Fyllingsgrad.** Er du enig i vurderingene mine: Hendelser ut av menyen, men lista blir stående som oppslag uten figur, og Fyllingsgrad blir «Hvor mye vann har vi?» med to nye figurer i stedet for å legges inn i andre sider?

## Svar fra August (2026-12-22)
Alle tre vedtakene er godkjent, og anbefalingene i spørsmålene følges:
1. Spotprissiden blir `index.qmd`. «Hva har endret seg?» flytter til `endret.qmd`.
2. Det holder at landingssiden står øverst i menyen.
3. «Norge» er et snitt vektet med forbruk (Elhub).
4. Standardperioden er «Uke».
5. `events.yaml` får feltet `kort`.
6. Ja til valutakurs fra Norges Bank, slik at «Alle år» kan vises i øre/kWh.
7. Timepris i «24 t». NO2 fra Energy-Charts før desember 2021 og hvakosterstrommen etterpå.
8. Trendmodellen kan vises som Modell på «Hva har endret seg?».
9. Ja til begge dataendringene for Kontinentet (produksjonsgruppe fra Elhub, tysk produksjon etter lisenssjekk).
10. Snødataene fra NVE brukes. NVE skal ikke spørres.
11. Enig: Hendelser ut av menyen som oppslagsside, Fyllingsgrad bygges om som egen side.

August vil ha fart: bølge 1 nå, bølge 2 og 3 rett etter. Byttene skjer direkte i PR-er med
skjermbilder, uten egen prototyperunde på utkastsider.
