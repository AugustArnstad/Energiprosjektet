# Energiprosjektet: startfil for kodeagenten

> Denne filen er skrevet for Claude i VS Code. Les hele før du gjør noe.
> Første oppgave: lag `CLAUDE.md` i roten av repoet basert på seksjon 2, 3 og 9, og følg deretter fase 1.

---

## 1. Hva vi bygger og hvorfor

En åpen nettside som gir et helhetlig bilde av det norske kraftmarkedet: spotpris per prisområde (NO1–NO5), fyllingsgrad, import/eksport, prisen og vinden på kontinentet, og politiske vedtak. Bak hver graf ligger en **transparent statistisk modell** (state-space, tidsserier, regresjon, Bayesiansk inferens), ikke en black box.

- **Visualisering på folkelig nivå, modellering på doktorgradsnivå.** Hver side har en enkel forklaring øverst og full matematikk lenger ned eller på en egen metodeside.
- **Vi sier tydelig hva modellen sier og ikke sier.** «I min modell forklarer X så mye av variansen» er greit. Påstander om årsakssammenheng er ikke greit uten et argument for det.
- **Prosjektet er også et læringsprosjekt** i agentiske arbeidsflyter: planlagte jobber, pipelines, hemmeligheter, overvåking og etter hvert LLM-agenter som samarbeider. Velg derfor løsninger som er enkle å forstå og forklare fremfor det smarteste.

## 2. Om eieren (August)

- PhD-stipendiat i Bayesiansk maskinlæring, med bakgrunn i fysikk og matematikk. Sterk på modellering og har lite erfaring med webutvikling, Docker, sky og databaser.
- Modellerer i **Python + NumPyro**.
- Hobbyprosjekt, ca. 10 timer i uka. Budsjett ca. **100 kr i måneden**.
- Skriver norsk. Nettsiden skal være på **norsk (bokmål)**. Kode, kommentarer og commit-meldinger skal være på engelsk.

**Slik jobber du med August:**
- Forklar infrastruktur kort når du innfører noe nytt (hva det er, hvorfor, og hva det koster). Han vil lære, ikke bare få det til å virke.
- **Modellkoden (`models/`) er hans.** Du kan foreslå, skrive utkast og teste, men aldri endre en modellspesifikasjon (priors, likelihood, struktur) uten at han har godkjent det. Endringer i data og infrastruktur kan du gjøre fritt.
- Små, avgrensede endringer. Én ting per commit og PR.

## 3. Arkitektur (start enkelt)

Ingen server som kjører hele tiden. Alt er **planlagte jobber + statisk nettside**.

```
GitHub Actions (cron)          GitHub-repo                    GitHub Pages
─────────────────────          ───────────                    ────────────
ingest/  hent data hver natt ─▶ data/*.parquet ─┐
models/  refit ukentlig     ─▶ results/*.json  ├─▶ site/ (Quarto) ─▶ nettside
agents/  (fase 4) rapporter ─▶ reports/*.md    ┘
```

**Teknologivalg (begrunnelse i parentes):**
- **Python 3.12 + `uv`** for avhengigheter (raskt og reproduserbart).
- **`polars`** eller `pandas` + **Parquet** for data (data­mengden er liten, en database er unødvendig i starten).
- **`entsoe-py`** for ENTSO-E, og vanlige `httpx`-kall for NVE.
- **NumPyro + JAX (CPU)** for modellene, og **ArviZ** for diagnostikk.
- **Quarto** for nettsiden (Python-vennlig, LaTeX ut av boksen, og den bygger statiske sider). **Plotly** for interaktive grafer.
- **GitHub Actions** for planlagte jobber og **GitHub Pages** for hosting (gratis).
- **`pytest` + `ruff`** for tester og linting.

Hvis datamengden eller kravene vokser, kan vi senere flytte data til en billig objektlagring (f.eks. Cloudflare R2) eller DuckDB. Ikke gjør det før det trengs.

### Foreslått mappestruktur

```
energiprosjektet/
├── CLAUDE.md
├── README.md
├── pyproject.toml
├── ingest/            # én modul per kilde, hver med fetch() -> DataFrame
│   ├── entsoe.py
│   ├── nve.py
│   └── events.py      # politiske vedtak / hendelser (manuell YAML i starten)
├── data/
│   ├── raw/           # ubehandlet, aldri endret etter lagring
│   └── processed/     # renset, felles tidsakse (UTC), felles enheter
├── models/
│   ├── price_regimes/ # flaggskip 1
│   └── wind_vs_nuclear/ # flaggskip 2
├── results/           # modellutdata som JSON/Parquet som nettsiden leser
├── site/              # Quarto-prosjektet
├── agents/            # fase 4
├── tests/
└── .github/workflows/
```

