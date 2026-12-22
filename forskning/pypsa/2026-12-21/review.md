# Review av PyPSA-utredningen 2026-12-21

## Konklusjon
**Holder med forbehold.** Retningen (kalibrert NO2-modell med observerte naboer, `systemmodell.md` trinn A) er fornuftig. Tilbakeberegningen er ikke god nok til å brukes som støtte for scenarioer, og kabeltapet må inn i koblingsmålet før E2026-12-21-1 kjøres.

## Kjørt selv
`coupling_proto.py` (9 s), `proto.py 168` (0,4 s i PyPSA, 1,9 s totalt) og `loss_check.py`. Alle tall i `kobling.md` ble gjengitt: s = 0,5 valgt på 2023, 2024-test 0,19/0,15/0,30 mot observert 0,19/0,16/0,33, NSL −300 MW gir −2,2 % og −16,4 %, 1,7 s per kjøring på 7 055 timer. Ikke kjørt: 8 760 timer og Actions-maskin.

## Alvorlige funn
1. **Tilbakeberegningen er svakere enn den ser ut.** (a) Ukenivået er stilt inn på observert NO2-pris hver uke, også i testperioden, så bare andelen timer uten full kabel og timeformen testes. (b) 2024-testen er allerede sett (`kobling.md` sier det selv), og nøyaktig ett parameter er tilpasset. (c) Etter flytbasert kobling treffer den ikke (DE 11 mot 5 %, DK1 17 mot 7 %). Krav 2 kalles «holdt», men sammenligningen er mot «samme som 2023» (observert 2023: 25/21/41 %), en stråmann i en periode med 5–7 % observert. Ukefeilen 0,07/0,05/0,12 er like stor som nivået selv; «alltid 5 %» ville slått modellen. **Gjør:** bruk «observert snitt i forrige periode» *og* en enkel trend som baseline; bruk mars–des. 2022 som ren test (foreslått, ikke kjørt); rapporter timekorrelasjon (0,87 / 0,72) mot korrelasjonen mellom NO2 og nabopris alene, ellers vet vi ikke hva modellen tilfører.
2. **Krav 3 er trivielt.** Fortegnet på en kabelendring er kjent på forhånd, og båndet kommer bare fra θ-trekk. **Gjør:** bytt til at konklusjonen (størrelsesorden) er stabil over alle akseptable s, kapasitet 9,5–12 GW og last.
3. **Hva-hvis-tallene bærer to antakelser som ikke er testet.** −2 % mot −16 % avhenger av vannantakelsen og av s (kurvens bredde). s er tilpasset kabelandeler, ikke prisfølsomhet; tabellen over s viser bare det faste-vannverdi-tallet (−1,9 til −2,9 %), ikke de 16 %. **Gjør:** vis begge variantene over hele s-settet. Punkt 2 i «Første versjon» (ca. 4 % ekstra ved at θ senker vannverdien) bruker en sammenheng (θ) som årsak og er et ukjørt overslag. Stryk, eller merk det som ren illustrasjon.
4. **Kabeltapet** – se vurdering av E2026-12-21-1 under.

