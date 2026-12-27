# Van lege machine naar de eerste chat

Gebruik voor alle voorbeelden de juiste Python-opdracht en vervang `S` door het absolute pad van de map `scripts`. Draai vanuit een nieuwe werkmap. Gebruik unieke namen per proef. Alle JSON-bestanden zijn UTF-8. Het profiel van de startpagina is direct bruikbaar. De volgende minimale invoer hoort bij één thuiscomputer.

```json
{
  "opstelling": "een",
  "webui": "native",
  "doel": "balans",
  "familie": "standaard",
  "toegang": "lokaal",
  "gebruik": "prive",
  "bediening": "uit",
  "netwerk": "download",
  "modules": ["basis", "stem", "kennis"],
  "max_gib": 40,
  "gebruikers": 1
}
```

| Sleutel | Geldige keuzes |
|---|---|
| opstelling | een, gesplitst |
| webui | native, docker, bestaand |
| doel | snel, balans, kwaliteit |
| familie | standaard, abliterated, eigen |
| toegang | lokaal, lan, vpn, domein |
| gebruik | prive, zakelijk |
| bediening | uit, bevestigen. Alleen bevestigen met de module pc |
| netwerk | offline, download, internet. Alleen internet met de module web |
| modules | basis, stem, web, kennis, documenten, code, pc, taken, beheer, taal, beeld, foto, media, audio, video, muziek, cad, blender, game |
| max_gib | positief geheel getal voor de totale nieuwe opslag. De planner toetst de taalgewichten en houdt daarnaast 12 GiB vrij. Toets aanvullende software en extra’s apart |
| opslag_gib | Vul na de eerste raming per post de piek in, bijvoorbeeld {"runtime":4, "beeld":14, "tijdelijk":6}. Gebruik zo nodig meerdere schijfmetingen. De planner telt deze posten mee bij de volgende berekening |
| gebruikers | piekaantal gelijktijdige sessies |
| gpu_index | optioneel, nul is de eerste kaart in hardware.json. Stel de echte runtime afzonderlijk in |
| snel, diep, gewichten_gib | alleen bij eigen. Twee lokale namen met vaste tag en gezamenlijke schijfruimte, één naam mag tweemaal |

Extra velden zoals taal, apparaat en voorbeelden zijn gesprekscontext. Neem geen geheimen op. Een ongeldige optie wordt niet automatisch uitgevoerd.
Bij een eigen model bevat het startprofiel intake_nodig. Vraag eerst naar de toegestane modellen en bepaal hun omvang. Vul de drie modelvelden in en verwijder daarna intake_nodig in de werkkopie.

```text
python -B "S/zelftest.py"
python -B "S/beest.py" scan --schijf "." --uit hardware.json
python -B "S/beest.py" plan --profiel profiel.json --hardware hardware.json --uit plan.json
python -B "S/lokaal.py" overzicht plan.json
```

## Eerst de werkelijke grenzen vaststellen

