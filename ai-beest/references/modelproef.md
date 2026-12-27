# Welk model past bij mij?

Een snelle chat, een werkplan en het herkennen van knoppen vragen verschillende dingen van een model. Laat de assistent eerst de korte proef doen. Vraag daarna welke fouten voor jou belangrijk zijn. Kies bijvoorbeeld een vlot model voor gewone gesprekken en test een tweede model alleen als de extra wachttijd iets oplevert.

> Vergelijk mijn lokale modellen op de taken die ik vaak doe. Laat me na de korte proef weten hoeveel tijd de volledige vergelijking kost. Behoud mijn huidige instellingen totdat we de verbetering ook in de gewone chat zien.

## Wat meet je?

| Proef | Omvang per model | Waarvoor? |
|---|---:|---|
| kort | 10 | Eén opgave per groep om fouten in de aansluiting op te sporen en de duur te schatten |
| volledig | 500 | 50 taalvragen, 50 logische vragen, 75 codevragen, 75 functieaanroepen, 50 browserkeuzes, 50 Windows-keuzes, 50 afbeeldingen, 50 stappenreeksen, 25 contextvragen en 25 tempoproeven |
| extra | 116 | 36 bedoelingen herkennen, 32 plannen, dezelfde 32 vanuit het einddoel benaderen en 16 rekenfouten herstellen |

De korte proef is een deel van de 500. De 116 extra controles staan apart. Kiest iemand in het keuzescherm de grootste proef, voer dan na de korte controle zowel `volledig` als `extra` uit in eigen mappen.

De functies in de proef zijn verzonnen. De beoordelaar vergelijkt de functienaam en alle argumenten. Hij voert geen functie uit, opent geen browser en installeert niets. De browser- en Windows-vragen zijn meerkeuzevragen. De beeldopgaven gebruiken 50 getekende tabellen. Een model zonder beeldinvoer krijgt de vooraf uitgelezen tekst en krijgt daarvan een vermelding. De rekenproef verwerkt uitsluitend een kleine lijst van toegestane rekenbewerkingen. De tien langste tempovragen toetsen lengte en een trefwoord. Daarmee beoordeel je geen schrijfstijl.

## Uitvoeren voor de installateur

Gebruik de eigen lokale modellen. Verifieer bron, licentie, tag, digest, mogelijkheden en vrije ruimte volgens [modellen.md](modellen.md). Installeer geen extra gewicht voor deze vergelijking zonder akkoord. Vervang `S` door de map met scripts en de voorbeeldnamen door de lokale tags. Gebruik in alle rondes dezelfde geteste context. Een korte proef met de echte belasting is belangrijker dan het maximale contextvenster uit de modelkaart.

```text
python -B "S/modelproef.py" --webui http://127.0.0.1:3000 --model MODEL:TAG --model ANDER:TAG --map proef-kort
python -B "S/modelproef.py" --webui http://127.0.0.1:3000 --model MODEL:TAG --model ANDER:TAG --reeks volledig --map proef-groot
python -B "S/modelproef.py" --webui http://127.0.0.1:3000 --model MODEL:TAG --model ANDER:TAG --reeks extra --map proef-extra
```

- De route via Open WebUI gebruikt de eigen Ollama-koppeling met `/ollama/api/tags`, `/ollama/api/show` en `/ollama/api/chat`. Laat de eigenaar een bestaande eigen API-sleutel invoeren in het verborgen terminalveld. Geen aanmeldgegevens in een chat of opdrachtregel. Gebruik bij een tweede host een bestaande privétunnel naar loopback of voer de proef op die host uit. Controleer eerst of de endpoints met deze rechten en deze versie beschikbaar zijn. Verander geen rechten voor een proef.
- Ontbreekt die mogelijkheid, gebruik voor een rechtstreekse meting `--ollama http://127.0.0.1:11434` in plaats van `--webui`. Gebruik één gecontroleerde lokale instantie. Een extern doorgestuurd model hoort hier niet bij. De proef weigert als lokaal herkenbare cloudverwijzingen aanwezig zijn.
- De standaardinstelling is `--context 8192`, temperatuur nul, seed 12, herhalingsfactor 1 en denkstand uit. Gebruik `--zonder-denkoptie` als de provider de parameter niet ondersteunt. Noteer de werkelijk gebruikte stand. Meng zulke resultaten niet zonder toelichting. Meet ook de [normale chat](meten.md) met de uiteindelijke context.
- Kies een nieuwe privémap buiten de gedownloade skill. Voor een pauze maak je daar een leeg bestand `STOP`. De lopende meting mag afronden. Verwijder daarna alleen dit eigen stopbestand en herhaal dezelfde opdracht met `--hervat`. De proef controleert de instellingen, versies en vragen en slaat afgeronde meetpunten over. Na drie technische fouten op rij stopt hij. Verhelp de oorzaak en gebruik een nieuwe map voor een nieuwe vergelijking. Technische fouten blijven in de eerdere uitslag staan.
- In `vergelijking.json` staan de uitslagen per groep, laadtijd, antwoordtijd en generatiesnelheid. De map bevat daarnaast modelversies en metingen per opgavenummer. Er worden geen modelantwoorden of sleutels opgeslagen door dit script. De diensten kunnen hun eigen logboeken bijhouden. Houd de map privé.

## Wat leverde een eerdere vergelijking op?

In één lokale proef kregen acht kandidaten elk 500 opdrachten via de Ollama-aansluiting van Open WebUI. De snelheid is de mediaan van tien antwoorden van 128 tokens per model, exclusief het laden. Het is een eigen Nederlandstalige meting. In de deelbare set is een browserzin opnieuw geformuleerd. Vergelijk modellen onderling in dezelfde nieuwe ronde.

| Kandidaat | Goed van 500 | Tokens per seconde |
|---|---:|---:|
| Qwen 3.8 27B Q3 | 449 | 21,7 |
| Qwen 4 35B Q4 | 416 | 18,9 |
| Gemma 4 12B QAT | 411 | 54,5 |
| Qwen 3.5 9B Q8 | 397 | 57,9 |
| Qwen 3.5 9B Q4 | 396 | 85,2 |
| Qwen 3.8 Distill 9B | 396 | 77,1 |
| Nemotron 3.5 Bolt | 383 | 103,3 |
| Qwen 4 29B met schermtekst | 372 | 91,0 |

De 9B Q4 was hier ruim vier keer zo snel als de 35B tijdens het genereren. De 27B beantwoordde 53 vragen meer goed dan de 9B Q4. Dat verklaart waarom de opstelling een snel model voor gewone vragen en extra hulp voor moeilijke plannen gebruikt. Deze cijfers geven geen voorspelling voor een nieuwe computer. De tabel bevat ook experimentele varianten zonder eenvoudig verkrijgbare standaardtag.

## Kiezen en terugtesten

Vergelijk de taken die de gebruiker vaak doet. Tel technische uitval en ongewenste acties apart. Kijk ook naar eerste antwoord, modelwissels, geheugengebruik, stroom en de wachttijd bij meerdere gebruikers. Houd de vorige keuze bij twijfel. Een gemiste ontkenning kan zwaarder wegen dan tientallen goed beantwoorde taalvragen.

Gebruik [de taakverdeling](regie.md) alleen voor bewezen rollen. Controleer daarna de ingestelde Auto-chat met de [praktijkproef](praktijk.md), inclusief echte zichtbare resultaten voor gekozen pc-functies. De meting via de Ollama-koppeling test de afzonderlijke modellen. Open WebUI-filters, Tether, live spraak en de telefoonbrowser vragen elk een eigen proef.
