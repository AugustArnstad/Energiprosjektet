---
flaggskip: kjernekraft-havvind
meny: Kjernekraft eller havvind
sider: [kjernekraft-havvind.qmd]
sist_oppdatert: 2026-12-22 (flyttet fra flaggskip-utkast.md, 21.12)
---
# Kjernekraft eller havvind

## Hovedspørsmål
Hva koster det egentlig, og hvorfor er ekspertene uenige? Type: kalkulator og debatt.

## Spørsmål leseren har
- Hva koster en kWh fra kjernekraft og havvind i Norge, og hvorfor spriker tallene?
- Hvilke antakelser avgjør svaret?
- Hva skjer med havvindsatsingen nå, og når kunne kjernekraft tidligst komme?

## Debatten i kortform
*Sjekket på nettet 21.12.2026. Tall og status må verifiseres av kildeleseren før de står på siden.*
- **Kjernekraftutvalget (NOU 2026: 4 «Kjernekraft i Norge»)**, levert april 2026, sendt på
  høring. Slik det er omtalt: lite lønnsomt med dagens forutsetninger, men utvalget beskriver
  handlingsrom og timing. Hvordan rapporten skal leses er selv omstridt (TU-debatten).
- **Jonas Kristiansen Nøland (NTNU)**: kjernekraft blir billigere når systemkostnader (profil,
  balansering, nett, backup) regnes med, ikke bare LCOE.
- **Fornybar Norge, DNV, NVE**: LCOE-baserte analyser og egne fremskrivinger.
- **Havvind**: Utsira Nord har fått reviderte støttevilkår (okt. 2026). Sørlige Nordsjø II har
  utsatt konsesjonsfrist og er omtalt som trolig skrinlagt. Må verifiseres.

## Status nå
`kjernekraft-havvind.qmd`: bare ingress og «Hva siden skal vise». Ingen data.

## Plan
**v0:** «Hva sier partene»-tabellen med partenes tall, og en statisk hovedgraf.
**v1:** kalkulatoren med 6–8 parametere.

1. **Hovedgraf:** kostnadsanslagene over tid. Hver prikk er et publisert anslag (aktør, år,
   LCOE eller systemkostnad), med spenn. Viser at anslagene har flyttet seg og hvem som sier hva.
2. **«Hva sier partene»:** forutsetningene side om side: rente (WACC), byggetid, levetid,
   brukstid, investeringskostnad, nettkostnad, backup.
3. **Kalkulator (analyseelementet):** velg «Utvalgets», «Nølands», «Fornybar Norges»
   forutsetninger eller juster selv. Hver forutsetning er en fordeling, Monte Carlo gir en
   fordeling for kostnaden, og en Sobol-analyse viser hvilke forutsetninger som betyr mest
   for spriket. PyPSA kan kobles på senere for systemkostnad.
4. **Tidslinje:** havvindutlysninger, NOU, høring, stortingsbehandling, kommuner som utreder
   kjernekraft.

## Figurer
Ingen i `design/backlog.md` ennå.

## Data og kilder
NOU 2026: 4 med vedlegg, høringssvarene (særlig NVE og Norske kjernekraftkommuner), Nølands
publikasjoner og NTNU-rapporten, Fornybar Norge, DNV Energy Transition Outlook, NVEs
kostnadsrapporter, TU-debatten 2026, regjeringens havvindsider, Statnett om nett til havs,
IEA/NEA «Projected Costs of Generating Electricity», Lazard LCOE. Tallene inn i
`library/tall/` med størrelsene `kostnad per kWh`, `investeringskostnad`, `byggetid`,
`levetid`, `brukstid`. `kobler` lager `reports/kontekst/uenighet-kjernekraft-havvind.md`.

## Åpne spørsmål til August
- Skal vindkraft på land være med, eller holder vi oss til havvind mot kjernekraft?

## Logg
- 2026-12-21: plan i flaggskip-utkast.md.
