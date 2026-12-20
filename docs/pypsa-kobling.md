# PyPSA og den raske modellen

*Bakgrunn for `pypsa-modellerer` og `koblingsarkitekt`. Oppdateres når en utredning er godkjent.*

## Arbeidsdeling
| Oppgave | Verktøy |
|---|---|
| Historiske priser, trender, regimer og sammenhenger, med usikkerhet | Den raske modellen |
| Sammenhenger mellom vær, magasinfylling og priser | Den raske modellen |
| Enkle prisestimater | Den raske modellen |
| Endringer i produksjonsmiks og kraftflyt | PyPSA |
| Konsekvenser av endret kapasitet eller magasinfylling | PyPSA |
| Hvordan endringer i ett land påvirker andre land | PyPSA |

**Kort sagt:** Den raske modellen forteller hva som skjer i kraftmarkedet. PyPSA lar oss undersøke hva som kan skje hvis forutsetningene i kraftsystemet endres. PyPSA er et supplement, ikke en erstatning.

## Hva PyPSA er
PyPSA (Python for Power System Analysis, https://docs.pypsa.org) er et åpent Python-bibliotek som setter opp kraftsystemet som et lineært optimeringsproblem: dekk forbruket i hver node og time til lavest kostnad, gitt kapasiteter, kabler, magasiner og vær. Marginalprisene (skyggeprisene) i hver node er modellens «pris». Den åpne løseren HiGHS er standard og gratis. PyPSA-Eur er et ferdig europeisk oppsett med data og nett, bygget med Snakemake.

## Eksempler på scenarioer
- Tysk vindkraft 20 % lavere.
- Lavere magasinfylling i Sør-Norge.
- Redusert kapasitet mellom Norge og Tyskland, eller på NSL (f.eks. 1 100 MW vinteren 2026/27).
- Høyere forbruk, mer sol og vind.

## Koblingsvarianter (utredes av koblingsarkitekten)
1. **Usikkerhet inn:** trekk inndata fra den raske modellens fordelinger, kjør PyPSA per trekning, og vis et bånd.
2. **Kalibrering:** juster usikre PyPSA-parametre mot observerte priser, bayesiansk.
3. **Emulator for nettsiden:** kjør PyPSA på et design av scenarioer, og tilpass en liten, transparent emulator som kan kjøre i nettleseren (glidebrytere på en statisk side).
4. **Struktur ut:** bruk PyPSA til å avlede f.eks. flaskehalser som en kovariat eller et regimesignal i kjernen (krever modellforslag).

## Rammer
- Statisk nettside på GitHub Pages, ingen server. Tunge kjøringer skjer i GitHub Actions eller lokalt, og resultatene lagres i `results/`.
- Budsjett ca. 100 kr i måneden totalt. Ingen betalte løsere eller data.
- Nettsiden skal skille tydelig mellom «dette har skjedd» og «hvis dette endres, gir modellen dette».

## Kjente vanskeligheter
- **Vannkraften:** en lineær modell uten vannverdier tømmer magasinene for billig eller sparer for mye. Sluttfylling, vannverdi eller en enkel rullerende horisont må velges bevisst.
- **Skyggepris er ikke markedspris:** budstrategier, ramping og nettinterne flaskehalser mangler.
- **Data:** kapasiteter per kabel, tilsig og produksjonsparken må ha åpne kilder med lisens.
- **Brensel- og CO2-priser:** i et scenario er gass- og CO2-prisen *forutsetninger* vi velger selv (f.eks. «gass 35 €/MWh, CO2 70 €/t»), så de har ikke noe lisensproblem og kan stå på nettsiden. En tilbakeskåring mot et historisk år (f.eks. 2023) trenger derimot de faktiske prisene. Gass finnes lokalt fra World Bank Pink Sheet (lisensen er ikke bekreftet, så den blir lokal), og vi har ingen åpen CO2-pris ennå. Til det er løst blir slike tilbakeskåringer lokale, og bare scenarioresultatene publiseres.

## Beslutninger
*(Fylles inn fra `forskning/pypsa/<dato>/beslutning.md` når August har godkjent.)*
