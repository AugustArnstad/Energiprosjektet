---
description: Utred hvordan PyPSA kan brukes og kobles til den raske bayesianske modellen. PyPSA-modellerer og koblingsarkitekt jobber parallelt, og PI anbefaler en første minimale versjon.
argument-hint: "[valgfritt: spørsmål eller fokus, f.eks. 'hvordan modellere magasinene' eller 'glidebryter for NSL-kapasitet']"
---

Du leder en utredning om PyPSA for Energiprosjektet. Fokus fra August (kan være tomt): $ARGUMENTS

Ikke endre `models/`, `site/`, `ingest/`, `data/`, `docs/` eller `pyproject.toml`.

## 1. Forbered
- Sett `DATO` og lag `forskning/pypsa/DATO/`.
- Skriv `oppdrag.md` med fokuset over, og en kort oppsummering av forrige utredning i `forskning/pypsa/*/beslutning.md` hvis den finnes.

## 2. Utredningen (parallelt)
Start disse to subagentene **samtidig**, med beskjed om å jobbe i `forskning/pypsa/DATO/`:
- `pypsa-modellerer` (oppgave 1, skriver `systemmodell.md` og eventuelt `prototype/`)
- `koblingsarkitekt` (skriver `kobling.md` og eventuelt `prototype-kobling/`)

De kan ikke snakke sammen. Når begge er ferdige, sjekk om de har antatt noe ulikt (f.eks. tidsoppløsning eller hvilke noder som er med). Er det store avvik, kjør `koblingsarkitekt` én gang til med `systemmodell.md` som input.

## 3. Kritisk blikk
Start `forsker-validering` med beskjed om å lese begge filene og skrive `review.md` i samme mappe: er tilbakeberegningen god nok, er anslagene for kjøretid troverdige, og blandes hva-hvis-resultater med beskrivelser av det som har skjedd?

## 4. PI
Start `pi` med beskjed om å kjøre oppgave C i `forskning/pypsa/DATO/`. Den skriver `beslutning.md`.

## 5. Rapporter til August
Vis August:
- anbefalt koblingsvariant og første minimale versjon
- hva leseren av nettsiden får se
- kjøretid og kostnad
- de alvorlige funnene fra reviewen
- spørsmålene til August

Ingen ny avhengighet eller kode utenfor `forskning/` før August har sagt ja.
