# Forslag fra driver-forskeren, 2026-12-21

Lite møte: to små forslag, begge på data som allerede ligger i `data/processed/weather/` (Open-Meteo, daglig, til 2026-12-17, i dag ikke brukt i noen modell). Begge bygger på v4 (`models/trends/`), uten gass og uten nye kilder. Ingen resultater her bygger på gassdataene, så ingenting må holdes lokalt av den grunn. Open-Meteo er gratis med kildehenvisning, CC BY 4.0 for ikke-kommersiell bruk (`ingest/openmeteo.py`). Vi bruker bare dagsdata til ukesgjennomsnitt, og kommersiell bruk av siden er ikke avklart.

Felles oppsett (gjelder begge): tilpass til og med 2023-12-31, skår 2024-01-01 til siste uke på prisen i EUR/MWh (med Jacobian), samme testuker som `models/trends/check.py`. Sammenligningsgrunnlaget er v4 på nytt tilpasset med samme seed, som skal gi −622,3 ± 0,5 for nivå NO2. Avvik større enn det betyr at oppsettet ikke er likt, og eksperimentet stoppes. Driverne gis en fast koeffisient med prior N(0, 0,5²), likt som γ og θ i v4. Eksperimentkode skrives i `forskning/eksperimenter/<id>/` og importerer fra `models/`, uten å endre den.

### 1. Temperaturavvik som etterspørselsdriver i nivå NO2
- **Spørsmål i agendaen:** A2 (vann og pris), delvis A1
- **Modul:** M3 Drivere
- **Hypotese:** Kalde uker gir høyere NO2-pris (oppvarming), også etter at fylling, tysk pris og sesong (Fourier) er med. Koeffisienten for ukentlig temperaturavvik (°C under klimanormalen) er positiv, og tas den med, flytter den ikke vannkoeffisienten θ mer enn én standardavvik.
- **Hvorfor nå:** Status.md peker på at trend og hendelsessteg tar opp felles drivere (åpen sak 1 i v4-README), og at temperatur ligger i repoet uten å være brukt. Forbruk (ENTSO-E) mangler, og temperatur er den billigste stedfortrederen for det. Fyllingsgraden (θ = −0,20 ± 0,02) er også korrelert med kalde og tørre år, så temperaturen kan snu på hvor mye vannet får æren for.
- **Eksperiment:** Nivå NO2 med én ekstra regressor `T_t` = ukesmiddel av `temp_NO2`, minus klimatologi per ukenummer. Klimatologien regnes bare fra årene 1991–2023, slik at testperioden ikke lekker inn. Videre: `T_t` skaleres til standardavvik 1. Reduksjonstest: koeffisient fastsatt til 0 skal gi den gamle log-likelihooden (toleranse 1e-6). Syntetisk test: simuler fra v4 med kjent koeffisient (0 og 0,15), 20 simuleringer, og sjekk dekning. Ekte data: v4 mot v4 + T. Kjøretid: ca. 15 s per tilpasning, hele eksperimentet under 1 time.
- **Foreslått suksesskriterium:** Alle fire må holde, ellers regnes forslaget som ikke nådd.
  1. Reduksjonstest: |Δ log-likelihood| < 1e-6 med koeffisient 0.
  2. Syntetisk gjenfinning: 90 %-båndet dekker sann koeffisient i minst 85 % av de 20 simuleringene.
  3. Ekte data: 90 %-intervallet for koeffisienten utelukker 0, og test-log-score er minst 3 høyere enn v4 (terskelen for ukemodellen i `forskningsprinsipper.md`), og forbedringen har samme fortegn i minst 2 av de 3 testårene (2024, 2025, 2026).
  4. Diagnostikk: 0 divergenser, R-hat ≤ 1,01, ESS ≥ 400.
  Rapporter uansett endringen i θ og i trinnet ved NordLink (tall, ikke kriterium).
- **Omfang:** liten, ca. 40 minutter (kode, én syntetisk runde, ett par ekte tilpasninger).
- **Risiko:** (a) Kollinearitet: temperaturavviket henger sammen med fyllingsavviket (kalde, tørre vintre) og med vind og tysk pris (kalde perioder gir høy pris i hele Nord-Europa). En positiv koeffisient kan derfor være felles vær og ikke norsk etterspørsel. Driveren kan **ikke** skille norsk oppvarming fra felles kuldeperioder som også løfter tysk pris. (b) `temp_NO2` er ett punkt eller gjennomsnitt av få punkter (`n_points` i filen), ikke befolkningsvektet. (c) Ukesmiddel skjuler kuldetopper som setter prisen. (d) Testperioden 2024–26 har få harde vintre, så score kan være lav av den grunn og ikke fordi sammenhengen er svak: da blir resultatet «ikke nådd», ikke «falsifisert».

