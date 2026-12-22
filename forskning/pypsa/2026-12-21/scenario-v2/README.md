# Scenarioverktøy v2: hele Norge, med Sverige

Siden ligger som utkast i grenen `scenario`: `site/utkast/scenario.qmd` (ikke pushet). Skjermbilder i `bilder/`.
Den er ikke en prognose og konkurrerer ikke med v4.

## Nytt fra v1
- Fem norske områder, Sverige nord (SE1+SE2) og sør (SE3), Tyskland, og 15 grenser.
- Tre vannlagre: sør (57,4 TWh), midt og nord (30,0) og Sverige (33,7).
- Priser i øre/kWh fra Hva koster strømmen.no.

## Er vanneffekten velbegrunnet?
- **Størrelsen** er θ fra v4 for hvert område: −0,17 til −0,27 i sør, −0,39 i NO3 og NO4. Svak og sterk ligger omtrent
  i ytterkantene av 90 %-intervallene.
- **Mekanismen** er vannbalansen: vann som ikke brukes, blir liggende. Ingenting forsvinner.
- **Svakhet:** θ er en sammenheng i historien. Her brukes den som en virkning.
- **Forkastet:** ett felles nordisk vannlager. Det ga større virkning i nord enn i sør av å stenge kablene i sør, mens
  NO4 i virkeligheten var avskåret (8,5 mot 58 EUR/MWh i NO1 i 2025).

## Er bryteren for tysk vind velbegrunnet?
Tysk pris følger forbruk minus vind og sol, med en kurve fra samme periode (v1). 20 % mindre vind gir 9 % høyere tysk
pris. Det usikre er hvor mye norske produsenter tar inn med en gang (`follow` 0 / 0,35 / 0,70). Det er valgt, ikke målt,
og spennet er stort: 3 til 10 % i NO2 i 2025.

## Kontroller (`check.py --days`, ca. 12 s)
- Uten endringer gir modellen det observerte året.
- Døgntesten (endring fra ett døgn til det neste) er gjengitt på siden. Den treffer best når stigningen er 0,75–1,5
  ganger den vi bruker, så stigningene står seg i en egen test. Den tester **ikke** vanneffekten over et helt år.
- For seks grenser i midt og nord er den dårligere enn å gjette på ingen endring. Siden viser derfor bare summen mot
  Sverige og Finland (0,13 og 0,22).
- Enkelte timer går ikke opp i noen få av de 5 400 kjøringene (feil opptil 900 MW i én time). To ulike løsere, som
  feiler i ulike timer, gir samme årspris i alle 1 800 scenarioer (under 0,1 øre forskjell).
- Likningene er løst direkte, ikke i PyPSA. v1 er kontrollert mot PyPSA, v2 er det **ikke**.

## Svakeste punkt
Begge kablene stengt gir 22–40 % lavere pris i NO2 i 2025. Statnett anslo ca. 10 % for Sør-Norge i 2021. Det er
ulike år og metoder, men tallet kan være for høyt.

## Kjøring
`SCENARIO_REPO` må peke på et repo med lokale priser (`ingest/local_prices.py`). Last (ENTSO-E) og svenske priser ligger
bare lokalt. `fetch.py` → `grid.py 2025` og `grid.py siste52` (ca. 12 min, kan gå samtidig). `scan.py` leter etter
scenarioer som ikke går opp.
