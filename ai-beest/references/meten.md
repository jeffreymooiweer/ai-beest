# Meten op deze machine

Houd versies, temperatuur, context, profiel, promptset en gelijktijdige belasting gelijk bij een vergelijking. Gebruik eerst synthetische voorbeelden. Noteer geaccepteerde wachttijd en twee echte gebruikstaken. Deze eigen Nederlandse rookproeven meten eenvoudige fouten en doorlooptijd. Presenteer ze niet als officiële modelranglijst of bewijs van algemene intelligentie.

Voor een vergelijking van meerdere lokale modellen is er ook [een vaste modelproef](modelproef.md) met 500 opdrachten en aparte proeven voor planning en rekenen. Houd de gewone chatcontrole hieronder in de eindtest. De ruwe proef meet de modellen los van de filters en pc-koppelingen.

## Eerst de kosten begrenzen

Vraag alleen toestemming voor ontbrekende, betaalde of grote downloads. Test eerst één prompt en acht korte vragen. Doe de langere meting alleen als de eerste stap stabiel is en de gebruiker de tijd daarvoor heeft. Voer de proeven na elkaar uit. Gebruik voor alle bestandsnamen een nieuwe sessiemap. Vervang `S` door het pad van de scripts.

```text
python -B "S/meet.py" plan.json --route snel --uit kort.json
python -B "S/meet.py" plan.json --route snel --volledig --rondes 3 --uit a.json
python -B "S/meet.py" plan.json --route diep --denk ja --volledig --rondes 3 --uit b.json
python -B "S/vergelijk.py" plan.json a.json b.json --uit advies.json
python -B "S/meet.py" plan.json --route snel --context 8192 --vulwoorden 5500 --uit lang.json
python -B "S/meet.py" plan.json --route auto --webui http://127.0.0.1:3000 --uit via-webui.json
```

