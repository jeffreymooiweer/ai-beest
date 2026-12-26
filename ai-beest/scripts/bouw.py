"""Maak een filter en optioneel afzonderlijke bronkopieën voor controle. Activeert niets."""
from pathlib import Path
import argparse,re,ast,json
from lokaal import geldig,modelnamen,ROOT,phases,tagged
from beest import out

def config(p,snel=None,diep=None,denken='bool',routes=(),vision=(),solo=False):
    modelnamen(p)
    if p['blokkades']:raise ValueError('Los de blokkades in het plan op.')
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
    return dict(alias='ai-beest-auto',snel=f,diep=d,denk=denken,doel=p['profiel']['doel'],context={f:a,d:b},routes=gereed,visie=list(vision))

def filtertekst(cfg):
    template=(ROOT/'assets/auto_filter.py.in').read_text('utf-8-sig')
    herkenning=(ROOT/'scripts/keuze.py').read_text('utf-8-sig')
    content=template.replace('__HERKENNING__',herkenning).replace('__INSTELLINGEN__',repr(cfg))
    compile(content,'ai-beest-auto.py','exec')
    return content

def bronnen(p,win):
    if not re.fullmatch(r'[A-Za-z]:/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*',win) or len(win)>90:
        raise ValueError('Gebruik een korte Windows-werkmap zonder spaties, zoals C:/AI-Beest.')
    if any(w.casefold()in ('windows','programdata','system32','users','boot','recovery')for w in win.split('/')):raise ValueError('Kies een zelfstandige map.')
    def back(x):return x.replace('/','\\')
    app=win+'/App';werk=win+'/Werk'
    vals={'APP':app,'APP_WIN':back(app),'APP_CLI':back(app),'WERK':werk,'WERK_WIN':back(werk),
          'WERK_ESC':back(werk).replace('\\','\\\\'),'MODELLEN':win+'/Modellen','RUNTIME':back(win+'/Run'),
          'MODELPAD':back(win+'/Ollama/models'),'SNEL':tagged(p['snel']),'DIEP':tagged(p['diep'])}
    base=ROOT/'assets/bouwstenen'
    for f in sorted(base.rglob('*.in')):
        s=f.read_text('utf-8-sig')
        for k,v in vals.items():s=s.replace('__'+k+'__',v)
        if f.name.endswith('.py.in'):ast.parse(s,str(f))
        yield f.relative_to(base),s

def bouw(p,mapje,cfg,win=None):
    if mapje.exists() or mapje.is_symlink():raise FileExistsError('Nieuwe lege bestemming vereist.')
    filtercode=filtertekst(cfg)
    source=list(bronnen(p,win))if win else []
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
    a.add_argument('--bron',metavar='C:/AI-Beest',help='Maak tevens een ongeactiveerde werkkopie voor Windows met doelpaden.')
    x=a.parse_args();p=geldig(x.plan)
    bouw(p,x.uit,config(p,x.ctx_snel,x.ctx_diep,x.denk,x.route,x.visie,x.solo),x.bron)
if __name__=='__main__':main()

