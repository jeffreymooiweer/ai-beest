# De uitgebreide referentie-installatie aanpassen

De map `assets/bouwstenen` bevat 116 tekstsjablonen. Ze bevatten gespecialiseerde code en ontwerpkeuzes die per computer moeten worden gecontroleerd. De extensie `.in` houdt de bestanden buiten de gewone plugin- en scriptpaden. Ze worden niet gestart bij installatie van de skill. Genereer de kopieën altijd met `bouw.py`. Dit voegt de gedeelde rekenhulp, gesprekscontrole, herkenning van websites en gemeten modelinstellingen in. De filters delen `kwaliteit.py.in` en `rekenhulp.py.in`. Deze werken met het gekozen snelle en diepgaande model, de geteste context per model en de ondersteunde denkstand. Bij één geschikt model kunnen beide rollen samenvallen. Test de gegenereerde bestanden samen via de [chatproef](chatproef.md). De doelmap `ontwerp` moet nieuw zijn. Het voorbeeld schrijft uitsluitend in die map.

```text
python -B "S/bouw.py" plan.json ontwerp --bron C:/AI-Beest
```

`C:/AI-Beest` is de voorgestelde toekomstige Windows-locatie. Verifieer dat de gebruiker daar met gewone rechten kan werken. Kies een korte, veilige locatie zonder spaties, bestaande systeemmap, junction of symlink. Pas voor andere paden de vaste argumentopbouw in de betreffende modules aan en test spaties en niet-ASCII. `App` is voor goedgekeurde code, `Werk` voor afgebakende projecten, `Modellen` voor losse gewichten, `Ollama/models` voor eventuele exports en `Run` voor runtimegegevens. Code en modeldata mogen niet door niet-vertrouwde werkprocessen gewijzigd kunnen worden. Gebruik de Windows-backend alleen op Windows. Voor andere besturingssystemen gebruik dezelfde taakcontracten met een passende ondersteunde lokale runtime. Geef de beperking expliciet aan als die ontbreekt.

| Locatie in controle | Rol en aansluiting |
|---|---|
| WebUI/compact85, werkplaats85 | Uitgebreid filter en bijbehorende Tools, met taakherkenning, compacte uitvoer, vastgelegde modelkeuze per beurt, bewijs, dossiers en opdrachten aan een gekoppelde pc |
| WebUI/bediening, rekenen, team, bewijs, monitor, geheugen, wachtrij | Selecteer afzonderlijke functies op basis van expliciet gekozen modules. Controleer opslag, noodstop en wisselwerking met werkplaats85 |
| WebUI/piper-nl, spraakintern | Voorbeelden voor twee besloten audioproviders. Vervang voicepaden, import en lokale sleutelvoorziening. Controleer CPU-threads en het echte afspeelformaat |
| Windows/Tools en Tools/Regie | Bestands- en projectcontrole, OCR, procedures, analyse, wachtrij en beperkte Windows-opdrachten. De originele vertrouwde-programmalijst ontbreekt bewust. Begin met een lege allowlist |
| Windows/Tools/Browser en Vision | Afzonderlijke browser en lokalisatie. Controleer de Node-dependencies en bijbehorende browserbuild en beeldprojector |
| Windows/WindowsNavigator | Bronproject voor .NET en Windows UI Automation. Controleer doel-framework, afhankelijkheden en rechten. Bouw uit bron. Gebruik aparte OCR-build uit Tools/Regie/Ocr |
| Windows/Specialisten | cli.py als schakel tussen Tether en de gekozen lokale bewerkingen. Controleer de imports, Python-versie per taak en alle paden. Pas de toegestane taken aan vóór ingebruikname |
| Windows/qwen_images | Privévoorbeeld voor sd-cli en OpenAI-compatibele beeldgeneratie. Controleer poort, modelnaam, secret, vrijmaken van GPU en gewichten. Vermijd het ontladen van actieve chats |
| Windows/Atelier48 en Studio60 | Beeld, audio, generatie en controle van oorspronkelijk werk. Externe binaries en stemmen apart controleren |
| Windows/Werkplaats68 | CAD, Blender en Godot met scripts voor een origineel voorbeeldspel en maatcontrole |
| Windows/Lab76 en Proeven84 | Montage, houding, analyse, experimenten met beeld, code, stem en muziek. Behoud alleen aantoonbaar nuttige routes |
| Modellen | Historische downloadselecties als naslag voor bestandsnamen. Nooit integraal uitvoeren. Controleer bij de bron wat nog bestaat en download alleen de geselecteerde bestanden met een vaste revisie |