## Mindre funn
- **Kjøretid.** Målt: 1,7 s per kjøring (kobling), 0,4 / 1,0 / 4,6 s for 1 uke / 13 uker / 8 760 timer (systemmodell, placeholder-data uten vannverdiberegning). Anslått og ikke målt: «2–5× tregere på Actions», «600 kjøringer ≈ 20 min» (600 × 2 s, uten bygging av nettverket og de 4 trekkene per variant) og «under 100 kB». Mer enn en kjøring per punkt trengs for «vannet brukes» (to optimeringer). **Gjør:** mål én full celle på Actions før tallet står på siden.
- **Systemmodell-prototypen** (`proto.py`) er bare en tekniske røykprøve: hydro uten marginalkost gir 80 % lik NO2–DE-pris (artefakt, sier teksten selv), sluttfylling er `>=` og ikke «lik», og vannverdien er ikke hentet ut. Ingen backcast er kjørt for denne modellen; kriteriene (rang > 0,8, bias < 15 %) er forslag. README sier `netcdf4<1.7.3`, oppdraget `<1.7.4`.
- **Skille mellom «har skjedd» og «hva hvis»** er godt i designet (egen bakgrunn, stiplet, aldri felles akse), og tallene er merket (P). Svakhet: scenarioet «NSL −300 MW» er lagt på 2024 med faste nabopriser, som ikke tåler at norsk eksport påvirker naboene, og modellen treffer ikke dagens (flytbaserte) marked. Teksten på siden må si «i markedet slik det var før okt. 2024».
- **Antakelser som bærer mest:** (1) vannverdikurven og at uke-nivået tvinges til observert pris; (2) flat last 4 200 MW fra én høstuke; (3) NSL 1 400 MW hver time; (4) vannkraft 10 GW (9,5–12 GW sagt å endre lite, ikke vist her); (5) tapsvinduet 2,8–3,4 %, lest av dataene. Uten magasin og uke-til-uke-kobling sier modellen lite om sesongvannverdi.
- **loss_check:** tapsvinduet er fast over alle år, ikke satt per kabel fra kjent innføringsdato. NL har «tapstimer» (8–15 %) allerede fra 2016, så NL-«samme pris» er skjev også før 2021. Tallene avviker fra møteleders tabell (f.eks. DK1 2020: 37 mot 25 %), fordi filter og bakgrunnsfradrag er ulike. Kilde og lisens: bare åpne priser brukt; kabeltall (Skagerrak 1 700 MW) ikke kontrollert i kilde.

## Vurdering av E2026-12-21-1
**Kan kjøres teknisk, men ikke som planlagt.** Sju av ni trinn dømmes på et mål som er endret av en regelendring. Kriterium (b)–(d) kan da gi «holder» eller «holder ikke» av feil grunn:
- *Flytbasert* (okt. 2024): faller også med tapstimer (DK1 30→8, DE 16→6), så trinnet holder trolig uansett mål.
- *Nord Stream* (sept. 2022): mot DK1 og DE er dagens regel nesten flat rundt hendelsen (DK1 10→15, DE 4→7), mens tapstimene gir 42→42 / 28→26. Resultatet kan dermed være en artefakt av begge regler. Må sees på nytt, som møteleder sier.
- *Placebo*: 2015-10-01 ligger 7 uker før tap innføres på NorNed (18. nov. 2015) og er dermed ikke et rent placebo for NL. 2020-01-01 og 2020-04-01 er 8–11 mnd. før Skagerrak-tapet (feb. 2021). Placeboandelen (a) blir da feil begge veier.
- Krav (c) avgjøres av hvor mye støy tapet legger til alle datoer.

**Anbefaling (først rett, så kjør):**
1. PI bestemmer koblingsmålet, med tapsvindu satt **fra kildene** (NorNed 3,2 % fra 2015-11-18, Skagerrak 2,9 % fra 2021-02, NordLink-tap fra kilde; ikke tilpasset dataene), ±0,3 prosentpoeng, og uten data-leste vinduer. Dette er en endring i `models/`; eksperimentet kan **ikke** gjøre den, men kan beregne målet i egen løkke i eksperimentmappa.
2. Kjør begge mål (dagens regel og tapsregel) for de fire koblingsmålene: ca. 120 flere tilpasninger, +25–35 min (anslag fra planens 10–18 s per tilpasning). Rapporter hvert trinn under begge, og la bare tapsmålet dømme.
3. Fjern eller flytt placebodato 2015-10-01 og legg til minst to datoer 2021–2026 utenfor halvårsvinduer (planen bruker allerede 2026-04-15), siden tapsregimet nå er stabilt der.
4. Nivå NO2 (NordLink, Viking Link) er ikke berørt av tapet og kan kjøres som planlagt.
