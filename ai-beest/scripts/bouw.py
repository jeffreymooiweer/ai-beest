"""Maak een filter en optioneel afzonderlijke bronkopieën voor controle. Activeert niets."""
from pathlib import Path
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

def config(p,snel=None,diep=None,denken='bool',routes=(),vision=(),solo=False,venster=False,alias='ai-beest-auto',begrip=None):
    modelnamen(p)
    if p['blokkades']:raise ValueError('Los de blokkades in het plan op.')
    if denken not in ('bool','low','medium','high','uit'):raise ValueError('Onbekende denkstand.')
    if venster and ('pc' not in p['modules'] or p['profiel']['bediening']!='bevestigen'):
        raise ValueError('Kies voor het Windows-voorbeeld eerst pc-bediening met bevestiging.')
    if venster and p['profiel']['netwerk']!='internet':
        raise ValueError('Websites openen vereist de keuze internet tijdens gebruik.')
    if begrip is not None and not venster:raise ValueError('Voor lokale intentieherkenning is de Windows-koppeling met bevestiging vereist.')
    if auto_alias(alias) in (p['snel'],p['diep']):raise ValueError('Kies een zelfstandige WebUI-model-ID.')
    f=p['snel'];d=f if solo else p['diep']
    a=snel or min(4096,p['basiscontext']);b=diep or a
    if not 1024<=min(a,b)<=max(a,b)<=1048576 or (f==d and a!=b):raise ValueError('Controleer beide contexten. Eén model krijgt één context.')
    gereed={}
    for pair in routes:
        nr,naam=pair.split('=',1);nr=int(nr)
        if nr not in p['fasen'] or nr<33 or nr==79 or not re.fullmatch('[a-zA-Z][a-zA-Z_0-9]{0,62}',naam):
            raise ValueError('Koppel alleen een gekozen, geverifieerde specialist met geldige toolnaam.')
        gereed[nr]=naam
    if set(vision)-{f,d}:raise ValueError('Onbekend vision-model.')
    return dict(alias=alias,snel=f,diep=d,denk=denken,doel=p['profiel']['doel'],context={f:a,d:b},routes=gereed,visie=list(vision),venster=bool(venster),begrip=lokaal_model(begrip) if begrip is not None else '')

def onderdelen(s,cfg):
    """Lever één zelfstandig bestand aan WebUI. Geen imports uit de privéwerkmap."""
    for sleutel,naam in [('TEKST87','tekstcontrole'),('WEB87','webdoel'),('OPTIES87','denkstand'),('STAND87','gesprek'),('PLAN90','plancontrole'),('TAAL90','bedoeling')]:
        marker='# @@'+sleutel+'@@'
        if marker in s:s=s.replace(marker,(ROOT/'assets'/(naam+'.py.in')).read_text('utf8'))
    return s.replace('# @@CONFIG87@@','CONFIG87 = '+repr(cfg)+'\nBROWSER87 = CONFIG87["venster"]')

def filtertekst(cfg):
    template=(ROOT/'assets/auto_filter.py.in').read_text('utf-8-sig')
    herkenning=(ROOT/'scripts/keuze.py').read_text('utf-8-sig')
    content=onderdelen(template.replace('__HERKENNING__',herkenning).replace('__INSTELLINGEN__',repr(cfg)),cfg)
    compile(content,'ai-beest-auto.py','exec')
    return content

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
    base=ROOT/'assets/bouwstenen'
    for f in sorted(base.rglob('*.in')):
        s=onderdelen(f.read_text('utf-8-sig'),lokaal_cfg)
        for k,v in vals.items():s=s.replace('__'+k+'__',v)
        if f.name.endswith('.py.in'):ast.parse(s,str(f))
        yield f.relative_to(base),s

def bouw(p,mapje,cfg,win=None):
    if mapje.exists() or mapje.is_symlink():raise FileExistsError('Nieuwe lege bestemming vereist.')
    filtercode=filtertekst(cfg)
    if cfg.get('venster')and not win:raise ValueError('--venster vereist --bron voor de Windows-uitbreiding.')
    source=list(bronnen(p,win,cfg))if win else []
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
    a.add_argument('--venster',action='store_true',help='Bereid zichtbare Chrome-bediening voor in de uitgebreide Windows-sjablonen. Activeert niets.')
    a.add_argument('--begrip',metavar='LOKALE_OLLAMA_BASIS',help='Bereid intentieherkenning met het gekozen snelle model voor. Alleen voor de uitgebreide set met --venster.')
    a.add_argument('--bron',metavar='C:/AI-Beest',help='Maak tevens een ongeactiveerde werkkopie voor Windows met doelpaden.')
    x=a.parse_args();p=geldig(x.plan)
    bouw(p,x.uit,config(p,x.ctx_snel,x.ctx_diep,x.denk,x.route,x.visie,x.solo,x.venster,x.alias,x.begrip),x.bron)
if __name__=='__main__':main()

