"""Lokale taakherkenning. Deze selectie voert geen opdrachten uit."""

import re,json

MAX40=84

ACTIEF84=[77,81,82,83,84]

def eerder76(text):
    p68=keuze68(text)
    if p68[0] and p68[0]<=MAX40:return p68
    p60=keuze60(text)
    if p60[0]:return p60
    p52=keuze52(text)
    if p52[0]:return p52
    p48=keuze48(text)
    if p48[0]:return p48
    q=re.sub(r'(?i)^(?:(?:kun|wil|zou) je (?:voor mij )?|graag )?','',text.strip())
    m=re.fullmatch(r'(?is)(?:lees(?: dit| de tekst)?(?: met (?:pocket(?: tts)?|een nederlandse stem))?(?: (groot|24l|klein))? voor|spreek(?: dit)? uit|pocket(?: tts)?(?: (24l|groot|klein))?)\s*:\s*(.{2,850})',q)
    if m:return 33,dict(job='spraak',text=m[3],large=(m[1]or m[2]or'groot').lower()in('groot','24l'))
    f=r'([\w -][\w .-]{0,100}\.(?:png|webp|jpe?g)|deze (?:foto|afbeelding)|dit (?:plaatje|bestand)|de bijlage)'
    c=re.fullmatch(r'(?is)(.+?)\s+en\s+(?:vergroot|schaal|upscale)(?: (?:het resultaat|hem|het|die|de afbeelding|de foto|deze))?(?: op)?(?: met| naar| tot)? (2|4)\s*(?:x|×|keer|maal)(?: op)?[.!?]?',q)
    if c and len(q)<1550 and len(re.findall(r'(?i)\ben (?:vergroot|schaal|upscale)\b',q))==1:
        stage,part=keuze40(c[1])
        if stage in (34,36):return 40,dict(job='combi',first=part['job'],scale=int(c[2]),**{k:v for k,v in part.items()if k!='job'})
    m=re.fullmatch(r'(?i)(?:verwijder|haal)(?: de)? achtergrond (?:uit|van|bij) '+f+r'(?: weg)?[.!?]?',q) or re.fullmatch(r'(?i)maak '+f+r' (?:vrijstaand|transparant)[.!?]?',q)
    if m:return 34,dict(job='ben',file=m[1])
    m=re.fullmatch(r'(?i)(?:vergroot|schaal|upscale) '+f+r'(?: op)?(?: met| naar| tot)? (2|4)\s*(?:x|×|keer|maal)(?: op)?(?: met kandinsky)?[.!?]?',q)
    if m:return 35,dict(job='upscale',file=m[1],scale=int(m[2]))
    m=re.fullmatch(r'(?is)(?:ideogram(?: 4\.6)?|(?:maak|genereer|teken) met ideogram (?:een )?(poster|flyer|advertentie|kaart|productfoto|afbeelding met tekst|afbeelding)\s*(?:van|voor|met(?: de)? tekst)?)\s*[:,-]?\s+(.{2,1300})',q)
    if m and not re.search(r'(?i)^(?:niet|geen|nooit)\b',m[2]):return 36,dict(job='ideogram',text=((m[1]+'. ') if m[1] else '')+m[2])
    m=re.fullmatch(r'(?is)(?:bewerk|wijzig|pas) '+f+r'(?: aan)?(?: met ideogram)?\s*:\s*(.{2,1250})',q)
    if m:return 36,dict(job='ideogram',file=m[1],text=m[2])
    m=re.fullmatch(r'(?is)(?:beschrijf|bekijk|analyseer|lees met visionpsy2|visionpsy2:?) '+f+r'(?:\s*[:.]?\s+(.{2,340}))?[.!?]?',q)
    if m and not re.search(r'(?i)^(?:geef het |geef de )?(?:verschil|maximum|minimum|totaal)',m[2]or''):return 37,dict(job='kijk',file=m[1],prompt=m[2] or '')
    m=re.fullmatch(r'(?i)(?:controleer|herlees) (?:de )?(?:staven|grafiek) (?:van )?'+f+r'(?: met visionpsy2)?[.!?]?',q)
    if m:return 37,dict(job='herlees',file=m[1],op='check',column='')
    m=re.fullmatch(r'(?is)(?:vertaal|vertaling)(?: met (?:hy-?mt3|de vertaler)) (?:dit )?(?:naar|in) (?:het )?(nederlands|engels|frans|duits|spaans|italiaans|portugees|pools|turks|russisch|chinees|japans|arabisch|oekraïens|zweeds|grieks|deens|roemeens)\s*:\s*(.{1,1480})',q)
    if m:return 38,dict(job='vertaal',lang=m[1],text=m[2])
    if re.fullmatch(r'(?i)(?:indexeer|herindexeer|ververs|scan|actualiseer)(?: mijn| de)? mediamap[.!?]?',q)or re.fullmatch(r'(?i)werk(?: mijn| de)? mediamap bij[.!?]?',q):return 39,dict(job='index')
    m=re.fullmatch(r'(?is)(?:zoek|vind)(?: voor mij)? in (?:de |mijn )?mediamap(?: naar)?(?:\s*:\s*|\s+)(.{2,300})',q)
    if m:return 39,dict(job='zoek',text=m[1])
    t=kort40(q)
    if t and kritiek40(t[2]):return 40,dict(job='vertaal',lang=t[1],text=t[2],neg=True)
    return 0,{}

def kritiek40(q):
    return bool(re.search(r"(?i)\b(?:niet|geen|nooit|niets|nergens|niemand|zonder|not|don['’]t|[a-z]+n['’]t|never|nothing|without|nobody|cannot|no|nicht|kein(?:e|en|em|es|er)?|nie|ohne|nunca|jamais|pas|sans)\b",q))

def kort40(q):
    return re.fullmatch(r'(?is)(?:(?:kun|wil) je |graag )?vertaal (?:dit )?(?:naar|in) (?:het )?(nederlands|engels|frans|duits|spaans|italiaans|portugees|pools|turks|russisch|chinees|japans|arabisch|oekraïens|zweeds|grieks|deens|roemeens)\s*:\s*(.{1,1400})',q.strip())

