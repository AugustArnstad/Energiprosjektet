---
status: forslag   # August endrer til godkjent
---
# Designmøte 2026-12-21: Strømprisen

*Grunnlag: publisert versjon (`origin/main`, 60e0794), alle 19 figurene i lys og mørk modus, og alle seks sidene på mobil. Bare standardvalget i hver figur er fotografert. Andre menyvalg er vurdert ut fra koden.*

## Hovedinntrykk
Strømpris-delen har gode enkeltfigurer, men for mange av dem viser det samme. NO2 mot Tyskland er hovedsaken i sju av 19 figurer. `pris.qmd` har sju figurer, og fire av dem gjentar noe som står på forsiden eller viser bare de siste 30 dagene. Samtidig ligger det mest interessante ubrukt: andelen av tiden NO2 har samme pris som hver nabo er ferdig beregnet, men vises ingen steder. Vedtakene tar delen fra 19 til 15 figurer og `pris.qmd` fra sju til to, og de to nye figurene viser alle naboene med åpen pris.

## Figur for figur
| Side | Figur | Dom | Kort begrunnelse |
|---|---|---|---|
| Hva har endret seg? | index-1 Tolv år i kraftmarkedet | forbedre | Felles tidsakse og hendelser med etiketter fungerer godt. Panelet «NO2 i prosent av tysk pris» viser bare ett land og går ut når vedtak 3 er godkjent. Knekker på mobil. |
| Hva har endret seg? | index-2 Når på døgnet er strømmen dyr? | slå sammen med pris-3 i vedtak 2 | Klar på fem sekunder, men viser bare NO2 og fire perioder. Leseren ser ikke *når* døgnet endret seg. Blir stående til prototypen er minst like tydelig. |
| Hva har endret seg? | index-3 Betyr vannet mindre enn før? | behold | Svarer på et prioritert leserspørsmål, med sesong, periode og siste 8 uker. Aksetitlene overlapper på mobil. |
| Strømprisen der du bor | fylker-1 Landet delte seg i 2021 | forbedre | Sidens beste figur: 18 år, og svaret står i tittelen. Fargene bryter regelen: Rogaland (NO2) har Tysklands oransje, og Oslo (NO1) har NO2-blått. Hendelser mangler. |
| Strømprisen der du bor | fylker-2 Hva regningen består av | slå sammen med fylker-1 | Søyler for ett år. Dataene går tilbake til 2008. Se `fylkesregning` under Parkert. |
| Strømprisen der du bor | fylker-3 Hvem betaler mer enn før? | slå sammen med fylker-1 | Godt spørsmål og lett å lese, men bare ett sluttår. Kan bli et valg i samme figur. Tall over fylkesnavn på mobil. |
| Prisen i fem områder | pris-1 Fem prisområder | behold | Den eneste figuren med alle fem prisområdene, og bruddet mellom nord og sør er tydelig. **Lisensen er uavklart** (spørsmål 1). Hendelser mangler, og NO1 og NO5 er vanskelige å skille. |
| Prisen i fem områder | pris-2 Siste 30 dager | fjern | Øyeblikksbilde (prinsipp 2). Tabellen på siden har siste 30 dager for de norske områdene, og index-1 har «Siste 2 år». |
| Prisen i fem områder | pris-3 Gjennom døgnet | slå sammen med index-2 i vedtak 2 | 30 dagers snitt uten sammenligning med før. Samme spørsmål som index-2. |
| Prisen i fem områder | pris-4 I år mot tidligere år | forbedre | Viser godt hvor uvanlig 2026 er. Menyen har bare NO2 og Tyskland, og båndet domineres av 2022. |
| Prisen i fem områder | pris-5 Siden 2015 | fjern | Samme fem serier, periode og standardvalg som øverste panel i index-1, bare per måned. |
| Prisen i fem områder | pris-6 Prisforskjellen NO2 og Tyskland | slå sammen med index-1 (panel 2) i vedtak 3 | Nyttig fortegn, men bare én nabo. Fortegnet blir med videre i vedtak 3. |
| Prisen i fem områder | pris-7 Pris og fyllingsgrad | fjern | Eldre og svakere versjon av index-3. Forklaringen sier fortsatt «Før kablene / Etter kablene», som du godkjente å fjerne 2026-12-20 (vedtak 3, punkt 1). |
| Fyllingsgrad | fyllingsgrad-1 Vannet og snøen | behold | To paneler på felles akse gir ny innsikt. **Snøpanelet bygger på `nve_hydrology`, lisens uklar** (spørsmål 2). Menyen bør starte på NO2, som er under laveste på 20 år. |
| Fyllingsgrad | fyllingsgrad-2 Avvik siden 1995 | forbedre | God lang serie. Bruker NVEs 20-årsnormal, mens forsiden bruker glidende normal. Leseren får to avvik for NO2 samme uke: 22 og 29,8 prosentpoeng. |
| Kontinentet | kontinentet-1 Vind i Nord-Tyskland | slå sammen med kontinentet-2 | Mye støy og lite mønster. Alene svarer den ikke på noe spørsmål om strømprisen. |
| Kontinentet | kontinentet-2 Temperatur i Norge | slå sammen med kontinentet-1 | Norsk temperatur på en side om kontinentet, uten kobling til pris. Kan bli én værfigur med meny nå, og paneler i `egen-tidslinje` senere. |
| Kontinentet | kontinentet-3 Vind og tysk strømpris | forbedre | Den eneste på siden som kobler to temaer, men bare siste år og bare Tyskland. Dataene går tilbake til 2015. |
| Hendelser | hendelser-1 Tidslinje | forbedre | Prikker uten navn sier ingenting før leseren holder musen over. Bruk de korte etikettene fra `_overview.SHORT_EVENT_LABELS`. |