## 4. Datakilder

| Kilde | Hva | Tilgang | Merknad |
|---|---|---|---|
| **ENTSO-E Transparency Platform** | Day-ahead-priser per budområde (NO1–NO5, DE-LU, GB, NL, DK1, SE3 …), flyt mellom land, last, produksjon per type, vind- og solprognoser | Gratis, krever API-token | Hovedkilden. Registrer bruker på transparency.entsoe.eu og be om API-tilgang (prosedyren står i hjelpesenteret deres). Python: `entsoe-py`. Day-ahead har hatt 15-minutters oppløsning siden okt. 2025, så håndter både 60 og 15 min. |
| **NVE magasinstatistikk** | Ukentlig fyllingsgrad per elspotområde, med historisk median, min og maks | Åpent REST-API: `https://biapi.nve.no/magasinstatistikk/swagger/index.html` | Sjekk Swagger-spesifikasjonen for endepunkter. |
| **NVE HydAPI** | Tilsig, vannføring og snø (observasjoner) | Gratis API-nøkkel via `hydapi.nve.no` (header `X-API-Key`) | Nyttig senere som forklaringsvariabel for fyllingsgrad. |
| **hvakosterstrommen.no** | Spotpris per område, enkel JSON | Åpent, uten nøkkel | Reserve og rask sjekk mot ENTSO-E. |
| **Statnett** | Kraftsystemdata, nyheter og vedtak om kapasitet | Nettside / åpne data | Kilde til hendelseslogg. |
| **Open-Meteo / MET** | Vær og vind (Norge og kontinentet) | Gratis | Fase 3+. |
| **Regjeringen, Stortinget, NVE-rapporter, DNV, Kjernekraftutvalget (NOU)** | Rapporter, vedtak og høringer | Manuelt i starten, deretter agent i fase 4 | Brukes i hendelseslogg og flaggskip 2. |

**Regler for data:**
- All tid i **UTC** internt. Vis i Europe/Oslo på nettsiden.
- Rådata lagres uendret med hentetidspunkt. All rensing skjer i `processed/`.
- Hver kilde har en test som sjekker skjema, at det ikke mangler timer, og at verdiene er rimelige.
- API-nøkler ligger i GitHub Secrets og en lokal `.env` som **aldri** commites.

## 5. Flaggskip-modeller

### Flaggskip 1: Prisregimer per prisområde
Spørsmål: *Hva forklarer spotprisen i NO1–NO5, og befinner vi oss i et «normalt» eller et «stresset» regime?*

- Start med **NO2** (eksportområdet med kabler til DE, GB, NL og DK) og dagsoppløsning.
- Modell v0: lineær regresjon på log-pris med fyllingsgrad (avvik fra median), tysk pris, netto eksport og sesong. Dette er baseline.
- Modell v1: **Markov-switching-regresjon / HMM** med 2–3 latente regimer, hvor koeffisientene avhenger av regimet. Inferens i NumPyro (marginaliser de diskrete tilstandene med forward-algoritmen, eller bruk `funsor`/`contrib.funsor`).
- Utdata til nettsiden: sannsynlighet for hvert regime over tid, variansdekomponering («hva driver prisen»), og prediktiv fordeling.
- Modellsjekk: posterior predictive checks, sammenligning med baseline (LOO/WAIC) og out-of-sample-evaluering.
- Utvid deretter til alle fem områdene, og eventuelt en hierarkisk modell på tvers av dem.

### Hendelseslogg (går på tvers)
En YAML-fil med datert hendelse, kilde og lenke, som vises som markører i grafene. Første innslag: **Statnett reduserte eksportkapasiteten på North Sea Link til Storbritannia med en femtedel, til 1 100 MW, for vinteren (meldt 11. des. 2026).** Senere kan vi bruke intervensjonsanalyse for å se om prisene endret seg rundt slike hendelser, og si tydelig at det er korrelasjon.

### Flaggskip 2: Havvind mot kjernekraft
Debatten: NTNU-professor Jonas Kristiansen Nøland hevder at kjernekraft er billigst når **systemkostnader** (profilkostnad, reservekapasitet og nett) regnes med, mens LCOE-baserte analyser (blant annet NVE, Kjernekraftutvalget, DNV og Fornybar Norge) kommer ut annerledes.

