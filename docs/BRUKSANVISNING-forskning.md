# Bruksanvisning: forskningsteamet

*Hvordan du bruker PI-en, forskerne og PyPSA-agentene i Claude (VS Code). Samme oppsett som redaksjonen: kommandoer orkestrerer, fordi subagenter ikke kan starte andre subagenter.*

---

## 1. Hvem gjør hva

```
                 FORSKNINGSMØTE                               EKSPERIMENT
  forsker-dynamikk ─┐                              ansvarlig forsker ──▶ forsker-validering ──▶ pi
  forsker-drivere  ─┼─▶ pi ──▶ beslutning.md        (kode, rapport)         (review)          (vurdering,
  forsker-validering┘   (velger ≤ 3)   │                                                     modellforslag)
                                       ▼                                                         │
                               DU godkjenner ─────────────────────────────────────────▶  DU godkjenner
                                                                                                 │
                 PYPSA-UTREDNING                                                                 ▼
  pypsa-modellerer ─┐                                                              kodeagenten endrer models/
  koblingsarkitekt ─┴─▶ forsker-validering ──▶ pi ──▶ beslutning.md ──▶ DU godkjenner
```

| Agent | Rolle | Modell |
|---|---|---|
| `pi` | Bestemmer hva vi modellerer, velger eksperimenter, konkluderer, skriver modellforslag | opus |
| `forsker-dynamikk` | Regimer, tidsvarierende koeffisienter, Kim-filter, støymodeller | sonnet |
| `forsker-drivere` | Kovariater, datakilder, confoundere, NO1–NO5 | sonnet |
| `forsker-validering` | Log score, kalibrering, priorsjekk, robusthet, formuleringer (reviewer 2) | sonnet |
| `pypsa-modellerer` | Liten PyPSA-modell av Norden og naboene, scenarioer | sonnet |
| `koblingsarkitekt` | Hvordan den raske modellen og PyPSA kobles, og hvordan nettsiden blir interaktiv | opus |

For å spare kjører de tre forskerne på sonnet. PI og koblingsarkitekten er opus. Trenger et vanskelig eksperiment mer, sett `model: opus` i agentfilen.

---

## 2. Filstruktur i repoet

Filene i denne mappen legges inn slik (nye filer er merket ★, resten finnes fra før):

```
Energiprosjektet/
├── .claude/
│   ├── agents/
│   │   ├── innsamler.md  kildeleser.md  kobler.md          (biblioteket)
│   │   ├── redaktor.md  journalist-*.md                    (redaksjonen)
│   │   ├── pi.md                                         ★
│   │   ├── forsker-dynamikk.md                           ★
│   │   ├── forsker-drivere.md                            ★
│   │   ├── forsker-validering.md                         ★
│   │   ├── pypsa-modellerer.md                           ★
│   │   └── koblingsarkitekt.md                           ★
│   └── commands/
│       ├── redaksjonsmote.md  oppdater-bibliotek.md  bakgrunn.md
│       ├── forskningsmote.md                             ★
│       ├── eksperiment.md                                ★
│       ├── pypsa-utredning.md                            ★
│       └── scenario.md                                   ★
├── docs/
│   ├── BRUKSANVISNING.md  redaksjonelle-prinsipper.md  bibliotekprinsipper.md
│   ├── modell-v3-tidsvarierende.md
│   ├── BRUKSANVISNING-forskning.md                       ★ (denne fila)
│   ├── forskningsprinsipper.md                           ★ (du eier den)
│   ├── modellarkitektur.md                               ★ (kjernen og modulene)
│   ├── forskningsagenda.md                               ★ (spørsmålene A1–A6)
│   └── pypsa-kobling.md                                  ★
├── forskning/                                            ★ lages av kommandoene
│   ├── <dato>/                     status.md, oppdrag.md, forslag-*.md, beslutning.md
│   ├── eksperimenter/<id>/         plan.md, kode, figurer, rapport.md, review.md,
│   │                               vurdering.md, (modellforslag.md)
│   ├── pypsa/<dato>/               systemmodell.md, kobling.md, review.md, beslutning.md,
│   │                               prototype/, prototype-kobling/
│   └── scenarioer/<dato>-<navn>/   scenario.yaml, resultat.md, review.md
├── models/price_regimes/           v0–v3, døgn (din, endres bare etter godkjent modellforslag)
├── models/trends/                  v4, uke: trender, hendelser, kobling (hovedsporet)
└── redaksjon/  library/  site/  ...
```

`.gitignore` holder `forskning/**/*.parquet`, `forskning/**/*.nc` og `forskning/**/.cache/` utenfor repoet, så store mellomresultater ikke havner der.

---

## 3. Kommandoene

### `/forskningsmote [fokus]`
Statusbilde, tre forskere foreslår parallelt, og PI velger høyst tre eksperimenter.
```
/forskningsmote
/forskningsmote kombinere v2 og v3
/forskningsmote ENTSO-E-data er inne, hva gjør vi med netto eksport?
```
**Etterpå:** les `forskning/<dato>/beslutning.md` og svar «godkjent», eller f.eks. «godkjent, men E…-2 med kriterium +50». Da lages `plan.md` for hvert eksperiment.

### `/eksperiment <id>`
Forskeren koder og kjører i `forskning/eksperimenter/<id>/`, validering reviewer, PI konkluderer.
```
/eksperiment E2026-12-21-1
```
**Etterpå:** ved «Foreslå for August» leser du `modellforslag.md`. Godkjenner du, flyttes det til `docs/` og implementeres i `models/` på en egen branch.

### `/pypsa-utredning [fokus]`
PyPSA-modellerer og koblingsarkitekt utreder parallelt, validering ser kritisk på det, og PI anbefaler en første versjon.
```
/pypsa-utredning
/pypsa-utredning hvordan modellere magasinene i Sør-Norge
/pypsa-utredning glidebryter for NSL-kapasitet på pris-siden
```

### `/scenario <hva-hvis>`
Kjører et scenario mot en basis. Virker først når en PyPSA-modell er godkjent.
```
/scenario tysk vind 20 % lavere i januar 2026
/scenario NSL på 1 100 MW hele vinteren 2026/27
```

---

## 4. Agentene direkte
| Agent | Eksempel |
|---|---|
| `pi` | «Be PI vurdere om vi bør gå for Kim-filteret eller sakte + rask komponent først. Bare en notat, ingen eksperimenter.» |
| `forsker-validering` | «Be forsker-validering lage en prior predictive check for v2 i `forskning/eksperimenter/adhoc-priorsjekk-v2/`.» |
| `forsker-drivere` | «Be forsker-drivere finne en åpen gasspris (TTF) med lisens og historikk fra 2015.» |
| `pypsa-modellerer` | «Be pypsa-modellerer måle hvor lang tid en uke med NO2, DE og GB tar å løse.» |

---

## 5. Gangen i det, første gang
1. `/forskningsmote` uten fokus. Forvent forslag rundt sakte + rask β^DE, Kim-filteret og en priorsjekk.
2. Godkjenn 1–2 små eksperimenter, og kjør `/eksperiment` på det første.
3. `/pypsa-utredning` en annen dag. Den er uavhengig av forskningsmøtet.
4. Når du godkjenner et modellforslag eller en utredning: oppdater status i `docs/modellarkitektur.md`, `docs/forskningsagenda.md` eller «Beslutninger» i `docs/pypsa-kobling.md`. Det er den sterkeste spaken du har, fordi alle agentene leser dem.

**Husk:** etter at du har lagt inn nye filer i `.claude/`, må du starte en ny samtale før agentene og kommandoene blir synlige (`/agents` viser dem).
