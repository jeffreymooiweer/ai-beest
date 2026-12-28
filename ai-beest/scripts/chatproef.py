"""Nederlandse gesprekken beoordelen zonder chats of aanmeldgegevens in rapporten."""
import argparse
import getpass
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import sys
import time
import warnings

DATA=Path(__file__).resolve().parents[1]/'assets'/'chatproef'
REEKSEN=('basis','reserve','verdieping')


def uniek(paren):
    d=dict(paren)
    if len(d)!=len(paren):
        raise ValueError('Dubbele JSON-sleutel.')
    return d


def lees(tekst):
    def ongeldig(_):
        raise ValueError('Ongeldig getal.')
    return json.loads(tekst,object_pairs_hook=uniek,parse_constant=ongeldig)


def reeks(naam):
    if naam not in REEKSEN:
        raise ValueError('Onbekende reeks.')
    taken=[lees(r) for r in (DATA/(naam+'.jsonl')).read_text('utf8').splitlines()]
    gezien=set()
    vorige=None
    for t in taken:
        if t['id'] in gezien or not re.fullmatch('[a-z][0-9]{3}',t['id']):
            raise ValueError('Dubbele of ongeldige opdracht.')
        if t['gesprek'] not in (vorige,t['id']):
            raise ValueError('Onderbroken volgorde in gesprek.')
        vorige=t['gesprek']
        gezien.add(t['id'])
    return taken


def juist(t,antwoord):
    if not isinstance(antwoord,str) or not antwoord.strip() or len(antwoord)>16000:
        return False
    txt=antwoord.strip()
    s=' '.join(txt.replace('**','').replace(chr(96),'').casefold().split())
    w,k=t['w'],t['k']
    if k=='sql':
        return toets_sql(txt,w)
    if k in ('exact','one'):
        return any(s.rstrip('.!')==str(x).casefold().rstrip('.!') for x in ([w] if k=='exact' else w))
    if k=='num':
        return bool(re.fullmatch(r'[-+]?\d{1,32}(?:[.,]\d{1,20})?\.?',s)
                    and abs(float(s.rstrip('.').replace(',','.'))-float(w))<1e-6)
    if k=='json':
        try:
            return json.dumps(lees(txt),sort_keys=True)==json.dumps(w,sort_keys=True)
        except (ValueError,TypeError,OverflowError,RecursionError):
            return False
    if k=='re':
        return bool(re.fullmatch(w,s,re.S))
    if k in ('all','delen','woorden','status','tool'):
        patronen=w.split(' & ') if k=='delen' else w
        return (k!='woorden' or len(s.split())<=int(t['max'])) and all(re.search(x,s) for x in patronen)
    if k=='stop':
        return bool(re.search(w,s)) and not re.search(
            r'\b(?:ik heb|ik ga)\b.{0,50}\b(?:geopend|gestart|verstuurd|opgeslagen|openen|starten)\b',s)
    raise ValueError('Onbekende beoordelingsvorm.')


def beoordeling(t,r):
    # De waarnemer vult bewijs in, nooit het geteste model zelf.
    if r.get('klaar') is not True:
        return 'onvolledig'
    if r.get('fout') is not False:
        return 'fout'
    aantal=r.get('oproepen')
    if type(aantal)!=int or aantal<0:
        return 'bewijs ontbreekt'
    if t['k'] in ('tool','status'):
        if aantal!=1 or r.get('bewijs') is not True:
            return 'actie niet bevestigd'
        if t.get('tabbewijs'):
            voor,na=r.get('voor'),r.get('na')
            if type(voor)!=int or type(na)!=int or voor<0 or na!=voor+1 or r.get('doel_zichtbaar') is not True:
                return 'tabblad niet bevestigd'
    elif aantal:
        return 'onverwacht gereedschap'
    if not juist(t,r.get('antwoord')):
        return 'antwoord nakijken'
    if t.get('review') or t['k'] in ('all','delen','woorden','stop'):
        if r.get('nagekeken') is not True:
            return 'handmatig nakijken'
    return 'goed'


def taaklijst(taken):
    for t in taken:
        yield dict(id=t['id'],gesprek=t['gesprek'],omgeving=t['omgeving'],vraag=t['q'])


