---
flaggskip: politikk
meny: Politikk og vedtak
sider: [politikk.qmd]
sist_oppdatert: 2026-12-22 (flyttet fra flaggskip-utkast.md, 21.12)
---
# Politikk og vedtak

## Hovedspørsmål
Hvilken retning har politikerne satt for kraftsystemet, og hva betyr den? Siden handler om
**retning**, ikke om pris før og etter (Augusts innspill 21.12). Type: retningskart og voteringer.

## Spørsmål leseren har
- Hvilken retning har politikerne satt, og hvor peker den?
- Hva betyr de store vedtakene for kraftbalansen, prisen og energimiksen fremover?
- Hvem har stemt for hva?

## Status nå
`politikk.qmd`: bare ingress og «Hva siden skal vise». Lenker til `hendelser.qmd`.

## Plan
**v0:** retningskartet med 15–20 håndplukkede vedtak og en partimatrise for 5–8 voteringer.
**v1:** retningsregnskapet, når Kraftbalansen har fremskrivingene. Innsamleren fyller på
vedtak, og et lite skript henter voteringer fra Stortinget-API-et.

1. **Retningskart (hovedgraf):** vedtak fra ca. 2015 på en tidslinje, én rad per retning:
   mer produksjon; mer forbruk og elektrifisering; tettere eller løsere kobling til Europa;
   skjerming av forbrukere; natur og arealbruk. Hver markør har status (forslag, høring,
   vedtatt, iverksatt, reversert).
2. **Et kort per vedtak** med «hva det betyr for» kraftbalansen, pris, energimiks og nett.
   Tallene fra kildene selv, med aktør og side. Ellers «ikke tallfestet». Lenker til de
   andre flaggskipene.
3. **Retningsregnskap (analyseelementet):** summen av tallfestede effekter per retning (f.eks.
   vedtatt ny produksjon mot vedtatt nytt forbruk innen 2030), mot gapet i Kraftbalansen. Med
   spenn, og skille mellom vedtatt og planlagt.
4. **Hvordan partiene har stemt:** matrise med 10–15 nøkkelvoteringer mot partiene (for,
   mot, delt), fra data.stortinget.no. Partiprogrammene som egen, tydelig merket kolonne.
5. **Følges med nå:** åpne høringer og saker til behandling.

## Ærlighet
- Effekttall er *kildens* anslag, og vi sier hvem som har regnet.
- Retningskategoriene er vårt valg. Et vedtak kan ligge i flere rader, og valget skal være
  synlig og begrunnet.
- Partimatrisen gjengir voteringer, uten karakterer.

## Figurer
Ingen i `design/backlog.md` ennå.

## Data og kilder
data.stortinget.no (saker, voteringer), regjeringen.no (proposisjoner, meldinger, NOU-er,
høringer), Lovdata, NVE og RME, Statnett (LMA, kapasitetsvedtak), EU og ESA (f.eks. klagen på
Norgespris), partiprogrammene 2025–2029. Felles grunnlag med `data/events.yaml`.

## Åpne spørsmål til August
- Ingen nå.

## Logg
- 2026-12-21: plan i flaggskip-utkast.md, revidert etter Augusts innspill.
