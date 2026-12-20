---
description: Kjør et hva-hvis-scenario i PyPSA mot en basis, og få det reviewet. Krever at en godkjent PyPSA-modell finnes i repoet.
argument-hint: "<scenario, f.eks. 'tysk vind 20 % lavere i januar 2026' eller 'NSL på 1 100 MW hele vinteren'>"
---

Scenario: $ARGUMENTS

## 0. Sjekk
Finnes det ingen godkjent PyPSA-modell i repoet ennå (se siste `forskning/pypsa/*/beslutning.md` med `status: godkjent`), si det til August og foreslå `/pypsa-utredning` i stedet. Stopp.

## 1. Gjør scenarioet presist
Skriv ned hva som endres (størrelse og periode), hva basisen er, og hvilke prisområder vi ser på. Vis August dette i tre linjer, og gå videre hvis det er entydig. Er det tvetydig, spør først.

## 2. Kjør
Lag `forskning/scenarioer/DATO-<kort-navn>/` og start `pypsa-modellerer` (oppgave 2) med beskrivelsen. Den skriver `scenario.yaml`, `resultat.md` og figurer.

## 3. Review
Start `forsker-validering` (oppgave 3) med beskjed om å skrive `review.md` i samme mappe.

## 4. Rapporter til August
Vis endringen i pris og flyt mot basis, forutsetningene, og forbeholdene fra reviewen. Bruk formuleringen «i modellen, gitt disse forutsetningene». Ingenting publiseres på nettsiden før August har godkjent det.
