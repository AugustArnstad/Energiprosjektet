# Plan: nye figurer for «Hva har endret seg?» (Strømprisen)

Status: **utkast, godkjent som retning av August 2026-12-21.** Legg filen i repoet som
`docs/figurplan-strompris.md`. Den bygger videre på `docs/forside-plan.md` og erstatter
figurdelen der.

> ## ⚠️ Viktigste regel
> **Vis August figurene før noe byttes ut på nettsiden.** Bygg alt på en egen gren og i en
> **utkast-PR (draft)**. Ikke endre `site/index.qmd`, `site/_quarto.yml` eller menyen, og ikke
> slett sider eller figurer, før August har sett figurene og sagt ja. Legg ved skjermbilder i
> PR-en og si hvordan han ser dem lokalt (`quarto preview site/utkast/<id>.qmd`).
> Byttet på forsiden er en egen PR etter godkjenning.

## Hvorfor

Augusts kritikk av dagens side:

- Figurene står stille. Leseren må finne historien selv.
- Det er for lite informasjon i hver figur, og nesten alt sammenlignes med Tyskland. Det er for snevert.
- Strømpris-delen har for mange sider med figurer som ikke gir noe.

Målet er **få figurer nedover, og mange valg inne i hver figur** der det gir mening. Hver
figur viser hele systemet (alle naboene, vann, flyt, vær), ikke NO2 mot Tyskland punkt for punkt.

## Prinsipper

- Fire figurer på siden, ikke flere. Hver figur svarer på ett leserspørsmål.
- Valg (meny, avkrysning, slider, ▶) ligger i **én rad over figuren**.
- Hendelser fra `data/events.yaml` (med `vis: true`) vises i alle figurer med tidsakse.
- Data først. Alt fra modellen merkes **Modell**.
- Ingen påstander om årsak i figurtekstene. Figurene viser *når* og *hvor mye*.
- Les `dataviz`-skillen før du skriver figurkode. Bruk fargene i `site/_charts.py` og
  `_prices.ZONES` (fargen følger området, aldri rangeringen). Sjekk lys og mørk modus.
- PC først, men figuren skal ikke knekke på mobil.

## Lisens: hva vi får vise (må følges)

| Data | Kilde | Kan publiseres? |
|---|---|---|
| Priser NO2, DE, NL, DK1, SE4 | Energy-Charts (CC BY 4.0) | Ja |
| Priser NO1, NO3, NO4, NO5, SE1–3, FI, GB | Energy-Charts privat / ENTSO-E | **Nei**, ikke vis dem |
| Fysisk flyt alle grenser (`data/processed/flows/`) | ENTSO-E 12.1.G | Ja |
| Last og produksjon fra ENTSO-E | ENTSO-E 6.1.A / 16.1 | **Nei** |
| Fyllingsgrad | NVE | Ja |
| Temperatur NO1–NO5, vind Nord-Tyskland | Open-Meteo | Ja |
| Årlig kraftbalanse og forbruk | SSB | Ja |

Grenser i flytdataene: NO1-NO2, NO1-NO3, NO1-NO5, NO1-SE3, NO2-DE, NO2-DK1, NO2-GB, NO2-NL,
NO2-NO5, NO3-NO4, NO3-NO5, NO3-SE2, NO4-FI, NO4-SE1, NO4-SE2. Positiv MW betyr flyt fra
første til andre område.

## Siden, ovenfra og ned

0. **Tittel, ingress og innsiktskortene** (beholdes som i dag, 3–4 kort med Data/Modell-merke).
1. **Figur 1: Prisfingeravtrykket**
2. **Figur 2: Kraftflyt-kartet**
3. **Figur 3: Hvem henger Norge sammen med?**
4. **Figur 4: Bygg din egen tidslinje**
5. **«Hva dataene ikke kan si»** (beholdes)
6. **Utforsk dataene** (lenker)

---

### Figur 1: Prisfingeravtrykket

**Spørsmålet:** Hvordan har strømprisen endret seg, time for time, i tolv år?

