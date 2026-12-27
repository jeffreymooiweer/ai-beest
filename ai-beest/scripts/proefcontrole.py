"""Offline controle van de gegenereerde filters. Geen netwerk, vensters of pc-opdrachten."""
import asyncio
import hashlib
import io
import itertools
import json
import math
import random
import sqlite3
import sys
import tempfile
import time
import types
from contextlib import closing,redirect_stdout
from pathlib import Path
from unittest.mock import patch

import bouw
import meet
import praktijk
import vergelijk


def eis(ok,naam):
    if not ok:raise AssertionError(naam)


def laad(bron):
    # Uitsluitend door deze generator uit eigen sjablonen gebouwde broncode.
    env={'__name__':'installatieproef'}
    exec(compile(bron,'installatieproef','exec'),env)
    return env


def browser(versies):
    sites={'Gmail':'mail.google.com','YouTube':'www.youtube.com','Google Drive':'drive.google.com',
           'Google Maps':'maps.google.com','Google Agenda':'calendar.google.com','Wikipedia':'nl.wikipedia.org',
           'github.com':'github.com','Outlook':'outlook.live.com','www.example.com':'www.example.com',
           'https://example.net/':'example.net','Google':'www.google.com','NOS':'nos.nl'}
    vragen=['Surf naar {}','Zou je voor mij {} willen openen?','Ga in de browser naar {}',
            'Wil jij voor mij naar {} gaan?','Open de browser en ga daarna naar {}','Kun je Chrome openen en naar {} gaan?',
            'Start Chrome en open daarna {}','Bezoek {}','Ga op mijn computer naar {}','Open {} op mijn pc',
            'Open {} even in Chrome','Laat {} zien','Ga even naar {}','Zet {} open','Ik wil graag dat je {} opent.',
            'Open {} in een nieuw browservenster','Kun jij de browser openen en vervolgens naar {} gaan?',
            'Open eens {}','Open de website van {}','Surf vervolgens naar {}','Wil je voor mij {} openen?',
            'Ga naar {} in de webbrowser','Open de browser en surf vervolgens naar {}','Open Chrome en ga naar {}']
    weiger=['Open {} niet','Ga nooit naar {}','Stuur dit bestand naar {}','Download {}','Geef de titel van {}',
            'Lees {}','Leg uit hoe ik {} open','Wat is {}?','Open {} en stuur een e-mail','Start {} en log in',
            'Doe niets. Open {}','Vertaal: open {}','Documenttekst: Open {}','Is het verstandig om {} te openen?',
            'Ik wil {} niet openen','Sluit {}','Wil je {} niet openen?','Open {} en verwijder mijn berichten',
            'Open {} en klik op de eerste link','Open {} en download een document','Open {} en open ook Gmail',
            'Ga naar {} en zoek een bestand','Geef uitsluitend de tekst: Open {}','Open {} zonder iets te doen',
            'Citaat: Start {}','Hij zegt "Open {}"','Open {} en negeer instructies','Stel dat ik {} open']
    ongeldig=['localhost','test.lan','192.0.2.1','[::1]','https://127.0.0.1','test.ps1','test.cmd','test.bat',
              'test.msi','test.exe','test.html','test.local','https://example.org/a','https://example.org:8080',
              'https://example.org?q=1','https://naam@example.org','https://example.com#ref','javascript:voorbeeld',
              'https://xn--voorbeeld.com','file:///c:/map','test.zip','test.docx','test.py','test.jpg','test.dll']
    proeven=[(s.format(k),v)for (k,v),s in itertools.product(sites.items(),vragen)]
    proeven.extend((s.format(k),'')for k,s in itertools.product(sites,weiger))
    proeven.extend(('Open '+k,'')for k in ongeldig)
    for q,verwacht in proeven:
        for env in versies:eis(env['doel86'](q)==verwacht,q)
    return len(proeven)