- Controleer de vrije ruimte op de échte model-, cache- en datavolumes. Leg bestaande modellen via Ollama tags, Open WebUI-versie, draagvlak voor Docker, beschikbare poorten, gebruikersaantal en te behouden data vast. De scan laat alleen detecteerbare toepassingen zien. Containerdata, WSL en alternatieve installatielocaties vereisen eigen controle. Een onbekende meting is geen nulmeting. Gebruik een apart, onderbouwd gecorrigeerd hardwarebestand. Vul geen hoger budget in om blokkades te omzeilen.
- [Controleer de GPU](https://docs.ollama.com/gpu). NVIDIA gebruikt bij voorkeur de ondersteunde CUDA-route. Test bij AMD de exacte GPU tegen de ROCm-lijst en de runtime van dit OS. Overweeg pas daarna een geïsoleerde Vulkan-proef. Intel en iGPU vragen een eigen proef. Bij gedeeld geheugen dezelfde RAM niet dubbel tellen. Op Apple Silicon draait Ollama bij voorkeur rechtstreeks op de Mac met Metal. Test CPU met een klein model als terugval. Beoordeel multi-GPU expliciet via werkelijk geheugengebruik. Selectie van een kaart in het plan stelt de driver niet in.
- De planner raamt de basis voor Qwen 2B, 4B, 9B en 35B. [Extra kandidaten](modellen.md) voor andere taken worden apart begroot. Controleer de exacte [standaardtags](https://ollama.com/library/qwen3.5/tags), [communitytags](https://ollama.com/huihui_ai/qwen3.5-abliterated/tags) of [Qwen4-kandidaat](https://ollama.com/huihui_ai/Qwen4-abliterated/tags). Controleer zowel de oorspronkelijke licentie als die van de afgeleide versie. Een tag kan veranderen. Bewaar digest, werkelijke bestandsgrootte, capabilities en versie. Controleer chattemplate, afbeeldingen, tools en denkmodus apart. Kies bij een ontbrekende tag een bewezen alternatief via `eigen`. Een externe dienst is geen automatische uitwijkmogelijkheid.
- Stop met wijzigingen bij onduidelijk eigenaarschap, actieve gebruikers zonder onderhoudsvenster, onvoldoende opslag, een onbetrouwbare bron of ontbrekende herstelmogelijkheid. Doe veilige, onafhankelijke controles wel.

## Kies precies één route

### Nieuwe installatie op één computer

1. Controleer de officiële [Ollama-installatie](https://ollama.com/download) voor het OS. Gebruik de ondertekende Windows- of macOS-uitgave, of de gecontroleerde Linux-uitgave voor de juiste architectuur. Verifieer uitgever en integriteit. Voer geen ongezien internet-script uit. Hergebruik het bestaande proces of start `ollama serve` onder de gewone gebruiker als dat nodig is. Beperk `OLLAMA_HOST` tot `127.0.0.1:11434`. Stel `OLLAMA_NO_CLOUD=1` in voor uitsluitend lokale modellen, expliciet bij het serviceproces. Verplaats bestaande modellen alleen apart na akkoord, kopiecontrole en met behoud van het origineel.
2. Controleer `ollama --version`, `ollama list` en lokaal `GET /api/version`. Sla een reeds aanwezige tag met afwijkende digest niet stilzwijgend over. Controleer de werkelijke omvang bij de bron, alle extra's en de piek. Laat eerst het overzicht zien. Gebruik `ophalen` met `--uitvoeren` wanneer alle gekozen ontbrekende modellen zijn goedgekeurd. Voor alleen het eerste model maak een tweede plan met familie eigen en tweemaal dezelfde naam. `modellen` downloadt niets.
3. Kies een actuele, geteste, exacte release uit [PyPI](https://pypi.org/project/open-webui/) die de lokale Python accepteert. Gebruik Python 3.11 of 3.12 voor de native helper. Kies een nieuwe private map onder de thuismap. Vervang `X.Y.Z` en `ABSOLUUT_PAD`. Gebruik dezelfde parameters bij herstart. Laat de langlopende server draaien in een beheerd gebruikersproces. Geen permanente taak zonder akkoord.

```text
python -B "S/lokaal.py" ophalen plan.json
python -B "S/lokaal.py" ophalen plan.json --uitvoeren
python -B "S/lokaal.py" modellen plan.json
python -B "S/lokaal.py" native plan.json --versie X.Y.Z --map "ABSOLUUT_PAD" --uitvoeren
python -B "S/lokaal.py" start plan.json --versie X.Y.Z --map "ABSOLUUT_PAD" --uitvoeren
```

De helper gebruikt een lege venv, een eigen datamap, een lokaal aangemaakt blijvend geheim en poort 3000. Geef zo nodig overal `--poort` of `--ollama http://127.0.0.1:POORT` mee. Controleer dat de map alleen toegankelijk is voor de eigenaar. Zorg dat pip-configuratie, extra pakketbronnen, omgevingsvariabelen en een oude Open WebUI-configuratie geen andere servers of onbedoelde downloads toevoegen. Leg de opgeloste afhankelijkheden en hashes vast voor herbouw. Voor strikt offline gebruik installeer vanuit een geverifieerde lokale wheelhouse met `--no-index` en een passend lockbestand, of gebruik bestaande offline images. Bereid benodigde embeddings, modellen en voicepacks lokaal voor. De online native installer en pulls blijven dan uit. Controleer uitgaand verkeer. Alleen een omgevingsvariabele is geen netwerkisolatie.

### Nieuwe gezamenlijke Docker-host

Controleer [Open WebUI Quick Start](https://docs.openwebui.com/getting-started/quick-start/) en [Ollama voor Docker](https://docs.ollama.com/docker). Gebruik deze route alleen als er nog geen te hergebruiken diensten zijn. Controleer de Docker-context, een eigen projectnaam, beschikbare volumeschijf en ondersteuning voor GPU-doorgifte. Gebruik volledige gepinde imageverwijzingen van de officiële registry. Kies de ROCm-image voor de Linux-ROCm-route. Gebruik een recente Compose die `gpus` ondersteunt voor NVIDIA, met werkende container-runtime. Gebruik `cpu` alleen als dat bij het doel past. Vervang de hoofdletters inclusief digest, voer de JSON-uitvoer als UTF-8 weg naar een nieuw bestand.

```text
python -B "S/lokaal.py" compose plan.json --web-image ghcr.io/open-webui/open-webui:VERSIE@sha256:DIGEST --model-image ollama/ollama:VERSIE@sha256:DIGEST --accelerator cuda --modelpoort 11436 > compose.json
docker compose -p ai-beest -f compose.json config --quiet
docker compose -p ai-beest -f compose.json up -d
python -B "S/lokaal.py" ophalen plan.json --ollama http://127.0.0.1:11436 --uitvoeren
```

Laat vooraf een blijvende willekeurige `AI_BEEST_SECRET` via het lokale geheimenbeheer aan Compose doorgeven. Geen sleutels in voorbeeldbestanden, chat of terminalhistorie. Controleer de gegenereerde instellingen vóór starten. Geen `config` zonder `--quiet` in een gedeeld log. Controleer het interne adres `http://ollama:11434` en de twee loopback-publicaties. Houd modelpoort en beeldservice gescheiden. Voor offline gebruik draai met lokale images en `--pull never` en pas het netwerk op de gekozen diensten aan.

### Bestaande WebUI of aparte server

Maak eerst een tijdgestempelde back-up van WebUI-data, database op consistente wijze, tools, functies, aangepaste modellen, serviceconfiguratie en benodigde geheime waarden in eigen beveiligde opslag. Test herstel naar een geïsoleerde kopie. Bewaar actieve modellen, chats en rechten. Geef nieuwe objecten unieke namen. Wijzig geen direct databaseveld.

- Meet de host met de modellen en de host met WebUI apart. Installeer bij een bestaande WebUI geen tweede WebUI. Bij alleen bestaande Ollama installeer alleen de losse WebUI. Bij een nieuwe gesplitste opstelling start WebUI apart op de server, native met een loopback-tunnel of als enkele gepinde WebUI-container met persistent volume en een besloten verbinding. De tweedelige Compose-generator is voor één nieuwe Docker-host.
- Gebruik een reeds toegestane, geauthenticeerde privékoppeling. Bij native WebUI kan een tunnel op de WebUI-host geschikt zijn, bijvoorbeeld `ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:11436:127.0.0.1:11434 GEBRUIKER@MODELHOST` na controle van de hostsleutel. Voor een container verwijst loopback naar die container. Gebruik een tunnel in dezelfde netwerknaamruimte of een afgeschermde proxy op een besloten netwerk. Test altijd vanuit de WebUI-runtime. Laat een tunnel nooit van een incidentele chatsessie afhangen voor dagelijks gebruik.
- In Beheer → Instellingen → Verbindingen kies de lokale Ollama-provider met basis-URL zonder `/api`. Gebruik alleen binnen een afgeschermde route geen extra providerlogin als de lokale dienst die niet ondersteunt. Publiceer de ruwe Ollama-, Tether-, beeld- en spraakpoorten niet. De helpers werken via loopback, zo nodig door een eigen lokale tunnel. Een NAS of Unraid is optioneel.

## Privé starten en Auto inschakelen

1. Open op de host `http://localhost:3000`, of gebruik de eigen poort. De eigenaar maakt lokaal het eerste beheerdersaccount. Controleer toegang, schakel vrije registratie uit en gebruik een gewone testaccount. Controleer op bestaande installs de opgeslagen beheerinstellingen naast [omgevingsvariabelen](https://docs.openwebui.com/reference/env-configuration/). Standaard geen externe AI-providers.
2. Test direct het gekozen model in een nieuwe chat. Meet beide modellen volgens [meten.md](meten.md). Genereer een filter met de gemeten waarden. De getallen hieronder zijn voorbeelden. Gebruik `--solo` als de tweede route geen verbetering geeft, `--denk uit` bij een model zonder think-optie en `--visie MODEL:TAG` per model dat beeldinvoer bewezen verwerkt. Test of beide modellen dezelfde denkoptie ondersteunen. Splits de configuratie per model bij verschillende API-eisen. Voeg pas na modulecontrole bijvoorbeeld `--route 66=specialist` toe.
   
```text
python -B "S/bouw.py" plan.json proef-01 --ctx-snel 4096 --ctx-diep 4096 --denk bool
```

3. Controleer de gegenereerde code en toegangsrechten. Gebruik [Functies](https://docs.openwebui.com/features/functions/) in Beheer voor het eigen filter. Maak in Werkruimte → Modellen een besloten model `ai-beest-auto` met het snelle model als basis. Koppel alleen daar het filter, nooit globaal. Laat een bestaand gelijknamig object ongemoeid. Gebruik in dat geval een eigen alias en pas de generator, tests en referenties consistent aan. Geef betrokken accounts alleen toegang tot beide bedoelde lokale routes en gekozen tools. Verifieer dat de provider bij elke route werkelijk het bedoelde model bereikt, met én zonder tools. Als de versie de modelnaam voor de hook al vervangt, controleer de feitelijk meegeleverde model-ID en pas het filter afgebakend aan. Controleer per release of `request`, `inlet` en `options` bij deze provider ondersteund zijn. Bij falen blijven twee rechtstreeks te kiezen modellen beschikbaar.
4. Promoveer Auto na de acceptatieproef alleen voor de bedoelde gebruiker. Met `[snel]`, `[diep]` en `[controle]` kan die een route vragen. Controle is in de basis dezelfde diepe route. Een apart oordeel vereist een tweede gecontroleerde stap. De lichte filter gebruikt tekstregels. Voor een afzonderlijke, lokaal geteste kandidaat met modelgestuurde planning gebruik [de uitgebreide taakverdeling](regie.md). Bewaar het originele gesprek. Geef in de systeemprompt mee dat een opdracht pas klaar is als het resultaat is gecontroleerd en de gebruiker hoort wat nog niet lukte.
5. Voor telefoon en domein gebruik de [HTTPS-vereisten](https://docs.openwebui.com/getting-started/advanced-topics/https/requirements/). Kies een vertrouwd certificaat, correcte externe `WEBUI_URL`, exacte `CORS_ALLOW_ORIGIN` en passende proxyheaders. Zet WebSocket-ondersteuning aan, geef `/ws/socket.io/` en de API door, test streaming zonder buffering en passend lange time-outs. Controleer een stabiele verbinding tijdens een lang antwoord, herverbinding en hoorbare spraak op de telefoon. Geen publieke toegang of poortwijziging zonder expliciete keuze. Gebruik waar mogelijk een privé-VPN.

## Controleren vóór ingebruikname

Volg [de praktijkproef](praktijk.md). Controleer eerst de korte vragen, de overdracht van de denkoptie en de reactie op een ontbrekende pc. Voor zichtbare bediening volgt na toestemming de [afzonderlijke Windows-koppeling](broncode.md#zichtbare-browser-op-windows). De lichte filter voert zelf geen pc-opdrachten uit. Vervang een bestaande filter pas na controle van de verschillen, de rechten en de terugweg.

## Terugzetten

Bij een mislukte proef eerst de vorige modelkeuze herstellen en alleen de nieuwe koppeling uitschakelen. Stop nieuw gestarte gebruikersprocessen of gebruik `docker compose -p ai-beest -f compose.json stop`. Bewaar volumes en data. Herstel bij een migratie de passende combinatie van oude software, data en geheime sleutel vanuit de geteste back-up. Test inloggen, eerder gesprek en modelantwoord. Verwijder extra modellen of bestanden pas na afzonderlijke bevestiging en controle op gedeeld gebruik. Voor het verwijderen van alleen deze skill volstaat het verplaatsen van haar eigen geïnstalleerde map naar een back-up buiten de ontdekkingpaden.