## Vedtatt (prioritert, høyst 3)

### 1. Prissiden: fra sju til fire figurer
- **Id:** prissiden
- **Side:** Prisen i fem områder (`pris.qmd`)
- **Leserspørsmål:** «Er strømmen uvanlig dyr nå, og hvor?»
- **Figur:** Ingen ny figurtype. pris-2, pris-5 og pris-7 går ut. Igjen står pris-1, pris-3, pris-4 og pris-6. pris-3 går ut med vedtak 2 og pris-6 med vedtak 3, så siden ender med to: «Fem prisområder» og «I år mot tidligere år». pris-4 flyttes opp rett etter områdefiguren.

  | Valg i pris-4 | Alternativer |
  |---|---|
  | Område (meny) | NO2 (standard) · Tyskland · Nederland · Danmark (DK1) · Sverige (SE4) |

- **Data:** `data/processed/prices/daily/` (Energy-Charts, CC BY 4.0). Lisens OK. **pris-1 bruker priser for NO1, NO3, NO4 og NO5, som lisenstabellen sier nei til.** Vedtaket endrer ikke pris-1 og kan gjennomføres uansett hva du svarer. Blir svaret nei, må pris-1, tabellen og «Kort fortalt» ut i en egen PR, og siden må få nytt navn.
- **Erstatter:** pris-2 (av tabellen og index-1), pris-5 (av index-1) og pris-7 (av index-3).
- **Ferdig når:**
  - [ ] `site/utkast/prissiden.qmd` har nøyaktig fire figurer, og `site/pris.qmd` er urørt.
  - [ ] pris-4 har alle fem områdene i menyen, og hvert valg viser riktig bånd, median, 2025 og 2026.
  - [ ] Ordene «Før kablene» og «Etter kablene» finnes ikke på siden.
  - [ ] Teksten lenker til index-1 for prisen siden 2015 og til index-3 for pris og vann.
  - [ ] Ubrukte funksjoner i `_prices.py` slettes først i PR-en som bytter siden.
  - [ ] Menyen dekker ikke forklaringen ved 390 px bredde.
  - [ ] August har sett utkastet og sagt ja til at de tre figurene fjernes. Ingenting byttes på nettsiden før det.
- **Omfang:** liten

### 2. Prisfingeravtrykket: når på døgnet er strømmen dyr, og når endret det seg?
- **Id:** prisfingeravtrykk
- **Side:** Hva har endret seg?
- **Leserspørsmål:** «Har døgnet endret seg, og når skjedde det?»
- **Figur:** To stablede varmekart med felles tidsakse. x = uke (2015 → i dag), y = time på døgnet (0–23, norsk tid).
  - **Øverst: pris i prosent av ukesnittet.** Divergerende skala med grå midt på 100 %.
  - **Nederst: pris i EUR/MWh.** Sekvensiell skala i én farge, lik for alle områdene.
  - Hendelser (`vis: true`) som linjer gjennom begge, med korte etiketter øverst.

  | Valg | Alternativer |
  |---|---|
  | Område (meny) | NO2 (standard) · Tyskland · Nederland · Danmark (DK1) · Sverige (SE4) |
  | Periode (knapper) | Alle år (standard) · Siste 5 år · Siste 2 år |

  **Tre avvik fra figurplanen:**
  1. *Uke i stedet for dag på x-aksen.* Tolv år er rundt 4 400 dager på en figur som er rundt 900 piksler bred, så enkeltdagene vises ikke uansett når alle år er valgt. To mål for fem områder per dag blir rundt én million celler og trolig over grensen på 2 MB. Per uke blir det rundt 150 000.
  2. *To paneler i stedet for menyen «Vis».* To Plotly-menyer kan ikke kombineres uten ekstra kode, og leseren får se nivå og døgnmønster samtidig.
  3. *Nettoeksport er ikke med.* `kablene.qmd` viser allerede døgnrytmen i kablene. Lenk dit.
