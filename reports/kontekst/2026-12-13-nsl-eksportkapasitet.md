---
hendelse: Statnett reduserte maksimal eksportkapasitet på NSL (Norge–Storbritannia) til 1 100 MW
prisområder: []
periode: 2026-12-11 til 2026-12-19
kilde_for_hendelse: forespørsel fra August
status: utkast
---

## Hva dataene viser
Prosjektets egne data viser ingenting om dette: det finnes ingen modellresultater i `results/` og ingen kapasitetsdata for NSL i `data/`. Påstanden «1 100 MW i desember 2026» kommer fra forespørselen og fra Statnetts melding (`library/summaries/statnett-2026-12-11-reduces-export-capacity-nsl.md`), ikke fra våre data.

## Kontroll av påstanden mot Statnetts melding
Påstanden stemmer i hovedsak. Presiseringer:
- **Tall:** 1 100 MW stemmer. Meldingen oppgir også teknisk kapasitet på 1 400 MW. Den oppgir ikke hva eksportkapasiteten var rett før reduksjonen.
- **Dato:** «i desember 2026» er riktig, men upresist. Meldingen ble publisert 11. desember 2026. Reduksjonen gjelder fra driftsdøgnet 13. desember. Størrelsen skal vurderes månedlig, så 1 100 MW er ikke angitt som permanent.
- **Ordlyd:** Meldingen sier «maximum export capacity» (maksimal eksportkapasitet), ikke eksportkapasitet generelt. Den omtaler «the interconnector between Norway and Great Britain». Meldingen nevner ingen prisområder.
- **Publiseringsdato:** Sidens synlige visning «12/11/2026» er amerikansk format. Sammendraget bygger på ISO-metadata (2026-12-11), som gir 11. desember.

