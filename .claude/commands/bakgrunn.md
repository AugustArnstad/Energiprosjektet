---
description: Be kobler gi bakgrunn med kildehenvisninger for en hendelse, en periode eller et spørsmål.
argument-hint: "<hendelse eller spørsmål, f.eks. 'NO1 var dyr i januar 2026'>"
---

Gi bakgrunn for: $ARGUMENTS

1. Gjør hendelsen presis: hvilke prisområder, hvilken periode, og hvor stor endringen er. Hent tallene fra `data/` eller `results/` og vis dem til August før du går videre, hvis du er usikker på avgrensningen.
2. Sjekk at biblioteket har sammendrag fra perioden (ca. 3 måneder før til 2 måneder etter). Er det færre enn tre relevante, si det og foreslå å kjøre `/oppdater-bibliotek` først.
3. Kjør subagenten `kobler` med den presise beskrivelsen.
4. Vis August utkastet: «Hva dataene viser», koblingene med styrke, «Hva vi ikke vet» og forslaget til tekst på siden.
5. Sjekk selv at hver kobling med styrke A eller B har sitat og sidetall, og at formuleringene følger styrkeskalaen i `docs/bibliotekprinsipper.md`. Si fra om avvik.
6. Ingenting publiseres før August har godkjent det.
