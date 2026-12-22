# Review av E2026-12-21-1 (del A: NordLink og Viking Link)

## Konklusjon
holder med forbehold

Tallene i rapporten stemmer med de lagrede kjøringene, og begge trinnene oppfyller (a)-(d) slik planen er skrevet. Men testen er svak, og ordlyden i rapporten går lenger enn dateringen støtter, særlig for NordLink. Ingen av trinnene bør omtales på nettsiden før punktene under er håndtert.

## Er suksesskriteriet nådd?
Ja, formelt, for begge trinnene (tallene sjekket mot `runs/*.json` og `.cache/gas.json`):

| Krav | NordLink | Viking Link |
|---|---|---|
| (a) placebo-treff, høyst 2 av 20 | 0 av 20 | 0 av 20 |
| (b) eget intervall utelukker 0 | 0,32 [0,12, 0,50] | -0,45 [-0,72, -0,11] |
| (c) \|median\| > alle 20 placebo | 0,32 > 0,22 | 0,45 > 0,22 |
| (d) gass | holdt (kontrollert lokalt) | holdt (kontrollert lokalt) |

Referansekjøringen gjengir `results/trends/level_NO2/events.csv` (største avvik i median under 0,01, grensen var 0,05). R-hat, ESS og divergenser stemmer for alle kjøringer unntatt den ene beskrevne (se funn 1). Placebodatoene ligger alle >= 6 måneder fra ekte hendelser i data (2020-04-01 er 8 måneder før NordLink).

## Funn
1. **middels: dateringen av NordLink er ikke bare «uten støtte», den er uløst på den ene siden.** Kjøringen med konkurrerende trinn 2020-09-09 (13 uker før) feilet to ganger (R-hat 1,05/1,04, ESS 71/166, 181 divergenser i omkjøringen), og der inkluderer det ekte intervallet 0. To trinn 13 uker fra hverandre er nesten kollineære, så feilen er et funn: dataene skiller ikke «høsten 2020» fra «desember 2020». Bare siden etter (2021-03-10) er testet rent. I tillegg har placebodatoene 2020-01-01 og 2020-04-01 negative medianer (-0,12 og -0,22; sistnevnte er den største av alle placebo), altså motsatt fortegn av NordLink like før trinnet. Det passer med at det våte, lave 2020 (se `models/trends/README.md`) og NordLink-trinnet henger sammen. Tåler konklusjonen at kjøringen feilet? Dommen «holder» tåler det (dateringen avgjør ifølge planen bare ordlyden). Ordlyden «i løpet av halvåret rundt» gjør det ikke: bare +13 uker er testet. Foreslått ordlyd: «et opptrinn i NO2-nivået etter våren 2020, uten at vi kan datere det nærmere enn et halvt år, og ikke skilt fra et trinn 13 uker tidligere».
2. **middels: planen er tvetydig om en feilet dateringskjøring.** Planen sier at feiler en kjøring to ganger, regnes «en kjøring av et ekte trinn» som «holder ikke». Rapporten sier «Planen sier ikke hva som skjer med dateringskjøringer». Det er ikke helt riktig; setningen kan leses slik at NordLink «holder ikke». Rapportens lesning (dateringen avgjør bare ordlyden, ifølge planens egen setning) er forsvarlig, men valget skulle vært lagt fram for August, ikke tatt stille. Gjør: skriv begge lesningene i rapporten og la August avgjøre; bruk NordLink som «ikke publiserbart» til han har gjort det.
3. **middels: styrken i placebotesten.** (c) avgjorde ingenting alene (`holds_without_c` er lik `holds`, bekreftet i `summary_local.json`). Det betyr: (a) og (c) overlapper sterkt (små placebo-medianer gir både brede intervaller som inkluderer null og små medianer), så testen har i praksis færre uavhengige krav enn den ser ut til. Med 20 korrelerte datoer er oppløsningen for «større enn alle» 1/21 i beste fall, og effektivt dårligere. Marginen for NordLink er 0,32 mot 0,22 (faktor 1,5), og fire placebointervaller ligger 0,04-0,07 fra null. Forbehold i planen (32 % sjanse for å feile (a) ved sann rate 10 %) gjelder også motsatt vei: testen forkaster sjelden et trinn som er moderat stort. «Holder» betyr «ikke avvist av en svak test».
4. **middels: placebodekningen i tid er skjev mot Viking Link.** 19 av 20 datoer er fra 2015-2020, ingen fra 2021-2025. Av de tre beskrivende datoene i den perioden gir 2024-05-30 et intervall som utelukker null (0,22 [0,01, 0,41], 5 måneder etter Viking Link, i motsatt retning av trinnet). Ett treff av tre er ikke 10 %. Det er ikke dømt, men det er nettopp perioden trinnet ligger i. Gjør: legg 6-10 placebodatoer i 2021-2026 (de som er >= 6 måneder fra hendelser) før Viking Link omtales.
5. **middels: gasstesten er svak for nivå NO2.** Ja, gassarmen er testet i E1 (én kjøring, `gas=True`, diagnostikk ok). Men gass er månedlig, lineært interpolert og én serie (Pink Sheet), og modellen for NO2 har allerede tysk pris x_t, som bærer det meste av gassen. Eksempelet i prinsippene (tyske steg som forsvant) gjaldt DE-målet der det ikke finnes noen slik kontroll. Bestått her er derfor mindre informativt. I ord (tallene er lokale): trinnene holdt kravene, men for NordLink er det nærmere grensen enn i referansen. Rapporten bør si at stabilitetstesten er svak, ikke bare «holdt». Foreslått tillegg: test også med temperatur (E2 gjør det, og begge trinn holdt (d) der).
6. **liten: «samtidig med» for Viking Link.** Kriteriet er oppfylt (ekte steg utelukker 0 i begge kjøringene, konkurrerende i ingen: 0,01 [-0,20, 0,24] og 0,15 [-0,03, 0,33]). Men det er to kjøringer, kun ±13 uker, og det konkurrerende trinnet 2024-03-29 har nedre kant like under 0 (-0,03). Ordlyden «samtidig med» kan stå, men med «testet mot to konkurrerende datoer 13 uker unna». Rapporten sier selv at trinnet er uforklart (kabelen går ikke til Norge); det bør stå like synlig i en eventuell nettekst.
7. **liten: placebodatoene i `check.py`.** Svaret på spørsmålet om de to datoene nær nyere hendelser: ja. `PLACEBO_DATES` inneholder 2023-05-01 (ca. 2 uker etter tysk kjernekraft-slutt 2023-04-15) og 2023-12-01 (4 uker før Viking Link 2023-12-29). Begge bryter halvårsregelen. E1 bruker ikke `check.py`, så E1 er upåvirket; men ved retting av `PLACEBO_DATES` må de to byttes ut, og Viking Link er det trinnet som ville bli rammet av 2023-12-01 hvis `check.py` ble brukt som placebotest (en nær-hendelse-placebo skal gi treff). Også 2016-02-01 og 2018-03-01 ligger greit; 2016-06-01 er kjent som treff for kobling NO2-DK1. Gjør: rett datoene som planen sier, og dokumenter hvorfor.
8. **liten: reproduserbarhet.** Seeds er faste, kjøretid er logget, kjøringer lagres per fil. `.cache/` er gitignorert (bekreftet med `git check-ignore`), så gasstallene er lokale. Rapporten bør nevne at `summary_local.json` inneholder gassutfall (`gas_holds`, bare boolske verdier, ingen tall) og derfor trygt kan committes, eller flyttes til `.cache/` for å være sikker.