- **Data:** `data/processed/prices/hourly/` (Energy-Charts, CC BY 4.0). Lisens OK. Trenger verken NO1 og NO3–NO5 eller `nve_hydrology`.
- **Erstatter:** index-2 og pris-3. Tekstpunktene under index-2 (`_daily.summary`) og innsiktskortet beholdes.
- **Ferdig når:**
  - [ ] Bunnen midt på dagen synes i øverste panel uten forklaring. Sammenlign med skjermbildet av index-2. Er prototypen mindre tydelig, blir index-2 stående.
  - [ ] Prosenten er timens ukesnitt delt på hele ukas snitt. Uker med snitt under 10 EUR/MWh er tomme, samme grense som i `analysis/daily_profile.py`, og det står i teksten.
  - [ ] Fargeskalaene er klippet, og grensene står i teksten. 2023–2025 skal kunne skilles fra 2015–2019 i prispanelet. Start med 1–99 %, og senk øvre grense hvis krisen dominerer.
  - [ ] Hover viser uke, time, verdi med enhet og samme uke i fjor.
  - [ ] Kvarterspriser fra oktober 2025 er slått sammen til timer, og det står i teksten.
  - [ ] Figuren er under 2 MB HTML.
  - [ ] Test for databehandlingen: 24 timer per uke og område, ingen hull i fullstendige uker, riktig norsk tid ved sommertid.
  - [ ] Skalaene er lesbare i lys og mørk modus. På 390 px overlapper ingen etiketter.
  - [ ] August har sett prototypen på `site/utkast/prisfingeravtrykk.qmd`. Ingenting byttes på nettsiden før han har sagt ja.
- **Omfang:** middels

### 3. Hvem henger Sørvest-Norge sammen med?
- **Id:** sammenkobling
- **Side:** Hva har endret seg?
- **Leserspørsmål:** «Følger strømprisen her naboene, og hvem følger den mest?»
- **Figur:** Fire like, stablede rader på felles tidsakse 2015 → i dag, én per nabo: Danmark (DK1), Nederland, Tyskland, Sverige (SE4). Navnet står direkte på raden, og fargene er fra `_prices.ZONES`. y-aksen er lik i alle radene. Hendelser går gjennom alle radene.

  | Valg (knapper) | Alternativer |
  |---|---|
  | Vis | Andel av tiden med samme pris, 13 uker (standard) · NO2 minus naboen, EUR/MWh, 13 uker |
  | Periode | Alle år (standard) · Siste 5 år · Siste 2 år |

  **To avvik fra figurplanen:**
  1. *Ikke stablet areal.* Andelene summerer ikke til 100 %, fordi en time kan ha lik pris med flere naboer. Redaksjonen har vedtatt det samme (2026-12-20, andre møte, vedtak 2).
  2. *Ingen meny for terskel.* `analysis/coupling.py` lagrer tre terskler og sier at valget betyr lite. Bruk 0,5 EUR/MWh, og skriv det i teksten.
- **Data:** `results/coupling/weekly.parquet`. Andelene (`share_*_0_5`) er ferdig beregnet. Prisforskjellen regnes fra `price_*`. Kilden er Energy-Charts (CC BY 4.0). Lisens OK. Trenger verken NO1 og NO3–NO5 eller `nve_hydrology`.
- **Erstatter:** panelet «NO2 i prosent av tysk pris» i index-1, og pris-6. index-1 går fra fire til tre paneler, og prisen får mer plass. Forsiden får da fire figurer: index-1, denne, fingeravtrykket og index-3. **Den er full etter dette.**
- **Ferdig når:**
  - [ ] Alle fire naboene vises som standard, med lik y-akse (0–100 %).
  - [ ] Prisforskjellen har nullinje, og det står hvilken vei som betyr at NO2 er dyrest.
  - [ ] Teksten sier at samme pris inkluderer tapet i kablene, at SE4 ikke har direkte kabel til NO2, at Storbritannia mangler åpen pris, og at Tyskland var felles med Østerrike til 30. september 2018.
  - [ ] Teksten sier at NordLink, North Sea Link og energikrisen kom tett, og at figuren ikke kan skille dem. Ingen årsaksord.
  - [ ] Test: andelene ligger mellom 0 og 1, og ingen uker mangler etter de første tolv.
  - [ ] Utkastsiden viser også index-1 med tre paneler, så August ser hele byttet.
  - [ ] Fungerer i lys, mørk og på 390 px uten overlapp.
  - [ ] August har sett prototypen på `site/utkast/sammenkobling.qmd`. Ingenting byttes på nettsiden før han har sagt ja.
- **Omfang:** liten til middels

