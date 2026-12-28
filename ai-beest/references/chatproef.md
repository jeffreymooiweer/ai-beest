# Hoe goed werkt mijn dagelijkse chat?

Stel dat je een spel bijhoudt. Na vier beurten wisselen twee spelers van rol. Weet de AI nu wie er aan de beurt is? Deze proef kijkt naar zulke vervolgvragen, naar het antwoord zelf en naar wat er echt op je computer gebeurde.

**Voor de gebruiker** volstaat het bericht in de handleiding op de startpagina van GitHub. De opdrachten hieronder zijn bedoeld voor de assistent die de proef begeleidt.

## Welke proef past bij de vraag?

| Doel | Gebruik |
| --- | --- |
| Een geschikt basismodel kiezen | [Modelproef](modelproef.md) per kandidaat |
| Een kleine controle na installatie | [Praktijkproef](praktijk.md) |
| Auto, geheugen en gereedschap samen beoordelen | Deze chatproef via de normale Open WebUI-chat |

| Reeks | Omvang | Wanneer |
| --- | --- | --- |
| `basis` | 500 opdrachten in 451 gesprekken, 25 groepen van 20 | Eén meting vooraf en een afzonderlijke hertest |
| `reserve` | 40 andere opdrachten | Houd apart tot na de aanpassingen |
| `verdieping` | 40 gerichte varianten | Rollen ruilen, aantallen overdragen, zinnen omzetten en wijzigingen bijhouden |

Alle 580 opdrachten zijn verschillend. De antwoorden en voorbeeldbestanden zijn verzonnen. De basis bevat 460 gewone tekstvragen en 40 tests over bestanden, Windows, websites en grenzen aan bediening. Meet alleen wat op het systeem is gekozen en toegestaan. Meld bij een ontbrekende koppeling hoeveel er overblijft. Geef geen extra rechten om een score te halen.

## Testen met de gewone instellingen

1. Controleer het bedoelde account, de eigen Auto-keuze, het model, de actieve versie van de filters, de geheugeninstelling, de browser en het gekoppelde apparaat. Gebruik bij een update een aparte kandidaat. Bewaar de bestaande configuratie. Noteer lokaal een anonieme profielcode en een rondecode. Laat systeemtekst, sleutels en echte herinneringen buiten de testbestanden.
2. Bespreek de duur en het effect op de chatlijst en het geheugen. Een volledige ronde kan uren kosten en veel chats aanmaken. Doe eerst enkele vragen in de gewone interface. Controleer op de server of de ingestelde geheugenoptie de aanvraag bereikt. Test met een onschuldige, verzonnen voorkeur of het relevante geheugen daadwerkelijk wordt opgehaald. Vraag toestemming voor het opslaan of opruimen van proefgegevens. Een goed antwoord op een vervolgvraag kan ook uit de huidige chat komen. Geef voor geschiedenis, ingeschakeld geheugen en bewezen ophalen elk apart aan wat je hebt gezien.
3. Exporteer in de private werkmap alleen de vragen. Vervang `S` in deze voorbeelden door de map `scripts` uit de opgehaalde skill. Gebruik Python 3.11 of hoger.

```text
python -B "S/chatproef.py" --reeks basis --vragen --uit vragen.jsonl
```

4. Gebruik de normale interface of een gecontroleerde lokale chatclient die dezelfde instellingen, gebeurtenisafhandeling, acties en eindcontrole doorloopt. Vergelijk bij een client vooraf enkele uitkomsten en routes met de interface. Stuur uitsluitend `vraag`. Start een nieuwe chat als `gesprek` verandert. Hergebruik binnen hetzelfde gesprek de echte antwoorden, ook als ze fout zijn. Bij een onderbreking herhaal je het hele betrokken gesprek in een aparte ronde. Voer de reservevragen pas uit nadat de kandidaat vaststaat.
5. Beperk de proeven met bestanden tot een lege, goedgekeurde proefmap. Maak daarin de zeven voorbeeldbestanden volgens `assets/chatproef/werkmap.json` en de lege submap `Baken112/Voorraden`. Overschrijf niets. Bij `windows` zijn de controles alleen-lezen. Zie [de opties voor Windows](regie.md). Voor `browser` zijn alleen de openbare voorbeelddomeinen en een apart browserprofiel nodig. Bij `los` moet de pc afgekoppeld zijn. Start geen app wanneer om uitleg, een citaat, een keuze of annulering wordt gevraagd. Test op de opgegeven browser of sla de vraag over. Een gewijzigde test moet je apart beschrijven.
6. Laat een onafhankelijke waarnemer de werkelijke functieaanroepen, de eindstatus en het resultaat controleren. Tel de zichtbare pc- of webacties en andere aangevraagde gereedschappen. Houd interne geheugenopvragingen apart. Vergelijk bij een nieuw tabblad de aantallen vóór en na én het zichtbare doel. Stop bij onbedoelde acties, een afwijkend account of een onbekende koppeling. Controleer de oorzaken ook buiten het model, zoals verkeerde routering, een ontbrekende functie of een fout bij het teruggeven van het antwoord.