## Uitgebreide taakverdeling

Lees [de stappen voor fase 91 tot en met 108](regie.md) voor de huidige uitbreiding. Kies die bij nieuwe installatie van bediening met Opera, Edge of Chrome. De twee voorbeelden hieronder beschrijven de eerdere Chrome-koppeling. Bewaar die bij onderhoud als de nieuwe aanpak geen verbetering geeft. De map `Zichtbaar108` staat naast `Zichtbaar`. Vervang nooit één uitvoerbaar bestand door het andere.

## Zichtbare browser op Windows

Deze uitbreiding hoort bij de uitgebreide set. De server mag op een andere computer staan. Gebruik alleen de door de eigenaar gekozen Windows-pc en een expliciet goedgekeurde Tether-koppeling met bevestiging per actie. Een profiel en de optie hieronder geven op zichzelf geen toestemming. Als de bevestiging in deze versie niet kan worden afgedwongen, laat deze bediening uit. Voor enkel informatie opzoeken is geen zichtbare browser nodig.

```text
python -B "S/bouw.py" plan.json proef-venster --bron C:/AI-Beest --venster --denk bool
```

1. Pas de voorbeeldlocatie en denkstand aan. Kies de module pc met bevestiging en controleer ook de netwerkkeuze. Zonder `--venster` weigeren beide uitgebreide sjablonen de nieuwe browserfunctie. De lichte filter blijft een aparte keuze. Leg het verschil uit tussen een webpagina lezen en een zichtbaar venster openen.
2. Gebruik de twee bestanden uit `controle/Windows/Tools/Browser/Zichtbaar`. Kopieer ze na inspectie naar een nieuwe bouwmap onder de namen `Program.cs` en `BrowserVenster.csproj`. Controleer Windows x64, de .NET 8 SDK, het targetingpack en het vertrouwde Chrome-pad onder Program Files. Bouw lokaal met `dotnet publish BrowserVenster.csproj -c Release --self-contained false -o uit`. Controleer de Desktop Runtime. Voer vanuit de bouwmap in PowerShell `./uit/BrowserVenster.exe --zelftest` uit. Verwacht 12 van de 12 adresproeven zonder internet of browser. Bij onderhoud moeten de twee WebUI-onderdelen én de Windows-hulp uit dezelfde versie komen. Bewaar de vorige set bij elkaar voor herstel. Plaats de gecontroleerde uitvoer uit `uit` in `App/Tools/Browser/Zichtbaar` onder de gekozen locatie op de pc. Laat onbevoegde processen die uitvoer niet overschrijven.
3. Controleer de koppeling van de gegenereerde `WebUI/compact85.py.in` en `WebUI/werkplaats85.py.in` volgens de punten hieronder. De toegekende functie `specialist` leest alleen de oorspronkelijke gebruikersopdracht. Het doel is een losse openbare hostnaam of een nieuw tabblad. Geen URL met wachtwoord, query of een bestandspad. Controleer de toegestane sites en het lokale browserprofiel. DNS-controle alleen kan doorverwijzingen of inhoud van een website niet garanderen.
4. Controleer op de doel-pc de echte adresbalk en de status voor inloggen, ontbrekende verbinding, weigering en herhaling. Het hulpprogramma leest geen mailbox en meldt een inlogpagina afzonderlijk. Een herhaling met ‘probeer nog eens’ mag alleen de eerder gemarkeerde pagina in dezelfde chat controleren. De terugzoekfunctie vereist dat de versie van WebUI de verwachte ouderketen beschikbaar stelt. Zie [praktijk.md](praktijk.md) voor de proef en terugval.

