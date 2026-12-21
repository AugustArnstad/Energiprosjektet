# Snø og flyt i ukemodellen v4

**Avgjort av August 2026-12-21:** Snø er med i modellen for prisnivået i de norske områdene. Flyten er
ikke med, og brukes bare som beskrivelse. Målene for samme pris som nabolandene er uendret, for der er ikke
snø prøvd. Resten av dokumentet er grunnlaget for avgjørelsen.

**Anbefaling:** Ta inn snø som fast ledd i modellen. Bruk flyt som en egen beskrivelse, ikke i
hovedmodellen. Begge ledd er kodet som valg i `tdata.build`. Uten dem gir modellen nøyaktig
samme svar som før.

## Modellen

$$
y_t = \mu_t + \beta_t x_t + \theta f_t + \underbrace{\zeta s_t}_{\text{ny}} + \underbrace{\psi n_t}_{\text{ny}}
  + \gamma^\top c_t + \sum_e \delta_e S_{et} + u_t
$$

| Ledd | Hva det er | Prior |
|---|---|---|
| $s_t$ | Snø, mark- og grunnvann i området minus NVEs normal. 1 enhet er like mye energi som 10 prosentpoeng av magasinkapasiteten, samme enhet som $f_t$ | $\zeta \sim \mathcal N(0, 0{,}5^2)$, som $\theta$ |
| $n_t$ | Netto eksport fra området over alle grenser, også til andre norske områder, i GW | $\psi \sim \mathcal N(0, 0{,}2^2)$ |

Flyten er prøvd på to måter: samme uke, og snittet av de fire ukene før.

## Resultat for NO2

Modellen er tilpasset til og med 2023 og testet på de 155 ukene etterpå. Høyere er bedre.
Usikkerheten er standardfeilen til forskjellen når ukene regnes som uavhengige.

| Variant | Log score | Mot v4 | Koeffisient, 90 %-intervall |
|---|---|---|---|
| v4 | −622,7 | | |
| **v4 med snø** | **−617,1** | **+5,6 ± 2,1** | $\zeta$ = −0,13 [−0,16, −0,09] |
| v4 med flyt samme uke | −619,0 | +3,7 ± 2,7 | $\psi$ = 0,05 [0,03, 0,07] |
| v4 med flyt fra ukene før | −623,7 | −0,9 ± 1,3 | $\psi$ = −0,04 [−0,08, −0,01] |
| Tilfeldig gange | −687,6 | | |

**Snø:** Når det er mer snø enn normalt, er prisen lavere. Like mye energi i snøen og i magasinene
veier ikke likt: snøen teller omtrent 60 prosent så mye ($\zeta/\theta$). $\theta$ endrer seg nesten
ikke når snøen kommer inn (−0,20 til −0,21), så de to måler hver sin ting.

**Flyt:** Prisen er høyere i uker med mye eksport. $\beta$ mot Tyskland faller samtidig fra 0,55 til
0,42 det siste året.

**De fire andre områdene** er kjørt lokalt, med priser som ikke kan publiseres. Snø gir samme fortegn
i alle, og bedre treff i alle, men i NO3 og NO4 er forbedringen mindre enn usikkerheten.
Tallene ligger i `results/local/trends/`, som ikke er i repoet.

## Hvorfor flyten ikke bør inn i hovedmodellen

- **Pris og flyt bestemmes i samme auksjon.** Strømmen går dit prisen er høyest. $\psi$ forteller
  derfor hvordan de beveger seg sammen, ikke hva eksport gjør med prisen.
- **Flyten er en del av koblingen til Tyskland.** Holder vi den fast, tar vi bort en av veiene tysk
  pris virker gjennom. $\beta$ blir lavere uten at koblingen er svakere.
- **Flyten er ikke kjent på forhånd.** Med flyten fra ukene før forsvinner forbedringen.

Skal modellen si noe om hva kablene betyr, trenger vi noe som ikke er bestemt av prisen: ledig
kapasitet per time, eller perioder med feil og vedlikehold. Det er et eget arbeid.

## Placebotesten

Listen med oppdiktede hendelsesdatoer hadde to datoer som lå nær ekte hendelser (mai og desember 2023).
De er byttet ut, og det er lagt til datoer i 2021, 2024, 2025 og 2026. En test passer nå på at alle er
minst 20 uker fra en ekte hendelse.

Med de nye datoene utelukker 2 av 20 intervaller for NO2 null (én nivåendring i april 2025, én endring
i koblingen i februar 2016). Med snø i modellen er det 3 av 20: juni 2016 kommer i tillegg, trolig den
samme endringen som februar 2016. Med 90 %-intervaller venter vi omtrent 2 av 20 ved en tilfeldighet.
Modellen finner altså ikke hendelser oftere enn den skal der det ikke var noen.

## Svakheter

- Snøtallene er beregnet av NVE, ikke målt, og NVE retter dem bakover i tid. Modellen er testet med
  dagens versjon, som kan være bedre enn det man visste da.
- NVEs normal for snø er gjennomsnittet for 2002–2021. Fyllingsgraden måles mot en glidende normal.
- For NO3 og NO4 er Tyskland en dårlig referanse. Sverige er et bedre valg, men prisene for SE1–SE3
  kan bare brukes lokalt.

## Kjøring

```bash
uv run python -m models.trends.extensions --only NO2 --variant snow
```