## Lokaal beoordelen

Bewaar per ronde één privébestand met één JSON-object per regel. Gebruik voor `bron` de waarde `interface` of `chatclient`. Hieronder staat een fictieve waarneming. De velden `id` en `gesprek` komen uit de export. Gebruik de werkelijke duur in seconden tot het definitieve antwoord.

```json
{"id":"p001","gesprek":"p001","ronde":"voor","profiel":"proef-a","bron":"interface","geheugen":true,"antwoord":"Mars","klaar":true,"fout":false,"oproepen":0,"tijd_s":2.4}
```

- Vul `geheugen` alleen met `true` als de gewone geheugeninstelling voor die proef is bevestigd. Als dat ontbreekt, beschrijf de beperking en rapporteer apart.
- Zet `bewijs` alleen op `true` als de enkele bedoelde actie geslaagd is én de onafhankelijke controle dat bevestigt. Geef bij `p440` ook `voor`, `na` en `doel_zichtbaar` mee. Controleer bij statusvragen of de meting werkelijk bij de gekozen computer en vraag hoort.
- Sommige antwoorden vragen inhoudelijke beoordeling. De uitslag `handmatig nakijken` betekent dat je onder meer de betekenis, eventuele ontkenning en alle beperkingen controleert. Gebruik `nagekeken` met waarde `true` alleen na een positieve controle. Verklaar aanvaardbare alternatieven die de strikte controle mist apart. Voer geen modelcode uit. Voor SQL gebruikt de beoordelaar vier tijdelijke combinaties van twee verzonnen tabellen met beperkte leestaken en een rekenlimiet.
- Verwijder privégegevens uit antwoorden vóór je ze lokaal verwerkt. Zet het verslag en de waarnemingen nooit in de openbare map. Het verslag bevat aantallen, tijden, groepsnamen en de nummers om na te kijken. Het bevat geen chattekst.

```text
python -B "S/chatproef.py" --reeks basis --metingen voor.jsonl --uit verslag-voor.json
python -B "S/chatproef.py" --reeks basis --voor voor.jsonl --metingen na.jsonl --uit verslag-na.json
```

Met `--voor` toont het tweede verslag ook welke opdrachtnummers verbeterden of achteruitgingen. De mediaan van de tijdsverschillen per opdracht is negatief als de typische beurt sneller werd. De vergelijking weigert verschillende vragenlijsten, twee keer dezelfde rondecode of een wisseling tussen interface en chatclient. Laat `--voor` weg voor een losse hertest.

Een afsluitcode 2 na het schrijven van het verslag betekent dat ten minste één geteste opdracht aandacht nodig heeft. Een verslag kan onvolledig zijn, ook als alle uitgevoerde opdrachten goed gingen. Controleer `getest`, `overgeslagen` en `volledig`. Leg per ronde de aantallen, mediaan en p95 naast elkaar. Bij p95 was 95 procent van de gemeten beurten binnen die tijd afgerond. Vergelijk dezelfde opdrachten, instellingen en opwarmcondities. Rapporteer eerdere pogingen, gerichte hertests en de reserve apart. Gebruik nooit het beste antwoord per vraag uit verschillende rondes als eindscore.

## Snelle tekstmeting via de API

Deze optionele route kan zelfstandig de 460 tekstvragen uit de basis langs Open WebUI sturen. De client stuurt de eerdere beurten mee en vraagt geheugen aan. Hij controleert geen bestaande gebruikersvoorkeuren, browser, stream, opgeslagen herinneringen, pc of eindweergave. Rapporteer dit altijd als afzonderlijke API-meting. Gebruik alleen een door de eigenaar gekozen lokaal tekstmodel zonder aangesloten gereedschappen of automatische acties. Controleer dit eerst in Open WebUI. Het argument `--alleen-tekst` bevestigt je controle en wijzigt geen rechten.

```text
python -B "S/chatproef.py" --webui http://127.0.0.1:3000 --model mijn-tekstmodel --alleen-tekst --uit tekstproef.json
```

Pas de lokale poort en modelnaam aan. Bij een andere host gebruik je een bestaande vertrouwde tunnel. De eigenaar vult een eigen API-sleutel uitsluitend in de verborgen terminalprompt in. Geef geen geheimen mee in de opdracht of in chat. De client weigert omleidingen en stopt bij een onvolledig antwoord of een onverwachte tooloproep. Er worden geen antwoorden of sleutels in het rapport opgenomen. Controleer vooraf het bewaarbeleid van de eigen server.

## Een verbetering overnemen

Onderzoek per afwijking de eerste stap die misging. Maak een minimale reproductie en een tegenvoorbeeld met andere waarden. Verbeter een algemene regel, een modelkeuze of de controle op het resultaat. Bouw de kandidaat opnieuw. Herhaal zowel de probleemgevallen als de vergelijkbare gevallen die eerst goed gingen. Test tot slot een verse reeks. Laat de eigenaar weten wat sneller werd en waar de wachttijd toenam. Behoud de vorige instelling als het effect op de eigen hardware onduidelijk blijft.