## In eigen woorden op Windows

Deze extra optie werkt met de uitgebreide Windows-koppeling hierboven, Chrome en Tether. De gebruiker moet pc-bediening met bevestiging en internet voor het openen van sites hebben gekozen. Vraag eerst of de snelle lokale Ollama ook losse chatberichten mag beoordelen. Ook een korte vraag die uiteindelijk geen bediening vraagt, kan daarvoor naar dat model gaan. Houd de keuze van de pc en de bevestiging van handelingen intact.

```text
python -B "S/bouw.py" plan.json proef-taal --bron C:/AI-Beest --venster --begrip http://127.0.0.1:11434 --denk bool
```

Gebruik het voorbeeldadres alleen als Ollama vanuit de omgeving van Open WebUI op dat adres draait. In een container is dat de container zelf. Bij een aparte computer gebruik je de bestaande, afgeschermde verbinding naar je eigen Ollama, liefst met TLS of een lokale tunnel. De bouwer accepteert alleen een lokaal of privé-IP met poort. Zet geen sleutel in het adres en open geen publieke poort. Kan de koppeling de bestaande toegangscontrole niet gebruiken, laat de optie dan uit.

Pas de denkstand aan het gekozen model aan. Test of het snelle model de gevraagde keuzelijst en JSON-uitvoer aankan. De bouwer maakt een proefkopie. Koppel beide gegenereerde WebUI-bestanden uit dezelfde versie eerst in de testomgeving. De lichte filter ondersteunt deze optie niet.

De herkenning beoordeelt het huidige, korte tekstbericht. De uitkomst is een voorstel voor een bekende dienst, een letterlijk genoemd webadres, een lege browser, Kladblok of Rekenmachine. Een vrij commando uit het model kan via deze functie niet worden uitgevoerd. De aparte controle vergelijkt het voorstel met de opdracht. Pas na controle van het zichtbare resultaat mag de chat succes melden. Andere taken zoals installeren en documenten lezen hebben hun eigen afhandeling.

Een vervolgcontrole gebruikt hoogstens twintig minuten later de vorige bevestigde bestemming in dezelfde chat op dezelfde pc. De extra tabel koppelt de keuze en bestemming met controlewaarden aan de gebruiker, pc en beurt. De volledige vraag komt niet in die tabel. De normale geschiedenis van Open WebUI blijft ongewijzigd. Controleer de [praktijkproef](praktijk.md) en bouw zonder `--begrip` of herstel beide vorige bestanden als het resultaat tegenvalt.

## Controle vóór koppeling

De hulpscripts van de skill zelf vragen Python 3.11 of nieuwer. Windows-modules met `Path.is_junction()` vragen minimaal Python 3.12. Houd die runtime zo nodig apart van de WebUI-venv. Gebruik voor de C#-projecten de passende .NET 8 SDK met Windows-targetingpack. Win32- en x64-afhankelijkheden vragen afzonderlijke controle op ARM.