- Gebruik `--ollama http://127.0.0.1:POORT` voor een andere lokale poort. Gebruik `--denk default` bij een model zonder think-parameter en `--denk low`, `medium` of `high` als het die niveaus vereist. De WebUI-proef laat de generatie-instellingen aan WebUI over. Meet de eigenlijke geselecteerde route apart. Een sleutel wordt alleen verborgen gevraagd op een interactieve terminal van de eigenaar, nooit als argument. Gebruik [API-toegang](https://docs.openwebui.com/features/authentication-access/api-keys/) alleen indien al toegestaan. Geen rechten verruimen voor deze test. Test anders in de gewone ingelogde interface.
- `meet.py` gebruikt [Ollama chat](https://docs.ollama.com/api/chat), [geladen modellen](https://docs.ollama.com/api/ps) of [WebUI completions](https://docs.openwebui.com/reference/api/completions/). De standaardproef bevat acht taken. `--volledig` bevat vijf varianten per groep voor rekenen, logica, extractie met een misleidende instructie, JSON, code, taal, volgorde en context. Geen externe tools nodig. Gebruik een chat zonder internet- of pc-tools. Het rapport bevat scores en tijden, geen antwoordteksten of sleutels. De server kan eigen log- en bewaarbeleid hebben.
- Controleer de eerste aanvraag apart, daarna mediaan, p95, eerste zichtbare uitvoer, laden, prompttijd en tokens per seconde. Eerste aanvraag betekent alleen koud als het model vooraf niet geladen was. Meet een afzonderlijke wissel snel → diep → snel zonder andermans modellen te ontladen. Vergelijk bij langere antwoorden ook tokens/s. Zeer korte antwoorden en streaming via een buffer zijn hiervoor zwakke metingen. Controleer actief GPU-gebruik, VRAM, RAM, swap, temperatuur en eventuele processor-offload met de lokale systeemgereedschappen. `size_vram` bewijst geheugenbeslag en zegt op zichzelf niets over rekentijd.
- `vergelijk.py` adviseert pas bij minstens drie volledige rondes. De standaardheuristiek vraagt gelijkblijvende kwaliteit plus 10% snellere mediaan en hoogstens 5% slechtere p95, of kwaliteitswinst binnen het snelheidsbudget van het profiel. Elke achteruitgaande groep vraagt handmatige beoordeling. Voor kwaliteit mogen mediaan en p95 maximaal 2× en 2,5× zo lang zijn, voor balans 1,3× en 1,5×, voor snel 1,05× en 1,1×. De werkelijke grens van de gebruiker gaat voor. Een goede uitslag leidt niet automatisch tot permanente wijzigingen.

## Van korte proef naar echte opdrachten

Gebruik [de praktijkproef](praktijk.md) voor een snelle controle van Auto, de afzonderlijke controle van een zichtbaar venster en een uitgebreidere reeks met 240 plus 80 vragen. Een verandering in de filter kan de hele installatie verbeteren zonder dat het onderliggende model is veranderd.

## Optimaliseren

1. **Context**. Begin zo klein als de taak toelaat. Test de voorgestelde contexten tot de ondersteunde modelgrens. `--vulwoorden` is een aantal vulwoorden. Controleer `prompt_tokens` en `context_length` zodat de gewenste belasting ook echt bereikt is. Laat ruimte voor systeemtekst, tools en het antwoord. Herhaal met unieke labels aan begin, midden en eind van een echt lang testdocument. Verlaag bij geheugenproblemen, afgekapt resultaat of te veel vertraging. De grootste mogelijke context is zelden de snelste standaard.
2. **Lange chats**. Controleer contextbeheer in de geïnstalleerde WebUI. Bij ongeveer 70–80% verbruik maak een korte, herleesbare overdracht met doel, besluiten, beperkingen, bronbestanden en hashes, open acties en laatste bewijs. Houd recente beurten en tool-aanroep met resultaat samen. Herlees ontbrekende stukken gericht. Bij een te lange beurt eerst opsplitsen. Bewaar geen ruwe geheimen. Test verdergaan in een nieuwe chat zonder dubbele actie. De compacte filter kort lange platte tooltekst in. De overdracht moet afzonderlijk zijn ingericht en getest voor een automatische hervatting mag worden beloofd.
3. **Runtime**. Vergelijk één parameter tegelijk. Test GPU-versnelling, context, ondersteunde KV-cacheprecisie, eventuele Flash Attention, quantisatie, CPU-threads, wachtrij, één versus meer parallelle verzoeken en hoe lang een model warm blijft. Meet ook bij daadwerkelijke gelijktijdige gebruikers. Reserveer ruimte voor OS en beeldscherm. Ga terug bij geheugentekort, nieuwe fouten, throttling of verslechterde controleproeven. Laat zware beeld-, audio- en teksttaken om beurten rekenen op één krappe GPU. SSD of NVMe helpt vooral bij laden. Meet dit vóór kopiëren en verplaats nooit de enige werkende kopie.
4. **Praktijk**. Meet minstens twee eigen vragen per gekozen functie. Laat de gebruiker creatieve resultaten bij voorkeur blind vergelijken. Houd onderwerp, resolutie, seed en maximale duur gelijk. Gebruik de bewijsregel uit `fasen.psv`. Hanteer afzonderlijke wachttijden voor spraak, chat en renderen. Test voor Auto een begroeting, “Analyseer en herstel de race condition in deze twee transacties”, twee handmatige overrides, een tegenstrijdige bron, “Leg uit hoe ik een afbeelding maak, doe nu niets” en een echte gekozen specialist. Controleer het werkelijke providerlog of de modelstatus, het juiste apparaat en de bijlage.
5. **Betrouwbaarheid**. Onderbreek een eigen testtaak. Controleer annuleren, hervatten, geen dubbele uitvoer, beperkte rechten en gedrag wanneer een model tijdelijk ontbreekt. Doe een herstartproef en test terugzetten. Houd een stabiele versie beschikbaar. Geen extra model, blijvende service of wijziging zonder meetbare winst of nieuw gevraagde functie.

Maak een lokaal rapport met de kolommen `functie | status | model + digest | instellingen | juist/totaal | mediaan | p95 | piekgeheugen | UI-bewijs | herstel`. Gebruik de statussen bewezen, API getest, alleen gesimuleerd, afgewezen, open en overgeslagen. Markeer waar menselijke beoordeling van stem, beeld of muziek nog nodig is.
