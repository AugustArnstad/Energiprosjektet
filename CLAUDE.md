# CLAUDE.md

Guidance for coding agents working in this repo. Full background and roadmap: `START.md`.
Website structure and data roadmap (Norwegian): `docs/portal-plan.md`.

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
- `entsoe-py` for ENTSO-E; plain `httpx` for NVE.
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
docs/              plans and design notes
agents/            phase 4
tests/
.github/workflows/
```

### Data rules

- All times **UTC** internally; display in Europe/Oslo on the site.
- Raw data stored unchanged with fetch time. All cleaning happens in `processed/`.
- Each source has a test checking schema, no missing hours, and plausible values.
  ENTSO-E day-ahead has been 15-min resolution since Oct 2025: handle both 60 and 15 min.
- API keys live in GitHub Secrets and a local `.env` that is **never** committed.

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

## Commands

```bash
uv sync                      # install dependencies
uv run pytest                # tests
uv run ruff check .          # lint
uv run ruff format .         # format
uv run pre-commit install    # enable git hooks (once)
quarto preview site          # local preview of the website
```