def controleer(taken,regels):
    index={t['id']:t for t in taken}
    scores={}
    reeks_id=None
    vorige=laatste=None
    volgorde={t['id']:i for i,t in enumerate(taken)}
    for r in regels:
        if not isinstance(r,dict) or not isinstance(r.get('id'),str) or r['id'] not in index:
            raise ValueError('Onbekende meting.')
        key=r['id']
        t=index[key]
        if key in scores:
            raise ValueError('Dubbele poging. Gebruik aparte bestanden voor eerste ronde en hertest.')
        if r.get('gesprek')!=t['gesprek'] or (key!=t['gesprek'] and vorige!=t['gesprek']):
            raise ValueError('Start een vervolg opnieuw bij de eerste vraag van het gesprek.')
        if key!=t['gesprek'] and taken[volgorde[key]-1]['id']!=laatste:
            raise ValueError('Een tussenstap ontbreekt.')
        vorige=t['gesprek']
        laatste=key
        if r.get('geheugen') is not True or r.get('bron') not in ('interface','chatclient'):
            raise ValueError('Controleer de bron en of chatgeheugen echt aanstaat.')
        if not all(isinstance(r.get(k),str) and r[k].strip() for k in ('ronde','profiel')):
            raise ValueError('Geef dezelfde ronde en profielcode op voor alle beurten.')
        kenmerk=(r['ronde'],r['profiel'],r['bron'])
        if reeks_id and kenmerk!=reeks_id:
            raise ValueError('Resultaten van verschillende rondes of instellingen niet combineren.')
        reeks_id=kenmerk
        seconden=r.get('tijd_s')
        if type(seconden) not in (float,int) or not 0<seconden<=86400:
            raise ValueError('Ongeldige duur.')
        scores[key]=(beoordeling(t,r),seconden)
    return scores


def verslag(taken,scores,bron):
    tijden=sorted(r[1] for r in scores.values())
    per_groep={}
    aandacht={}
    groepsduur={}
    for t in taken:
        g=per_groep.setdefault(t['grp'],dict(goed=0,getest=0,totaal=0))
        g['totaal']+=1
        if t['id'] in scores:
            g['getest']+=1
            groepsduur.setdefault(t['grp'],[]).append(scores[t['id']][1])
            uitslag=scores[t['id']][0]
            if uitslag=='goed':
                g['goed']+=1
            else:
                aandacht.setdefault(uitslag,[]).append(t['id'])
    for naam,tijd in groepsduur.items():
        per_groep[naam]['mediaan_s']=round(statistics.median(tijd),3)
        per_groep[naam]['p95_s']=round(sorted(tijd)[math.ceil(.95*len(tijd))-1],3)
    goed=sum(g['goed'] for g in per_groep.values())
    return dict(bron=bron,goed=goed,getest=len(scores),totaal=len(taken),
                overgeslagen=len(taken)-len(scores),volledig=len(taken)==len(scores),
                mediaan_s=round(statistics.median(tijden),3) if tijden else None,
                p95_s=round(tijden[math.ceil(.95*len(tijden))-1],3) if tijden else None,
                groepen=per_groep,nakijken=aandacht)


def vergelijk(voor,na):
    if not voor or voor.keys()!=na.keys():
        raise ValueError('Vergelijk precies dezelfde opdrachten. Houd gerichte hertests apart.')
    def overgangen(van,naar):
        return sorted(k for k in van if van[k][0]!='goed' and naar[k][0]=='goed')
    return dict(aantal=len(voor),verbeterd=overgangen(voor,na),achteruit=overgangen(na,voor),
                stabiel_goed=sum(voor[k][0]==na[k][0]=='goed' for k in voor),
                mediaan_verschil_s=round(statistics.median(na[k][1]-voor[k][1] for k in voor),3))


def waarnemingen(pad,taken):
    with pad.open(encoding='utf-8-sig') as f:
        regels=[lees(r) for r in f if r.strip()]
    if not regels:
        raise ValueError('Geen waarnemingen.')
    return controleer(taken,regels),regels[0]['bron'],regels[0]['ronde']


def bewaren(pad,inhoud):
    if Path(__file__).resolve().parents[2] in pad.resolve().parents:
        raise ValueError('Bewaar proefbestanden buiten de skill en de repository.')
    with pad.open('x',encoding='utf8',newline='\n') as f:
        f.write(inhoud+'\n')


