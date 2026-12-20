# Forskningsprinsipper

*Felles grunnlag for PI, forskerne og PyPSA-agentene. August eier dokumentet, og bare han endrer det.*

## Hva modellarbeidet er til for
Modellene skal gi nettsiden **faglig støtte**: tall med usikkerhet, og sammenhenger vi kan forklare. Målet er ikke å slå markedet eller spå prisen best mulig, men å beskrive hva som har skjedd, hvor sikkert det er, og hva som henger sammen med hva. Vi er åpne om confoundere, og vi skiller korrelasjon fra årsak.

## Fem regler
1. **Én modell, mange moduler.** Vi bygger én kombinert modell (se `modellarkitektur.md`). En ny idé er en ny modul eller en endring i en modul, ikke en ny modell ved siden av.
2. **Transparent.** Tilstandsrom, tidsserier, regresjon og regimer. Hver parameter skal kunne forklares på nettsiden i én setning. Ingen black box.
3. **August godkjenner spesifikasjonen.** Agentene kan foreslå, prototype og teste, men `models/` endres bare etter at August har godkjent et modellforslag.
4. **Kriteriet bestemmes før resultatet.** Hvert eksperiment har et suksesskriterium i `plan.md` før koden skrives. Rapporten måles mot det.
5. **Billig og reproduserbart.** CPU, faste seeds, `float64`, logget kjøretid. En vanlig tilpasning skal ta minutter, ikke timer, så den kan kjøre i GitHub Actions.

## Hvor agentene skriver
| Hvem | Skriver i | Rører aldri |
|---|---|---|
| PI | `forskning/` | `models/`, `data/`, `site/`, `docs/` |
| Forskere | `forskning/<dato>/`, `forskning/eksperimenter/<id>/` | `models/`, `ingest/`, `data/`, `site/`, `docs/` |
| PyPSA-agentene | `forskning/pypsa/`, `forskning/scenarioer/` | det samme, og `pyproject.toml` |

Kode i eksperimentmappene kan importere fra `models/`, men endrer den aldri. Når et modellforslag er godkjent, implementerer kodeagenten det i `models/` som en vanlig oppgave.

## Evalueringsprotokoll
En endring er en forbedring bare hvis den holder på disse punktene:
- **Syntetisk gjenfinning:** simuler med kjente parametre. 90 %-båndet skal dekke sannheten på minst 85 % av tidspunktene (dager i dagsmodellene, uker i ukemodellen).
- **Reduksjonstest:** modulen slått av gir samme log-likelihood som modellen den bygger på (toleranse 1e-6).
- **Ut-av-utvalget log score:** tilpass til og med 2023-12-31, og skår fra 2024-01-01 til siste tidspunkt. Rapporter totalt og per år, og for prisnivå alltid på prisen i €/MWh (med Jacobian), ikke på den transformerte skalaen.
  - *Dagsmodellene (v2, v3):* samme testdager som `models/price_regimes/evaluate.py`, mot v2 K = 3, v3 og random walk. En forskjell under ca. 30 totalt er ikke en klar forbedring.
  - *Ukemodellen (v4, `models/trends/`):* samme testuker som `models/trends/check.py` (ca. 156 uker), mot v4 og random walk. Med så få punkter er terskelen ca. 3 totalt, ikke 30.
  - I begge tilfeller: en forskjell som snur fra år til år er ikke en klar forbedring.
- **Kalibrering:** 50 %- og 90 %-dekning og PIT-histogram for ett-steg-prediksjonene.
- **Diagnostikk:** R-hat ≤ 1,01, ESS ≥ 400, 0 divergenser, og hvor mange kjeder som ble beholdt.
- **Tolkbarhet:** kan vi fortsatt forklare koeffisientene? Hva taper vi?

## Når et hendelsessteg kan publiseres
Et estimert steg ved en hendelse (nivå, β eller kobling) kan omtales på nettsiden bare hvis begge holder:
1. **Placebo:** med placebohendelser på tilfeldige datoer utelukker høyst ca. 10 % av intervallene null (`check.py`). Ellers er det ikke skilt fra tilfeldige brudd.
2. **Stabilitet:** steget står seg når relevante drivere legges til. Eksempel: de tyske stegene ved NSL og invasjonen forsvant da gassprisen kom inn, så de skal ikke publiseres som hendelseseffekter.
Selv da er formuleringen «samtidig med» eller «i modellen», aldri årsak (se styrkeskalaen).

## Lisens for forskningsresultater
Lisensen til inndataene gjelder også resultatene. Resultater, figurer og tall som bygger på data med uavklart eller lukket lisens (i dag f.eks. Pink Sheet-gass, Energy-Charts for NO1 og NO3–NO5, og Nord Pool) blir lokale: de committes ikke og brukes ikke på nettsiden. Rapporter kan beskrive dem i ord og si at tallene er lokale.

## Styrkeskala for formuleringer
| Styrke | Når | Eksempel |
|---|---|---|
| **Samtidighet** | to ting skjedde samtidig | «Koeffisienten steg i 2021, samme år som NSL åpnet.» |
| **Sammenheng i modellen** | modellen måler en robust sammenheng, med usikkerhet | «I modellen henger 10 prosentpoeng mindre vann sammen med 39–53 % høyere pris.» |
| **Sannsynlig mekanisme** | sammenhengen + en fysisk eller økonomisk mekanisme + en kilde | «Det passer med at mer kabelkapasitet gjør at prisene følger hverandre tettere (Statnett, 2022).» |
| **Årsak** | bare med et eget identifikasjonsargument (naturlig eksperiment, intervensjon) | Brukes nesten aldri. |

PyPSA-resultater er en egen kategori: **betinget beregning**. «I modellen, gitt disse forutsetningene, gir 20 % mindre tysk vind X.» Aldri en prognose.

## Forslagsformat (forskningsmøtet)
```markdown
### <nr>. <tittel>
- **Spørsmål i agendaen:** A<n>
- **Modul:** <kjerne | M1 … M6>
- **Hypotese:** <presis og falsifiserbar>
- **Hvorfor nå:** <hva i status.md som gjør dette viktig>
- **Eksperiment:** <modell, data, sammenligning>
- **Foreslått suksesskriterium:** <tall>
- **Omfang:** liten | middels | stor, og forventet kjøretid
- **Risiko:** <hva kan gjøre resultatet misvisende>
```

## Rapportmal (eksperiment)
```markdown
# Rapport <id>: <tittel>

## Konklusjon i tre setninger
## Suksesskriteriet
<kriteriet fra plan.md, og tallene: nådd / ikke nådd>
## Modellen
<likninger, priorer, og hva som er endret fra modellen den bygger på>
## Tester
<syntetisk gjenfinning, reduksjonstest>
## Resultater på ekte data
<log score totalt og per år, kalibrering, diagnostikk, kjøretid, figurer>
## Tolkning
<med styrkeskalaen>
## Avvik fra planen
## Hva dette ikke viser
## Neste steg
```