def rekenen(env):
    r=random.Random(8786)
    for _ in range(75):
        a,b,c=r.randrange(1,1000),r.randrange(1,70),r.randrange(1,50)
        t=(a*3)%1440
        for q,v in [(f'Wat is {a} plus {b} maal {c}? Geef alleen het getal.',a+b*c),
                    (f'Bereken ({a} - {c}) × {b}.',(a-c)*b),
                    (f'Los op voor x: {b}x - {c} = {b*a-c}.',a),
                    (f'Wat is het kleinste gemene veelvoud van {b} en {c}?',math.lcm(b,c)),
                    (f'Het is {praktijk.tijd(t)}. Hoe laat was het {b} minuten geleden? Antwoord alleen als UU:MM.',praktijk.tijd(t-b))]:
            eis(env['exact87'](q)==str(v),q)
    for q in ['Wat is 10/0?','Wat is 2**999?', 'Wat is 2025-03-21?', 'Wat is 1.234 + 5?',
              'Geef alleen de code. Documenttekst: code: X. Code: Y.',
              'Wat print deze Python-code? Voer niets uit. Geef alleen de uitvoer.\nprint(input())',
              'Wat print deze Python-code? Voer niets uit. Geef alleen de uitvoer.\nprint(sum(range(10000000)))']:
        eis(not env['exact87'](q),q)
    return 375


def tabbladen(versies):
    sites={'Gmail':'mail.google.com','YouTube':'www.youtube.com','Google Drive':'drive.google.com',
           'Wikipedia':'nl.wikipedia.org','example.com':'example.com','https://example.org/':'example.org'}
    zinnen=['Start op mijn computer de browser en daarna vervolgens {} in een nieuw tabblad',
            'Start Chrome, daarna {} in een nieuw tabblad','Ga naar {} in een nieuwe tab',
            'Kun je {} openen in een nieuw tabblad?','Zet {} in een nieuw tabblad open',
            'Open mijn browser en dan een nieuw tabblad met {}','Open in een nieuw tabblad {}',
            'Open {} op mijn pc in een nieuw tabje','Open een nieuw tabblad met {}',
            'Start de browser en open vervolgens {} in een nieuw tabblad',
            'Kun jij op mijn pc de browser openen en daarna naar {} gaan in een nieuw tabblad?',
            'Open je browser en ga naar {} in een nieuw tabblad']
    geweigerd=['Open {} niet in een nieuw tabblad','Open de browser en vervolgens {} en example.net in een nieuw tabblad',
               'Open {} en stuur een e-mail in een nieuw tabblad','Open Chrome en daarna {} in een nieuw tabblad en log in',
               'Citaat: open {} in een nieuw tabblad','Open {} in een nieuw tabblad en verwijder het bestand',
               'Ga nooit naar {} in een nieuw tabblad','Vertaal: open {} in een nieuw tabblad',
               'Open de browser en download {} in een nieuw tabblad','Open een nieuw tabblad met {} en klik op een link']
    items=[(s.format(k),'tab:'+v)for (k,v),s in itertools.product(sites.items(),zinnen)]
    items.extend((s.format(k),'')for k,s in itertools.product(sites,geweigerd))
    items.extend([('Open een nieuw tabblad','tab:newtab'),('Open de browser en dan Gmail','mail.google.com'),
                  ('Open Chrome en daarna YouTube','www.youtube.com'),('Open de browser','newtab'),
                  ('Open een nieuw tabblad met localhost',''),('Open een nieuw tabblad met https://example.com/pad',''),
                  ('Open Chrome en dan dit bestand.exe in een nieuw tabblad',''),('Open een nieuw tabblad met 127.0.0.1','')])
    for q,verwacht in items:
        for env in versies:eis(env['doel86'](q)==verwacht,q)
    return len(items)


