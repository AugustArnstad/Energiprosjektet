---
description: Gjennomfør et godkjent eksperiment. Ansvarlig forsker koder og kjører i forskning/eksperimenter/, forsker-validering reviewer, og PI konkluderer (foreslå for August, iterer eller forkast).
argument-hint: "<eksperiment-id, f.eks. E2026-12-21-1>"
---

Gjennomfør eksperimentet: $ARGUMENTS

## 0. Sjekk
- Les `forskning/eksperimenter/$ARGUMENTS/plan.md`. Finnes den ikke, eller står ikke eksperimentet i en `beslutning.md` med `status: godkjent`, stopp og si fra til August.
- Vis August hypotesen, suksesskriteriet og hvem som er ansvarlig, i tre linjer, og gå videre.

## 1. Forskeren
Start subagenten som står som ansvarlig i planen (`forsker-dynamikk`, `forsker-drivere` eller `forsker-validering`) med beskjed om å kjøre oppgave 2 for `$ARGUMENTS`. Den skriver kode, figurer og `rapport.md` i eksperimentmappen.
Hvis den stopper fordi en kjøring blir for lang, vis August hva den foreslår, og vent på svar.

## 2. Review
Start `forsker-validering` med beskjed om å reviewe `$ARGUMENTS` (oppgave 2). Den skriver `review.md`.
Var `forsker-validering` selv ansvarlig for eksperimentet, la `forsker-dynamikk` gjøre reviewen i stedet, med samme mal.

## 3. PI
Start `pi` med beskjed om å kjøre oppgave B for `forskning/eksperimenter/$ARGUMENTS/`. Den skriver `vurdering.md`, og `modellforslag.md` hvis konklusjonen er «Foreslå for August».

## 4. Rapporter til August
Vis August:
- konklusjonen fra PI og om suksesskriteriet ble nådd (med tallene)
- konklusjonen og de alvorlige funnene fra reviewen
- en eller to av figurene
- ved «Foreslå for August»: hovedpunktene i `modellforslag.md`

**Ikke endre `models/` før August har godkjent modellforslaget.** Når han godkjenner, kopier `modellforslag.md` til `docs/modell-<navn>.md`, og implementer det som en vanlig oppgave på en egen branch, i samme stil som v3 (tester først, avvik under «Open questions» i README).