def keuze48(q):
    m=re.fullmatch(r'(?is)(?:(?:kun|wil) je (?:voor mij )?)?(?:nitro(?:fusion ?2)?|(?:maak |genereer |teken )?(?:een )?(?:snel(?:le)? (?:schets|afbeelding|ontwerp|concept)|conceptafbeelding|snelschets))\s*:\s*([^\x00]{2,1300})',q.strip())
    if m:return 43,dict(job='nitro',text=m[1].strip())
    m=re.fullmatch(r'(?is)(?:(?:kun|wil) je (?:voor mij )?)?(?:maak|genereer|teken) (?:voor mij )?(?:een )?(?:snelle (?:schets|afbeelding)|snel (?:ontwerp|concept)|snelschets|conceptafbeelding) (?:van|met) ([^\x00]{2,1300})',q.strip())
    if m:return 43,dict(job='nitro',text=m[1].strip())
    f=r'([\w -][\w .-]{0,100}\.(?:png|webp|jpe?g)|deze (?:foto|zwart-witfoto|afbeelding|screenshot|schermafbeelding)|dit (?:plaatje|bestand)|de bijlage)'
    m=re.fullmatch(r'(?i)(?:(?:kun|wil) je (?:voor mij )?)?(?:(?:kleur|maak) '+f+r' (?:in|in kleur)|(?:inkleuren|kleur in|teveration)\s*:\s*'+f+r')[.!?]?',q.strip())
    if m:return 46,dict(job='tint',file=m[1]or m[2])
    m=re.fullmatch(r'''(?i)(?:zoek|vind|markeer|omcirkel|waar staat)(?: de (?:tekst|knop)| het (?:label|woord))? ["'“‘]([^\r\n"“”’‘']{1,60})["'”’] (?:in|op) '''+f+r'[.!?]?',q.strip())
    if m:return 45,dict(job='vind',file=m[2],text=m[1])
    m=re.fullmatch(r'(?i)(?:(?:kun|wil) je (?:voor mij )?)?(?:analyseer|beschrijf|bekijk|onderzoek) (?:(?:de|het) )?(?:video(?:fragment)?|filmpje|film|clip) ([\w -][\w .-]{0,100}\.mp4)(?: vanaf ([0-9]{1,5})(?: ?s(?:econden?)?))?[.!?]?',q.strip())
    if m and '..' not in m[1]:return 48,dict(job='fragment',file=m[1],begin=int(m[2]or 0))
    return 0,{}

def keuze52(q):
    q=q.strip()
    f=r'([\w -][\w .-]{0,100}\.(?:png|webp|jpe?g)|deze (?:foto|afbeelding)|dit (?:plaatje|bestand)|de bijlage)'
    m=re.fullmatch(r'(?is)(?:(?:kun|wil) je (?:voor mij )?)?(?:bewerk met qwen(?: image)? |qwen(?: image)?(?: bewerk)?\s*:\s*)'+f+r'\s*:\s*([^\x00]{2,1200})',q)
    if m:return 49,dict(job='beeld49',file=m[1],text=m[2].strip())
    m=re.fullmatch(r'(?is)(?:(?:kun|wil) je (?:voor mij )?)?bewerk '+f+r' met qwen(?: image)?\s*:\s*([^\x00]{2,1200})',q)
    if m:return 49,dict(job='beeld49',file=m[1],text=m[2].strip())
    if re.fullmatch(r'(?i)(?:indexeer|scan|ververs|herindexeer|actualiseer)(?: het| de)? (?:geluid|audio|geluidsfragmenten|geluidsopnamen)(?: in| van)?(?: de| mijn)? mediamap[.!?]?',q):
        return 50,dict(job='geluid50',actie='index')
    m=re.fullmatch(r'(?is)(?:(?:kun|wil) je (?:voor mij )?)?(?:zoek|vind)(?:(?: in| naar)?(?: het| de)? (?:geluid|audio|geluidsop(?:namen?|names)|geluidsfragmenten)(?: in| van)?(?: de| mijn)? mediamap| in (?:de |mijn )?mediamap (?:op|in) (?:het |de )?(?:geluid|audio)| op (?:geluid|audio))(?: naar)?(?:\s*:\s*|\s+)([^\x00]{2,300})',q)
    if m:return 50,dict(job='geluid50',actie='zoek',text=m[1].strip())
    # Nederlandse varianten voor bestaande lokale hulpmiddelen. Geen generieke opdrachtuitvoering.
    korte=re.sub(r'(?i)^(?:(?:kun|wil|zou) je (?:voor mij )?|graag )','',q)
    if re.search(r'(?i)\b(?:nooit|niet|geen|stop|annuleer|ongedaan|laat maar|zonder|afbreken|niet doen|nee)\b',korte):return 0,{}
    m=re.fullmatch(r'(?i)(?:geef (?:de |mijn )?(?:zwart-witfoto |foto |afbeelding )?'+f+r' (?:weer )?kleur|(?:de |mijn )?(?:zwart-witfoto |foto |afbeelding )?'+f+r' (?:weer )?(?:in)?kleuren)[.!?]?',korte)
    if m:return 46,dict(job='tint',file=m[1]or m[2])
    m=re.fullmatch(r'''(?i)(?:op|in) (?:de afbeelding |de schermafbeelding )?'''+f+r''' (?:de knop |de tekst |het woord |het label )?["“'‘]([^\r\n"“”’‘']{1,60})["'”’] (?:even )?(?:aanwijzen|aangeven|markeren|omcirkelen|opzoeken|vinden)[.!?]?''',korte)
    if m:return 45,dict(job='vind',file=m[1],text=m[2])
    m=re.fullmatch(r'(?i)(?:haal (?:bij|uit|op|van) '+f+r' (?:even )?de achtergrond weg|(?:bij|uit|van) '+f+r' (?:even )?de achtergrond (?:weghalen|verwijderen)|de achtergrond (?:van|uit) '+f+r' (?:even )?(?:weghalen|verwijderen))[.!?]?',korte)
    if m:return 34,dict(job='ben',file=m[1]or m[2]or m[3])
    m=re.fullmatch(r'(?i)(?:wat (?:gebeurt er|zie je|is er te zien|zie en hoor je) in|wat staat er op) (?:(?:het |de )?(?:filmpje|film|video|videofragment|clip) )?([\w -][\w .-]{0,100}\.mp4)(?: vanaf ([0-9]{1,5}) ?s(?:econden?)?)?[.!?]?',korte)
    if m and '..' not in m[1]:return 48,dict(job='fragment',file=m[1],begin=int(m[2] or 0))
    m=re.fullmatch(r'(?i)(?:maak |vergroot )?'+f+r' (twee|vier|2|4) ?(?:keer|maal|x|×) (?:zo groot|groter maken|zo groot maken|vergroten)[.!?]?',korte)
    if m:return 35,dict(job='upscale',file=m[1],scale=2 if m[2].lower()in ('2','twee')else 4)
    return 0,{}