1. Kies óf de lichte `ai-beest-auto.py` óf een afzonderlijke aangepaste kopie van de uitgebreide set. Het lichte filter heeft geen pc-dienst nodig en voert geen commando uit. Activeer niet beide filters voor hetzelfde model. Een volledige kopie van de oude omgeving past alleen na controle van elke afhankelijkheid. Hergebruik afzonderlijke routines waar passend.
2. Bekijk `lokale-waarden.json` en zoek in de eigen kopie naar paden, sleutelpaden, oude aliassen, lokale poorten, absolute interpreterpaden, hardcoded modellen, datums, featurelijsten, verwijzingen naar een gids en de vaste submap `/app/backend/data/qwen-werkplek`. Gebruik een nieuwe afgeschermde persistente datamap met juiste eigenaar. Vervang `LOKALE_DIGEST_1` en `LOKALE_DIGEST_2` uitsluitend door geverifieerde modeldigests, `MODEL_BLOB_LOKAAL` door een gecontroleerde projector indien nodig. Maak een eigen gids en map of verwijder die route. Geef `GIDS_ID_LOKAAL` en `MAP_ID_LOKAAL` nooit willekeurige persoons-ID's. Sla de handmatig afgegeven koppelingen buiten de skill op.
3. De uitgebreide route verwacht in de oorspronkelijke opzet `qwen-auto`, `qwen-werkroute` en eventueel `qwen-35b-controle`. Koppel de namen aan bewezen lokale modellen of pas beide kanten consequent aan. De referentiefilters nemen specifieke toolnamen, versienummers, denkopties, app-ID's, bestandspaden en een eigen database aan. Controleer sqlite-initialisatie op een lege testhost. Beperk modelkeuze, contextlimieten, tijdslimieten, gebruikers en dispatcher tot de geaccepteerde variant. Verwijder uitgesloten taken uit herkenning én uitvoering. Bij één gekozen model voorkom dubbele aliases in de uitgebreide router.
4. De originele beheercontrole vergelijkt `beheer` met SHA-256 van het eigen lokale WebUI-gebruikers-ID. Dit is alleen identificatie. Behoud de gewone WebUI-authenticatie en autorisatie. De afzonderlijke waarde `modelpc` moet de actuele koppeling zijn die de eigenaar zelf goedkeurde. Ontbreekt een waarde, dan blijft bediening uit. Test `STOP`, een verkeerde gebruiker, een niet-geselecteerde pc, ongeldige paden en gelijktijdige opdrachten. Scheid meerdere gebruikers met aparte opslag en rechten. Een enkel gedeeld gebruikers-ID is ongeschikt.
5. De referentie gebruikt voor bepaalde taken de keten WebUI → toegewezen tool → Tether/Open Terminal → vaste Python-wrapper → taak → gevalideerd resultaat. Regie gebruikt zijn eigen Python en een beperkt berichtformaat. Specialisten gebruikt een eigen venv en `cli.py`. Bouw de corresponderende kanten uit dezelfde versie op. Controleer import van lokale modules met geïsoleerde Python, alle externe programma's en de vertrouwenslijst. Controleer bron en beperkingen ook als een script syntactisch slaagt. Maak een eigen gecontroleerde pakketlijst aan de hand van imports en de actuele uitgever. Kopieer geen venv of Node-installatie van een andere machine. Test één versienummer, één alleen-lezen taak en één afgebroken taak voordat schrijven mag.
6. Oude voorbeelden met WinMerge, lokale services, experimenten of installatieprocedures gelden alleen als bronmateriaal. Vervang geen integriteitscontrole door een vrije download. Schakel brede opdrachten, automatische installatie, gedeelde toolrechten en niet-aangevraagde toegang uit. Als een specialist geen pc-bediening nodig heeft, gebruik een losse beperkte provider voor die functie. Laat de WebUI-gebruiker nooit een servercommando, host of shellargument bepalen.
7. Test elke aangepaste functie met een schone, tijdelijke gebruikersmap, één gekozen taak, een onbekende taak en een ongeldig invoerbestand. Controleer daadwerkelijk opgeslagen uitvoer en correcte weigering. Promoveer pas daarna de beoordeelde bestanden apart uit `controle`. Bewaar eigen configuraties en correcties buiten de bronmap.

De sjablonen omvatten geen oorspronkelijke gebruikersdatabase, projecten, chats, aanmeldingen, stemmen, licenties, externe programmacode uit afhankelijkheden of modelgewichten. Archiveer bij de ontvanger wel de benodigde officiële kennisgevingen en licenties van geïnstalleerde componenten.