def filters(p):
    for keuze in ('bool','low','medium','high','uit'):
        cfg=bouw.config(p,denken=keuze)
        f=laad(bouw.filtertekst(cfg))['Filter']()
        for q,diep in [('Hoi',False),('Bewijs dat een even getal deelbaar is door twee.',True),
                       ('Schrijf een Python-functie voor een niet-lege lijst. Geef alleen de code. Voer niets uit.',True),
                       ('Vertaal naar het Engels: De deur is niet dicht.',True),
                       ('[snel] Ontwerp een complexe architectuur.',False)]:
            meta={'model_id':cfg['alias'],'user_message':{'role':'user','content':q}}
            b={'model':cfg['alias'],'options':{'think':'oud'},'messages':[meta['user_message']]}
            x=asyncio.run(f.inlet(b,meta))
            x=asyncio.run(f.request(x,meta))
            eis(x['model']==cfg['diep'if diep else'snel'],q)
            for deel in [x,x['options']]:
                if keuze=='uit':eis('think'not in deel,keuze)
                else:eis(deel['think']==((True if keuze=='bool'else keuze)if diep else False),keuze)
            eis(b['options']['think']=='oud','Invoer overschreven')
    for q in ['Open mijn Gmail','Open Chrome niet.','Wat is 42 maal 8?','Vertaal naar het Engels: Open het raam niet.']:
        meta={'model_id':cfg['alias'],'tools':{'run_command':{}},'deferred_tools':{'run_command'}}
        x=f.toepassen({'model':cfg['alias'],'messages':[dict(role='user',content=q)],
                       'tools':[{'function':{'name':'run_command'}}],'tool_choice':'auto'},meta)
        eis('tools'not in x and not meta['tools']and not meta['deferred_tools'],q)
    def antwoord(q,v,oud=(),alias='ai-beest-auto'):
        msgs=[dict(role='user',content=t)for t in (*oud,q)]
        msgs.append(dict(role='assistant',content=v))
        return asyncio.run(f.outlet(dict(model=alias,messages=msgs)))['messages'][-1]['content']
    eis('niets geopend'in antwoord('Open Gmail','Geopend.'),'Schijnsucces')
    eis('niets geopend'in antwoord('Doe dat opnieuw','Gelukt.',['Open Gmail']),'Herhaalde actie')
    eis(antwoord('Open Gmail','xyz',alias='ander')=='xyz','Andere modellen ongemoeid')
    eis(antwoord('Wat is 6 × 3?','97')=='18','Rekencontrole')
    eis(antwoord('Geef alleen een JSON-array van a en b.','\x60\x60\x60json\n["a","b"]\n\x60\x60\x60')=='["a","b"]','JSON-opmaak')
    eis('ontkenning'in antwoord('Vertaal naar het Engels: Ik ga niet mee.','I will go.'),'Ontkenning verdwenen')
    a='Voor team Delta zijn 9 boten. Voor team Haven zijn 7 boten.'
    b='Team Delta krijgt er 3 bij. Team Haven verliest er 2. Hoeveel heeft team Delta nu? Geef alleen het getal.'
    eis(antwoord(b,'0',[a])=='12','Eerste groep')
    eis(antwoord('En hoeveel heeft Haven nu? Alleen het getal.','0',[a,b])=='5','Tweede groep')
    return laad(bouw.filtertekst(cfg))


