# Designprinsipper for figurene

**Eier: August.** Agentene leser denne, men endrer den aldri. Forslag til endringer skrives
under «Spørsmål til August» i en beslutning.

## Hva en figur skal være

1. **Starter i et leserspørsmål.** Hver figur svarer på ett spørsmål en vanlig leser kunne
   stilt («Hvor går strømmen?», «Har døgnet endret seg?»). Figuren viser ikke modellens indre.
2. **Utvikling over tid, ikke øyeblikksbilder.** Ingen figurer for én dag eller én uke alene.
   Søylediagram og fossefall bare hvis ingenting annet fungerer.
3. **Hele systemet, ikke ett land.** Ikke sammenlign alt med Tyskland. Vis alle naboene,
   vann, flyt, forbruk og vær der det gir mening.
4. **Få figurer, mange valg.** Høyst 4 figurer per side. Heller én figur med gode valg
   (meny, avkrysning, slider, ▶) enn tre figurer etter hverandre.
5. **Informasjonstett, men ryddig.** Et varmekart med 100 000 timer kan være lettere å lese
   enn tre linjegrafer. Tetthet er bra så lenge leseren ser mønsteret på fem sekunder.
6. **Moderne og levende.** Animasjon (▶ og slider) når endring over tid er poenget.
   Myke overganger. Ingen pynt som ikke bærer data.
7. **Data først, modellen som støtte.** Alt fra en modell merkes **Modell**.
8. **Ærlig.** Ingen årsaksord der dataene bare viser samvariasjon. Figurene viser *når* og
   *hvor mye*. Klippede akser og fargeskalaer står i teksten.

## Faste regler

- **Farger:** følg `site/_charts.py` og `_prices.ZONES`. Fargen følger området, aldri
  rangeringen. Tid (perioder) i én farge fra lys (gammel) til mørk (ny). Divergerende skala
  har grå midt på null. Aldri regnbue.
- **Én y-akse per panel.** Aldri to y-akser i samme panel. Bruk stablede paneler med felles
  tidsakse.
- **Hendelser** fra `data/events.yaml` (`vis: true`) i alle figurer med tidsakse, med
  korte etiketter og hover-tekst.
- **Valg ligger i én rad over figuren.** Standardvalget skal være det mest interessante.
- **Hover** på alt: dato, verdi med enhet, og gjerne samme tidspunkt i fjor.
- **Lys og mørk modus** skal begge se bra ut. **PC først**, men mobil skal ikke knekke.
- **Tekst** på bokmål, kort. Tall med desimalkomma og mellomrom som tusenskille.
- **Ytelse:** én figur under ca. 2 MB HTML. Bruk matriser (`go.Heatmap`) og aggregering
  fremfor hundretusener av punkter.
- **Verktøy:** Plotly fra Python. For figurer der ett valg må styre mange ting samtidig,
  Observable JS (`{ojs}` i Quarto) som leser JSON fra `results/`. Ingen server.

## Lisens

Bare data som datakatalogen merker «Ja» under Lisens kan vises. Er det uklart, vis det ikke
og spør August.

## Prosess

- Ingen figur byttes ut på nettsiden før August har sett en prototype og sagt ja.
- Prototyper bygges på `site/utkast/<id>.qmd` med `draft: true`, i en utkast-PR.
- Byttet på nettsiden (inn med ny, ut med gammel) er en egen PR.

## Sjekkliste (designsjefen bruker denne)

- [ ] Hvilket leserspørsmål svarer figuren på? Står det i tittelen?
- [ ] Ser leseren hovedmønsteret på fem sekunder?
- [ ] Viser den utvikling over tid?
- [ ] Er flere enn ett land eller én variabel med der det gir mening?
- [ ] Har den valg som gir nye innsikter, ikke bare flere linjer?
- [ ] Farger, akser, hendelser og hover følger reglene over?
- [ ] Ser den bra ut i lys, mørk og på mobil?
- [ ] Er det noe i teksten som kan leses som årsak?
- [ ] Kan figuren erstatte en annen figur på siden?