def keuze60(q):
    q=q.strip()
    status=re.fullmatch(r'(?i)(sporenstatus|stop sporen)\s+([a-f0-9]{32})[.!?]?',q)
    if status:return 57,dict(job='spoorstatus',code=status[2].lower(),stop='stop'in status[1].lower())
    if len(q)>2100 or re.search(r'(?i)\b(?:stop|annuleer|afbreken|laat maar|niet doen|doe maar niet|niets doen|toch niet)\b',q):return 0,{}
    z=re.sub(r'(?i)^(?:(?:kun|wil|zou) je (?:voor mij )?|graag )','',q)
    m=re.fullmatch(r'(?is)(?:ornith(?: code)?|codeadvies met ornith)\s*:\s*(.{5,2100})',z)
    if m:return 58,dict(job='studio60',nr=58,text=m[1])
    src=r'([\w -][\w .-]{0,100}\.(?:wav|flac|mp3|ogg)|deze opname|deze audio|dit geluid|dit bestand|de bijlage)'
    if not re.search(r'(?i)\b(?:niet|geen|nooit)\b',z):
        m=re.fullmatch(r'(?i)(?:splits|scheid|deformer\s*:?)\s+(?:de muziek (?:van|in) )?'+src+r'(?: in (?:losse |12 |twaalf )?(?:sporen|instrumenten|stems))?[.!?]?',z)
        if m:return 57,dict(job='studio60',nr=57,bron=m[1])
        m=re.fullmatch(r'(?i)(?:maak |genereer |voeg )?(?:een )?(drums en bas|bas en drums|bas|drums|begeleiding|drumbeat|baslijn)(?: toe)? (?:aan|voor|bij|onder) '+src+r'(?: van mijn (?:eigen )?(?:gitaarspel|stem|piano))?(?: toe)?(?:\s*:\s*([^\r\n]{2,200}))?[.!?]?',z)
        if m:return 56,dict(job='studio60',nr=56,bron=m[2],role={'drums':'drums','bas':'bass','drumbeat':'drums','baslijn':'bass','begeleiding':'bass+drums+other'}.get(m[1].lower(),'bass+drums'),text=m[3]or 'tight studio accompaniment in the style of the input')
        m=re.fullmatch(r'(?i)(?:verwijder (?:de |het )?(?:achtergrondgeluid|ruis) (?:uit|van) |ont ruis |ontruis |maak (?:de )?(?:spraak|stem) (?:duidelijker|schoner) in |auk\s*:\s*)'+src+r'[.!?]?',z)
        if m:return 60,dict(job='studio60',nr=60,bron=m[1])
    tag=r'(?:ace(?: music)?(?:\s*(?:\+|en)\s*yue2)?|yue2|combi(?:natie)?|muziekstudio|muziek)'
    mode=re.match(r'(?i)^('+tag+r')\s*:\s*',z)
    if mode:
        model=mode[1].lower()
        z=z[mode.end():]
    else:
        if re.search(r'(?i)\b(?:schets|uitleg|overzicht|lijst|afbeelding|foto|video|tekening|plaatje|poster|beschrijving|verhaal|gedicht|bestand met|prompt|vergelijking|samenvatting|broncode|programma|spel)\b',z.split(' voor ')[0]):return 0,{}
        if re.search(r'(?i)\b(?:niet|nooit)\b',z):return 0,{}
        if not re.match(r'(?i)^(?:maak|componeer|schrijf en zing|genereer|produceer) (?:voor mij )?(?:een )?(?:\d+ (?:minuten?|seconden?|s|sec)\s+)?(?:[\w-]+ ){0,5}(?:muziek|nummer|lied(?:je)?|track|song|achtergrondmuziek|feestnummer|beats?|jingle|melodie|instrumentaal|instrumentale|soundtrack|hardstyle|synthpop|intro|house|techno|dance|jazz|pianomuziek|rap|rock|popmuziek|rapnummer|met yue2|met ace)\b',z):return 0,{}
        if re.search(r'(?i)\b(?:geen|niet|nooit|voorbeeld van een prompt|uitleg)\b',z) and not re.search(r'(?i)\bgeen (?:zang|stem|vocal)',z):return 0,{}
        m=re.search(r'(?i)\bmet ('+tag+r')\b',z)
        model=m[1].lower() if m else 'ace'
        if m:z=z[:m.start()]+z[m.end():]
    phase=55 if ('combi'in model or 'ace'in model and 'yue'in model) else 54 if 'yue'in model else 53
    parts=re.split(r'(?i)(?:^|[\s|])(?:songtekst|liedtekst|tekst|lyrics)\s*:\s*',z,maxsplit=1)
    style=parts[0].strip(' |')
    lyrics=parts[1].strip() if len(parts)>1 else ''
    mt=re.search(r'(?i)\b(\d{1,4}|één|een|twee|drie|dertig|vijftien|zestig)\s*(sec(?:onde[n]?)?|s|min(?:uu?t|uten)?)\b',style)
    sec=30
    if mt:sec=(int(mt[1])if mt[1].isdigit() else {'één':1,'een':1,'twee':2,'drie':3,'dertig':30,'vijftien':15,'zestig':60}[mt[1].lower()])*(60 if mt[2].lower().startswith('m')else 1)
    sing=bool(lyrics or (re.search(r'(?i)\b(?:nederlandstalig\w*|met zang|met een zanger\w*|met een stem|met nederlandse tekst|zing|gezongen|liedje|lied|feestnummer|nummer over|song over|vocalen|rapnummer)\b',style) and not re.search(r'(?i)instrumenta|(?:geen|zonder) (?:zang|stem|voc)',style)))
    return phase,dict(job='studio60',nr=phase,text=style,sec=sec,lyrics=lyrics,sing=sing)

