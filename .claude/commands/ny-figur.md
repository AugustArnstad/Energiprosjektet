---
description: Bygg en figurprototype fra et godkjent designvedtak. Figurbyggeren lager den på en utkastside, designsjefen vurderer den, og August ser resultatet før noe byttes på nettsiden.
argument-hint: "<id fra design/backlog.md>  eller  \"<fri beskrivelse av en idé>\""
---

Figur: $ARGUMENTS

## 0. Brief
- Er argumentet en id med `design/figurer/<id>/brief.md`: bruk den.
- Er det en fri beskrivelse: lag en kort id, og skriv `design/figurer/<id>/brief.md` med leserspørsmål, figurtype, valg over figuren, data og «ferdig når». Vis briefen til August og **vent på ja** før du går videre.
- Lag en egen arbeidsmappe fra siste `main`: `git fetch && git worktree add -b figur/<id> .claude/worktrees/figur-<id> origin/main`. Kopier `design/figurer/<id>/` dit hvis briefen ikke er på `main` ennå. Alt under skjer i den mappen, og subagentene må få den fulle stien. Hovedmappen blir stående på `main`.

## 1. Bygg
Start subagenten `figurbygger` med `design/figurer/<id>/`.

## 2. Skjermbilder
Bygg `site/utkast/<id>.qmd` og ta skjermbilder med Playwright MCP til `design/figurer/<id>/`: `desktop-lys.png`, `desktop-mork.png`, `mobil.png`, og de valgtilstandene figurbyggeren ba om i `notater.md`.

## 3. Vurdering (høyst to runder)
Start subagenten `designsjef` med *Oppgave 2* i `design/figurer/<id>/`.
- Dommen er «én runde til»: start `figurbygger` på nytt med `vurdering.md`, ta nye skjermbilder og kjør `designsjef` én gang til. Så går du videre uansett.
- Dommen er «forkast»: stopp og vis August hvorfor.

## 4. Vis August
Åpne en **utkast-PR (draft)** med tittelen «Figurutkast: <id>». Legg skjermbildene i beskrivelsen, med designsjefens siste vurdering og figurbyggerens notater. Skriv hvordan han ser figuren lokalt: `cd .claude/worktrees/figur-<id> && uv run --group site quarto preview site/utkast/<id>.qmd -M draft-mode:visible`. Uten `-M draft-mode:visible` blir siden tom, fordi den er merket som utkast.

Avslutt med spørsmålet: **«Skal denne inn på nettsiden, og hva skal den erstatte?»**

Ikke endre publiserte sider, menyen eller `site/index.qmd`. Når August sier ja, er det en egen PR som flytter figuren inn og fjerner det den erstatter. Den PR-en oppdaterer også *Status nå*, *Figurer* og *Logg* i `docs/sider/<side>.md`.