**Rekkefølge:** 1, 2, 3. Hvert vedtak kan gjennomføres alene. Er bare vedtak 1 godkjent, har `pris.qmd` fire figurer og er innenfor grensen.

## Feil å rette (ikke designvedtak, kan tas i en egen PR)
- **Hendelsesmarkører:** `_events.add_markers` tegner også hendelser med `vis: false` og har ingen etiketter. Gjelder pris-5, pris-6 og fyllingsgrad-2. Etiketter ble godkjent 2026-12-20 (første møte, vedtak 4, punkt 3).
- **Fylkesfarger:** Rogaland bør ha NO2-blått, Oslo NO1-lyseblått, Vestland NO5-turkis og Nordland NO4-rosa, som i `_zones.ZONES`. Trøndelag er allerede riktig. Fylker følger ikke prisområdene helt, så det bør stå i teksten.
- **Mørk modus:** Pilen i nedtrekksmenyene er nesten usynlig, og aktiv knapp skiller seg ikke ut (index-2, fyllingsgrad-2).
- **Mobil:** Tabellen på Fyllingsgrad gjør siden bredere enn skjermen. Menyer dekker forklaring eller knapper i pris-4, fyllingsgrad-1, fyllingsgrad-2 og kontinentet-2. Løses helst én gang i `_charts.option_menu`.

## Ubrukte data verdt å se på
- **Andel tid med samme pris** (`results/coupling`): ferdig beregnet, vises ikke. Brukes i vedtak 3.
- **Vind og pris siden 2015** (`weather` × `prices/daily`): «Betyr vinden mer for prisen enn før?», per periode og for alle områdene med åpen pris. Kan erstatte kontinentet-1 og kontinentet-3. Lisens OK.
- **Temperatur og pris i NO2** (`temp_NO2` × `prices/daily`): «Blir strømmen dyrere når det er kaldt, og er det mer slik enn før?» Lisens OK for NO2. De andre områdene venter på spørsmål 1.
- **Flyt mellom norske områder mot prisforskjell** (`flows` × `prices_no`): det beste spørsmålet om nord og sør, og bare delvis dekket av `nettet.qmd`, som viser 2025. Venter på spørsmål 1.
- **Trendmodellen** (`results/trends`, **Modell**): underliggende prisnivå med usikkerhet for fem områder. Venter på spørsmål 5.

## Parkert / Avvist
| Forslag | Status | Grunn |
|---|---|---|
| `egen-tidslinje` | parkert | Kan erstatte index-1, index-3 og det meste av Kontinentet, men er stor og krever Observable JS. Tas når vedtak 2 og 3 har vist hvilke paneler som virker. |
| `flytkart` på forsiden | avvist som ny figur | `kablene.qmd` har allerede kart, døgnrytme og netto per år. I stedet: gi kartet der en slider for år i stedet for to faste år. Ligger i backlog som `flytkart-aar`. |
| `fylkesregning` | parkert, første kandidat neste gang | Én figur 2008–2025 med valgene strøm, nettleie, avgifter, hele regningen og endring mot 2015–2019. Kan erstatte alle tre fylkesfigurene. Siden er innenfor grensen i dag, så den haster ikke. |
| `fylling-normal` | parkert | Bruk glidende normal i fyllingsgrad-2, så tallene stemmer med forsiden. `results/filling_normal` dekker allerede hele landet og NO1–NO5. Venter på spørsmål 4. |
| `vaer-samlet` | parkert | Slå sammen kontinentet-1 og -2 til én figur med meny. Liten jobb, men siden kan forsvinne med `egen-tidslinje`. |
| Fingeravtrykk for NO1, NO3, NO4 og NO5 | parkert | Prisene er ikke avklart, og de starter først i desember 2021. |

## Spørsmål til August
1. **Priser fra hvakosterstrommen.no:** Får vi vise NO1, NO3, NO4 og NO5? Lisenstabellen sier nei, men pris-1, tabellen og teksten på `pris.qmd` viser dem i dag. Ja betyr en egen rad i tabellen. Nei betyr at de må ned.
2. **Snødata fra NVE:** Er `nve_hydrology` dekket av en åpen lisens, eller skal vi spørre NVE? Til det er avklart, bygger ingen vedtak på dem. Snøpanelet i fyllingsgrad-1 og snøtallene i teksten er allerede publisert.
3. **Fjerning av figurer:** Er det greit at pris-2, pris-5 og pris-7 går ut når du har sett utkastet?
4. **Én normal for fyllingsgrad:** Skal hele nettstedet bruke den glidende normalen du valgte 2026-12-20, også på fyllingsgradsiden?
5. **Trendmodellen:** Skal den vises under Strømprisen, eller vente til en egen modellside?
6. **Uke eller dag i fingeravtrykket:** Jeg har valgt uke på grunn av filstørrelsen. Er det viktig for deg å kunne zoome inn på enkeltdager?
