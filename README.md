# AI-Beest

Wil je op je eigen computer met een AI praten, vragen stellen over je pdf’s of afbeeldingen maken? AI-Beest helpt je kiezen wat op jouw computer goed werkt. Je hoeft zelf geen model te kiezen of te weten welke videokaart je hebt.

Na de installatie gebruik je **Open WebUI**. Dat is de pagina in je browser waar je straks met je eigen AI chat. Alles kan op één computer. Je hebt geen aparte server nodig.

## Begin met één bericht

Open [Codex](https://developers.openai.com/codex/quickstart/) of [Claude Code](https://code.claude.com/docs/en/quickstart) **op de computer waarop je de AI wilt gebruiken**. Kies een lokale werkmap waarin de assistent mag werken. Een lege map is prima.

Kopieer dit hele bericht en plak het in de chat.

```text
Haal https://github.com/jeffreymooiweer/ai-beest op in een nieuwe map.
Gebruik ai-beest/SKILL.md meteen in deze chat. Stel me één vraag tegelijk
en kijk wat mijn computer aankan. Laat me eerst zien wat je wilt installeren,
hoeveel ruimte dat kost en of ik iets moet betalen.
Installeer en test na mijn akkoord de gekozen functies via Open WebUI.
```

Dat is alles om te beginnen. Je hoeft zelf niets op GitHub te downloaden. Krijg je een vraag over toegang tot je werkmap of internet? Controleer of die bij je opdracht hoort. Een gewone chat zonder toegang tot je computer kan je wel uitleg geven, maar kan de installatie niet uitvoeren.

## Heb je AI-Beest al?

Je kunt je huidige installatie laten nakijken met één bericht. Plak dit in Codex of Claude Code op je eigen computer.

```text
Haal https://github.com/jeffreymooiweer/ai-beest opnieuw op in een nieuwe map.
Gebruik de nieuwe ai-beest/SKILL.md voor mijn bestaande Open WebUI.
Maak een herstelkopie en test eerst hoe het nu werkt. Controleer of een
moeilijke vraag echt naar het juiste model gaat en de denkstand aankomt.
Als ik al pc-bediening gebruik, controleer ook of een venster echt opent.
Bespreek de aanpassingen met mij. Herhaal na akkoord de tests en laat
alleen verbeteringen staan. Laat mijn chats, modellen en rechten intact.
```

Een nieuwe download verandert op zichzelf niets aan je draaiende AI. Voor een korte controle kun je het bij dit bericht laten. Wil je weten hoe goed je AI een heel gesprek volgt en of hij opdrachten echt uitvoert? Plak dan dit bericht in Codex of Claude Code.

```text
Haal https://github.com/jeffreymooiweer/ai-beest opnieuw op.
Gebruik ai-beest/SKILL.md en de chatproef voor mijn eigen Open WebUI.
Controleer eerst met enkele vragen of mijn normale instellingen en
chatgeheugen werken. Vertel me hoelang de 500 opdrachten ongeveer
gaan duren en wat er in mijn chatlijst en geheugen terecht kan komen.
Vraag mijn akkoord voor de lange proef. Test alleen wat ik gebruik.
Onderzoek de fouten, maak een herstelkopie en bespreek verbeteringen
met me. Test daarna opnieuw. Houd de 40 reservevragen apart.
Laat me in gewone taal zien wat beter ging, wat trager werd en wat
nog misgaat. Bewaar alle resultaten privé op mijn computer.
```

De [chatproef](ai-beest/references/chatproef.md) telt 500 opdrachten in 451 gesprekken. Sommige vragen bouwen op elkaar voort. Daarnaast zijn er 40 reservevragen en 40 gerichte controles. Zo kun je nagaan of de AI een nieuwe situatie ook aankan. Zonder pc-koppeling blijven de bijbehorende proeven achterwege. Het verslag laat dat apart zien.

## Wat is erbij gekomen?

- **Een gesprek blijven volgen.** Stel dat drie spelers punten overdragen of van rol wisselen. De assistent controleert bij herkenbare vragen de tussenstand aan de hand van eerdere berichten. Ook bij vertalen let hij op een weggevallen woord als “niet”.
- **Beter rekenen en gegevens controleren.** Bij eenvoudige vragen kan de computer zelf een datum, tijd of getal controleren. Voor lastige vragen over tabellen, code en voorwaarden kan Auto een krachtiger model kiezen als dat op jouw computer goed werkt.
- **Kijken of iets al openstaat.** Op Windows kun je apart kiezen voor metingen. Bij “Is Paint al open?” controleert de assistent dan of er een zichtbaar venster is. Paint blijft dicht als het nog niet gestart was.
- **Je browser kiezen.** Op Windows kun je bijvoorbeeld zeggen “Open Opera en zet Hotmail in een nieuw tabblad”. De uitbreiding controleert het webadres en telt de tabbladen. Een inlogpagina wordt als zodanig gemeld. Je meldt je zelf aan.
- **Hulp bij ingewikkelde vragen.** Vraag bijvoorbeeld “Maak alleen een plan voor een rapport met twee bronnen, een grafiek en een gesproken samenvatting”. Bij de uitgebreide installatie kan een tweede model de volgorde controleren. Een plan start geen programma’s.
- **Modellen vergelijken op jouw computer.** Begin met tien opdrachten. De uitgebreide [modelproef](ai-beest/references/modelproef.md) telt er 500 per model, met 116 extra controles als je verder wilt testen. Je ziet welke kandidaat beter antwoordt op jouw soort vragen en hoeveel tijd dat kost. De proef kan uren duren.

Wil je dit automatisch laten uitzoeken? Voeg deze zin toe aan het startbericht of het bericht voor een bestaande installatie.

> Vergelijk eerst de geschikte modellen met een korte proef. Laat zien waar extra hulp echt iets oplevert. Vraag me voor een lange proef en zet alleen de functies aan die ik kies.

De [uitgebreide versie](ai-beest/references/regie.md) vraagt meer voorbereiding. Je kunt op een laptop ook gewoon één model gebruiken. Je hebt voor chat en planning geen Windows of aparte server nodig.

## Wat wordt er gecontroleerd?

**Vraag het in je eigen woorden.** Bij zichtbare pc-bediening op Windows kun je je lokale model laten uitzoeken wat je bedoelt. Probeer eens “Mag ik de kaarten van Google naast deze pagina hebben?” Het model kan dan Google Maps én een extra tabblad kiezen. Bij “Haal mijn webmail erbij” hoort het eerst te vragen welke dienst je gebruikt. Je hoeft geen lijst met commando’s te leren.

Deze optie staat bij een nieuwe installatie uit. Vraag erom als je op Windows Chrome, Edge of Opera wilt bedienen. De assistent controleert eerst met [een korte proef](ai-beest/references/praktijk.md) of je eigen model het verschil begrijpt tussen iets vragen, uitleg willen en een opdracht intrekken. Dat kan per model verschillen. Bij twijfel kan de assistent doorvragen en een antwoord kan enkele seconden langer duren.

- **De juiste hulp bij de vraag.** Probeer een kort antwoord, een lastige planning en daarna weer een kort antwoord. De assistent controleert welk model het werk deed en hoeveel tijd het wisselen kostte.
- **Een antwoord dat je kunt gebruiken.** De assistent probeert onder meer rekenvragen, vertalingen met ‘niet’, code en gegevens uit een tekst met een misleidende zin.
- **Echt geopend?** Als je voor zichtbare pc-bediening kiest, telt de tekst ‘geopend’ alleen mee als het juiste venster en webadres zijn gecontroleerd. Zonder koppeling hoort de chat dat aan te geven. Je kiest zelf of de assistent de pc mag bedienen. Voor handelingen zoals software installeren is apart akkoord nodig. Bij “Open Wikipedia in een nieuw tabblad” controleert ze zowel de adresbalk als het aantal tabbladen. Bij een onduidelijke bestemming hoort de assistent om uitleg te vragen.

**De chat herkent mijn opdracht, maar mijn browser doet niets.** Vraag de assistent om de [browserproef](ai-beest/references/praktijk.md) te doen met je gewone chatinstellingen. Je kunt je chatgeheugen aan laten staan. De bijgewerkte uitbreiding kan een duidelijke browseropdracht alsnog aan Open WebUI doorgeven als het model alleen tekst geeft. Een al gestarte actie wordt daarbij niet herhaald. Werkt de chat op je telefoon, controleer dan ook het scherm van de gekoppelde pc.

## Wat zeg ik als de assistent me vragen stelt?

Je kunt bijvoorbeeld iets over je laptop vertellen.

> Ik wil in het Nederlands praten met mijn computer en vragen stellen over mijn eigen handleidingen. Ik heb een gewone laptop en wil nog genoeg ruimte overhouden voor mijn foto’s. Begin klein.

Of vertel wat voor resultaat je in gedachten hebt.

> Ik wil illustraties maken en soms een achtergrond uit een foto halen. Ik vind het prima als een mooie afbeelding wat langer duurt. Ik wil geen betaald abonnement voor de modellen.

Je mag altijd **‘Ik weet het niet, kijk jij even?’** antwoorden. De assistent bekijkt met jouw toestemming de computer en controleert wat er al is geïnstalleerd. Daarna krijg je een voorstel. Je kunt eerst alleen chat kiezen en later uitbreiden.

## Wat kan ik kiezen?

| Ik wil graag… | Bijvoorbeeld |
|---|---|
| Chatten en praten | Een korte vraag typen of inspreken en het antwoord horen. |
| Mijn documenten begrijpen | Een vraag stellen over een handleiding en de juiste pagina terugvinden. |
| Op internet zoeken | Twee producten vergelijken en de bronnen openen. |
| Iets creatiefs maken | Een afbeelding maken, een foto bewerken of eigen muziek bedenken. |
| Programmeren en ontwerpen | Een fout in code vinden, een 3D-onderdeel tekenen of een klein spel maken. |
| Mijn computer laten bedienen | Een programma openen en een proefzin typen. Dit vraagt apart toestemming. |

Niet elke computer kan alles even goed. Een klein model kan bijvoorbeeld veel sneller reageren tijdens een gesprek. Voor een lastige puzzel kan een groter model de extra wachttijd waard zijn. De assistent vergelijkt wat haalbaar is en laat zien wat echt is getest. Een deel van de uitgebreidere pc-bediening is voor Windows geschreven.

## Wanneer is het klaar?

Vraag de assistent de chatpagina te openen en je het adres te geven. Probeer meteen iets waar je de AI voor wilde gebruiken. Heb je voor spraak gekozen? Spreek twee vragen achter elkaar in en luister of je beide antwoorden hoort. Wil je met je eigen documenten werken? Probeer eerst een document waarvan je het antwoord al weet.

**Bewaar het adres van Open WebUI bij je favorieten.** De volgende keer kun je daar direct naartoe zodra de lokale diensten draaien.

## Veelgestelde vragen

**Wat is een skill?**

Een handleiding met hulpmiddelen die Codex of Claude Code kan gebruiken om het werk voor je te doen. Je kunt hem direct vanuit de gedownloade map gebruiken.

**Moet ik betalen?**

Je kunt kiezen voor lokaal draaiende modellen zonder kosten per bericht. Voor Codex of Claude Code zelf kunnen kosten gelden. Modellen kunnen meerdere gigabytes per stuk innemen. Je ziet vóór installatie hoeveel ruimte je ongeveer nodig hebt.

**Blijft alles op mijn computer?**

Je kunt de modellen lokaal laten werken. Bij de installatie gelden de privacy-instellingen van Codex of Claude Code. Voor online zoeken gaan zoekvragen naar een zoekdienst. Bespreek het als je na de installatie helemaal offline wilt werken. Plak geen wachtwoorden of geheime sleutels in de chat.

**Ik heb al Open WebUI of een aparte server. Kan dat ook?**

Ja. Vertel waar Open WebUI draait en welke computer de modellen moet uitvoeren. Laat eerst een herstelkopie maken voordat je iets aan een bestaande installatie verandert.

**Ik wil liever eerst aanklikken wat ik wil. Hoe doe ik dat?**

[Download de ZIP](https://github.com/jeffreymooiweer/ai-beest/archive/refs/heads/main.zip), pak hem helemaal uit en dubbelklik op `START-HIER.html`. Je kunt daar je keuzes bewaren. Volg daarna de stappen op die pagina.

<details>
<summary>Bekijk een voorbeeld van het keuzescherm</summary>

![Keuzescherm met het voorbeeld Studie, vier geselecteerde functies en de knop Bewaar profiel.json](docs/keuzescherm.png)

</details>

**De chat krijgt de link niet open. Wat nu?**

Gebruik dezelfde [ZIP](https://github.com/jeffreymooiweer/ai-beest/archive/refs/heads/main.zip). Open de uitgepakte map met `START-HIER.html` in Codex of Claude Code en plak het volgende bericht.

```text
Gebruik de skill in ai-beest/SKILL.md vanuit deze map.
Neem mijn profiel.json mee als ik dat heb opgeslagen.
Stel me één vraag tegelijk en maak een plan voor mijn computer.
Installeer en test de gekozen functies na mijn akkoord.
```

---

### Voor wie onder de motorkap wil kijken

[De skill](ai-beest/SKILL.md) · [Installatie](ai-beest/references/installeren.md) · [Alle functies](ai-beest/references/modules.md) · [Modellen](ai-beest/references/modellen.md) · [Prestaties meten](ai-beest/references/meten.md) · [Bronsjablonen](ai-beest/references/broncode.md)

De 108 fasen vormen een keuzelijst. De installatie gebruikt alleen de onderdelen die bij jouw wensen en computer passen. In de repository zitten ook 116 aanpasbare bronsjablonen. Grote modellen, externe programma’s en stemmen worden apart opgehaald als je ervoor kiest en de licentie dat toelaat. Je profiel, aanmeldingen en chatgeschiedenis horen buiten deze openbare map. De pakkettest gebruikt gesimuleerde systemen. De [praktijkproef](ai-beest/references/praktijk.md) helpt de assistent jouw eigen installatie te beoordelen. Een goede uitslag op één computer voorspelt de uitslag op een andere computer niet.
