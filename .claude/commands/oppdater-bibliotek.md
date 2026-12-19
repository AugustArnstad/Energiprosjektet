---
description: Finn nye rapporter med innsamler, og les de viktigste med kildeleser parallelt.
argument-hint: "[valgfritt: maks antall dokumenter å lese, standard 5]"
---

Oppdater biblioteket. Maks antall dokumenter å lese: $ARGUMENTS (standard 5 hvis tomt).

1. Kjør subagenten `innsamler`. Vis August køfilen den lager (tabellen «Les» og eventuelle problemer).
2. **Vent på svar fra August.** Han kan stryke, legge til eller endre rekkefølgen.
3. Kjør `kildeleser` **parallelt** på de godkjente dokumentene, ett dokument per subagent, opptil maks antall.
4. Når alle er ferdige: kontroller to tilfeldige tall og ett sitat fra hvert sammendrag mot originalen i `library/raw/`. Rapporter hva som stemte og hva som ikke stemte.
5. Oppsummer for August: nye sammendrag (tittel, utgiver, tre linjer om hvert), feil i kontrollen, og forslag fra innsamler til nye kilder.
6. Ikke commit før August har sagt ja. Lag da en branch `bibliotek/<dato>` og en PR.
