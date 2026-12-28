"""Maak een filter en optioneel afzonderlijke bronkopieën voor controle. Activeert niets."""
from pathlib import Path,PurePosixPath,PureWindowsPath
from urllib.parse import quote
import argparse,re,ast,json
from lokaal import geldig,modelnamen,ROOT,phases,tagged,auto_alias
from beest import out

def lokaal_model(url):
    """Alleen een expliciete lokale Ollama-basis. Geen variabele adressen uit een chat."""
    import ipaddress,urllib.parse
    u=urllib.parse.urlsplit(url)
    if u.scheme not in ('http','https') or not u.hostname or not u.port or u.path not in ('','/') or u.query or u.fragment or u.username is not None or u.password is not None:
        raise ValueError('Gebruik de lokale Ollama-basis met poort, zonder pad of sleutel.')
    ip=ipaddress.ip_address(u.hostname)
    if not ip.is_loopback and not any(ip in ipaddress.ip_network(cidr)for cidr in ('10.0.0.0/8','192.168.0.0/16','172.16.0.0/12','fc00::/7')):
        raise ValueError('Gebruik uitsluitend de eigen Ollama op loopback of het privénetwerk.')
    if '%'in url or any(c.isspace() for c in url):raise ValueError('Ongeldig adres.')
    host='['+str(ip)+']' if ip.version==6 else str(ip)
    return f'{u.scheme}://{host}:{u.port}/api/chat'

STAPPEN=('web','meten','lezen','export','venster','typen','software','installeren')

def modellen(p,f,d,dubbel,planners,ctx):
    """Reserveer alleen lokaal gemeten, versiegebonden planners. Geen downloads."""
    def digest(s):
        if not re.fullmatch('[0-9a-f]{64}',s):raise ValueError('Gebruik de volledige lokale SHA-256 van het model.')
        return s
    gekozen={}
    if dubbel:
        digest(dubbel)
        if f==d:raise ValueError('Dubbele controle vereist een onafhankelijke terugval.')
    for regel in planners:
        tag,sha,waarde=regel.split('=')
        naam=tagged(tag)
        if '..' in naam or naam.lower() in {t.lower() for t in ctx} or not 1024<=int(waarde)<=1048576:
            raise ValueError('Gebruik per assistent een andere lokale tag en een gemeten context.')
        if p['profiel']['familie']!='abliterated' and re.search(r'(?i)abliterated|heretic|uncensored',naam):
            raise ValueError('Kies communityvarianten alleen als daar om gevraagd is.')
        gekozen[naam]=digest(sha)
        ctx[naam]=int(waarde)
    if len(gekozen)>2:raise ValueError('Kies maximaal twee gemeten assistenten.')
    return gekozen