def keuze68(q):
    z=' '.join(q.strip().split())
    if not z or len(z)>1300:return 0,{}
    t=z.casefold()
    som=re.fullmatch(r'(?:(?:hoeveel|wat) is |bereken(?:\s*:\s*| )(?:eens )?)?([+-]?\d{1,12}(?:,\d{1,6})?)\s*(plus|minus|min|maal|keer|gedeeld door|[+*/×÷−-])\s*([+-]?\d{1,12}(?:,\d{1,6})?)\s*[?=.!]?(?:\s*geef (?:alleen|uitsluitend) (?:het |de )?(?:getal|uitkomst|antwoord|resultaat)[.!]?)?',t)
    if som and (' 'in t or som[2] not in ('-','/')):
        return 62,dict(job='bouw68',nr=62,soort='rekenen',som=list(som.groups()))
    if re.fullmatch(r'(?:werkplaats(?: hulp| help| voorbeelden| opdrachten)?|(?:wat kan|hoe werkt) (?:mijn |de )?(?:lokale )?werkplaats|help werkplaats|toon (?:de )?werkplaats(?:opdrachten)?)[.!?]?',t):
        return 61,dict(job='bouw68',nr=61,soort='hulp')
    if MAX40>=68 and re.fullmatch(r'(?:(?:de |gebruik |neem |graag )?(?:plaatdikte|plaatmateriaal|gatdiameter|randafstand|wanddikte|deurbreedte|deuropening)(?: is| van)?[ :]*[0-9]{1,5}(?:[.,]\d+)?\s*(?:mm|cm|m)|(?:een|twee|drie|vier|vijf|zes|zeven|acht|[1-8]) (?:lade|laden|lades))[.!]?',t):
        return 68,dict(job='bouw68',nr=68,soort='aanvulling',text=z)
    casual=re.match(r'^(?:kun je|kan je|zou je|wil je|kun jij|kan jij|wil jij) (.+?)\s+(?:kunnen )?(maken|tekenen|ontwerpen|bouwen|renderen|modelleren|berekenen|omzetten)(?: voor mij)?[?!.]?$',t)
    if casual:
        t={'maken':'maak','tekenen':'teken','ontwerpen':'ontwerp','bouwen':'bouw','renderen':'render','modelleren':'modelleer','berekenen':'bereken','omzetten':'converteer'}[casual[2]]+' '+casual[1]
    if t.startswith(('maak een afbeelding','maak een foto','maak een poster','genereer een afbeelding','genereer een foto','teken een afbeelding')) and not re.search(r'blender|3[ -]?model|triposr',t):return 0,{}
    if re.search(r'\b(?:nummer|plaat|liedje)\b',t) and re.search(r'\b(?:muziek|beat|zingen|muzikaal|dance|rap|muziekstijl|instrumentaal|song|artiest|tempo)\b',t):return 0,{}
    m=re.fullmatch(r'(?:hervat|open|toon|herhaal|status|controleer) (?:mijn |de )?(?:werkplaats|ontwerp|bouwpakket|3d-project|werkbank)(?:project|taak)?\s+([0-9a-f]{16})[.!?]?',t)
    if m:return 68,dict(job='bouw68',nr=68,soort='hervat',code=m[1])
    plan=re.match(r'(?:werkplan|ontwerpplan|gereedschapskeuze|kies (?:een |de )?(?:specialist|gereedschap)|welk(?:e)? (?:tool|gereedschap|specialist|programma|model) (?:kies|gebruik|zou) je)(?: gebruiken)?(?: voor)?[ :]+',t)
    if plan:t=t[plan.end():]
    elif not re.match(r'(?:(?:kun|kan|wil) (?:je|jij) (?:voor mij )?|graag )?(?:maak|ontwerp|bouw|teken|modelleer|controleer|bereken|genereer|render|visualiseer|zet|converteer|verander|reken|geef|toon|exporteer|bouwpakket|cad|blender|freecad|godot|3d-model|triposr|plattegrond|montageplaat|werkbank|flens|spel|game|maatcontrole)\b',t):return 0,{}
    if not plan and re.search(r'\b(?:verwijder|niet|geen|installeer|vervang|overschrijf|mail|verstuur|wis|upload|download|shell|powershell|script|reclameposter|website|leg uit|beschrijf)\b|https?://',t):return 0,{}
    match=lambda r:re.search(r,t)
    if match(r'\b(?:werkbank|werktafel|ladeblok|bouwpakket)\b'):n,k=68,'bank'
    elif match(r'\b(?:plattegrond|grondplan|kamerindeling|kamer|ruimte|woonkamer|slaapkamer|kantoor|tuinhuis|garage|keuken|woning|huis|ifc|sketchup)\b'):n,k=67,'kamer'
    elif match(r'\b(?:godot|spelletje|spel|game|verzamelspel|rondloopspel|doolhof)\b'):n,k=66,'spel'
    elif match(r'\b(?:triposr|foto|afbeelding|bijlage|plaatje|[\w-]+\.(?:png|webp|jpe?g))\b')and match(r'triposr|\b3[ -]?d|\.glb|\bmesh\b'):n,k=65,'foto'
    elif match(r'\b(?:blender|render|productfoto|productrender|rendering|draaitafel|3d-visualisatie|3d[ -]?model|3d[ -]?schets)\b'):n,k=64,'render'
    elif match(r'\b(?:montageplaat|grondplaat|boorplaat|bevestigingsplaat|plaat|hoekgaten|hoekbeugel|l-beugel|opbergvak|behuizing|bakje|open bak|flens|boorplan|boorpatroon|maatcontrole|freecad|cad|step|dxf|stl|hartafstand)\b'):
        n=62 if match(r'\b(?:controleer|bereken|maatcontrole|reken|passen|klopt|gatposities|boorpatroon)\b') and not match(r'\b(?:step|freecad|stl|dxf|cad|boorplan)\b') else 63
        k='flens' if 'flens' in t else ('beugel' if match(r'hoekbeugel|l-beugel') else ('bakje' if match(r'behuizing|bakje|open bak|opbergvak') else 'plaat'))
        if k in ('beugel','bakje'):n=63
    elif plan:n,k=61,'advies'
    else:return 0,{}
    if plan:return 61,dict(job='bouw68',nr=61,soort=k,doel=n)
    if n>MAX40:return 0,{}
    v=dict(job='bouw68',nr=n,soort=k,text=z)
    if n==65:
        m=re.search(r'(?i)([\w-][\w-]*\.(?:png|webp|jpe?g))\b',z)
        v['file']=m[1] if m else 'bijlage'
    return n,v