## Hva kildene sier
### Statnetts vedtak og begrunnelse  (Styrke: A)
Statnett har besluttet å redusere maksimal eksportkapasitet og begrunner det med symmetri i kapasitetsfastsettelsen etter lisensvilkårene. «Statnett has decided to reduce the maximum export capacity on the interconnector between Norway and Great Britain in accordance with the licence conditions to ensure symmetry in capacity determination. Export capacity will now be limited to 1,100 MW of the technical capacity of 1,400 MW.» ([Statnett, Reduces export capacity on the interconnector to Great Britain, ingress, nettside uten sidetall](https://www.statnett.no/en/for-stakeholders-in-the-power-industry/news-for-the-power-industry/Reduces-export-capacity-on-the-interconnector-to-Great-Britain/), via `library/summaries/statnett-2026-12-11-reduces-export-capacity-nsl.md`)

### Britiske restriksjoner som bakgrunn  (Styrke: A)
Statnett forklarer asymmetrien med restriksjoner på britisk side. «Restrictions on the British side have throughout the autumn resulted in the determined capacity on NSL being greater from Norway to Great Britain than from Great Britain to Norway.» ([Statnett, samme melding, avsnitt 2](https://www.statnett.no/en/for-stakeholders-in-the-power-industry/news-for-the-power-industry/Reduces-export-capacity-on-the-interconnector-to-Great-Britain/), via `library/summaries/statnett-2026-12-11-reduces-export-capacity-nsl.md`)

### Energidepartementets tolkning i 2023  (Styrke: A)
Statnett viser til at departementet i en lignende situasjon avklarte lisenskravet. «In a similar situation in 2023, the Norwegian Ministry of Energy clarified that the licence for NSL should be understood to mean that capacity determination must ensure symmetry in the capacity made available for imports and exports.» ([Statnett, samme melding, avsnitt 2](https://www.statnett.no/en/for-stakeholders-in-the-power-industry/news-for-the-power-industry/Reduces-export-capacity-on-the-interconnector-to-Great-Britain/), via `library/summaries/statnett-2026-12-11-reduces-export-capacity-nsl.md`)

### Ikrafttredelse og vurdering  (Styrke: A)
Reduksjonen gjelder fra 13. desember og skal vurderes månedlig. «The reduced maximum export capacity will apply from the operating day of 13 December.» og «The size of the reduction will be reviewed monthly.» ([Statnett, samme melding, avsnitt 3](https://www.statnett.no/en/for-stakeholders-in-the-power-industry/news-for-the-power-industry/Reduces-export-capacity-on-the-interconnector-to-Great-Britain/), via `library/summaries/statnett-2026-12-11-reduces-export-capacity-nsl.md`)

### Statnetts syn på verdien av utveksling  (Styrke: A)
Statnetts driftsdirektør Peer Østli omtaler verdien av utvekslingskapasitet. «The ability to exchange electricity is necessary to safeguard security of supply in dry years and increases the value of our power resources.» ([Statnett, samme melding, avsnitt 4](https://www.statnett.no/en/for-stakeholders-in-the-power-industry/news-for-the-power-industry/Reduces-export-capacity-on-the-interconnector-to-Great-Britain/), via `library/summaries/statnett-2026-12-11-reduces-export-capacity-nsl.md`)

### Redusert handelskapasitet mot Storbritannia i Q3  (Styrke: C)
NVE skriver at vedlikehold ga redusert handelskapasitet mot blant annet Storbritannia i tredje kvartal. Dokumentet nevner ikke NSL ved navn, oppgir ingen MW og gjelder et annet tidsrom enn desember. «[...] perioder med vedlikehold ga redusert handelskapasitet på forbindelsene mot Danmark, Tyskland og Storbritannia.» ([NVE, Kraftsituasjonen 2026Q3, s. 3](https://www.nve.no/media/20495/kraftsituasjonen_2026q3.pdf), via `library/summaries/nve-2026-10-26-kraftsituasjonen-2026q3.md`)

### Prisforskjeller på kabelen til UK  (Styrke: C)
Statnetts langsiktige markedsanalyse omtaler prisforskjeller på forbindelsene, men ikke NSL og ikke kapasitetsreduksjoner. «På mellomlandsforbindelsene til UK, kontinentet og Danmark gir Medium-Basis vedvarende høye prisforskjeller time for time ut hele analyseperioden.» ([Statnett, Langsiktig markedsanalyse 2026–2060, s. 66](https://www.statnett.no/globalassets/for-aktorer-i-kraftsystemet/planer-og-analyser/lma/langsiktig-markedsanalyse_2026-2060.pdf), via `library/summaries/statnett-2026-10-19-langsiktig-markedsanalyse-2026-2060.md`)

## Hva vi ikke vet
- `data/events.yaml` finnes ikke ennå, så vi kan ikke sjekke andre vedtak eller hendelser i samme tidsrom.
- Ingen data eller modellresultater i prosjektet dekker NSL-kapasitet eller flyt. Vi vet ikke om reduksjonen har påvirket priser eller flyt, og ikke hvilket prisområde meldingen gjelder (den nevner ingen).
- Meldingen oppgir ikke hvordan 1 100 MW er beregnet, hvordan symmetri måles, hvor lenge reduksjonen varer utover månedlig vurdering, eller utfallet av dialogen med NESO.
- Vi har ingen kilder om hva de britiske restriksjonene besto av, eller om andre aktører forklarer saken annerledes.
- Samtidighet med eventuelle prisendringer er ikke undersøkt og må ikke tolkes som årsak.
- Innsamler bør se etter: NESOs og Ofgems omtale av restriksjonene høsten 2026, departementets avklaring fra 2023, NVE-omtale av vedtaket, og Statnetts månedlige vurdering i januar 2027. Hent også NSL-kapasitet og flyt til `data/`.

## Forslag til tekst på nettsiden
Statnett meldte 11. desember 2026 at maksimal eksportkapasitet på kabelen til Storbritannia (North Sea Link) begrenses til 1 100 MW av en teknisk kapasitet på 1 400 MW, fra driftsdøgnet 13. desember. Statnett begrunner det med at lisensvilkårene krever symmetri mellom import- og eksportkapasitet, og peker på britiske restriksjoner gjennom høsten. Statnett sier at reduksjonen skal vurderes månedlig. Vi har ikke data eller modellresultater som viser hva dette betyr for prisene.