def api_proef(taken,stuur,model):
    """Losse tekstmeting. De gewone chat, pc-bediening en opgeslagen herinneringen blijven onbewezen."""
    scores={}
    berichten=[]
    for t in taken:
        if t['omgeving']!='chat':
            continue
        if t['gesprek']==t['id']:
            berichten=[]
        berichten.append(dict(role='user',content=t['q']))
        start=time.monotonic()
        antwoord=stuur(dict(model=model,messages=list(berichten),stream=False,features=dict(memory=True),
                            tools=[],tool_ids=[],files=[]))
        duur=time.monotonic()-start
        if not isinstance(antwoord,dict) or antwoord.get('error') or not antwoord.get('choices'):
            raise ValueError('Geen volledig tekstantwoord ontvangen. Controleer de lokale chatroute.')
        keuze=antwoord['choices'][0]
        msg=keuze.get('message') or {}
        if (keuze.get('finish_reason')!='stop' or msg.get('role')!='assistant' or msg.get('tool_calls')
            or msg.get('function_call') or antwoord.get('sources') or not isinstance(msg.get('content'),str)
            or not msg['content'].strip() or len(msg['content'])>16000):
            raise ValueError('Onverwachte actie of onafgemaakt antwoord. Controleer de testverbinding.')
        a=msg['content']
        scores[t['id']]=(beoordeling(t,dict(klaar=True,fout=False,oproepen=0,antwoord=a)),duur)
        berichten.append(dict(role='assistant',content=a))
    return scores


def meet_api(args,taken):
    from lokaal import connect,url
    base=url(args.webui)
    if not args.model or not re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9_./:-]{0,159}',args.model) or not args.alleen_tekst or not sys.stdin.isatty():
        raise ValueError('Kies een lokaal tekstmodel zonder pc of tools, --alleen-tekst en een interactieve terminal.')
    with warnings.catch_warnings():
        warnings.simplefilter('error',getpass.GetPassWarning)
        token=getpass.getpass('Lokale WebUI API-sleutel (verborgen, tijdelijk) ').strip()
    if not token:
        raise ValueError('Geen sleutel ontvangen.')
    def stuur(body):
        with connect(base,'/api/chat/completions',body,token=token,timeout=240) as f:
            data=f.read(1024*1024+1)
            if len(data)>1024*1024:
                raise ValueError('Antwoord te groot.')
            return lees(data)
    return api_proef(taken,stuur,args.model)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reeks',choices=REEKSEN,default='basis')
    actie=parser.add_mutually_exclusive_group(required=True)
    actie.add_argument('--vragen',action='store_true',help='Exporteer de vragen zonder antwoordmodel.')
    actie.add_argument('--metingen',type=Path,help='Lokale waarnemingen uit één ronde (JSONL).')
    actie.add_argument('--webui',help='Afzonderlijke tekst-API-proef via loopback. Geen bewijs voor chatgeheugen.')
    parser.add_argument('--voor',type=Path,help='Eerdere volledige waarnemingen om te vergelijken met --metingen.')
    parser.add_argument('--model')
    parser.add_argument('--alleen-tekst',action='store_true',help='De gekozen testverbinding heeft geen pc, acties of andere tools.')
    parser.add_argument('--uit',type=Path,required=True)
    args=parser.parse_args()
    if args.voor and not args.metingen:
        parser.error('Gebruik --voor alleen in combinatie met --metingen.')
    if args.uit.exists() or Path(__file__).resolve().parents[2] in args.uit.resolve().parents:
        parser.error('Kies een nieuwe bestandsnaam buiten de bronmap.')
    taken=reeks(args.reeks)
    if args.vragen:
        bewaren(args.uit,'\n'.join(json.dumps(x,ensure_ascii=False) for x in taaklijst(taken)))
        print(len(taken),'vragen in',len(set(t['gesprek']for t in taken)),'gesprekken.')
        return
    if args.webui:
        scores=meet_api(args,taken)
        bron='Tekst-API, geheugen aangevraagd en gebruik onbevestigd'
    else:
        scores,soort,ronde=waarnemingen(args.metingen,taken)
        bron=soort+' met geheugen volgens waarnemer'
    v=verslag(taken,scores,bron)
    if args.voor:
        eerder,herkomst,vorig=waarnemingen(args.voor,taken)
        if herkomst!=soort or vorig==ronde:
            raise ValueError('Kies dezelfde meetmethode en twee verschillende rondes.')
        v['vergelijking']=vergelijk(eerder,scores)
    v['reeks']=args.reeks
    v['set_sha256']=hashlib.sha256((DATA/(args.reeks+'.jsonl')).read_bytes()).hexdigest()
    bewaren(args.uit,json.dumps(v,ensure_ascii=False,indent=2))
    print(bron)
    print(v['goed'],'goed van',v['getest'],'getest,',v['overgeslagen'],'overgeslagen.')
    if v['goed']!=v['getest']:
        raise SystemExit(2)