DAG: kuldeperiode → temperaturavvik (T) → forbruk → NO2-pris; kuldeperiode → tysk pris → NO2-pris (via β); kuldeperiode og tørt år → lav fylling → NO2-pris. T og fylling deler en felles årsak, og det er derfor θ kan flytte seg.

### 2. Tysk vind som felles driver bak både tysk pris og NO2-pris
- **Spørsmål i agendaen:** A1 (hvor mye av tysk pris slår inn i NO2, og endring siden 2015)
- **Modul:** M3 Drivere (confounder-kontroll)
- **Hypotese:** Tysk vind (`wind_de_north`) trekker den tyske prisen ned og påvirker NO2 gjennom den. Tas vind med i nivå DE, har den negativ koeffisient. Tas den i tillegg med i nivå NO2 ved siden av tysk pris, flytter den ikke gjennomsnittlig β (2022–26) mer enn 0,05, altså er den ikke noen confounder for kobling i modellen, og det avgjøres av tallene.
- **Hvorfor nå:** Status.md og A1 viser at β^DE steg, men at gass (lokalt) tar noe av det. Spørsmålet er om en felles *værdriver* er en annen skjult forklaring på at to priser beveger seg likt. Vinddata finnes, ingen modell bruker dem, og dette er den billigste confoundertesten.
- **Eksperiment:** Wind-avvik `W_t` = ukesmiddel av 100 m vindfart (`wind_de_north`), minus klimatologi per ukenummer fra 2015–2023, skalert til standardavvik 1. To tilpasninger: nivå DE og nivå NO2, hver med og uten `W_t`. For NO2 legges `W_t` til som egen regressor ved siden av β_t · x_t. Reduksjonstest og syntetisk test som i nr. 1 (kjent koeffisient 0 og −0,15). Kjøretid ca. 15–20 s per tilpasning, 4 tilpasninger pluss syntetisk test, under 1 time.
- **Foreslått suksesskriterium:** Reduksjonstest og syntetisk dekning (≥ 85 % av 20 simuleringer) som i nr. 1, pluss disse tallene:
  1. Nivå DE: koeffisient for `W_t` har 90 %-intervall under 0, og test-log-score er minst 3 høyere enn v4 (nivå DE, i dag −687,5), med forbedring med samme fortegn i minst 2 av 3 testår.
  2. Nivå NO2: gjennomsnittlig β_t over 2022-01-01 til siste uke endres med mindre enn 0,05 (absolutt) når `W_t` tas med. Er endringen ≥ 0,05, er vind en confounder i modellen og dette rapporteres som hovedfunn. Kriteriet er «nådd» når tallet er målt og rapportert, uansett retning, siden begge utfall svarer på spørsmålet.
  3. Diagnostikk: 0 divergenser, R-hat ≤ 1,01, ESS ≥ 400.
- **Omfang:** liten, ca. 50 minutter.
- **Risiko:** (a) Vindfart er ikke produksjon: effekten er kubisk, dekker bare fem punkter i Nord-Tyskland, og installert kapasitet har vokst mye siden 2015, så en fast koeffisient gir feil i begge ender av perioden (kan senere gjøres tidsvarierende eller regimeavhengig). (b) Vind i Nord-Tyskland henger sammen med vind i Danmark, Nederland og Norge, så den kan ikke skille tysk vind fra felles vindvær i Nordsjøregionen. (c) Vind og kulde er motsatt korrelert om vinteren, så driveren kan ikke skilles fra temperatur uten å ta begge med (nr. 1 og nr. 2 kan kjøres sammen etterpå). (d) Gass er en felles driver i 2021–23 som vind ikke fanger. Et lite β-skifte med vind betyr derfor ikke at gass er uten betydning, og et tomt resultat for vind sier ingenting om gass.

DAG: nordsjøvær → vind → tysk pris → NO2-pris (via β); nordsjøvær → vind → NO2-pris direkte (via kablene og felles flaskehalser); gass og kvarterspriser → tysk pris og NO2-pris (ikke målt her).

## Hvilke hendelser eller datoer?
Ingen endringer i `data/events.yaml` foreslås nå. Om temperatur eller vind får et tydelig utslag, bør rapporten se på om trinnet ved Viking Link (2023-12-29, −0,45) og NordLink (2020-12-09) endrer seg. De ligger begge i vintersesongen, og dermed er de utsatt for temperaturforskjeller.

Hvis PI bare velger ett, bør det være nr. 1, fordi det er den billigste testen på om vann og pris blir feilfordelt, og den har en klar fysisk mekanisme (oppvarming) som nr. 2 mangler for NO2.
