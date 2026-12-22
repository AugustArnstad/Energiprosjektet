# Bruksanvisning for August

*Hvordan du bruker agentene, kommandoene og modellene i Claude (VS Code). Hold dette dokumentet oppdatert. Be gjerne agenten fylle inn de faktiske kommandoene i seksjon 5 når de finnes.*

---

## 1. Oversikt: hvem gjør hva

```
             DATA                         BIBLIOTEK                        REDAKSJON
  GitHub Actions (hver natt)      innsamler → kildeleser            4 journalister → redaktør
  ingest/ → data/                  (finner)    (leser)               (pitcher)       (bestemmer)
            │                              │                                  │
            ▼                              ▼                                  ▼
  models/ → results/  ───────────────▶  kobler  ──▶ reports/kontekst/   redaksjon/<dato>/beslutning.md
                                     (setter i sammenheng)                     │
                                                                               ▼
                                   DU godkjenner alt i PR  ◀──────── kodeagenten bygger
```

| Type | Hvor | Hvordan du bruker den |
|---|---|---|
| **Kommando** | `.claude/commands/` | Du skriver `/navn` i chatten |
| **Agent** (subagent) | `.claude/agents/<team>/` | Hovedagenten delegerer, eller du ber om den ved navn |
| **Prinsipper** | `docs/` | Agentene leser dem. Du endrer dem for å endre linjen. |
| **MCP-server** | lokal konfigurasjon | Gir agenten nye verktøy (data, skjermbilder) |

---

## 2. Grunnleggende i Claude Code

| Gjøre | Hvordan |
|---|---|
| Ny samtale (blanke ark) | Ny samtale i Claude-panelet, eller `/clear` |
| Se agentene | `/agents` |
| Se MCP-servere og status | `/mcp` |
| Se kommandoene | Skriv `/` og bla |
| Vise til en fil | `@` og filnavnet, f.eks. `@docs/redaksjonelle-prinsipper.md` |
| Avbryte agenten | `Esc` |
| Planmodus (agenten planlegger, men endrer ingenting) | Modusvelgeren i panelet, eller `Shift+Tab` i terminal |
| Lang samtale som blir treg | `/compact`, eller start en ny samtale |

**Tommelfingerregler**
- **Én oppgave per samtale.** Start en ny samtale når du bytter tema. Da blir agenten skarpere og billigere.
- **Planmodus for alt som er større enn en liten endring.** Les planen, juster den, og la agenten gjennomføre.
- **«Ikke commit før jeg har sett det»** er en god standardsetning.
- Etter endringer i `.claude/` (nye agenter eller kommandoer) må du starte en ny samtale før de blir synlige.

---

## 3. Kommandoene

### `/redaksjonsmote [fokus]`
Redaksjonsmøte: skjermbilder, fire journalister pitcher parallelt, og redaktøren bestemmer.
```
/redaksjonsmote
/redaksjonsmote pris-siden
/redaksjonsmote forsiden på mobil, for en leser uten fagbakgrunn
```
Hvert flaggskip har en sidefil i `docs/sider/` (status, plan, figurer). Gi gjerne et flaggskip som fokus, f.eks. `/redaksjonsmote Kraftbalansen` eller `/designmote Strømprisen`, så tar møtet den siden som én modul og foreslår endringer i sidefila.

**Etterpå:** les `redaksjon/<dato>/beslutning.md`, og svar «godkjent», eller f.eks. «godkjent, men dropp nr. 3». Be så agenten bygge:
> Bygg vedtak 1 og 2 fra `redaksjon/<dato>/beslutning.md`. Lag en branch, og vis meg skjermbilder før du committer.

**Hvor ofte:** etter hver større endring på siden, eller én gang i uka.
**Krever:** Playwright MCP (`claude mcp add playwright -- npx @playwright/mcp@latest`).

### `/oppdater-bibliotek [antall]`
Innsamler finner nye dokumenter, du godkjenner køen, og kildeleser leser dem parallelt.
```
/oppdater-bibliotek
/oppdater-bibliotek 8
```
**Hvor ofte:** ukentlig, f.eks. mandag etter at NVEs «Kraftsituasjonen» kommer.

