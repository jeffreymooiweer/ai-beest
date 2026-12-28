# Van een vraag naar een gecontroleerd resultaat

Gebruik deze uitbreiding voor complexe plannen of handelingen op een gekozen pc. Wie gewoon wil chatten, begint met de [lichte Auto-filter](installeren.md). Laat één concrete taak zien en vraag wat de gebruiker verwacht. Bij “Zoek een handleiding” volstaan vaak zoekresultaten in de chat. Bij “Open de handleiding op mijn scherm” moet het juiste venster zichtbaar zijn.

## Wat wil de gebruiker?

1. Is alleen een antwoord, een stappenplan of ook uitvoering gewenst? Bespreek welke opdrachten de lokale modelhost mag beoordelen. Bij de uitgebreide optie kan ook een korte tekstvraag naar het lokale model gaan.
2. Alleen bij pc-bediening, welke computer, welke browser en welke handelingen? Laat de gebruiker kiezen uit zichtbare websites, openbare pagina’s lezen, een werkmap, metingen van vensters en belasting, vensters openen, typen, een export, geïnstalleerde software controleren of installeren. Vraag specifiek akkoord voor de betreffende toegang. Via een aparte server loopt de bediening naar de gekozen pc. Een modelhost heeft niet automatisch recht op bediening.
3. Is extra lokale opslag van bewezen werkwijzen gewenst? Begin met hergebruik uit. Het uitgebreide filter heeft ook dan tijdelijke status nodig voor de huidige taak, foutcontrole en het voorkomen van dubbele uitvoering. Wie die opslag niet wil, kan de lichte filter kiezen.
4. Hoe belangrijk is wachttijd? Gebruik eerst de twee gekozen routes of één geschikt model. Meet de [proef met extra modellen](modelproef.md) alleen als de gebruiker die wil.

## Installatie door Codex of Claude Code

Lees eerst [broncode.md](broncode.md). Maak een gecontroleerde kopie in een nieuwe privémap. Vervang `S` door de map met scripts en gebruik het adres van Ollama zoals de WebUI-host dat ziet. De adressen hieronder werken alleen als die host de eigen Ollama op loopback bereikt. Gebruik bij een gesplitste installatie een al beveiligde privéverbinding. Open geen poort voor deze uitbreiding.

**Alleen het uitgebreide serverfilter** kan zonder Windows-hulpen worden voorbereid.

```text
python -B "S/bouw.py" plan.json proef-planning --regie http://127.0.0.1:11434 --denk bool
```

**Een gekozen Windows-pc met zichtbare browser** vereist de pc-module met bevestiging en internet tijdens gebruik.

```text
python -B "S/bouw.py" plan.json proef-pc --bron C:/AI-Beest --regie http://127.0.0.1:11434 --venster --browser opera --denk bool
```

De tweede opdracht is een voorbeeld voor iemand die Opera heeft gekozen. Kies `edge`, `chrome` of `opera` volgens de intake en controleer de normale installatie op de pc. Laat deze functie bij een andere browser uit totdat er een passende, gecontroleerde koppeling is. De eerdere `--begrip` blijft bruikbaar voor de oude Chrome-uitbreiding. Gebruik één van de twee varianten per kandidaat.