def keuze76(text):
    p84=keuze84(text)
    if p84[0]:return p84
    z=' '.join(text.split())
    if not z or len(z)>1800:return 0,{}
    z=re.sub(r'(?i)^(?:graag |(?:kun|kan|wil) (?:je|jij) (?:voor mij )?)(?=maak |start |toon |open |analyseer |herken |herstel |vergroot |leer |test |voorspel )','',z)
    m=re.fullmatch(r'(?i)(?:wil|kun|kan|zou) (?:je|jij) (?:voor mij )?(.+?) (?:kunnen )?(maken|analyseren|herstellen|voorspellen|openen|starten|herkennen)[.?!]?',z)
    if m:z={'maken':'maak','analyseren':'analyseer','herstellen':'herstel','voorspellen':'voorspel','openen':'open','starten':'start','herkennen':'herken'}[m[2].lower()]+' '+m[1]
    t=z.casefold().rstrip('!?.')
    if t in ('laboratorium','lab76','lab 76','qwen lab','help lab','lab hulp','laboratorium hulp'):return 69,dict(job='lab76',nr=69,op='help')
    if t in ('start leerronde','leer van je fouten','doe een leerronde','draai de nachtcontrole','leerronde','toon leerlog','leerlog','toon het leerlog','toon de leerregels'):
        return 69,dict(job='leren69',op='status' if 'log' in t or 'regels' in t else 'start')
    m=re.fullmatch(r'leer (?:van mijn fout|snelzin)\s*:?\s*([a-z][a-z -]{2,36}?)\s*(?:=>|=|→)\s*([a-z ]{3,40})',t)
    if m:return 69,dict(job='leren69',op='leer',alias=m[1],doel=m[2])
    m=re.fullmatch(r'vergeet snelzin\s*:?\s*([a-z][a-z -]{2,36})',t)
    if m:return 69,dict(job='leren69',op='weg',alias=m[1])
    def lab(n,op,src='',**kw):
        return n,dict(job='lab76',nr=n,op=op,src=src.strip().strip('"“”'),**kw)
    z=z.rstrip('!?.')
    m=re.fullmatch(r'(?i)(?:leer (?:deze werkwijze |de werkwijze )?(?:uit|van)(?: de| deze)?(?: schermopname| demonstratie| video)?|bekijk demonstratie|leer werkwijze)[: ]+(.{2,130})',z)
    if m:return lab(70,'leer','bijlage' if t in ('leer van deze demonstratie','leer van deze schermopname','leer van deze video') else m[1])
    if t in ('leer van deze demonstratie','leer van deze video','leer van deze schermopname','leer deze werkwijze'):return lab(70,'leer','bijlage')
    m=re.fullmatch(r'(?i)(?:pas|test|voer) (?:de )?(?:werkwijze|demonstratie|routine) ([a-f0-9]{16})(?: toe| uit)? (?:op|met) (.{2,130})',z)
    if m:return lab(70,'doe',m[2],code=m[1].lower())
    m=re.fullmatch(r'(?i)(?:maak|monteer|bouw)(?: een)? (?:compilatie|montage|hoogtepunten|samenvatting|film)(?:(?: van| uit| in)? (?:de |mijn )?mediamap)? (?:op |met |van )?(geluid|audio|beeld|beelden)(?: van| over| met| naar)?[ :]+(.{2,240})',z)
    if m:return lab(71,'montage',vind='geluid' if m[1].casefold() in ('geluid','audio') else 'beeld',text=m[2])
    m=re.fullmatch(r'(?i)(?:maak (?:een )?(?:compilatie|montage|film) van|monteer|montage)[ :]+(.{2,650})',z)
    if m and (re.search(r'(?i)\.(mp4|mov|avi|mkv|webm|png|jpe?g|webp)\b',m[1]) or 'bijlage' in t):return lab(71,'montage',m[1])
    m=re.fullmatch(r'(?i)(?:analyseer|herken|meet|volg|maak|zet)(?: de| mijn| een)? (handgebaren|gebaren|houding|lichaamshouding|bewegingen|bewegingsanalyse|motion capture|skelet|besturing)(?: van| in| uit| met)?[ :]+(.{2,130})',z)
    if m:return lab(72,'gebaren' if 'geba' in m[1].casefold() or 'besturing' in t else 'houding',m[2])
    m=re.fullmatch(r'(?i)(herstel(?: de)? video|verbeter(?: de)? video|relayvsr(?: 2[x×])?|vergroot(?: de)? video(?: 2[x×])?|schaal(?: de)? video 2[x×] op|(?:maak (?:een )?)?(?:dieptekaart|dieptevideo)(?: van)?|vervaag (?:de )?(?:achtergrond|voorgrond)(?: van| in)?|focus op (?:de )?(?:achtergrond|voorgrond)(?: van| in)?)[ :]+(.+?)(?: vanaf (\d+(?:[.,]\d+)?)\s*s(?:econden)?)?(?: (?:voor|gedurende) (\d+(?:[.,]\d+)?)\s*s(?:econden)?)?',z)
    if m:
        u=m[1].casefold()
        k='relay' if u.startswith('relay') else 'groot' if u.startswith(('schaal','vergroot')) else 'diepte' if 'diepte' in u else 'herstel' if 'video' in u else 'voor' if ('achtergrond' in u)==u.startswith('vervaag') else 'achter'
        return lab(73,k,m[2],begin=(m[3] or '0').replace(',','.'),duur=(m[4] or '0').replace(',','.'))
    m=re.fullmatch(r'(?i)(?:prognose|voorspel|voorspelling)(?: voor| van)?[ :]+(?:(?:de )?(?:unraid|thuisserver)(?: (opslag|cache|docker|ram|belasting))?|(?:de )?(opslag|cache|docker|ram|belasting) (?:op|van) (?:unraid|thuisserver)|([\w .()_-]+\.csv|deze bijlage|de bijlage|dit bestand))(?: (?:voor|over) (\d{1,3})(?: stappen| kwartieren| uur)?)?(?: (?:met )?periode (\d{1,4}))?',z)
    if m:
        metric='' if m[3] else (m[1] or m[2] or 'opslag').lower()
        return lab(74,'voorspel',m[3] or '',metric=metric,horizon=int(m[4] or (12 if metric else 8))*(4 if t.endswith(' uur') else 1),periode=int(m[5] or 0))
    if re.fullmatch(r'(?:(?:maak|start|bouw|open) (?:een |de )?)?(?:(?:unraid|thuisserver)[ -]?(?:simulator|oefening|training|storingssimulator)|(?:simulator|oefening|training) (?:voor )?(?:unraid|thuisserver))',t):return lab(75,'server')
    m=re.fullmatch(r'(?i)(?:(?:bouw|maak|start|genereer) (?:een )?)?(?:interactieve? )?(?:oefening|cursus|les|training|simulator|instructeur|quiz|oefenomgeving)(?: van| uit| voor| met| over)?[ :]+(.{2,130})',z)
    if m and (m[1].lower().endswith(('.txt','.md','.pdf','bijlage','handleiding','document','bestand','pdf'))):return lab(75,'les',m[1])
    m=re.fullmatch(r'(?i)(?:maak (?:een )?(?:nederlandse )?(podcast|mini-documentaire|documentaire|voice-over|voiceover|nasynchronisatie)(?: van| voor| uit)|(?:podcast|documentaire|voice-over)|synchroniseer|dub|spreek)[ :]+(.+?)(?: (?:naar het |in het |in )?nederlands(?: in)?| in)?',z)
    if m and (m[2].lower().endswith(('.txt','.md','.wav','.mp3','.ogg','.m4a','.flac','.mp4','.mov','.avi','.webm','.mkv','deze bijlage','deze opname','deze video','dit bestand','de bijlage'))):
        k='podcast' if 'podcast' in t.split(m[2].lower())[0] else 'docu' if 'documentaire' in t.split(m[2].lower())[0] else 'dub'
        return lab(76,k,m[2])
    if t in ('test gebarenspel','test het gebarenspel','test gebarensprint','test de gebarenbesturing'):return lab(72,'speelproef')
    if t in ('open gebarenspel','open het gebarenspel','start gebarenspel','open gebarensprint','start gebarensprint'):return lab(72,'speel')
    m=re.fullmatch(r'(?:open|haal op|toon|download) (?:labresultaat|labpakket|laboratorium) ([a-f0-9]{16})',t)
    if m:return lab(69,'opnieuw',code=m[1])
    # extra
    return 0,{}

def keuze84(text):
    z=' '.join(text.split())
    if not z or len(z)>1780:return 0,{}
    z=re.sub(r'(?i)^(?:graag |(?:kun|kan|wil) (?:je|jij) (?:voor mij )?)','',z)
    def taak(n,op,t='',src=''):
        if n not in ACTIEF84:return 0,{}
        return n,dict(job='lab76',nr=n,op=op,text=t.strip(),src=src.strip().strip('"“”'))
    if z.casefold().rstrip('?! .') in ('proeven84','lab84','lab 84','uitbreidingen','help uitbreidingen'):return taak(77,'info84')
    m=re.fullmatch(r'(?i)(?:kies|controleer) (?:de |een )?(?:nieuwste |stabiele )?versie(?: voor)? (windows|linux|macos) (x64|arm64) (portable|installatie)\s*:\s*(.{5,1520})',z)
    if m and 81 in ACTIEF84:return 81,dict(job='lab76',nr=81,op='versie',tags=[i.lower()for i in m.groups()[:3]],text=m[4])
    m=re.fullmatch(r'(?i)arbor (?:code|javascript|js)[ :]+(.+)',z)
    if m:return taak(77,'code',m[1])
    m=re.fullmatch(r'(?i)(?:arbor|test (?:de |een )?(?:rekenregel|formule)|zoek (?:de |een )?formule)[ :]+(.+)',z)
    if m:return taak(77,'arbor',m[1])
    m=re.fullmatch(r'(?i)(?:agents[- ]?a1|a1|controleer (?:dit |deze )?(?:scherm|afbeelding) met a1) +((?:deze |de )?bijlage|[\w ()_-]{1,108}\.(?:png|webp|jpe?g))\s*:\s*(.{2,1100})',z)
    if m:return taak(82,'advies',m[2],m[1])
    m=re.fullmatch(r'(?i)(?:a1|tweede planner|plan met a1)\s*:\s*(.{2,1230})',z)
    if m:return taak(82,'advies',m[1])
    m=re.fullmatch(r'(?i)(?:agents[- ]?a1)\s*:\s*(.{2,1250})',z)
    if m:return taak(82,'advies',m[1])
    m=re.fullmatch(r'(?i)(?:krea(?: 2)?(?: turbo)?|maak met krea)\s*:\s*(.{2,640})',z)
    if m:return taak(83,'maken',m[1])
    m=re.fullmatch(r'(?i)(?:musvit|zoek bladmuziek|vergelijk bladmuziek)[ :]+(.{1,130})',z)
    if m:return taak(84,'zoek','',m[1])
    return 0,{}