### `/bakgrunn <hendelse eller spørsmål>`
Kobler gir bakgrunn med kildehenvisninger.
```
/bakgrunn Statnett reduserte NSL-kapasiteten til 1 100 MW i desember 2026
/bakgrunn uenighet kraftbalanse        (hvor er kildene enige og uenige om tallene?)
/bakgrunn Hvorfor falt korrelasjonen mellom fyllingsgrad og prisforskjell NO2–DE etter 2021?
```

---

## 4. Agentene direkte

Du kan alltid be om en agent ved navn i vanlig tekst:

| Agent | Eksempel |
|---|---|
| `kildeleser` | «Bruk kildeleser på https://… og vis meg sammendraget.» |
| `innsamler` | «Kjør innsamler, men bare for Statnett og NVE.» |
| `kobler` | Bruk heller `/bakgrunn`. |
| `redaktor` | «Be redaktøren vurdere pris-siden mot prinsippene. Ingen journalister denne gangen.» |
| `journalist-*` | «Be datajournalisten se kritisk på grafen ‘Pris og fyllingsgrad’.» |

**Hvor agentfilene ligger:** én mappe per team under `.claude/agents/`. Mappen er bare for orden: agenten kalles med navnet i filen (`name:`), så navnene må være unike.

| Mappe | Agenter | Brukes av |
|---|---|---|
| `bibliotek/` | `innsamler`, `kildeleser`, `kobler` | `/oppdater-bibliotek`, `/bakgrunn` |
| `redaksjon/` | fire `journalist-*`, `redaktor` | `/redaksjonsmote` |
| `forskning/` | `pi`, tre `forsker-*`, `koblingsarkitekt`, `pypsa-modellerer` | `/forskningsmote`, `/eksperiment`, `/pypsa-utredning`, `/scenario` (se `BRUKSANVISNING-forskning.md`) |

Bibliotek og redaksjon jobber på tvers av alle temaene på siden. Trenger ett flaggskip en agent som ingen andre har nytte av, legges den i `flaggskip/`. Kommandofilene ligger samlet i `.claude/commands/`, fordi en undermappe der endrer navnet på kommandoen.

**Justere en agent:** «Kildeleseren tar med for lite fra tabellene. Oppdater instruksen i `.claude/agents/bibliotek/kildeleser.md` slik at …». Start deretter en ny samtale.

**Endre linjen for alle:** rediger `docs/redaksjonelle-prinsipper.md` eller `docs/bibliotekprinsipper.md`. Det er den sterkeste spaken du har.

---

## 5. Data og modeller

### Hente data
| Gjøre | Lokalt | I skyen |
|---|---|---|
| Priser (Energy-Charts, daglig 13:30 UTC) | `uv run python -m ingest.energycharts` | GitHub → Actions → **Ingest prices** → **Run workflow** |
| Fyllingsgrad (NVE, onsdag og torsdag) | `uv run python -m ingest.nve` | GitHub → Actions → **Ingest NVE** → **Run workflow** |
| Vær og vind (Open-Meteo, mandag) | `uv run python -m ingest.openmeteo` | GitHub → Actions → **Ingest weather** → **Run workflow** |
| Hente all pris-historikk på nytt | `uv run python -m ingest.energycharts --backfill` | |
| Se om en jobb feilet | | GitHub → Actions, eller en issue som «Price ingest failed» |

### Kjøre modellene
| Gjøre | Kommando |
|---|---|
| Baseline-regresjon (v0) | `uv run python -m models.price_regimes.fit --model v0 --source real` |
| Markov-switching (v1) | `uv run python -m models.price_regimes.fit --model v1 --source real` |
| Markov-switching med AR(1)-feil (v2), K regimer | `uv run python -m models.price_regimes.fit --model v2 --regimes 3 --source real` (ca. 5 min) |
| Sammenligne modellene utenfor tilpasningsperioden | `uv run python -m models.price_regimes.evaluate --source real` (ca. 8 min, standard: tilpasser på data til og med 2023 og tester på 2024–) |
| Annen testperiode | legg til `--train-until 2024-12-31` |
| Testene for modellene | `uv run pytest tests/test_price_regimes.py` |
| Diagnostikk (R-hat, ESS, divergenser, hvilke kjeder som ble beholdt) | Skrives ut etter hver kjøring og lagres i `results/price_regimes/<modell>/meta.json` |

Bytt `--source real` med `--source synthetic` for å kjøre på simulerte data med kjente parametere. Resultatene og de åpne modellvalgene står i `models/price_regimes/README.md`.

