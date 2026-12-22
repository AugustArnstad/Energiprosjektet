# Brief: regningen

Fra `design/2026-12-22/beslutning.md`, vedtak 2, godkjent av August 2026-12-22.
Svarene hans på spørsmålene står nederst i beslutningen og gjelder her.

## 2. Regningen: hva betaler du, og hvor mye mer enn før?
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