def config(p,snel=None,diep=None,denken='bool',routes=(),vision=(),solo=False,venster=False,alias='ai-beest-auto',begrip=None,
           *,regie=None,stappen=(),dubbel=None,planners=(),embedding=None,herwegen=None,hergebruik=False,browser=None,
           werkplaats_id=None):
    modelnamen(p)
    if werkplaats_id is not None and (not regie or not re.fullmatch('[a-z][a-z0-9_]{0,62}',werkplaats_id)):
        raise ValueError('Gebruik --werkplaats-id met --regie en de gecontroleerde ID van de WebUI-tool.')
    if p['blokkades']:raise ValueError('Los de blokkades in het plan op.')
    if denken not in ('bool','low','medium','high','uit'):raise ValueError('Onbekende denkstand.')
    if venster and ('pc' not in p['modules'] or p['profiel']['bediening']!='bevestigen'):
        raise ValueError('Kies voor het Windows-voorbeeld eerst pc-bediening met bevestiging.')
    if venster and p['profiel']['netwerk']!='internet':
        raise ValueError('Websites openen vereist de keuze internet tijdens gebruik.')
    if begrip is not None and not venster:raise ValueError('Voor lokale intentieherkenning is de Windows-koppeling met bevestiging vereist.')
    if begrip and regie:raise ValueError('--regie omvat al de herkenning van --begrip.')
    voorkeur=p['profiel'].get('browser')
    if venster and voorkeur=='anders':
        raise ValueError('Bespreek eerst een geschikte browser en pas het profiel aan.')
    if venster and voorkeur in ('edge','chrome','opera'):
        if browser and browser!=voorkeur:raise ValueError('De browser wijkt af van het profiel.')
        if voorkeur!='chrome' and not regie:raise ValueError('Gebruik --regie voor Edge of Opera.')
        if regie:browser=voorkeur
    if (stappen or dubbel or planners or embedding or herwegen or hergebruik or browser) and not regie:
        raise ValueError('Uitgebreide instellingen vereisen --regie op de eigen modelhost.')
    if (stappen or venster) and p['hardware']['os']!='Windows':raise ValueError('Deze pc-hulpen zijn bedoeld voor Windows.')
    if browser and (not venster or browser not in ('chrome','edge','opera')):raise ValueError('Kies een ondersteunde browser met --venster.')
    gekozen=set(stappen)
    if gekozen and (gekozen-set(STAPPEN) or 'pc' not in p['modules'] or p['profiel']['bediening']!='bevestigen'):
        raise ValueError('Gebruik alleen gekozen pc-stappen met bevestiging.')
    if gekozen & {'web','installeren'} and p['profiel']['netwerk']!='internet':raise ValueError('Deze functies gebruiken internet.')
    for stap,eis in [('export','web'),('typen','venster'),('installeren','software')]:
        if stap in gekozen and eis not in gekozen:raise ValueError(stap+' vereist '+eis)
    if herwegen and not embedding:raise ValueError('Kies eerst een lokale embedding.')
    for naam in (embedding,herwegen):
        if naam is not None and not re.fullmatch(r'[\w-]+/[\w][\w.-]{0,100}',naam):raise ValueError('Kies een lokaal gecontroleerde model-ID.')
    if auto_alias(alias) in (p['snel'],p['diep']):raise ValueError('Kies een zelfstandige WebUI-model-ID.')
    f=p['snel'];d=f if solo else p['diep']
    a=snel or min(4096,p['basiscontext']);b=diep or a
    if not 1024<=min(a,b)<=max(a,b)<=1048576 or (f==d and a!=b):raise ValueError('Controleer beide contexten. Eén model krijgt één context.')
    gereed={}
    for pair in routes:
        nr,naam=pair.split('=',1);nr=int(nr)
        if nr not in p['fasen'] or not 33<=nr<=84 or nr==79 or not re.fullmatch('[a-zA-Z][a-zA-Z_0-9]{0,62}',naam):
            raise ValueError('Koppel alleen een gekozen, geverifieerde specialist met geldige toolnaam.')
        gereed[nr]=naam
    if set(vision)-{f,d}:raise ValueError('Onbekend vision-model.')
    if regie and venster:begrip=regie
    ctx={f:a,d:b}
    extra=modellen(p,f,d,dubbel,planners,ctx)
    return dict(alias=alias,snel=f,diep=d,denk=denken,doel=p['profiel']['doel'],context=ctx,routes=gereed,visie=list(vision),
                venster=bool(venster),begrip=lokaal_model(begrip) if begrip is not None else '',
                regie=lokaal_model(regie) if regie is not None else '',pc='pc' in p['modules'],pc_stappen=sorted(gekozen),
                werkplaats_id=werkplaats_id or 'qwen_werkplaats',browser=browser or 'chrome',dubbel=dubbel,planners=extra,
                embedding=embedding,herwegen=herwegen,hergebruik=bool(hergebruik))

def onderdelen(s,cfg):
    """Lever één zelfstandig bestand aan WebUI. Geen imports uit de privéwerkmap."""
    for sleutel,naam in [('TEKST87','tekstcontrole'),('KWALITEIT','kwaliteit'),('REKENHULP','rekenhulp'),
                         ('WEB87','webdoel'),('OPTIES87','denkstand'),('STAND87','gesprek'),('PLAN90','plancontrole'),('TAAL90','bedoeling'),
                         ('TAKEN91','taken91'),('REGIE91','regie91'),('UITVOER93','uitvoer93')]:
        marker='# @@'+sleutel+'@@'
        if marker in s:s=s.replace(marker,(ROOT/'assets'/(naam+'.py.in')).read_text('utf8'))
    return s.replace('# @@CONFIG87@@','CONFIG87 = '+repr(cfg)+'\nBROWSER87 = CONFIG87["venster"]')

def filtertekst(cfg):
    # De lichte filter krijgt geen netwerklocaties, extra modelgegevens of pc-instellingen.
    cfg={k:v for k,v in cfg.items() if k in ('alias','snel','diep','denk','doel','context','routes','visie')}
    cfg.update(venster=False,begrip='',context={k:cfg['context'][k] for k in (cfg['snel'],cfg['diep'])})
    template=(ROOT/'assets/auto_filter.py.in').read_text('utf-8-sig')
    herkenning=(ROOT/'scripts/keuze.py').read_text('utf-8-sig')
    content=onderdelen(template.replace('__HERKENNING__',herkenning).replace('__INSTELLINGEN__',repr(cfg)),cfg)
    compile(content,'ai-beest-auto.py','exec')
    return content