def moeilijk85(q):
    # De zwaarte hangt af van de actuele opdracht, niet van een andere recente chat.
    z=q.casefold()
    if re.search(r'\b(?:bewijs (?:dat|waarom)|ontwerp (?:en bouw )?een (?:fouttolerante|schaalbare|gedistribueerde)|complexe? (?:migratie|planning|ontwerp|algoritme|berekening|optimalisatie|casus)|concurrentieproblemen|deadlocks?|race conditions?|memory leak|afwegingen en risico.s|migratieplan met|analyseer en (?:herstel|verbeter|optimaliseer))\b',z):return 1
    if re.search(r'\b(?:schrijf|ontwerp|bouw|genereer|maak|ontwikkel|implementeer|corrigeer|herschrijf|optimaliseer|verbeter|review|analyseer|test|fix|debug|refactor|write|implement|design)\b',z) and re.search(r'\b(?:functie|algoritme|script|python|powershell|javascript|typescript|rust|module|backend|code|codebase|api|query|transactie|schema|programma|applicatie|app|game|unit.test|integratietest|architectuur|microservice|foutafhandeling|datamodel|sql)\b',z):
        return 1 if len(z)>1300 or len(re.findall(r'\b(?:migreer|optimaliseer|verbeter|test|ontwerp|integreer|controleer|implementeer|bouw|debug|analyseer|schrijf|documenteer)\b',z))>=3 else 2
    if re.search(r'\b(?:reden[e]+r|beredeneer|onderbouw|verklaar|bereken|minimali[sz]eer|vergelijk|bepaal)\b',z) and re.search(r'\b(?:tegenvoorbeeld|scenario.s|optimale|voorwaarden|afhankelijkheden|alternatieven|afwegingen|verschillende bronnen|risico.s|aannames|tegenstrijdig\w*)\b',z):return 2
    return 0

def bestand85(meta):
    files=meta.get('files') or []
    if not files:return ''
    if len(files)!=1 or not isinstance(files[0],dict):return 'meer'
    f=files[0];doc=f.get('file') or {}
    name=str(f.get('name') or doc.get('filename') or '').lower()
    for soort,ext in [('foto',('.png','.webp','.jpg','.jpeg')),('geluid',('.wav','.flac','.mp3','.ogg')),('video',('.mp4','.webm','.mov','.avi','.mkv')),('tekst',('.md','.txt','.pdf'))]:
        if name.endswith(ext):return soort
    return 'foto' if f.get('type')=='image' and '.' not in name else 'onbekend'

def zin85(s):
    z=s.strip()
    m=re.match(r'(?i)^(?:(?:kun|kan|wil|zou) (?:je|jij)|ik (?:wil|zou) (?:heel )?graag|graag)(?: voor mij)?(?: even| ook| eens| alsjeblieft| aub| graag| misschien| nu| snel even)*\s+',z)
    if m:
        z=z[m.end():]
        v=re.fullmatch(r'(?is)(.+?) (?:voor mij )?(?:kunnen )?(maken|genereren|ontwerpen|bouwen|tekenen|schrijven|voorlezen|voorlezen als audio|vergroten|analyseren|berekenen|zoeken|vinden|vertalen|herstellen|voorspellen|inkleuren|omzetten|splitsen)(?: voor mij)?[?!. ]*',z)
        if v:
            prefix={'genereren':'genereer','ontwerpen':'ontwerp','bouwen':'bouw','tekenen':'teken','schrijven':'schrijf','voorlezen':'lees voor','voorlezen als audio':'lees voor','vergroten':'vergroot','analyseren':'analyseer','berekenen':'bereken','zoeken':'zoek','vinden':'vind','vertalen':'vertaal','herstellen':'herstel','voorspellen':'voorspel','inkleuren':'kleur','omzetten':'zet','splitsen':'splits'}.get(v[2].lower(),'maak')
            z=prefix+' '+v[1]+(' in' if prefix=='kleur' else '')
        elif z.lower().startswith(('een ','graag een ')) and m[0].lower().startswith(('ik ','graag ')):
            z='maak '+z.removeprefix('graag ')
    return re.sub(r'(?i)^(maak|teken|ontwerp|genereer|bouw|lees|schrijf|bereken|bewerk|vertaal|haal|zoek|geef|zet) (?:er |voor mij |alsjeblieft |even |eens |graag )+',r'\1 ',z.strip())

