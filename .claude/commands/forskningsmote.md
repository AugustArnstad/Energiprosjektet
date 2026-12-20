---
description: Kjør et forskningsmøte. Lager et statusbilde av modellene, lar tre forskere foreslå eksperimenter parallelt, og lar PI bestemme hva som skal undersøkes.
argument-hint: "[valgfritt: fokus, f.eks. 'fyllingsgraden', 'ENTSO-E-data er inne' eller 'kombinere v2 og v3']"
---

Du leder et forskningsmøte for Energiprosjektet. Fokus fra August (kan være tomt): $ARGUMENTS

Følg stegene i rekkefølge. Ikke endre `models/`, `data/`, `site/` eller `docs/` i dette møtet.

## 1. Forbered
- Sett `DATO` til dagens dato (ÅÅÅÅ-MM-DD) og lag `forskning/DATO/`.
- Skriv `forskning/DATO/status.md` med:
  - Modellene som finnes: v0–v3 på døgn (`models/price_regimes/README.md`) og v4 på uke, hovedsporet (`models/trends/README.md`). Spesifikasjon i én linje, siste log score og viktigste funn.
  - Siste resultater i `results/price_regimes/` og `results/trends/` (dato og diagnostikk fra `meta.json`, og `results/trends/checks_*.json`).
  - Åpne beslutninger og spørsmål for August fra README, ordrett.
  - Hvilke data som finnes i `data/processed/` og `results/` (analysene), med periode, hvilke som bare finnes lokalt på grunn av lisens (gass, `data/raw/worldbank/`), og hvilke som mangler (f.eks. ENTSO-E, CO2).
  - Status for eksperimentene i `forskning/eksperimenter/` (plan, rapport, review, vurdering).
  - Siste `forskning/*/beslutning.md` og om den ble godkjent.
- Skriv `oppdrag.md` med fokuset over.

## 2. Forskerne (parallelt)
Start disse tre subagentene **samtidig**, hver med beskjed om å jobbe i `forskning/DATO/`:
`forsker-dynamikk`, `forsker-drivere`, `forsker-validering`.
Vent til alle tre har skrevet forslagsfila si. Feiler én, kjør den på nytt én gang, og gå videre uten den hvis den feiler igjen. Skriv det i `oppdrag.md`.

## 3. PI
Start subagenten `pi` med beskjed om å kjøre oppgave A i `forskning/DATO/`. Den skriver `beslutning.md`.

## 4. Rapporter til August
Vis August:
- «Hvor står vi» fra PI
- de vedtatte eksperimentene: id, tittel, hypotese, suksesskriterium, ansvarlig og omfang
- forslag til endringer i agenda eller arkitektur
- spørsmålene til August

Spør om han vil godkjenne, endre eller avvise. **Ikke start noen eksperimenter før August har sagt ja.** Når han godkjenner, sett `status: godkjent` øverst i `beslutning.md`, og lag `forskning/eksperimenter/<id>/plan.md` for hvert godkjent eksperiment (kopier blokken fra beslutningen, med Augusts eventuelle endringer). Si deretter at han kan kjøre `/eksperiment <id>`.