- Gebruik de werkelijk gemeten `--ctx-snel`, `--ctx-diep` en `--denk`. Zorg bij één model voor gelijke contexten. Met `--webdata` stel je het absolute pad naar de datamap op de WebUI-host in. De standaard is `/app/backend/data` voor de gebruikelijke container. Bij native Windows, macOS of Linux neem je het gecontroleerde pad van die installatie. Controleer serviceaccount, rechten, database en de optionele geschiedenisfunctie. Schakel terugzoeken uit als de bestaande installatie een andere database of tabelindeling heeft.
- De gegenereerde `controle/WebUI/compact85.py.in` is de uitgebreide filter. De werkwijzen voor fase 91–98 zijn daarin opgenomen. Een eigen actieve, gecontroleerde WebUI-skill met dezelfde ID kan de betreffende tekst vervangen. Geef alleen de eigenaar schrijfrechten daarop. Houd `ai-beest-auto.py` als afzonderlijke lichte kandidaat. Koppel nooit beide filters aan hetzelfde model.
- Gebruik voor de uitgebreide kandidaat een besloten WebUI-model met de ID `qwen-auto` en de gecontroleerde snelle basis. Test de model-ID zoals de lokale WebUI-versie die doorgeeft. Kies bij een bestaande naam een andere proefnaam en pas beide sjablonen consequent aan in een aparte kopie. Verifieer de API van de geïnstalleerde versie voor `request`, `outlet`, `user_message`, `machine_id`, functies en uitgestelde functies. Controleer de nieuwe versie eerst met een synthetische chat.
- Maak onder de eigen datamap een afgeschermde map `qwen-werkplek`. Gebruik de [eigenaar- en pc-koppeling](broncode.md#controle-vóór-koppeling) van de bedoelde gebruiker. In `beheer` staat de lokale SHA-256 van het WebUI-gebruikers-ID. Bij pc-bediening staat in `modelpc` de exacte goedgekeurde Tether-machine-ID. Maak geen gedeelde beheeridentiteit. Test het ontbreken van de koppeling. Gebruik `STOP` in die map als noodstop voor nieuwe acties. Controleer afzonderlijk wat al gestart is.
- Alleen voor de pc koppel je ook `controle/WebUI/werkplaats85.py.in` uit dezelfde bouw. Met `--regie` is standaard alleen de methode `specialist` opgenomen. Gebruik `--hulpmiddel NAAM` per extra, beoordeelde WebUI-methode. Eerdere creatieve specialisten vereisen ook `--route NR=specialist` voor de gekozen, werkende fase. Bevestig dat de eindgebruiker uitsluitend de passende tools en rechten heeft. Geef de modelchat geen algemene shell voor deze koppeling.
- De beeldwachtrij met `--beeldwacht` hoort uitsluitend bij een reeds geteste lokale capaciteitsdienst. Test anders AI-werk en renderwerk na elkaar. Laat serverstatus, beeld, stem en andere niet gekozen koppelingen weg.

### Waarom blijft een herkende browseropdracht soms liggen?

Open WebUI kan vlak voor het antwoord een verborgen geheugenresultaat toevoegen. Sommige modellen reageren dan met een zin en slaan de browserfunctie over. De uitgebreide filter controleert bij een afgeronde tekstreactie of de opdracht voor de gekozen browser nog op uitvoering wacht. Alleen in dat geval kan hij één gewone aanvraag voor `specialist` zonder argumenten doorgeven. Open WebUI blijft verantwoordelijk voor toestemming. Het Windows-hulpmiddel controleert het resultaat.

1. Verifieer bij installatie en updates de ID van de WebUI-tool uit `werkplaats85.py.in`. De standaard is `qwen_werkplaats`. Gebruik bij een eigen ID bijvoorbeeld `--werkplaats-id mijn_werkplaats` samen met `--regie`. Controleer dat de toegekende functie daadwerkelijk uit die tool komt. Gebruik nooit een gelijknamige functie uit een andere uitbreiding.
2. Controleer of de client streaming gebruikt en de geïnstalleerde WebUI-versie de filter `stream` met `__body__`, `__metadata__` en `__user__` aanroept. Deze aanvulling werkt met een enkele keuze en een normaal einde (`finish_reason=stop`). Hij slaat een al begonnen functie, fout, onderbreking en hervatte goedkeuring over. Zonder passende interface blijft de gewone gereedschapskeuze nodig.
3. Beperk dit tot openen en adrescontrole bij de gekozen Windows-koppeling met `--venster`. Test met de normale geheugeninstelling, met een afgewezen verzoek en met de noodstop. Een weigering mag nooit via een tweede aanvraag alsnog tot bediening leiden. Deze aanvulling geldt niet voor typen, verzenden, installeren of downloaden.

## Welke modellen beslissen mee?

De eerste selectie (91–92) maakt onderscheid tussen uitleg, plannen, doen, stoppen en een vervolg. Alleen de werkwijze van deze stap en zo nodig de volgende gaat mee. Fasen 99–101 verwijderen onbereikbare functies uit de lijst. Een concrete meting krijgt waar mogelijk één functie. Fase 106 onderscheidt de pc, een eventuele NAS en notities. Een ontbrekende meting blijft onbekend.

Je kunt de lokaal geladen embedding en een tweede beoordeling vergelijken met de bestaande keuze. Voorbeelden van eerder geteste instellingen zijn `--embedding Qwen/Qwen3-Embedding-0.6B` en `--herwegen BAAI/bge-reranker-v2-m3`. Gebruik de werkelijke lokale namen op de WebUI-host. De tweede beoordelaar bekijkt de beste drie alleen bij een verschil kleiner dan 0,06. Controleer de interfaces en de ingestelde lokale provider. De opties downloaden zelf niets. Verander de embedding van een bestaande kennisbank niet voor deze proef. Test een aparte kopie als herindexering nodig is. Vergelijk ook verkeerde keuzes bij vage opdrachten, ontkenningen en uitleg. De rangorde geeft nooit toestemming.

Bij een plan met vier of meer herkende onderdelen kan de planner de volgorde controleren. Een duidelijk opgegeven volgorde heeft voorrang. Voor moeilijkere plannen zijn de volgende extra opties beschikbaar na een geslaagde lokale proef.

| Optie | Werking |
|---|---|
| `--dubbel SHA256_SNEL` | Vraagt het snelle model de volgorde vanuit twee richtingen te bepalen. Alleen een geldige, gelijke uitkomst telt. Vereist een andere diepe route. |
| `--planner MODEL:TAG=SHA256=CONTEXT` | Maximaal twee verschillende, al aanwezige modellen in gemeten volgorde. Vervang SHA256 door de volledige lokale digest en CONTEXT door het gemeten aantal tokens. |
| `--hergebruik` | Geeft toestemming in de gegenereerde configuratie voor beperkt hergebruik. Zet dit pas na akkoord aan. |

Bij de voorbeeldopstelling waren de snelle en diepe route Qwen 3.5 9B en Qwen 4 35B. Voor plannen kwamen `huihui_ai/gemma-4-abliterated:12b-qat` en daarna `huihui_ai/Qwen3.8-abliterated:27b-q3_K` in aanmerking. Standaardmodellen, een andere quantisatie of minder modellen kunnen op een andere machine beter passen. Meet per rol de kwaliteitswinst inclusief wisseltijd, gebruik de echte tags en controleer de SHA-256 op de modelhost. Verifieer ook de basisroutes. Bij gewijzigde of ontbrekende extra modellen gaat de keuze verder naar de volgende gecontroleerde optie. De diepe basisroute is de laatste terugval. De planner krijgt uitsluitend een tekstvraag en een lijst toegestane stappen. Hij krijgt geen pc-gereedschap. Een korte exacte berekening heeft een aparte rekencontrole.

## Windows aansluiten

Gebruik Tether en Open Terminal op de gekozen Windows-pc. Verifieer de match met de eigenaar en een actieve sessie voor elke pc-route. Laat de goedkeuringsmodus aan en test een weigering. Als de bedoelde autorisatie niet afdwingbaar is, activeer de koppeling niet. Beperk ook de rechten van het Windows-account. Een openbare site, bestand, toolantwoord of modelvoorstel kan geen nieuwe opdracht geven.

1. Bij `--venster` bouw je zowel de bestaande Chrome-hulp uit [broncode.md](broncode.md#zichtbare-browser-op-windows) voor de eerdere Chrome-route als de nieuwe hulp voor expliciete browserkeuze. Gebruik voor de nieuwe hulp uit `controle/Windows/Tools/Browser/Zichtbaar108` de twee bestanden zonder de laatste extensie `.in`. Bouw op Windows x64 met .NET 8 en het geschikte Windows-targetingpack. Gebruik een nieuwe bouwmap.
2. Voer daar `dotnet publish BrowserKeuze.csproj -c Release --self-contained false -o uit` uit en daarna `./uit/BrowserKeuze.exe --zelftest`. Verwacht 15/15 zonder een browser te openen. Plaats pas na controle de volledige uitvoer in `App/Tools/Browser/Zichtbaar108`. Controleer de digitale uitgever van de browser. De hulp controleert tabbladen en de adresbalk via UI Automation. Bij een vraag naar de status geeft hij geen opdracht om iets te openen. Een ontbrekende browser wordt gemeld.
3. Voor aanvullende handelingen gebruik je per keuze `--pc-stap NAAM`. De hulpbestanden staan in `controle/Windows/Tools/Regie98`. Plaats alleen beoordeelde kopieën zonder `.in` onder `App/Tools/Regie98`. De koppeling gebruikt `App/python/python.exe` met geïsoleerde Python. Controleer het pad en gebruik een passende Python-versie. Houd de hulpmappen alleen beschrijfbaar door de beheerder van de installatie. Neem voor de toegang tot de werkruimte een nieuwe map `Werk` en submap `Uitvoer` zonder koppelingen.
4. Voor openbare websites gebruikt `inspect.mjs` een afzonderlijke Chrome-sessie met Playwright en ipaddr.js uit `App/Tools/Browser`. Leg beide afhankelijkheden expliciet vast met hun geteste versie. Controleer het Node-pad. Voor vensters gebruikt `window.py` de apart gebouwde `App/Navigator/WindowsNavigator.exe`. Controleer de feitelijke schermtaal. Een browserinstallatie gebruikt daarnaast `webplus.mjs`. Gebruik bij ontbrekende ondersteuning geen vrije download of alternatief programma.

| Naam | Gekozen handeling |
|---|---|
| web | Een openbare titel en zichtbare links lezen. Een kleine afwijking in een linknaam mag alleen met één unieke match worden hersteld. |
| meten | Alleen op Windows. Controleer of een ondersteunde app een zichtbaar hoofdvenster heeft, hoeveel geheugen vrij of bezet is of hoe druk de CPU of GPU is. Gebruik `meter112.py` en test de tellers op het gekozen apparaat. |
| lezen | Een begrensde lijst uit de werkmap of de eerste of laatste regel van een klein TXT-, CSV- of MD-bestand daar. |
| export | Met web een titel of vergelijking bewaren als TXT of DOCX en teruglezen. |
| venster | Een ondersteund Windows-venster opzoeken of openen. |
| typen | Met venster een korte proefzin of eenvoudige som invoeren en controleren. |
| software | Een aanwezige toepassing en waar mogelijk de handtekening controleren. |
| installeren | Met software en internet een vooraf beoordeeld pakket installeren na apart akkoord. Het browserrecept is beperkt tot de gecontroleerde Nederlandstalige Firefox-installer voor Windows x64. |

De taakstatus kan onder meer bestemmingen, bestandsnamen en korte bewijsregels bevatten. De uitbreiding ruimt de gegevens van taken en meetpunten na ongeveer een dag op bij volgende verzoeken. Hergebruik kan voor een overeenkomstig plan maximaal een dag een volgorde en voor een bewezen leesmethode maximaal dertig dagen een voorkeur bewaren. Gebruik voor tests een aparte datamap. De normale geschiedenis en oudere modules hebben eigen bewaartermijnen.

## Wanneer is de koppeling geslaagd?

Controleer met [de praktijkproef](praktijk.md) of de gekozen computer, browser, bestemming en het nieuwe tabblad werkelijk kloppen. Test ook een vraag om uitleg, een ingetrokken opdracht, een uitgevallen verbinding, een dubbel verzoek, een onduidelijke dienst en een geweigerde actie. Bij een handeling met gevolgen telt een uitblijvend antwoord als onzeker. Verifieer eerst de toestand voordat je iets opnieuw probeert. Controleer dat een fout geen tweede installatie, toetsaanslag of export veroorzaakt. Controleer vanaf de telefoon apart de terugmelding in de chat als de gebruiker dat wil.

Bewaar bij een update de vorige filter, tool, Windows-hulpen, modelversies en lokale instellingen samen. Herstel bij een verslechtering die set, zet de kandidaat uit en behoud gesprekken, modellen en andere eigen wijzigingen. Noteer welke stappen echt via de chat, via een API of alleen in een simulatie zijn getest.

## Windows-metingen uitproberen

`--pc-stap meten` is optioneel. Gebruik de bestaande verbinding met de door de eigenaar gekozen pc en bevestig de eerste proef in de normale interface. Deze keuze geeft op zichzelf geen toestemming om programma's te starten, bestanden te lezen of tekst in te voeren. Controleer met de optie uit dat de assistent geen programma opent bij een statusvraag. Controleer daarna met de optie aan zowel een open als een gesloten venster. Vergelijk de resultaten met wat de gebruiker ziet.

De controle telt zichtbare hoofdvensters van een beperkte lijst programma's in dezelfde Windows-sessie. Een achtergrondproces en een tweede bureaublad kunnen buiten beeld blijven. Alleen de telling of meetwaarde gaat terug. De GPU-meting geeft de drukst bezette GPU-engine aan. Windows kan meerdere grafische chips en tellers tonen. Behandel ontbrekende tellers als onbekend. Activeer de functie uitsluitend na een geslaagde proef op de betreffende hardware.