def webdata(pad):
    """Pad op de WebUI-host, ook bij bouwen op een ander besturingssysteem."""
    s=pad.replace('\\','/')
    windows=bool(re.match('^[A-Za-z]:/',s))
    path=(PureWindowsPath if windows else PurePosixPath)(s)
    if not path.is_absolute() or s.startswith('//') or not path.name or '..'in path.parts or not re.fullmatch(r'[\w ./:-]{2,240}',s) or ':'in s[2:] or '__'in s:
        raise ValueError('Gebruik de absolute lokale datamap van Open WebUI.')
    return path.as_posix()

def beperkt_gereedschap(s,gekozen):
    """Laat alleen de expliciet gekozen WebUI-methoden zichtbaar in de uitgebreide kandidaat."""
    blok=next(n for n in ast.parse(s).body if isinstance(n,ast.ClassDef)and n.name=='Tools')
    regels=s.splitlines(keepends=True)
    for fn in reversed(blok.body):
        if isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef))and fn.name not in gekozen:
            begin=min([t.lineno for t in fn.decorator_list]+[fn.lineno])
            del regels[begin-1:fn.end_lineno]
    return ''.join(regels)

def bronnen(p,win,cfg=None):
    cfg=cfg or config(p)
    if not re.fullmatch(r'[A-Za-z]:/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*',win) or len(win)>90:
        raise ValueError('Gebruik een korte Windows-werkmap zonder spaties, zoals C:/AI-Beest.')
    if any(w.casefold()in ('windows','programdata','system32','users','boot','recovery')for w in win.split('/')):raise ValueError('Kies een zelfstandige map.')
    def back(x):return x.replace('/','\\')
    app=win+'/App';werk=win+'/Werk'
    vals={'APP':app,'APP_WIN':back(app),'APP_CLI':back(app),'WERK':werk,'WERK_WIN':back(werk),
          'WERK_ESC':back(werk).replace('\\','\\\\'),'MODELLEN':win+'/Modellen','RUNTIME':back(win+'/Run'),
          'MODELPAD':back(win+'/Ollama/models'),'SNEL':tagged(cfg['snel']),'DIEP':tagged(cfg['diep'])}
    lokaal_cfg={**cfg,'context':{tagged(k):v for k,v in cfg['context'].items()}}
    vals.update(PC_STAPPEN=repr(cfg['pc_stappen']),PC_VENSTER=str(bool(cfg['regie'] and cfg['venster'])).lower())
    base=ROOT/'assets/bouwstenen'
    for f in sorted(base.rglob('*.in')):
        s=onderdelen(f.read_text('utf-8-sig'),lokaal_cfg)
        if f.name in ('compact85.py.in','werkplaats85.py.in') and cfg['regie']:
            locatie=webdata(cfg.get('webdata','/app/backend/data'))
            uri='file://'+('' if locatie.startswith('/') else '/')+quote(locatie,safe='/:')
            s=s.replace('file:/app/backend/data/webui.db?mode=ro',uri+'/webui.db?mode=ro')
            s=s.replace("Path('/app/backend/data/","Path('"+locatie+"/")
            if f.name=='werkplaats85.py.in':
                s=beperkt_gereedschap(s,{'specialist',*cfg.get('hulpmiddelen',())})
                s=s.replace('if not phase or phase>MAX40','if phase not in CONFIG87["routes"] or not phase or phase>MAX40')
            else:
                # De oude referentie gebruikt een eigen optionele wachtdienst voor beeldwerk.
                if not cfg.get('beeldwacht'):s=s.replace('        await wait_gpu()','        # Geen extra lokale wachtdienst gekozen.')
            s=s.replace('http://127.0.0.1:11434/api/chat',cfg['regie'])
            s=s.replace("'num_ctx':131072","'num_ctx':"+str(cfg['context'][cfg['diep']]))
            s=s.replace('"qwen-35b-controle"','"__DIEP__"')
        for k,v in vals.items():s=s.replace('__'+k+'__',v)
        if f.name.endswith('.py.in'):ast.parse(s,str(f))
        yield f.relative_to(base),s