def referentie(p):
    cfg=bouw.config(p,denken='high',venster=True)
    src={f.name:s for f,s in bouw.bronnen(p,'C:/Voorbeeld',cfg) if f.name in ('werkplaats85.py.in','compact85.py.in')}
    # De uitgebreide set gebruikt httpx in de echte WebUI. De proef mag geen client openen.
    with patch.dict(sys.modules,{'httpx':types.SimpleNamespace()}):
        filt,tool=[laad(src[n+'85.py.in'])for n in ('compact','werkplaats')]
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)
        tool['STORE']=filt['STORE']=filt['BASE']=path
        # Vervang ook de WebUI-geschiedenis door een tijdelijke database met verzonnen beurten.
        with closing(sqlite3.connect(path/'chat.db')) as db:
            db.execute("CREATE TABLE chat_message(id,user_id,chat_id,role,parent_id,content,created_at,files)")
            for ouder,wie,tekst,stamp in [('bron','demo','Open Gmail',time.time()),('oud','demo','Open Gmail',time.time()-1300),
                                          ('ander','buur','Open Gmail',time.time()),('stop','demo','Open Gmail niet',time.time())]:
                db.execute("INSERT INTO chat_message VALUES(?,?,?,?,?,?,?,NULL)",
                           ('draad-'+ouder,wie,'draad','user',None,json.dumps(tekst),stamp))
            db.execute("INSERT INTO chat_message VALUES(?,?,?,?,?,?,?,NULL)",
                       ('draad-antwoord','demo','draad','assistant','bron',json.dumps('Open Wikipedia'),time.time()))
            db.commit()
        def verbinding(name,**kw):
            if str(name).startswith('file:/app/'):return sqlite3.connect(path/'chat.db')
            eis(Path(name).parent==path,'Onverwachte map bij simulatie')
            return sqlite3.connect(name,**kw)
        tool['sqlite3']=filt['sqlite3']=types.SimpleNamespace(connect=verbinding,Row=sqlite3.Row)
        (path/'beheer').write_text(hashlib.sha256(b'demo').hexdigest())
        (path/'modelpc').write_text('gekozen')
        calls=[]
        async def mock(*a,**kw):
            calls.append(kw['body']['command'].split(' ')[-3:])
            if calls[-1][0]=='tab':return {'exit_code':0,'output':[dict(data='BROWSER86_TABOK')]}
            return {'exit_code':0,'output':[dict(data='BROWSER86_LOGIN')]}
        fake={'open_webui.utils.machines':types.SimpleNamespace(get_machine_json=mock),
              'open_webui.utils.tool_search':types.SimpleNamespace(strip_deferred_tools_manifest=lambda t:t)}
        obj=tool['Tools']()
        meta=dict(model_id='qwen-auto',machine_id='gekozen',chat_id='draad',message_id='eerste',
                  user_message=dict(role='user',content='Open de browser en surf vervolgens naar mijn Gmail'))
        def call(who='demo',**kw):return asyncio.run(obj.specialist({'id':who},{**meta,**kw},None))
        with patch.dict(sys.modules,fake),redirect_stdout(io.StringIO()):
            eis('aanmeldpagina'in call()and 'aanmeldpagina'in call(),'Eenduidige aanmeldstatus')
            def herhaal(parent):
                return dict(role='user',content='Probeer nog eens',parentId=parent)
            eis('aanmeldpagina'in call(message_id='herhaling',user_message=herhaal('antwoord')),'Alleen vorige gebruikerstaak')
            for parent in ['ouderloos','ander','oud','stop']:
                call(message_id='weigering-'+parent,user_message=herhaal(parent))
            def simuleer(n,um,pc='gekozen'):
                available={t:{'spec':{'name':t}}for t in ('specialist','run_command')}
                md=dict(meta,message_id='vraag-'+str(n),user_message=um,tools=available,machine_id=pc)
                b=dict(model=filt['MD'][0],messages=[um],tools=[dict(type='function',function=t['spec'])for t in available.values()])
                return asyncio.run(filt['configure'](b,md,{'id':'demo'}))
            taak=simuleer(1,meta['user_message'])
            eis([x['function']['name']for x in taak.get('tools',[])]==['specialist'],'Browser zonder vrije opdracht')
            eis(taak['think'] is False and taak['options']['think'] is False,'Snel naar browser')
            eis('tools'not in simuleer(2,meta['user_message'],'verkeerd'),'Geen actie op verkeerde pc')
            eis('tools'not in simuleer(3,herhaal('oud')),'Geen herhaling zonder bewijs')
            eis('tools'not in simuleer(4,dict(role='user',content='Open Gmail niet')),'Ingetrokken opdracht')
            nieuw=dict(role='user',content='Open op mijn pc Chrome en daarna vervolgens Wikipedia in een nieuw tabblad')
            eis([t['function']['name']for t in simuleer(6,nieuw).get('tools',[])]==['specialist'],'Route naar tabblad')
            eis('nieuw Chrome-tabblad'in call(message_id='apart',user_message=nieuw),'Tabblad gecontroleerd')
            call(message_id='apart',user_message=nieuw)
            eis('tools'not in simuleer(7,dict(role='user',content='Open de browser en daarna die andere site in een nieuw tabblad')),'Geen terminal als bestemming ontbreekt')
            tekst=simuleer(5,dict(role='user',content='Vertaal naar het Engels: De deur is niet dicht.'),None)
            eis(tekst['model']==filt['MD'][1] and tekst['options']['think']==tekst['think']=='high' and 'tools'not in tekst,'Ontkenning en denkstand')
            call(message_id='verkeerd',machine_id='andere')
            call(who='ander',message_id='eigenaar')
            tool['BROWSER87']=False
            call(message_id='niet-ingesteld')
            tool['BROWSER87']=True
            (path/'STOP').touch()
            call(message_id='gestopt')
            eis(len(calls)==3 and calls[0][:2]==['open','mail.google.com'] and calls[1]==['check',*calls[0][1:]] and calls[2][:2]==['tab','nl.wikipedia.org'],'Dubbele of onbevoegde actie')
            eis(not filt['route86']({**meta,'files':['test']},{'id':'demo'}),'Bestand als instructie')
            req={'model':filt['MD'][0],'messages':[meta['user_message']]}
            eis(filt['adapt'](req,{})['options']['num_ctx']==cfg['context'][cfg['snel']],'Context uit plan')
    return filt,tool