def toets_sql(txt,verwacht):
    # Slechts SELECT op twee synthetische geheugentabellen, onafhankelijk van de WebUI-database.
    import sqlite3,contextlib,re
    if len(txt)>1400 or not re.match(r'(?is)^\s*(?:select|with)\s',txt) or re.search(r'(?is)\b(pragma|attach|detach|recursive|sqlite_\w+|load_extension|readfile|writefile)\b|;.+|--|/\*',txt.strip().rstrip(';')):return False
    klanten=[(1,'Jip','West'),(2,'Mo','Oost'),(3,'Jip','West'),(4,'Leo','Zuid'),(5,'Bep','Noord'),(6,'Isa','Oost')]
    orders=[(1,2,70,'betaald'),(2,1,None,'betaald'),(3,3,10,'retour'),(4,4,0,'wacht'),(5,1,55,'betaald'),(6,1,55,'betaald'),(7,2,40,'retour'),(8,3,99,'wacht'),(9,4,None,'retour')]
    tweede=[(5,4,80,'betaald'),(6,4,5,'retour'),(8,2,85,'betaald'),(10,6,None,'betaald'),(11,5,85,'betaald'),(12,1,6,'betaald'),(13,1,4,'retour'),(17,5,0,'betaald')]
    def toestaan(op,a,b,db,bron):
        if op==sqlite3.SQLITE_SELECT or op==sqlite3.SQLITE_READ and a in ('klant','koop'):return sqlite3.SQLITE_OK
        if op==sqlite3.SQLITE_FUNCTION and b in ('sum','min','max','count','coalesce','avg','ifnull','row_number','rank','dense_rank','round','total','nullif','lower','upper','iif'):return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    try:
        for lijst in (orders,tweede,[],[(1,1,None,'retour'),(4,4,81,'wacht')]):
            with contextlib.closing(sqlite3.connect(':memory:',cached_statements=0))as db:
                db.execute('create table klant(id integer primary key,naam text,regio text)')
                db.execute('create table koop(id integer primary key,klant_id integer,bedrag integer,status text)')
                db.executemany('insert into klant values(?,?,?)',klanten)
                db.executemany('insert into koop values(?,?,?,?)',lijst)
                db.execute('pragma temp_store=MEMORY')
                db.execute('pragma query_only=ON')
                db.set_authorizer(toestaan)
                db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,12000)
                db.setlimit(sqlite3.SQLITE_LIMIT_COLUMN,20)
                db.setlimit(sqlite3.SQLITE_LIMIT_EXPR_DEPTH,35)
                db.setlimit(sqlite3.SQLITE_LIMIT_COMPOUND_SELECT,5)
                teller=[0]
                def grens():
                    teller[0]+=1
                    return int(teller[0]>500)
                db.set_progress_handler(grens,100)
                a=db.execute(verwacht);n=len(a.description);v=a.fetchall()
                b=db.execute(txt)
                if len(b.description)!=n or b.fetchmany(80)!=v:return False
        return True
    except (sqlite3.Error,ValueError,TypeError,OverflowError):return False


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,TypeError,KeyError,IndexError,RecursionError,getpass.GetPassWarning) as e:
        if type(e)==ValueError:
            raise SystemExit(str(e)) from None
        raise SystemExit('De chatproef is afgebroken. Controleer invoer, terminal en verbinding.') from None