## Formuleringer
- «for NordLink kan vi bare skrive "i løpet av halvåret rundt"» går lenger enn dateringen (se funn 1). Bedre: «for NordLink kan vi ikke datere trinnet nærmere enn etter våren 2020».
- «Begge trinnene ... holder alle fire krav» bør følges av «mot en test som ikke skiller tydelig» (funn 3) og «gass-testen er svak for NO2» (funn 5).
- «Dommen over trinnet påvirkes ikke» er riktig for kravene (a)-(d), men ikke gitt etter planens setning om omkjøring (funn 2).
- «Det er sammenheng i modellen, ikke en effekt av kablene.» God og i tråd med styrkeskalaen. Behold.
- «samtidig med» for Viking Link: se funn 6.

## Hva jeg kjørte selv
- Leste alle 28 filer i `runs/`, `.cache/gas.json` og `summary_local.json`; regnet ut igjen tabell, treff, største placebo-median (0,216), R-hat/ESS/divergenser per kjøring. Alle tall i rapporten stemte.
- Sammenlignet `runs/reference.json` mot `results/trends/level_NO2/events.csv`: identiske til 3 desimaler for alle ni steg.
- Kjørte ikke tilpasningene på nytt (ca. 26 min, og lagrede kjøringer var tilstrekkelig; en omkjøring av den feilede dateringen ville ikke fjernet kollineariteten).
- Fant ingen gasstall i filene som er committbare; denne reviewen siterer ingen.
- Del B er ikke vurdert.