- Mål: en **transparent og interaktiv kalkulator** der brukeren ser hvilke antakelser som gir hvilket svar (rente, levetid, kapasitetsfaktor, nettkostnad, backup), med usikkerhet som fordelinger og ikke punktestimater.
- Bayesiansk/Monte Carlo-propagering av usikkerhet, pluss en sensitivitetsanalyse (f.eks. Sobol-indekser): «Uenigheten skyldes i hovedsak antakelse X».
- Startoppgave for agenten: samle kildene (Nølands NTNU-rapport, Kjernekraftutvalgets NOU, NVEs kostnadsrapporter, DNVs analyser og DN-debatten) i `models/wind_vs_nuclear/sources.md` og trekk ut tallene hver part bruker i en tabell. August vurderer tolkningene.
- Kommer etter at fase 2 kjører stabilt.

## 6. Faser

### Fase 1: Grunnmur (jula 2026)
- [ ] Repo, `pyproject.toml` med `uv`, `ruff`, `pytest` og pre-commit.
- [ ] `CLAUDE.md` (fra denne filen).
- [ ] Quarto-side med forside og «Om prosjektet», publisert på GitHub Pages via Actions.
- [ ] August: registrerer seg på ENTSO-E og ber om API-token, og legger det i GitHub Secrets som `ENTSOE_API_KEY`.
- **Ferdig når:** siden ligger ute på en offentlig URL og CI kjører grønt.

### Fase 2: Datapipeline
- [ ] `ingest/entsoe.py`: day-ahead-priser for NO1–NO5 og DE-LU, og fysisk flyt NO2↔(DE, GB, NL, DK1). Last ned historikk fra 2015.
- [ ] `ingest/nve.py`: fyllingsgrad per område med median og min/maks.
- [ ] `ingest/events.py` + `data/events.yaml`.
- [ ] Workflow som kjører hver natt, committer nye data, og varsler (åpner en GitHub-issue) hvis noe feiler.
- [ ] Første datasider: pris per område, fyllingsgrad mot normalen, og netto eksport.
- **Ferdig når:** jobben har kjørt i en uke uten manuell inngripen.

### Fase 3: Første modell
- [ ] Baseline-regresjon og deretter Markov-switching i NumPyro (August leder, agenten hjelper).
- [ ] Ukentlig refit i Actions, med resultater til `results/`.
- [ ] Modellside: enkel forklaring øverst og full metode nederst.

### Fase 4: Agenter
- [ ] **Rapportagent:** sjekker ukentlig nye publikasjoner og vedtak (Statnett, NVE, regjeringen) og foreslår nye innslag i hendelsesloggen som en PR.
- [ ] **Skriveagent:** lager et ukentlig sammendrag («Uka i kraftmarkedet») fra data og modellresultater, som et utkast i en PR. **August godkjenner før publisering.**
- [ ] Bygges med Claude API (Agent SDK eller enkel tool use), kjører i Actions, med kostnadstak og logging.
- **Prinsipp:** agentene foreslår, mennesket godkjenner. Ingenting publiseres automatisk uten review.

## 7. Kostnader
- Fase 1–3: 0 kr (GitHub Actions og Pages er gratis for offentlige repoer).
- Fase 4: API-kostnader for LLM. Sett et hardt tak, og logg tokenforbruk per kjøring. Målet er godt under 100 kr i måneden.
- Eget domene (valgfritt): ca. 100–150 kr i året.

## 8. Åpne spørsmål (avklar med August når de blir aktuelle)
- Navn på prosjektet og domenet.
- Offentlig repo fra dag én? (Anbefales: det er gratis og gir åpenhet.)
- Dags- eller timeoppløsning for modell v1?
- Hvor mye av hendelsesloggen skal kurateres manuelt?

## 9. Regler for kodeagenten
1. Les `CLAUDE.md` før hver oppgave.
2. Lag en kort plan før større endringer, og vent på OK når planen rører `models/` eller koster penger.
3. Aldri commit hemmeligheter. Sjekk `.gitignore` før første commit.
4. Skriv tester for ingest-kode. Kjør `ruff` og `pytest` før commit.
5. Skriv tydelig når noe er antakelse eller usikkert, spesielt om data og kilder.
6. Nettsidetekst skal være på norsk, enkel og nøktern. Ingen påstander om årsak uten belegg.
7. Hold det enkelt. Ny infrastruktur (database, server, rammeverk) skal begrunnes og godkjennes først.