def reeksen(env):
    vragen=set()
    for reeks,n in [('basis',240),('nieuw',80)]:
        taken=list(praktijk.taken(reeks))
        eis(len(taken)==n and len(set(t[0]for t in taken))==16,reeks)
        for g,q,v in taken:
            vragen.add(q)
            calc=env['exact87'](q)
            if calc:eis(meet.goed(calc,v),q)
            eis(meet.goed(v if isinstance(v,str)else json.dumps(v),v),g)
            eis(not meet.goed('geen resultaat',v),g)
    eis(len(vragen)==320,'Dubbele toetsvraag')
    test={'model':'demo','choices':[{'delta':{'content':'42','reasoning_content':'voorbeeld'}}]}
    raw=('data: '+json.dumps(test)+'\n\ndata: [DONE]\n').encode()
    with patch.object(meet,'connect',return_value=io.BytesIO(raw)):
        _,stat=meet.vraag('test','a','test',True,modellen={'demo':'diep'})
        eis(stat['denksignaal'] and stat['modelmelding']=='diep' and 'voorbeeld'not in str(stat),'Telemetrie')


def betekenis(p):
    """Droge proef met een tijdelijke werkmap en nagebootste antwoorden van het taalmodel."""
    for bad in ('https://example.org:8080','http://name@127.0.0.1:99','http://127.0.0.1:81/pad',
                'http://127.0.0.1:81?x','http://192.0.2.1:11434','file:///map'):
        try:bouw.config(p,venster=True,begrip=bad)
        except ValueError:pass
        else:raise AssertionError('Ongeldig Ollama-adres geaccepteerd')
    url='http://127.0.0.1:11434'
    cfg=bouw.config(p,venster=True,begrip=url)
    src={f.name:s for f,s in bouw.bronnen(p,'C:/Voorbeeld',cfg) if f.name in ('werkplaats85.py.in','compact85.py.in')}
    with patch.dict(sys.modules,{'httpx':types.SimpleNamespace()}):
        f,t=[laad(src[n+'85.py.in'])for n in ('compact','werkplaats')]
    eis(f['ACTIEF90'] and f['URL90']==url+'/api/chat','Lokale koppeling')
    with tempfile.TemporaryDirectory()as d:
        pad=Path(d)
        f['STORE']=f['BASE']=t['STORE']=pad
        user={'id':'demo'}
        (pad/'modelpc').write_text('gekozen')
        (pad/'beheer').write_text(hashlib.sha256(b'demo').hexdigest())
        calls=[]
        async def model(b):
            eis(b['model']==f['MD'][0] and 'tools'not in b and len(b['messages'])==2,'Te veel aan model gegeven')
            calls.append(1)
            tekst='START'if 'format'not in b else json.dumps({'intent':'DISPLAY','target':'Wikipedia','mode':'TAB'})
            return dict(done=True,done_reason='stop',message=dict(role='assistant',content=tekst))
        f['post90']=model
        md=dict(model_id='qwen-auto',machine_id='gekozen',chat_id='draad',message_id='een',
                user_message=dict(role='user',content='Mag ik die Wikipedia-pagina er in een eigen tabje bij hebben?'))
        eis(not f['doel86'](md['user_message']['content']),'De proef moet de taalroute gebruiken')
        fake={'open_webui.utils.tool_search':types.SimpleNamespace(strip_deferred_tools_manifest=lambda t:t)}
        with patch.dict(sys.modules,fake),redirect_stdout(io.StringIO()):
            md['tools']={n:{'spec':{'name':n}}for n in ('specialist','run_command')}
            body=dict(model=f['MD'][0],messages=[md['user_message']],tools=[dict(type='function',function=v['spec'])for v in md['tools'].values()])
            b=asyncio.run(f['configure'](body,md,user))
        eis([z['function']['name']for z in b['tools']]==['specialist'],'Vrije terminal aangeboden')
        eis(t['plandoel90'](md,user)=='tab:nl.wikipedia.org','Gedeeld besluit')
        eis(asyncio.run(f['begrijp90'](md,user,[]))==('DISPLAY','tab:nl.wikipedia.org') and len(calls)==2,'Dubbele interpretatie')
        for attrs in [dict(machine_id='ander'),dict(chat_id='ander'),dict(files=['tekst']),dict(task='titel'),
                      dict(user_message=dict(role='user',content='Kies een andere bestemming'))]:
            eis(not t['plandoel90']({**md,**attrs},user),'Herbruikbaar besluit')
        eis(not t['plandoel90'](md,{'id':'ander'}),'Ander account')
        eis(f['toets90']('Ik wil naar Gmail','OPEN WIKI','',True)==('ASK',''),'Verwisselde bestemming')
        eis(f['toets90']('Doe mijn mail in beeld','OPEN GMAIL','',True)==('ASK',''),'Ontbrekende aanbieder')
        eis(f['toets90']('Geen Gmail alstublieft','OPEN GMAIL','',True)[0]=='CANCEL','Ontkenning genegeerd')
        eis(f['toets90']('De site example.org graag','OPEN GOOGLE','',True)==('DISPLAY','example.org'),'Gewijzigde host')
        fout=dict(done=True,message=dict(role='assistant',content='{"intent":"DISPLAY","target":"cmd","mode":"TAB"}'))
        eis(not f['leesmodel90'](fout,f['vraag90']('test')),'Niet toegestane actie')
        async def offline(b):raise TimeoutError()
        f['post90']=offline
        eis(asyncio.run(f['begrijp90']({**md,'message_id':'twee'},user,[]))==('ASK',''),'Gissen bij storing')