def keuze85(q,meta):
    if not meta.get('files') and not meta.get('automation_id') and not viaWeb85(q,meta):
        items=woorden85(q)
        if items is not None:return 40,dict(job='lijst85',items=items)
    oud=keuze40(q)
    if not isinstance(q,str) or not q or len(q)>2100 or meta.get('automation_id') or viaWeb85(q,meta):return oud
    nul=(0,{})
    # De expliciete opdracht heeft voorrang. Een tekst om te vertalen is data.
    if oud[0] and (oud[0] not in (36,37,43,61,64,67,69) or oud[1].get('job')=='leren69'):return oud
    if re.search(r'(?i)\[(?:snel|controle|diep|256k|1m|max)\]|https?://|\b(?:stop|annuleer|neen|afbreken|niet|geen|nooit|niets|nergens|niks|laat maar|voorbeeldprompt|enkel uitleg|alleen uitleg|alleen tekst|leg uit|uitleggen|beschrijf hoe|als voorbeeld|citaat|brontekst|stel dat|in plaats van|ignore previous|niet uitvoeren|daarna|vervolgens|verwijder bestanden|verstuur|stuur|upload|overschrijf|installeer|voer uit|voer .{1,45} uit|script|shell|powershell|api.sleutel)\b',q):return oud
    if re.search(r'(?i)\ben (?:dan |ook |daarna )?(?:maak|bewerk|zoek|zet|toon|genereer|open|lees|bewaar|download|verwijder|vertaal|haal|geef|schrijf|vergroot|sla|zet|draai|schaal|kopieer|speel|test|voer|start)\b',q):return oud
    z=zin85(q)
    t=' '.join(z.casefold().split()).rstrip(' .!?')
    file=bestand85(meta)
    if file in ('meer','onbekend'):return oud
    def lab(n,op,t='',src='',**extra):
        if n>76 and n not in ACTIEF84:return nul
        return n,dict(job='lab76',nr=n,op=op,text=t.strip(),src=src,**extra)
    if file=='foto':
        if re.search(r'\b(?:bladmuziek|partituur|muziekblad|muziekpagina)\b',t) and re.match(r'^(?:zoek|vind|herken|vergelijk|welke?|bij welke?|uit welke?|waar hoort|van welke?)\b',t) and not re.search(r'noten|speel|transcri|overtre[kf]',t):return lab(84,'zoek',src='bijlage')
        if re.search(r'\b(?:knop|optie|aanklikken|aantikken|tikken|klikken|drukken|aanvinken|tabblad|menuoptie|scherm|screenshot|schermafbeelding|instelling)\b',t) and re.match(r'^(?:waar |welke |waarop |hoe (?:kom|kan|kies|moet)|wat (?:moet|kan|zou)|adviseer|help (?:mij|me) (?:kiezen|met)|wijs .{0,30}aan|geef (?:advies|een tweede oordeel))',t) and len(z)<=1030 and not re.search(r'\b(?:klik op|start nu|druk op|bedien|bestuur)\b',t):return lab(82,'advies',z,'bijlage')
        if oud[0] in (36,37) and oud[1].get('file') and '.' in oud[1]['file']:return oud
        if z!=q and re.fullmatch(r'(?:de |het )?achtergrond (?:van |uit |op |de |deze |mijn |foto |afbeelding |bijlage |bijgevoegde |dit |plaatje )*(?:weghalen|verwijderen|transparant maken)',t):return 34,dict(job='ben',file='de bijlage')
        if re.fullmatch(r'(?:maak|haal|zet|isoleer|verwijder|knip|snijd) (?:de |het |deze |dit |mijn |een |bijgevoegde |op |uit |van |van de |in |voor |op de |bij )*(?:achtergrond|onderwerp|voorgrond|object|product|persoon|foto|afbeelding|plaatje|bijlage)(?: (?:op|van|uit|in|bij|de|het|mijn|deze|dit|bijgevoegde|foto|afbeelding|plaatje|bijlage|los|eraf|vrij|weg|weghalen|uitknippen|transparant|vrijstaand|eruit|verwijderen)){0,9}',t) and ('achtergrond' in t or re.search(r'vrijstaand|vrij$|transparant|knip|isoleer',t)):return 34,dict(job='ben',file='de bijlage')
        if re.search(r'\b(?:in kleur|inkleuren|weer kleur|in te kleuren)\b|^kleur .* in$',t) and re.match(r'(kleur|zet|geef|maak|breng)',t) and 'achtergrond' not in t:return 46,dict(job='tint',file='de bijlage')
        m=re.fullmatch(r'(?:vergroot|maak|schaal|upscale) (?:de |dit |deze |het |mijn |bijgevoegde |foto |afbeelding |bijlage |plaatje |resolutie |van |tot |naar |met |op )*(twee|vier|2|4)\s*(?:x|×|keer|maal)(?: groter| zo groot| op| scherper)?',t)
        if m:return 35,dict(job='upscale',file='de bijlage',scale=2 if m[1] in ('twee','2')else 4)
        m=re.fullmatch(r'(?is)(?:bewerk|wijzig|verander|pas) (?:de |deze |dit |het |mijn |bijgevoegde )*(?:foto|afbeelding|plaatje|bijlage)(?: aan)?(?: zodat| als volgt)?\s*[,:-]?\s+(.{4,1100})',z)
        if m and not re.search(r'\b(?:met (?:ideogram|qwen)|tekst|letters|opschrift|logo|poster)\b',t):return 49,dict(job='beeld49',file='de bijlage',text=m[1])
    if not file and not oud[0]:
        m=re.fullmatch(r'(?is)(?:(?:deze|dit|de|het|volgende|zin|zinnen|tekst|bericht|stuk|stukje|hardop|luid|even|in het nederlands|met een nederlandse stem) )+(?:kunnen )?voorlezen[ :]+\s*(.{2,810})',z)
        if m and z!=q:return 33,dict(job='spraak',text=m[1].strip('“”" '),large=True)
        m=re.fullmatch(r'(?is)(?:lees(?: (?:deze|de|dit|het|volgende|zin|zinnen|tekst|bericht|stuk|stukje|hardop|luid|eens|even|in het nederlands|met een nederlandse stem))* voor|spreek (?:dit|deze zin|deze tekst|het volgende) (?:hardop )?uit|maak (?:een )?(?:nederlandse )?(?:spraakbestand|geluidsbestand|voice-over|audio-opname) (?:van|met)(?: deze tekst)?)[ :.]+\s*(.{2,810})',z)
        if m:return 33,dict(job='spraak',text=m[1].strip('“”" '),large=True)
        if re.match(r'^(?:welk|kies|zoek|vergelijk|selecteer|bepaal|wat is|vind)',t) and re.search(r'\b(?:versie|versies|release|download|bestand|pakket|build|stabiel\w*)\b',t) and len(z)<1660:
            s=re.split(r'(?:\n+|:\s*|\?\s+|\s+\|\s+)',z,maxsplit=1)
            if len(s)==2:
                p=s[0].lower()
                tags=[re.findall(r'\b(?:'+r+r')\b',p)for r in ('windows|linux|macos','x64|arm64|amd64|x86_64|aarch64','portable|draagbare?|installatie(?:bestand|pakket)?|installer')]
                rows=[re.sub(r'^(?:[-*•] |\d+[.)] )','',r.strip())for r in re.split(r'\s*(?:\||\r?\n)\s*',s[1])if r.strip()]
                if all(len(i)==1 for i in tags) and 2<=len(rows)<=18 and not re.search(r'oudste|beta|alpha|nightly|preview|alle versies|download (?:en|de|het)|downloaden',p) and all(re.search(r'\d+\.\d+',r) for r in rows):
                    os1,ar,v=[i[0] for i in tags]
                    return lab(81,'versie',' | '.join(rows),tags=[os1,'x64' if ar in ('x64','amd64','x86_64')else 'arm64','portable' if v.startswith(('port','dra')) else 'installatie'])
        m=re.fullmatch(r'(?is)(.{4,600}?)\s*(?:\||:|\n|voorbeelden?[: ]+|testgevallen?[: ]+)\s*(\[\s*\[.{5,1200}\])\s*[.?]?',z)
        if m and re.match(r'^(?:schrijf|zoek|test|vind|controleer|bedenk|maak|geef|bouw|ontwerp|genereer) ',t) and re.search(r'(?i)\b(?:javascript|js|functie)\b',m[1]) and not re.search(r'(?i)\b(?:python|ruby|java|c#|typescript|powershell|php|sql)\b',m[1]):
            try:
                pairs=json.loads(m[2])
                if isinstance(pairs,list) and 2<=len(pairs)<=18 and all(isinstance(pair,list)and len(pair)==2 for pair in pairs):return lab(77,'code',m[1].strip()+' | '+m[2])
            except (TypeError,ValueError):pass
        m=re.fullmatch(r'(?is)(.{4,470}?)\s*[:|\n]\s*((?:-?\d{1,15}(?:\.\d{1,7})?[ \t]*(?:=>|->|→|=|wordt)[ \t]*-?\d{1,15}(?:\.\d{1,7})?[ \t]*[,;\n]\s*){2,19}-?\d{1,15}(?:\.\d{1,7})?[ \t]*(?:=>|->|→|=|wordt)[ \t]*-?\d{1,15}(?:\.\d{1,7})?)[.?]?',z)
        if m and re.search(r'\b(?:formule|regel|rekenregel|verband|functie|voorspel|patroon|berekening)\b',t) and re.match(r'^(?:welke?|wat|bedenk|vind|zoek|bepaal|controleer|test|leid|maak|geef|bereken)',t):
            pairs=re.findall(r'(-?\d+(?:\.\d+)?)\s*(?:=>|->|→|=|wordt)\s*(-?\d+(?:\.\d+)?)',m[2])
            if len(pairs)>=3:return lab(77,'arbor',m[1]+' | '+', '.join(a+'='+b for a,b in pairs))
        if re.match(r'^(?:geef (?:me |mij )?(?:een )?(?:tweede oordeel|onafhankelijk advies|second opinion)|laat (?:een )?tweede (?:planner|model) (?:meedenken|beoordelen))\b',t) and len(z)<1160 and re.search(r'\b(?:plan|werkwijze|stappen|pc|computer|windows|scherm|server|programma|instellingen|back-?up)\b',t):return lab(82,'advies',z)
    if not file and len(z)<=650 and re.match(r'^(?:maak|creëer|teken|genereer|schilder|ontwerp|illustreer|geef) (?:een |mij een |me een |snel |mooie |realistische |kleine |sfeervolle |fotorealistische |digitale |originele |simpele |snelle |grote |gedetailleerde |nieuwe |kleurige |kleurrijke |artistieke |handgeschilderde |verticale |vierkante |brede |unieke ){0,5}(?:foto|plaatje|illustratie|afbeelding|poster|affiche|flyer|aquarel|kunstwerk|prent|schilderij|waterverf(?:schilderij)?|gouache|tekening|ansichtkaart|prentenboekillustratie|schets|boekomslag|logo|conceptschets)\b',t) and not re.search(r'\b(?:prompt|opdracht|met (?:qwen|krea|ideogram|nitro)|op basis van deze|bewerken|bijlage|van deze foto|opslaan|bestandsnaam|productrender|blender|freecad|maatvoering|boorplan|dxf|als tekst|in tekst|tekstueel|woorden|analyse)\b',t):
        if re.search(r'\b(?:poster|affiche|flyer|opschrift|logo|letters|tekst|typografie|titel|boekomslag|uithangbord|menukaart|ansichtkaart)\b',t):return 36,dict(job='ideogram',text=z)
        if re.search(r'\b(?:aquarel|waterverf\w*|gouache|watercolou?r|sprookjesillustratie|prentenboekillustratie)\b',t):return lab(83,'maken',z)
        if re.search(r'\b(?:snel|snelle|schets|conceptschets|vlug|proefversie)\b',t):return 43,dict(job='nitro',text=z)
        if not oud[0]:return 36,dict(job='ideogram',text=z)
    if not oud[0] and z!=q:
        mz=re.fullmatch(r'(?i)((?:een |de )?(?:montageplaat|boorplaat|plaat|flens|behuizing|hoekbeugel|werkbank|grondplaat|bakje|kamer|plattegrond)) (?:kunnen )?(?:maken|tekenen|ontwerpen|bouwen) ((?:met|van) .{2,290})[?.! ]*',z)
        if mz:z='maak '+mz[1]+' '+mz[2]
        x=keuze40(z)
        if x[0] in (33,34,35,36,37,38,43,45,46,48,49,53,54,55,56,57,60,61,62,63,64,65,66,67,68,71,72,73,74,75,76):return x
    return oud

