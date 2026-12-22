# Oppdrag: forskningsmøte 2026-12-21

**Fokus fra August:** Lite møte. Hold det kort og billig, med få og små forslag. Ukemodellen v4 er hovedsporet.

**Praktisk ramme (satt av møtelederen ut fra fokuset):**
- Hver forsker skriver 2 forslag (ikke 4), begge små: under ca. 1 time med koding og kjøring.
- Bare data vi allerede har. Ingen nye kilder eller betalte tjenester.
- Forskerne tilpasser ikke modeller i møtet; de leser og foreslår.
- PI velger 1–2 eksperimenter, høyst 3.

**Gjennomføring:** Alle tre forskerne leverte på første forsøk.

## Merknader fra møtelederen til PI (sjekket i koden etter at forslagene kom)
1. **To av åtte placebodatoer i `check.py` er ikke lenger gyldige.** `PLACEBO_DATES` skal ligge minst et halvt år fra ekte hendelser, men etter de fem nye hendelsene ligger 2023-05-01 to uker etter `tysk-kjernekraft-slutt` (2023-04-15) og 2023-12-01 fire uker før `viking-link-drift` (2023-12-29). `check.py` kan altså ikke kjøres «som den er». Eksperimentet må bruke egne datoer (i eksperimentmappa; `models/` endres ikke).
2. **De gyldige placebodatoene ligger alle i 2016–2019**, den rolige perioden. De sier lite om hvor ofte modellen finner falske trinn i 2020–2026, der de fleste ekte hendelsene ligger.
3. **Få datoer per mål gir grov oppløsning.** Med 8 datoer og sann rate 10 % er sjansen for minst 2 treff ca. 19 % og for minst 3 ca. 4 %. Et 95-persentil av 8 verdier er i praksis maksimum.
4. **Viking Link-trinnet ligger ikke i kanten av tilpasningsdataene.** Trinnet på −0,45 er fra tilpasningen på alle data til 2026-12-14, med ca. 155 uker etter datoen. `--train-until` påvirker bare variantskåringen. Begrunnelsen i valideringsforslag 2 holder derfor ikke, men spørsmålet om trinnet er robust (gass, forskjøvet dato) står.
5. **Log score med og uten trinn sier ingenting om flytbasert og Viking Link.** Hendelser uten nok data før 2024 utelates når modellen skåres (trening til 2023-12-31). Kriteriet «forskjell under 3» i dynamikkforslag 1 tester derfor ikke disse trinnene.
6. Prinsippene sier høyst ca. 10 % placeboutslag; valideringsforslag 1 bruker 15 %.