**Gode spørsmål til agenten om modellene**, som du kan be om uten at den endrer modellkoden:
- «Kjør Markov-switching-modellen på data til og med 2024 og vis posterior predictive checks for 2025. Ikke endre modellen.»
- «Sammenlign CRPS og 90 %-dekning for baseline og regimemodellen i rullerende validering, i en tabell.»
- «Vis regimesannsynlighetene for NO2 sammen med hendelsesmarkørene, og marker NordLink, NSL og flytbasert kobling.»
- «Sjekk om fallet i korrelasjonen etter 2021 holder hvis vi tar ut 2022, og hvis vi kontrollerer for tysk prisnivå.»
- «Foreslå tre alternative spesifikasjoner for overgangssannsynlighetene, med fordeler og ulemper. Bare forslag, ingen kode.»

**Husk:** agenten endrer ikke `models/` uten at du har godkjent det. Vil du at den skal, si det eksplisitt: «Du kan endre priors i `models/price_regimes/`».

### Bygge og se siden
| Gjøre | Kommando |
|---|---|
| Forhåndsvise lokalt | `uv run --group site quarto preview site` |
| Bygge | `uv run --group site quarto render site` |
| Publisere | Skjer automatisk ved merge til `main` |

---

## 6. MCP-servere

| Server | Til hva | Legg til |
|---|---|---|
| Luminus | Utforske energidata (ENTSO-E, gass, Nord Pool, vær …). Installert: 0.7.0, uten nøkler | `claude mcp add luminus -e ENTSOE_API_KEY=<token> -- npx -y luminus-mcp@0.7.0` |
| Playwright | Skjermbilder til redaksjonsmøtet. Installert: 0.0.87, bruker Chrome i en tom profil uten innlogginger | `claude mcp add playwright -s local -- npx -y @playwright/mcp@0.0.87 --headless --browser chrome --isolated --output-dir <prosjektmappen>` |
| MET Norway | Vær (eksperimentell) | se webapi.met.no/mcp-docs |

**Eksempler på utforsking:**
- «Bruk Luminus og vis flyten NO2→GB rundt 11. desember 2026, sammen med prisene på begge sider.»
- «Hvor ofte har NO2 og DE hatt lik pris per måned siden 2019? Bruk Luminus, og lag en rask graf.»

Utforsking med MCP er til å finne ut hva som er interessant. Det som skal på siden, bygges i `ingest/` med vanlig kode.

---

## 7. Forslag til rutine

| Når | Hva |
|---|---|
| **Når du setter deg ned** | `git pull` i prosjektmappen, som alltid står på `main`. Claude gjør det samme først i hver økt, og lager grener i egne mapper under `.claude/worktrees/`. |
| **Hver dag** (automatisk) | Nattjobben henter data. Du gjør ingenting, med mindre det kommer en feil-issue. |
| **Mandag** | `/oppdater-bibliotek`, og les gjennom køen (10 min). |
| **Ukentlig** | Modellen refittes automatisk. Se på resultatoversikten. |
| **Etter større endringer** | `/redaksjonsmote`, godkjenn, og la kodeagenten bygge. |
| **Når noe skjer** | Legg hendelsen i `data/events.yaml` og kjør `/bakgrunn`. |

---

## 8. Når noe går galt
- **`git pull` stopper med «untracked working tree files»:** filene fra et møte ligger løst i mappen og kommer også inn fra GitHub. Be Claude rydde: like kopier slettes, og er noe ulikt, blir du spurt.
- **Agenten eller kommandoen finnes ikke:** start en ny samtale, og sjekk `/agents`. Sjekk at filen ligger i en mappe under `.claude/agents/`, eller rett i `.claude/commands/` (med punktum foran `claude`).
- **MCP-server er ikke tilkoblet:** `/mcp`. Sjekk at `node -v` virker, og prøv `claude mcp remove <navn>` og legg den til på nytt.
- **Agenten gjør for mye på én gang:** avbryt med `Esc`, og bruk planmodus.
- **Agenten finner på ting:** be den vise kilden (fil og linje, eller side i dokumentet). Gjelder det biblioteket, sjekk at reglene i `docs/bibliotekprinsipper.md` blir fulgt, og stram dem inn.
- **Samtalen blir treg eller rotete:** `/compact` eller ny samtale.