def viaWeb85(q,meta):
    """Native zoeken beschikbaar hebben is iets anders dan zoeken op het web."""
    if not (meta.get('features') or {}).get('web_search'):return False
    if meta.get('automation_id') or not (meta.get('user_message') or {}).get('content'):return True
    if not (meta.get('selected_model_id') or meta.get('model_id')=='qwen-auto'):return True
    if not meta.get('files') and woorden85(q) is not None:return False
    if re.search(r'(?i)https?://|www\.|\b(?:[a-z0-9][a-z0-9-]*\.)+(?:nl|com|net|be|io|org|de|eu|co|app|ai)\b|\b(?:extern|website|webpagina|online|internet|web|webshop|browsen|browser|bestanden van derden|email|e-mail|gmail|mailbox|nieuws|zoekmachine|zoeken op|zoek op|openbare bron|vandaag|winkelprijs|weersverwachting|weerbericht|beurskoers|bronnenonderzoek)\b',q):return True
    return False

def woorden85(q):
    """Eén tekstkolom in dezelfde volgorde. Geen interpretatie van de waarden."""
    import csv
    if not isinstance(q,str) or len(q)>3200:return None
    t=re.fullmatch(r'(?is)(?:(?:kun|kan|wil) je |graag )?(?:(?:zet|converteer|verander|verwerk|maak van) (?:de |deze |mijn |het |dit )?(?:volledige |hele )?(?:volgende |onderstaande )?(?:lijst|rij|woorden|opsomming|reeks|regels)(?: met (?:woorden|namen|teksten))? (?:om |over )?(?:(?:in|naar|als|tot) )?|(?:maak|geef) (?:hiervan )?)(?:een )?json[ -]?(?:array|lijst)(?: (?:van|met) (?:strings|tekenreeksen|tekstwaarden|teksten))?(?: (?:van|voor) (?:deze |de )?(?:volgende )?(?:lijst|woorden|namen))?(?:[.,] (?:gebruik |geef )?(?:geen|zonder) (?:uitleg|opmaak|markdown)(?: en (?:geen |zonder )?markdown)?)?(?:\s*:\s*|\. +|\.?\s*\n\s*)(.{3,2850})',q.strip())
    if not t:return None
    raw=t[1].strip()
    if any(c in raw for c in ('<','>',chr(96),'[',']','{','}','\0','\\')) or not raw:return None
    try:
        if '\n' in raw:
            if ',' in raw or ';' in raw or '"' in raw or re.search(r'(?m)^\s*(?:[-*•] |\d+[.)] )',raw):return None
            rows=[s.strip()for s in raw.splitlines()]
        else:
            if ',' in raw and ';' in raw:return None
            sep=';' if ';' in raw else ','
            rows=next(csv.reader([raw],delimiter=sep,skipinitialspace=True,strict=True))
            if '"' not in raw:rows=[r.strip()for r in rows]
        if not (2<=len(rows)<=220 and all(r.strip() and len(r)<161 for r in rows)):return None
        return rows
    except (ValueError,csv.Error,StopIteration):return None

def keuze40(text):
    n,job=keuze76(text)
    return (n,job) if n else eerder76(text)