Varmekart der hver piksel er én time: **x = dato** (2015 → i dag), **y = time på døgnet**
(0–23, norsk tid), farge = verdien. Rundt 100 000 celler. Krisen, døgnmønsteret, årstidene
og negative priser skal synes i ett bilde.

**Valg over figuren:**

| Valg | Alternativer |
|---|---|
| Vis | Pris (EUR/MWh) · Pris i % av dagssnittet (døgnmønster) · Nettoeksport fra NO2 (MW) · Prisforskjell NO2 minus valgt nabo |
| Område | NO2 (standard) · Tyskland · Nederland · Danmark (DK1) · Sverige (SE4). Brukes for «Pris» og «% av dagssnitt» |
| Nabo | DE · NL · DK1 · SE4. Brukes for «Prisforskjell» |
| Periode | Alle år · Siste 5 år · Siste 12 måneder (zoom på x-aksen) |

**Detaljer:**
- Sekvensiell fargeskala (én farge, lys til mørk) for pris og eksport. Divergerende skala
  (to farger, grå midt på null) for prisforskjell og for nettoeksport (eksport/import).
- Klipp fargeskalaen på persentiler (for eksempel 1–99 %), ellers dominerer krisen.
  Skriv i teksten at den er klippet.
- Hover: dato, time, verdi, og verdien for samme time i fjor.
- Hendelser som små merker over x-aksen, med hover-tekst.
- Fra oktober 2025 er prisene per kvarter. Slå dem sammen til timer, som i dag.
- Hold filstørrelsen nede: bruk `go.Heatmap` med `z` som matrise (dager × 24), ikke 100 000
  punkter.

**Erstatter:** pris-panelet i dagens hovedfigur og døgnprofilfiguren (`_daily.chart`).

### Figur 2: Kraftflyt-kartet

**Spørsmålet:** Hvor går strømmen, og har det endret seg?

Et skjematisk kart (ikke kartfliser) med prisområdene som noder på faste koordinater:
NO1–NO5, SE1–SE4, FI, DK1, DE, NL, GB. Hver grense er en pil. **Tykkelsen** er hvor mye som
flyter (MW), og **retningen** er hvilken vei. Pilene animeres med ▶ og en slider.

**Valg over figuren:**

| Valg | Alternativer |
|---|---|
| Tidsrom | Typisk døgn, time for time (snitt per time på døgnet i valgt periode) · Ett år, uke for uke |
| Periode | Før kablene (2015–2019) · Krisen (2022) · Siste 12 måneder · Velg år |
| Farge på noder | Nettoposisjon (eksporterer/importerer, divergerende) · Pris (**bare** NO2, DE, NL, DK1, SE4. Andre noder er grå med teksten «ingen åpen pris») · Fyllingsgrad mot normalen (bare de norske) |

**Detaljer:**
- Ved siden av figuren: ett stort tall for Norges nettoeksport i valgt periode og tidsrom.
- Hover på en pil: grense, snitt-MW, andel timer i hver retning.
- Sammenlign to perioder ved å vise to kart side om side hvis det blir tydeligere. Lag begge
  variantene, så velger August.
- Teknisk: Plotly `go.Scatter` med linjer og annotations-piler går fint. Animasjon med `frames`.
  Hvis det blir tregt eller klønete, bruk Observable JS (se under).

**Ny figur.** Bruker `data/processed/flows/` (ENTSO-E) og `analysis/flows.py` om den passer.

### Figur 3: Hvem henger Norge sammen med?

**Spørsmålet:** Er NO2 en del av Europa, og av hvilken del?

Stablet arealgraf (strømgraf) over tid: andelen timer der NO2 har **samme pris** som hver
nabo, og andelen der NO2 er **alene** (ulik alle). En time kan ha lik pris med flere naboer.
Da må det velges en regel. Forslag: vis kategorier som «lik med DK1 og DE», «bare DK1» osv.
hvis det er lesbart, ellers én linje per nabo (ikke stablet). Lag begge, så velger August.

**Valg over figuren:**

