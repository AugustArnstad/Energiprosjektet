# Review av E2026-12-21-2 (temperatur i v4)

## Konklusjon
holder med forbehold

Funnet om ψ og gevinsten i log score er ekte og robust (jeg kjørte per-uke-analysen selv). Men planens kriterium 5 er ikke nådd, kriterium 6 er strengt tatt heller ikke nådd, og rapporten myker begge opp. Etter planen betyr det: ingen modellforslag, og 18 %-tallet må tas opp igjen.

## Er suksesskriteriet nådd?
Nei. Planen krever at alle seks holder.

| # | Krav | Tall (kontrollert mot `runs/`) | Dom |
|---|---|---|---|
| 1 | Reduksjon < 1e-6 | 0,0 (10 prior-trekk, `reduction.txt`) | nådd |
| 2 | Syntetisk dekning >= 34/40 | 37/40 (ψ=0: 17/20, ψ=0,15: 20/20) | nådd |
| 3 | ψ over null, trening og alle uker | [0,014, 0,030] og [0,022, 0,037] | nådd |
| 4 | Log score >= +3 og bedre hvert år | +10,7 (-609,42 mot -620,14); 2024 +6,1, 2025 +2,6, 2026 +2,0 | nådd |
| 5 | θ-median flytter seg <= 0,02 | 0,0228 (-0,1980 til -0,1753) | **ikke nådd** |
| 6 | R-hat <= 1,01, ESS >= 400, 0 divergenser | ekte: ok. Syntetiske: 5 av 40 har divergenser (nr. 15, 22, 24, 31, 39; 1-5 hver) | **ikke nådd, strengt lest** |

Forhåndsbestemt utfall: kriterium 5 feiler, så «hovedfunnet er at vanneffekten avhenger av været, og 18 %-tallet må tas opp igjen». «Alle holder: PI skriver modellforslag» utløses ikke. Marginen er ikke et argument: Monte Carlo-feilen er ca. 0,0005 (spredningen mellom seeds), så 0,0228 er klart over 0,02.

## Funn
1. **alvorlig: kriterium 5 er myket opp i teksten.** Rapporten kaller det «like over grensen», «marginalt», «ikke et sikkert brudd» og lar «modellforslag avgjøres etter kriterium 5». Planen sa hva som skjer ved feil, og det var ikke «marginalt, se an». Gjør: skriv at kriteriet ikke ble nådd, at utfallsregelen for 5 gjelder (vanneffekten henger sammen med været i modellen; 18 %-tallet gjenåpnes), og at det ikke kommer modellforslag. Det er helt greit å legge til at ett standardavvik er en lav terskel; men det er et argument for å revurdere terskelen til neste plan, ikke for å tolke dette resultatet.
2. **middels: θ-flyttet er ikke stabilt mellom tilpasningene.** I treningstilpasningene (til 2023-12-31) flytter θ seg bare 0,0156 (-0,1935 uten T til -0,1779 med T; alle tre seeds likt), altså under 0,02. På alle uker er flyttet 0,0228. ψ er også ustabil: 0,022 i trening, 0,030 på alle uker. Kriteriet er definert på alle uker, så dommen står, men rapporten bør vise begge tallene. Det betyr også at «18 % mot 16 %» er et anslag med spenn, ikke en korrigert verdi.
3. **middels: kriterium 6 er scopet om i etterkant.** Planens ordlyd har ingen avgrensning til ekte tilpasninger og ingen omkjøringsregel (E1 hadde en). Rapporten skriver «nådd for ekte data» og lister avviket under «Avvik fra planen». Det er godt at det er åpenlyst, men dommen i tabellen skal være «ikke nådd», med kommentar. Divergensene (1-5 av 4000 trekk, i 5 av 40 serier; alle fem serier dekket sann ψ, ESS >= 621) endrer ikke de andre tallene. Gjør: dom «ikke nådd (syntetiske)», og at August avgjør om scopet var meningen. Hvis det var meningen, endres kriteriet i neste plan.
4. **middels: log-score-gevinsten er robust, men er betinget på observert temperatur.** Jeg tilpasset begge modeller på nytt (seed 0, trening til 2023-12-31) og regnet differansen per uke: sum +11,0 (rapportens seed-0-tall: +11,0; snitt over seeds +10,7), 99 av 154 uker positive, medianuke +0,04. De fem beste ukene bidrar 3,4, de ti beste 6,2, resten (144 uker) 4,8. Uten de tre beste: +8,9. Bootstrap over uker: 5-95 % = [6,4, 15,7] (SE ca. 2,8), så minst +3 holder. Gevinsten er altså ikke drevet av få uker. Men den avtar: 2024 +6,1, 2025 +2,6, 2026 +2,0 (første halvår 2024 alene +3,3; første halvdel av testperioden gir 7,8 av 11,0). Det snur ikke (alle år positive), men det er et mønster som bør nevnes. De 11 ukene med |T| > 2 bidrar bare 0,6 av 11. Gevinsten kommer altså mest fra vanlige uker med moderat T, ikke fra kuldeperioder.
5. **middels: temperaturen er ikke kjent på prognosetidspunktet.** `one_step_log_density` bruker x_t og T_t for uke t (kontrollert i `models/trends/model.py`): tettheten for y_t er betinget på samme ukes observerte covariater. Det er det samme for tysk pris x_t i v4, så sammenligningen v4 mot v4 + T er rettferdig, men tallet er ikke en prognosegevinst. For å være bruk i en prognose trengs en værprognose (som har egen feil, og kuldeukene er de som er vanskeligst). Rapportens «forbedrer log score med 10,7» bør være «forklarer uka bedre, gitt observert temperatur (og tysk pris)». Dette er i tråd med planens hypotese (en sammenheng i modellen), men ikke med en bruk som «bedre prediksjon».
6. **liten: omregningen 18 % -> 16 % stemmer.** θ er koeffisienten per 10 prosentpoeng fylling (f_t er multiplisert med 10). 1 - exp(-0,198) = 17,9 %, 1 - exp(-0,1753) = 16,1 %. Det forutsetter asinh ≈ log (høy pris); i uker med lav pris er sammenhengen svakere, så «18 %» og «16 %» er omtrentlige. Relativt flytt: 0,0228/0,198 = 11,5 %, «ca. 12 %» stemmer. θ-intervallene overlapper nesten helt, som rapporten sier.
7. **liten: syntetisk test er mild.** Dataene simuleres fra v4-strukturen (uten feilspesifisering) med medianparametre estimert på alle uker, og ψ=0 gir 17/20. De tre bommene (serie 02, 06, 11) ligger knapt utenfor null, så dekningen 85 % ligger på planens grense for evalueringsprotokollen (85 %). 37/40 oppfyller planen (>= 34). Den sier lite om skjevhet fra ukjente confoundere eller tilsig/snø, som er det rapporten selv peker på.
8. **liten: kalibrering/PIT er ikke undersøkt** (rapporten sier det selv). Evalueringsprotokollen krever det før noe kan foreslås.
9. **liten: stabilitet for NordLink og Viking Link.** Tallene stemmer: NordLink 0,321 til 0,326, Viking Link -0,448 til -0,487, begge utelukker null, samme fortegn. Resten av trinnene er også omtrent uberørt (jeg sammenlignet alle ni steg). Dette er krav (d) fra E1 med temperatur i stedet for gass, og bare det. Placebo (a)-(c) er ikke gjentatt med T; det trengs ikke her, men «holder med begge» betyr (d) mot gass og (d) mot temperatur, ikke mer. Temperatur er bare et ett-punkts mål, så testen er svak mot f.eks. nordisk kulde.
10. **liten: trend i T.** Middel -0,26 mot klimatologi 1991-2023 (-0,36 i testperioden): uker er varmere enn normalt. ψ identifiseres derfor delvis fra trenden, ikke bare fra variasjon rundt den. Det kan skilles ved å legge T inn som avvik fra en glidende normal, som for fylling. Foreslått som liten sjekk.

