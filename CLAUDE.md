# CLAUDE.md

Guidance for coding agents working in this repo. Full background and roadmap: `START.md`.
Website structure and data roadmap (Norwegian): `docs/portal-plan.md`.
How August uses agents, commands and models (Norwegian): `docs/BRUKSANVISNING.md`.

## Project in one paragraph

An open website giving a complete picture of the Norwegian power market (spot price per
bidding zone NO1–NO5, reservoir filling, import/export, continental prices and wind,
policy decisions). Every chart is backed by a **transparent statistical model**
(state-space, time series, regression, Bayesian inference), never a black box.
Plain-language explanation at the top of each page, full maths further down.

## About the owner (August)

- PhD candidate in Bayesian machine learning (physics/maths background). Strong on
  modelling, little experience with web dev, Docker, cloud and databases.
- Models in **Python + NumPyro**.
- Hobby project, ~10 h/week. Budget ~**100 NOK/month**.
- **Language:** website text in Norwegian (bokmål). Code, comments and commit messages in
  English. August writes Norwegian; reply in Norwegian.

### How to work with August

- When introducing new infrastructure, explain briefly: what it is, why, and what it costs.
  He wants to learn, not just get it working.
- **`models/` belongs to August.** You may propose, draft and test, but never change a model
  specification (priors, likelihood, structure) without his approval. Data and
  infrastructure changes are fine to make freely.
- Small, scoped changes. One thing per commit and PR.

## Architecture (keep it simple)

No always-on server. Everything is **scheduled jobs + a static site**.

```
GitHub Actions (cron)          GitHub repo                    GitHub Pages
─────────────────────          ───────────                    ────────────
ingest/  nightly fetch      ─▶ data/*.parquet ─┐
models/  weekly refit       ─▶ results/*.json  ├─▶ site/ (Quarto) ─▶ website
agents/  (phase 4) reports  ─▶ reports/*.md    ┘
```

**Stack:**
- Python 3.12 + `uv` for dependencies.
- `polars` (or `pandas`) + Parquet for data. No database until it is needed.
- Plain `httpx` for ENTSO-E and NVE.
- NumPyro + JAX (CPU) for models, ArviZ for diagnostics.
- Quarto for the site, Plotly for interactive charts.
- GitHub Actions for scheduled jobs, GitHub Pages for hosting.
- `pytest` + `ruff` for tests and linting; `pre-commit` runs them locally.

Later, if needed: cheap object storage (e.g. Cloudflare R2) or DuckDB. Not before.

### Layout

```
ingest/            one module per source, each with fetch() -> DataFrame
data/raw/          untouched, never modified after saving (store fetch timestamp)
data/processed/    cleaned, common UTC time axis, common units
models/            August's models (price_regimes/, wind_vs_nuclear/)
results/           model output (JSON/Parquet) read by the site
site/              Quarto project; shared chart helpers in site/_charts.py
docs/              plans, design notes and the two principle documents (see below)
docs/sider/        one file per flagship page (status, plan, figures); meetings treat one as a module
library/           report library: sources.yaml, queue/, summaries/, tall/ (raw/ is gitignored)
reports/kontekst/  background drafts from the kobler agent (status: utkast until approved)
redaksjon/<date>/  editorial meetings: screenshots, pitches, beslutning.md
.claude/agents/    subagents, one folder per team: bibliotek/, redaksjon/, forskning/
.claude/commands/  slash commands; keep this folder flat (a subfolder changes the command name)
tests/
.github/workflows/
```

### Data rules

- All times **UTC** internally; display in Europe/Oslo on the site.
- Raw data stored unchanged with fetch time. All cleaning happens in `processed/`.
- Each source has a test checking schema, no missing hours, and plausible values.
  ENTSO-E day-ahead has been 15-min resolution since Oct 2025: handle both 60 and 15 min.
- API keys live in GitHub Secrets and a local `.env` that is **never** committed.
- **Licences decide what may be published.** Energy-Charts prices are CC BY 4.0 only for
  the zones SMARD covers (NO2, DE, NL, DK1, SE4, ...); NO1, NO3–NO5 from Energy-Charts are
  private use only. ENTSO-E has them too, but its list of data for free re-use covers
  physical flows, not day-ahead prices, load or generation, so those stay local. Prices for
  NO1–NO5 since December 2021 come from hvakosterstrommen.no, which allows any use and asks
  for credit (`ingest/hvakosterstrommen.py`). Nord Pool
  data (e.g. via the Luminus MCP) is for checking and exploring, never for the site.
  `ingest/energycharts.py` refuses non-open data.

## Library and editorial agents (August's design)

The site should **answer questions** a normal person asks, not just show raw data.
`docs/redaksjonelle-prinsipper.md` lists those questions and a page checklist;
`docs/bibliotekprinsipper.md` sets the rules for sources, citation and how strongly text may
link data to sources (strength A/B/C). August owns both: never edit them without being asked.

- Library: `innsamler` finds new documents → `kildeleser` writes a cited summary →
  `kobler` writes background drafts. Summaries use only the fixed themes.
- Editorial: four `journalist-*` agents pitch, `redaktor` decides in
  `redaksjon/<date>/beslutning.md`. Build a decision only after August approves it.
- Text on the site that links data to sources follows the strength scale: no "skyldes",
  "førte til" or "på grunn av" unless the source says so.
- Agents: reuse a team's agent before adding a new one. An agent that serves only one
  flagship page goes in `.claude/agents/flaggskip/`. Names must be unique across folders.
- Each flagship page has a file in `docs/sider/` (see its README). Meetings read it; after
  August approves a decision, update its Plan/Figures/Log in the same PR. A PR that changes a
  page updates its "Status nå" and Log.
- Agent outputs are drafts; nothing from the library or kobler is published without
  August's approval in a PR.

## Rules for the coding agent

1. Read `CLAUDE.md` before each task.
2. Make a short plan before larger changes; wait for OK when the plan touches `models/`
   or costs money.
3. Never commit secrets. Check `.gitignore` before committing.
4. Write tests for ingest code. Run `uv run ruff check . && uv run ruff format --check . && uv run pytest`
   before committing.
5. State clearly when something is an assumption or uncertain, especially about data and
   sources.
6. Website text in Norwegian, plain and sober. No causal claims without justification
   ("in my model X explains this much of the variance" is fine).
7. Keep it simple. New infrastructure (database, server, framework) must be justified and
   approved first.

## Git workflow (decided by August, 2026-12-21)

August merges pull requests on GitHub, often several a day. His folder must follow along.

1. **The main folder always stands on `main`.** Never switch branch or commit there.
2. **Start every session and every meeting command with** `git pull --ff-only`. If the folder is not
   on `main`, or the pull stops, sort that out before reading code, data or pages.
3. **Do changes in a worktree**, one per branch, made from the newest `main`:
   `git fetch && git worktree add -b <branch> .claude/worktrees/<branch> origin/main`.
   Push from there and open a PR. `.env`, `data/local/` and other ignored files exist only in the
   main folder. Remove the worktree (`git worktree remove`) when the PR is merged.
4. **Meeting files** (`design/`, `redaksjon/`, `forskning/`) are written in the main folder and copied
   to a worktree for the PR. After the merge they stop `git pull` as untracked files. Delete a local
   copy only if it is identical to `origin/main:<path>`, then pull. If it differs, ask August.

## Commands

```bash
uv sync                      # install dependencies
uv run pytest                # tests
uv run ruff check .          # lint
uv run ruff format .         # format
uv run pre-commit install    # enable git hooks (once)
quarto preview site          # local preview of the website
```