| Valg | Alternativer |
|---|---|
| Hva er «lik pris» | Under 0,1 · 0,5 · 1 EUR/MWh (finnes allerede som `same_*_0_1` osv. i `results/coupling`) |
| Oppløsning | Uke · Måned · År |
| Vis | Andel timer lik pris · Snitt prisforskjell (EUR/MWh) mot hver nabo |

**Detaljer:**
- GB mangler åpen pris. Skriv det rett under figuren.
- Hendelser som stiplede linjer.

**Erstatter:** panelet «NO2 i prosent av tysk pris» og vann-scatteret sin rolle som
Tyskland-sammenligning.

### Figur 4: Bygg din egen tidslinje

**Spørsmålet:** Hva skjedde samtidig?

Stablede paneler på **felles tidsakse** (uke). Leseren krysser av hvilke paneler som vises
(standard: de tre første). Felles hover og hendelseslinjer går gjennom alle panelene.

**Panelene som kan velges:**

| Panel | Data |
|---|---|
| Pris (NO2 + valgfrie naboer, med log-akse som valg) | Energy-Charts |
| Fyllingsgrad NO2 mot glidende normal | NVE, `results/filling_normal` |
| Nettoeksport fra Norge og per kabel | ENTSO-E flyt |
| Andel timer lik pris med naboene | `results/coupling` |
| Temperatur i NO1–NO5 (avvik fra normal) | Open-Meteo |
| Vind i Nord-Tyskland | Open-Meteo |
| Regimer (merket **Modell**) | `results/price_regimes` |
| *Senere:* gasspris og CO2-pris | Når vi har en åpen kilde |

**Detaljer:**
- Vann-spørsmålet («Betyr vannet mindre enn før?») besvares her ved å se pris og fyllingsgrad
  rett over hverandre. Den tilhørende teksten fra `_water.summary` kan stå under figuren.
- Periode-knapper: Alle år · Siste 5 år · Siste 2 år.
- Teknisk: Plotly-menyer klarer ikke godt å slå av og på paneler og samtidig flytte aksene.
  Bruk **Observable JS** (innebygd i Quarto, `{ojs}`-blokker, gratis, ingen server). Python
  skriver én JSON per figur til `results/site/`, og OJS tegner med Plotly.js som allerede
  lastes via `site/_plotly.html`. Forklar August kort hva OJS er og hvorfor før du tar det i bruk.

**Erstatter:** dagens hovedfigur (`_overview.main_chart`) og vann-scatteret (`_water.chart`).

---

## Strømpris-menyen etterpå (forslag, avgjøres av August)

Dagens meny: Hva har endret seg? · Strømprisen der du bor · Pris og regimer · Fyllingsgrad ·
Kontinentet · Hendelser.

Forslag: **Hva har endret seg?** · **Strømprisen der du bor** · **Fyllingsgrad** ·
**Modellen** (regimemodellen, erstatter «Pris og regimer») · **Hendelser**.
«Kontinentet» og det meste av «Pris og regimer» dekkes av figur 1 og 4.
**Ikke slett noe før August har bestemt det.**

## Rekkefølge og leveranser

Én figur per PR, alle som utkast:

1. Figur 1 (fingeravtrykket). Enklest, mest synlig.
2. Figur 3 (sammenkobling). Data finnes allerede.
3. Figur 2 (flytkartet).
4. Figur 4 (egen tidslinje, med OJS).
5. **Etter Augusts godkjenning:** ny `index.qmd` med figurene, ny meny, og fjerning av gamle
   figurer og sider. Egen PR.

Hver figur-PR skal ha:
- En utkastside `site/utkast/<id>.qmd` med figuren. Den er **ikke** lenket fra menyen.
  Sett `draft: true` i front matter så den ikke publiseres.
- Figurkode i en egen modul (for eksempel `site/_fingerprint.py`) og eventuell databehandling i
  `analysis/`.
- Skjermbilder (lys og mørk modus) i PR-beskrivelsen.
- En test for databehandlingen (form, ingen hull, plausible verdier).
- Et spørsmål til August: «Skal denne inn på forsiden?»