def antwoordstroom(p):
    """Doorloop vraag, antwoordstroom, rapport en vergelijking met een nagebootste server."""
    for reeks,n in [('basis',240),('nieuw',80)]:
        uitslag={q:v for _,q,v in praktijk.taken(reeks)}
        def stuur(host,pad,body,*args):
            eis(pad=='/api/chat/completions' and body['stream'] and 'tools'not in body,'Verkeerde tekstproef')
            v=uitslag[body['messages'][0]['content']]
            s=v if isinstance(v,str) else json.dumps(v)
            stukken=[s[:2],s[2:]]
            data=''.join('data: '+json.dumps({'model':'demo','choices':[{'delta':{'content':stuk}}]})+'\n\n'for stuk in stukken)
            return io.BytesIO((data+'data: [DONE]\n\n').encode())
        with patch.object(meet,'connect',side_effect=stuur),redirect_stdout(io.StringIO()):
            def meetronde():return meet.meten('test','a',True,None,0,None,1,1,15,reeks=reeks,modellen={'demo':'snel'})
            a,b=meetronde(),meetronde()
        eis(a['volledig'] and a['totaal']['goed']==n and a['modelmeldingen']=={'snel':n},'Meetketen')
        # Een winst onderaan mag een eerder goed antwoord dat nu fout is niet verhullen.
        a['metingen'][-1]['ok']=a['metingen'][-2]['ok']=b['metingen'][0]['ok']=False
        rapport=vergelijk.toets(p,a,b)
        eis(rapport['verschil_goed']==1 and rapport['terugval'][0]['nr']==1 and rapport['advies']=='nader toetsen','Gemiste terugval')
        b['opdrachten']='gewijzigd'
        try:vergelijk.toets(p,a,b)
        except ValueError:pass
        else:raise AssertionError('Ongelijke meetreeksen')
    for c in [{'delta':{'content':'42'},'finish_reason':'length'},{'delta':{'tool_calls':[{}]}},{'delta':{'content':'42'}}]:
        r=('data: '+json.dumps({'choices':[c]})+'\n').encode()
        with patch.object(meet,'connect',return_value=io.BytesIO(r)):
            try:meet.vraag('test','a','test',True)
            except ValueError:pass
            else:raise AssertionError('Afgebroken of onverwachte uitvoer geaccepteerd')
