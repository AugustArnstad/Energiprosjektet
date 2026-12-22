# Brief: scenario-design

Fra `design/2026-12-22/beslutning.md`, vedtak 3, godkjent av August 2026-12-22.
Svarene hans på spørsmålene står nederst i beslutningen og gjelder her.

## 3. Scenarioverktøyet: samme innhold, ryddigere design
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
