# Oppdrag – redaksjonsmøte 2026-12-20 (andre møte: spørsmål)

## Fokus fra August

> Møtet skal resultere i SPØRSMÅL vi kan undersøke, ikke endringer av eksisterende sider.
> Lang tidshorisont (fra 2015 og helst lenger tilbake, ikke bare 2025–2026): Hva har endret
> seg i kraftmarkedet, og hvorfor har strømprisene endret seg så mye? Hver journalist skal
> foreslå spørsmål som gir innsikt utover rådata, og si hvilke data og hvilken analyse eller
> modell som kan besvare dem. Fokus på PC-versjonen. Enheter skal ikke forklares.

Bakgrunn: Etter morgenens møte (`redaksjon/2026-12-20/`) stoppet August de vedtatte
småendringene. Han mener at siden, og særlig forsiden, fortsatt bare viser rådata. Ett eksempel
er et år med vindstyrke i Tyskland: det er støyete, sier ingenting alene og er uinteressant.
Siden skal gi **innsikter**: utsagn som svarer på et spørsmål, med usikkerhet, og som bare en
analyse eller modell kan gi. Grafer er bevis for utsagnet, ikke selve innholdet.

## Hva hver journalist skal levere

Ikke pitch endringer av de eksisterende sidene. Lever **spørsmål**. For hvert spørsmål:

1. **Spørsmålet**, slik en leser ville stilt det (f.eks. «Hvorfor er strømmen i Sør-Norge
   dobbelt så dyr som før 2020?»).
2. **Innsikten vi håper å finne**: hva slags utsagn svaret kan bli («X % av prisøkningen
   henger sammen med Y i modellen»). Ikke forhåndsbestem svaret.
3. **Tidshorisont**: hvilken periode som trengs. Lang horisont foretrekkes.
4. **Data**: hva vi har allerede (se under), og hva som mangler (kilde, åpen lisens, ja/nei).
5. **Analyse eller modell**: konkret metode (f.eks. dekomponering, regresjon med strukturbrudd,
   state-space med tidsvarierende koeffisienter, kontrafaktisk sammenligning, Markov-switching).
   Si hva den kan og ikke kan skille fra hverandre.
6. **Hvorfor det er viktig** for leseren.
7. **Gjennomførbarhet**: kan vi svare nå, eller etter ny data? Grovt omfang (liten/middels/stor).

Skill mellom spørsmål vi kan svare på **nå** og spørsmål som krever **nye data**.
Avslutt med de 2–3 spørsmålene du ville prioritert, og hvorfor.

## Data vi har i dag

| Data | Periode | Oppløsning | Merknad |
|---|---|---|---|
| Day-ahead-pris NO2, DE, NL, DK1, SE4 (Energy-Charts/SMARD, CC BY 4.0) | 2015-01 → i dag | time (kvarter fra okt. 2025), og dagssnitt | DE før 30.09.2018 er DE-AT. NO1, NO3–NO5 kan ikke publiseres fra denne kilden |
| Fyllingsgrad i magasinene (NVE) | 1995 → i dag | uke | NO, NO1–NO5, med 20-års min/median/maks |
| Temperatur per prisområde, vind i Nord-Tyskland (Open-Meteo, CC BY 4.0) | 1991 → i dag | dag | |
| Hendelseslogg (`data/events.yaml`) | 2015 → | | kildebelagte hendelser |
| Regimemodell for NO2-pris (`models/price_regimes/`, Augusts) | 2015 → | dag | Markov-switching med fyllingsgradavvik, tysk pris, kalender. Venter på nettoeksport fra ENTSO-E |
| Biblioteket (`library/summaries/`) | | | NVE 2025–2030, NVE Q3 2026, Statnett langsiktig markedsanalyse 2026–2060, Statnett om NSL-kapasitet |

**Mangler, men planlagt:** ENTSO-E (flyt mellom land, nettoeksport, forbruk, produksjon per
type, priser for NO1, NO3–NO5). Nøkkelen er søkt om, men ikke mottatt.
**Mangler helt:** gass- og CO2-pris fra en åpen kilde (ICE TTF er ikke åpen), priser før 2015.
Foreslå gjerne åpne kilder, men merk det som en antagelse hvis du ikke har sjekket lisensen.

Lisensregler (CLAUDE.md): Nord Pool-data er bare til kontroll, ikke til siden.
Energy-Charts-priser for NO1 og NO3–NO5 er bare til privat bruk.

## Kilde for skjermbildene

Skjermbildene og teksten er **kopiert fra morgenens møte** (`redaksjon/2026-12-20/`), tatt
fra et lokalt bygg samme dag. Det eneste som er endret siden da, er rettingen av konsollfeil
(PR #12). Sidene ser like ut. Dette møtet handler om nye spørsmål, ikke om de eksisterende
sidene. Bildene er derfor bare bakgrunn for å vise hva siden har i dag.

## Sider

`index`, `fyllingsgrad`, `pris`, `kontinentet`, `hendelser`, `om`. Alle ble fanget,
desktop og mobil (`skjermbilder/`), og teksten ligger i `tekst/`.

## Journalistene

Alle fire leverte på første forsøk.

| Journalist | Fil | Hva de oppga å ha lest |
|---|---|---|
| Forbruker | `pitch-forbruker.md` | oppdrag, begge prinsippdokumentene, events.yaml, modell-README, alle fire sammendrag. Ikke data, skjermbilder eller sidetekst |
| Økonomi | `pitch-okonomi.md` | oppdrag, begge prinsippdokumentene, events.yaml, modell-README, alle fire sammendrag. Ikke data, skjermbilder eller sidetekst. NorNed/Skagerrak før 2015 og forslag til åpne kilder er fra egen kunnskap |
| Politikk | `pitch-politikk.md` | oppdrag, redaksjonelle prinsipper, events.yaml, modell-README, alle fire sammendrag. Ikke bibliotekprinsippene, data, skjermbilder eller sidetekst |
| Data | `pitch-data.md` | oppdrag, begge prinsippdokumentene, events.yaml, modell-README, to av fire sammendrag (Statnett LMA, NVE Q3). Bare filnavnene i `data/processed/`, ikke selve dataene |

**Ingen journalist har regnet på dataene.** Alle tall om hva dataene eller modellen viser,
kommer fra README og sammendragene. Forslagene til åpne kilder for gass, CO2 og priser
før 2015 (Verdensbankens Pink Sheet, Ember, Eurostat, SSB) har ikke fått lisensen sjekket.

Rettet etter levering: «datfester» → «dateres» i siste setning av `pitch-okonomi.md`.
Journalisten meldte selv fra om feilen.