## Formuleringer
- «forbedrer log score med 10,7, positivt i alle tre testår» -> «gir 10,7 høyere ett-steg-log score gitt observert temperatur; positivt alle tre år, men avtagende (6,1 / 2,6 / 2,0)».
- «Kriterium 5 er ikke nådd ... Marginalt» -> «Kriterium 5 er ikke nådd (0,0228 mot 0,02). Utfallsregelen for 5 gjelder».
- «nådd for ekte data» (kriterium 6) -> «ikke nådd: 5 av 40 syntetiske kjøringer har divergenser; ekte kjøringer er rene».
- «NordLink- og Viking Link-trinnene står seg med temperatur» er greit, men legg til «(E1 krav (d)); ett-punkts temperatur er en svak test».
- «vannkoeffisienten delvis fanger kuldeeffekt» er en tolkning, ikke et funn. Skriv «henger sammen med», og at vi ikke har skilt kulde fra tilsig/snø.
- «Temperatur kan gå inn som stabilitetskontroll» er greit; «modellforslag avgjøres etter kriterium 5» er allerede avgjort: ikke noe forslag.

## Hva jeg kjørte selv
- Leste `plan.md`, `report.md`, `exp.py`, `run.py` og alle 48 lagrede kjøringer; regnet ut tall i tabellen på nytt: alle rapporterte tall stemte (θ -0,1980/-0,1753, ψ, log score per seed og år, 37/40, de fem syntetiske med divergenser).
- Per-uke-analyse: `uv run python` med et eget skript i scratchpad (ikke i prosjektet), seed 0, to tilpasninger à ca. 1 min (to prosesser samtidig). Summer: -620,20 og -609,22 (rapportens lagrede seed 0: -620,20 og -609,16); differanse +11,0, 99/154 positive, bootstrap [6,4, 15,7].
- Kontrollerte at modellen bruker samme-ukes covariater (`one_step_log_density`), og at θ-enheten er 10 prosentpoeng (README for v4).
- Kjørte ikke syntetiske tilpasninger på nytt (40 stk, ca. 35-60 s hver); dekning ble lest fra lagrede kjøringer.
- Ingen gassdata brukt. Ingenting i `models/`, `data/`, `site/` eller `docs/` er endret.
