Om prosjektet
Hva er dette?

Energiprosjektet er et åpent hobbyprosjekt som samler offentlige data om det norske kraftmarkedet og analyserer dem med transparente statistiske modeller. All kode og alle data ligger åpent på GitHub.

Prinsipper

Enkel forklaring, full metode. Hver side har en kort forklaring på vanlig norsk øverst, og den fullstendige modellen (antakelser, likninger og diagnostikk) lenger ned.

Vi skiller mellom sammenheng og årsak. Når vi skriver at en faktor «forklarer» en del av prisvariasjonen, betyr det at den gjør det i modellen. Påstander om årsak krever et eget argument, og vi sier fra når vi ikke har det.

Usikkerhet vises, ikke skjules. Modellene er Bayesianske, så resultatene er fordelinger og ikke enkelttall.

Datakilder
ENTSO-E Transparency Platform: spotpriser, flyt mellom land, forbruk og produksjon
Energy-Charts (Fraunhofer ISE), med data fra Bundesnetzagentur | SMARD.de (CC BY 4.0): day-ahead-priser for NO2 og nabolandene
NVE: fyllingsgrad i vannmagasinene
SSB: årlig strømforbruk
Open-Meteo (CC BY 4.0): vind og temperatur, basert på ERA5 fra Copernicus/ECMWF
Statnett, regjeringen og Stortinget: vedtak og hendelser
Planen videre

Den fullstendige planen for portalen ligger i docs/portal-plan.md.

Grunnmur: nettside og automatiske tester (ferdig)
Datapipeline: innhenting av priser, flyt og fyllingsgrad (fyllingsgrad, vær og priser for NO2 og naboland er på plass)
Første modell: hva forklarer spotprisen, og er vi i et «normalt» eller «stresset» prisregime?
Agenter: automatisk oppfølging av nye rapporter og vedtak, alltid godkjent av et menneske før publisering