def bouw(p,mapje,cfg,win=None):
    if mapje.exists() or mapje.is_symlink():raise FileExistsError('Nieuwe lege bestemming vereist.')
    filtercode=filtertekst(cfg)
    if cfg.get('venster')and not win:raise ValueError('--venster vereist --bron voor de Windows-uitbreiding.')
    if cfg['pc_stappen'] and not win:raise ValueError('Gebruik --bron met de gekozen Windows-map.')
    source=list(bronnen(p,win,cfg))if win else []
    if cfg['regie'] and not win:
        # Alleen het serverfilter. Gebruik geen pc-pad op macOS of Linux.
        source=[(f,s) for f,s in bronnen(p,'C:/Ongebruikt',cfg) if f.name=='compact85.py.in']
    mapje.mkdir(parents=True,mode=0o700,exist_ok=False)
    (mapje/'ai-beest-auto.py').write_text(filtercode,'utf8')
    out(cfg,mapje/'keuze.json')
    out([r for r in phases() if int(r['nr'])in p['fasen']],mapje/'controlelijst.json')
    rest={}
    for rel,s in source:
        target=mapje/'controle'/rel;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(s,'utf8')
        openpunten=sorted(set(re.findall(r'(?:LOKALE_DIGEST_\d|(?:MODEL_BLOB|GIDS_ID|MAP_ID)_LOKAAL|qwen-35b-controle|/app/backend/data|127\.0\.0\.1:\d+|vertrouwd.json)',s)))
        if openpunten:rest[str(rel)]=openpunten
    if source:out(rest,mapje/'lokale-waarden.json')
    print('Filter klaargezet, nog niet geactiveerd.',len(source),'bronsjablonen voor controle.')
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('plan');a.add_argument('uit',type=Path)
    a.add_argument('--ctx-snel',type=int);a.add_argument('--ctx-diep',type=int)
    a.add_argument('--denk',choices=['bool','low','medium','high','uit'],default='bool',help='Kies uit als think niet ondersteund is.')
    a.add_argument('--route',action='append',default=[],metavar='NR=TOOL');a.add_argument('--visie',action='append',default=[],metavar='MODEL:TAG')
    a.add_argument('--solo',action='store_true',help='Zet alleen het snelle model in.')
    a.add_argument('--alias',type=auto_alias,default='ai-beest-auto',help='Eigen model-ID voor de lichte filter in WebUI.')
    a.add_argument('--venster',action='store_true',help='Bereid zichtbare Windows-browserbediening voor. Activeert niets.')
    a.add_argument('--regie',metavar='LOKALE_OLLAMA_BASIS',help='Taakkeuze en planningscontrole in het uitgebreide filter.')
    a.add_argument('--werkplaats-id',metavar='ID',help='ID van de getoetste WebUI-tool met specialist. Standaard qwen_werkplaats.')
    a.add_argument('--webdata',type=webdata,help='Absolute datamap op de WebUI-host, standaard /app/backend/data.')
    a.add_argument('--hulpmiddel',action='append',default=[],choices=['taakdossier','formuliercontrole','werkprocedure','ontwikkelcontrole','projectcontrole','controledata','proefcode','beeldmeting','dossierplus','spraakcheck','keten','webbron'])
    a.add_argument('--beeldwacht',action='store_true',help='Alleen bij een werkende lokale qwen-capaciteit dienst.')
    a.add_argument('--browser',choices=['chrome','edge','opera'],help='Voorkeur bij een opdracht zonder browsernaam.')
    a.add_argument('--pc-stap',choices=STAPPEN,action='append',default=[])
    a.add_argument('--dubbel',metavar='SHA256_SNEL')
    a.add_argument('--planner',action='append',default=[],metavar='MODEL:TAG=SHA256=CONTEXT')
    a.add_argument('--embedding',metavar='UITGEVER/MODEL')
    a.add_argument('--herwegen',metavar='UITGEVER/MODEL')
    a.add_argument('--hergebruik',action='store_true')
    a.add_argument('--begrip',metavar='LOKALE_OLLAMA_BASIS',help='Bereid intentieherkenning met het gekozen snelle model voor. Alleen voor de uitgebreide set met --venster.')
    a.add_argument('--bron',metavar='C:/AI-Beest',help='Maak tevens een ongeactiveerde werkkopie voor Windows met doelpaden.')
    x=a.parse_args();p=geldig(x.plan)
    cfg=config(p,x.ctx_snel,x.ctx_diep,x.denk,x.route,x.visie,x.solo,x.venster,x.alias,x.begrip,regie=x.regie,stappen=x.pc_stap,
               dubbel=x.dubbel,planners=x.planner,embedding=x.embedding,herwegen=x.herwegen,hergebruik=x.hergebruik,browser=x.browser,
               werkplaats_id=x.werkplaats_id)
    if (x.webdata or x.hulpmiddel or x.beeldwacht) and not x.regie:a.error('Kies ook --regie.')
    if x.hulpmiddel and (not x.bron or not cfg['pc']):a.error('Kies eerst de pc en --bron.')
    if x.webdata:cfg['webdata']=x.webdata
    cfg.update(hulpmiddelen=sorted(set(x.hulpmiddel)),beeldwacht=x.beeldwacht)
    bouw(p,x.uit,cfg,x.bron)
if __name__=='__main__':main()

