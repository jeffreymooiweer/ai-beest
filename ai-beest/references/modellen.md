# Gewichten per ontvanger

Deel met vrienden de originele schone ZIP. De modellen worden op de ontvangende machine geselecteerd. Een persoonlijke werkmap kan lokale instellingen, voorbeelden, API-sleutels en autorisaties bevatten en hoort niet in die ZIP.

**De eerdere opstelling benaderen**. Kies in de startpagina Alles verkennen, balans, Qwen Abliterated en alleen bij gewenst zoeken ook internet tijdens gebruik. Kies één computer of een bestaande aparte WebUI afhankelijk van de ontvanger. De combinatie van [9B](https://ollama.com/huihui_ai/qwen3.5-abliterated/tags) voor snelle antwoorden en [35B](https://ollama.com/huihui_ai/Qwen4-abliterated/tags) voor moeilijke taken is een referentie. Stel voor een vriend met weinig opslag eerst een kleine proef voor. Het profiel van de ontvanger bepaalt de uiteindelijke keuze. Iedere schatting is vóór reservering van aanvullende capaciteit. Controleer tevens of voor het gekozen model een licentie geldt voor de situatie van die ontvanger.

### Kandidaten voor extra taken

De [modelproef](modelproef.md) bevat de geaggregeerde uitkomst voor acht eerdere varianten. Controleer eerst de beschikbare modellen. Bij een privéprofiel met expliciete communitykeuze en passende capaciteit geeft `lokaal.py overzicht` een shortlist. De raming geldt voor één extra model naast de basis. Controleer de huidige vrije ruimte opnieuw, inclusief tijdelijke bestanden en alle reeds toegevoegde modellen. Voeg een blijvende planner als aparte opslagpost toe. Laat de basis intact totdat de nieuwe combinatie ook in Open WebUI een verbetering geeft.

```text
python -B "S/lokaal.py" ophalen plan.json --kandidaat MODEL:TAG
python -B "S/lokaal.py" ophalen plan.json --kandidaat MODEL:TAG --uitvoeren
python -B "S/lokaal.py" modellen plan.json --kandidaat MODEL:TAG
```

Gebruik alleen een kandidaat uit het herberekende overzicht en doe de tweede stap pas na akkoord. Vul de lokale Ollama-basis aan met `--ollama` indien nodig. Standaard, zakelijk, eigen en offline krijgen geen automatisch voorstel voor dergelijke communitydownloads. Bij een eigen model blijft een lokale vergelijking met gekozen, toegestane alternatieven mogelijk. Zie [de taakverdeling](regie.md) voor de koppeling na de proef.

### Lokale taalmodellen

Laat `lokaal.py modellen` de eigen lokale modellen vergelijken. Als de versie van een eerder ingericht model afwijkt, bewaar de vorige digest en maak een gecontroleerde kopie of alias voor de nieuwe proef. Download uitsluitend de goedgekeurde tags met `lokaal.py ophalen`. Controleer na afloop de volledige digest, omvang en ondersteunde functies. Het script herschrijft geen bestaande tag. Test de versie door te chatten en controleer of geen provider buiten het eigen systeem wordt gebruikt.

### Specialisten van Hugging Face

De historische bestanden in `assets/bouwstenen/Modellen` en de bronkolom van `fasen.psv` geven kandidaten. Zoek de juiste actuele publieke repository bij de uitgever en de volledige 40 tekens van de gekozen revisie. Controleer alle vereiste onderdelen inclusief configuratie, processor, encoder en decoder en bevestig dat deze runtime de gekozen bestanden accepteert. Gebruik geen uitvoerbare code uit de repository. Sommige formaten vragen een aparte, goedgekeurde runtime.

Een extra helper kan via de officiële [Hugging Face-bibliotheek](https://huggingface.co/docs/huggingface_hub/guides/download) alleen de geselecteerde publieke databestanden op een vaste revisie ramen en ophalen. Installeer deze bibliotheek zo nodig in een geïsoleerde omgeving na akkoord. Gebruik nooit een persoonlijk token voor deze helper. Het volgende is een metadata- en integriteitsvoorbeeld voor de module foto. Controleer de [actuele bestanden](https://huggingface.co/PramaLLC/BEN3/tree/main) en vul de revisie in. De twee voorbeeldbestanden bewijzen op zichzelf geen complete installatie.

```text
python -B "S/gewichten.py" raming plan.json foto-lock.json --module foto --repo PramaLLC/BEN3 --revisie VOLLEDIGE_REVISIE --bestand ben3.onnx --bestand config.json
python -B "S/gewichten.py" ophalen nieuw-plan.json foto-lock.json --map "ABSOLUTE_NIEUWE_MAP"
python -B "S/gewichten.py" ophalen nieuw-plan.json foto-lock.json --map "ABSOLUTE_NIEUWE_MAP" --uitvoeren
python -B "S/gewichten.py" toets nieuw-plan.json foto-lock.json --map "ABSOLUTE_NIEUWE_MAP"
```

Na de raming tel alle pakketten van een functie op. Begroot ze onder de modulenaam in `opslag_gib` in de werkkopie van het profiel. Voeg eigen posten voor runtime, tijdelijke kopieën en andere caches toe en genereer `nieuw-plan.json` opnieuw. De helper vergelijkt een pakket met de gereserveerde post. Bewaak ook de cumulatieve uitgaven tussen downloads. Gebruik per download een nieuwe private map. Bewaar een mislukte download apart, herstel geen fout door de hashcontrole te verwijderen. De lokale toets controleert uitsluitend de genoemde bestanden met geregistreerde grootte en hash. Controleer herkomst van het manifest onafhankelijk. Een passende hash bewijst geen gebruiksrecht.

**Zonder internet**. Breng via eigen media alleen rechtmatig verkregen, voor de ontvanger toegestane bestanden met hun bronmanifesten en vereiste licentieteksten aan. Gebruik `toets` lokaal. De offline toets vereist geen externe bibliotheek. Voor niet-ondersteunde formaten gebruik de gecontroleerde officiële installatieprocedure of laat het onderdeel uit. Geen open server, gekopieerde accounts of vervangende cloud-API.
