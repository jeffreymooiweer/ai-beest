"""Lokale modelproef met 500 vaste opdrachten. Voert nooit een modelantwoord of functie uit."""
import argparse
import ast
import base64
import collections
import getpass
import hashlib
import json
import operator
import re
import statistics
import sys
import time
import warnings
from pathlib import Path
from beest import ROOT, read, out
from lokaal import connect, tagged, url

DATA = ROOT / 'assets/modelproef'
GROEPEN = ('taal','logica','code','gereedschap','browser','Windows','beeld','stappen','geheugen','tempo')
EXTRA = {'bedoeling':36, 'plannen':32, 'terug':32, 'rekenen':16}
REEKSEN = ('kort','volledig','extra')

def opgaven(reeks):
    if reeks not in REEKSEN:
        raise ValueError('Onbekende proef.')
    if reeks=='extra':
        for naam,n in EXTRA.items():
            items=read(DATA/(naam+'.json'))
            if len(items)!=n: raise ValueError('Onvolledige aanvullende proef.')
            for item in items:
                yield {**item,'groep':naam}
        return
    vragen=read(DATA/'vragen.json')
    functies=read(DATA/'functies.json')
    aantallen=collections.Counter(o['g'] for o in vragen)
    if [aantallen[i] for i in range(10)]!=[50,50,75,75,50,50,50,50,25,25]:
        raise ValueError('Onvolledige proef.')
    gezien=set()
    for x in vragen:
        g=x['g']
        if reeks=='kort' and g in gezien: continue
        gezien.add(g)
        if 'tools' in x: x['tools']=functies[x['tools']]
        if 'png' in x:
            if not re.fullmatch(r'p[0-4][0-9]\.png',x['png']): raise ValueError('Ongeldig testbeeld.')
            x['img']=base64.b64encode((DATA/x['png']).read_bytes()).decode('ascii')
        yield {**x,'groep':GROEPEN[g]}

def formule(expr,testen):
    # Lees uitsluitend begrensde gehele rekenbewerkingen. Geen eval, imports of gegenereerde code.
    if len(expr)>116: return False
    tree=ast.parse(expr.strip(),mode='eval').body
    if len(list(ast.walk(tree)))>48: return False
    def getal(node,x,y):
        if type(node)is ast.Constant and type(node.value)is int and abs(node.value)<=1000:return node.value
        if type(node)is ast.Name and node.id in ('x','y'):return x if node.id=='x' else y
        if type(node)is ast.UnaryOp and type(node.op)is ast.USub:return -getal(node.operand,x,y)
        if type(node)is ast.BinOp:
            fn={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod}[type(node.op)]
            antwoord=fn(getal(node.left,x,y),getal(node.right,x,y))
            if abs(antwoord)>10**10: raise ValueError()
            return antwoord
        if type(node)is ast.Call and type(node.func)is ast.Name and not node.keywords:
            fn={'min':min,'max':max,'abs':abs}[node.func.id]
            return fn(*(getal(z,x,y)for z in node.args))
        raise ValueError()
    return all(getal(tree,x,y)==r for x,y,r in testen)

def uniek(parens):
    d=dict(parens)
    if len(d)!=len(parens): raise ValueError('Dubbele sleutel.')
    return d

def juist(x,antwoord,tools):
    def norm(s):return str(s).strip().strip('.*" ').casefold()
    soort=x['z']
    a=x['a']
    try:
        if soort=='tool':
            if len(tools)!=1:return False
            fn=tools[0]['function']
            d=fn['arguments']
            if isinstance(d,str):d=json.loads(d,object_pairs_hook=uniek)
            return (fn['name']==a[0] and isinstance(d,dict) and d.keys()==a[1].keys() and
                    all((v==d[p] if p in ('naam','url','pad') else str(v).casefold()==str(d[p]).casefold())
                        for p,v in a[1].items()))
        if tools:return False
        if soort=='herstel':return formule(antwoord,a)
        if soort=='json':
            b=json.loads(antwoord,object_pairs_hook=uniek)
            return json.dumps(b,sort_keys=True)==json.dumps(a,sort_keys=True)
        if soort=='reeks':return bool(re.fullmatch('[a-zA-Z ,>→-]+',antwoord)) and re.sub('[^a-zA-Z]','',antwoord).upper()==a
        if soort=='lang':return len(antwoord)>250 and any(w in antwoord.casefold() for w in a)
        return soort=='tekst' and norm(antwoord)==norm(a)
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,SyntaxError,RecursionError):
        return False

def verzoek(x,model,visie,context,denken):
    ms=([dict(role='system',content=x['sys'])] if x.get('sys') else [])+x.get('hist',[])
    zin=dict(role='user',content=x['q'])
    if x.get('img'):
        if visie:zin['images']=[x['img']]
        else:zin['content']='OCR uit een scherm. Gebruik alleen deze schermtekst.\n'+x['ocr']+'\n'+x['q']
    lim=x.get('lim',80 if x['z']=='tool' else 64 if x['z']=='json' else 44)
    body=dict(model=model,stream=False,messages=ms+[zin],
              options=dict(temperature=0,seed=12,repeat_penalty=1.0,num_ctx=context,num_predict=lim))
    if denken:body['think']=False
    if x.get('tools'):body['tools']=x['tools']
    if x.get('fmt'):body['format']=x['fmt']
    return body

def samenvatting(rijen):
    def mediaan(k):
        a=[r[k]for r in rijen if r.get(k)!=None]
        return round(statistics.median(a),3) if a else None
    return dict(aantal=len(rijen),goed=sum(r['goed']for r in rijen),fouten=sum('fout'in r for r in rijen),
                mediaan_s=mediaan('seconden'),mediaan_tok_s=mediaan('tok_s'),mediaan_laden_s=mediaan('laden'))

def meet(stuur,model,context,visie,denken,x):
    vraag=verzoek(x,model,visie,context,denken)
    t=time.monotonic()
    v=stuur('/api/chat',vraag)
    sec=time.monotonic()-t
    if v.get('model')!=model or not v.get('done') or v.get('error'):raise ValueError('Ongeldige meting.')
    antwoord=v['message']
    s=(antwoord.get('content') or '').strip()
    calls=antwoord.get('tool_calls') or []
    return dict(goed=juist(x,s,calls),seconden=round(sec,4),
                tok_s=round(v['eval_count']*1e9/v['eval_duration'],3) if v.get('eval_duration') else None,
                laden=round(v['load_duration']/1e9,4) if 'load_duration'in v else None,
                tokens=v.get('eval_count'),invoer=v.get('prompt_eval_count'),aantal_tools=len(calls),
                afgekapt=v.get('done_reason')=='length')

def beproef(mapje,stuur,modellen,reeks='kort',context=8192,denken=True,webui=False,hervat=False):
    if not 1024<=context<=1048576:raise ValueError('Kies een eerder geteste context.')
    if not 1<=len(modellen)<=16 or len(set(modellen))!=len(modellen):raise ValueError('Kies 1 tot 16 unieke lokale modellen.')
    for model in modellen:tagged(model)
    if mapje.is_symlink()or mapje.exists()!=hervat:raise ValueError('Gebruik een nieuwe proefmap of hervat de bestaande proef.')
    vragen=list(opgaven(reeks))
    versies={}
    tags={r['name']:r for r in stuur('/api/tags',None)['models']}
    for model in modellen:
        info=tags.get(model)
        if not info or not re.fullmatch('[0-9a-f]{64}',info.get('digest','')):raise ValueError('Lokale tag of volledige digest ontbreekt.')
        meta=stuur('/api/show',dict(model=model))
        if any(o.get(k) for o in (info,meta) for k in ('remote_model','remote_host')):raise ValueError('Gebruik een lokaal model.')
        versies[model]={'sha256':info['digest'],'beeld':'vision' in (meta.get('capabilities')or [])}
    h=hashlib.sha256(json.dumps(vragen,sort_keys=True).encode()).hexdigest()
    instellingen=dict(schema=1,reeks=reeks,versies=versies,volgorde=modellen,context=context,vragen=h,
                      beoordelaar=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      denkoptie_uit=denken,via_webui=webui)
    if hervat:
        if read(mapje/'proef.json')!=instellingen:raise ValueError('Testset, script, instellingen of modelversie wijkt af.')
    else:
        mapje.mkdir(mode=0o700,parents=True)
        out(instellingen,mapje/'proef.json')
    scores=[]
    for n,model in enumerate(modellen,1):
        vis=versies[model]['beeld']
        rijen=[]
        for i,x in enumerate(vragen,1):
            if (mapje/'STOP').exists():raise InterruptedError('Proef gestopt.')
            bestand=mapje/f'{n:02}-{i:03}.json'
            if bestand.is_symlink():raise ValueError('Onverwachte verwijzing.')
            if bestand.exists():
                r=read(bestand)
                if (r['id'],r['groep'])!=(x['i'],x['groep']):raise ValueError('Ander meetpunt.')
            else:
                try:
                    r=meet(stuur,model,context,vis,denken,x)
                except (OSError,ValueError,TypeError,KeyError) as err:
                    r=dict(goed=False,fout=type(err).__name__)
                r.update(id=x['i'],groep=x['groep'])
                out(r,bestand)
                if len(rijen)>=2 and all('fout'in v for v in [*rijen[-2:],r]):
                    raise ValueError('Drie technische fouten op rij. Controleer de lokale aansluiting en modelondersteuning.')
            rijen.append(r)
            if i%25==0:print(f'Model {n}, {i}/{len(vragen)}',flush=True)
        groepen={g:samenvatting([r for r in rijen if r['groep']==g]) for g in dict.fromkeys(r['groep'] for r in rijen)}
        lange=[r for r in rijen if r.get('tokens')==128 and r['groep']=='tempo']
        s=dict(model=model,beeld='origineel' if vis else 'geleverde schermtekst',groepen=groepen,
               tempo128=samenvatting(lange),**samenvatting(rijen))
        scores.append(s)
        print(f"Model {n}  {s['goed']}/{len(vragen)} goed  {s['fouten']} technische fouten  mediaan {s['mediaan_s']} s",flush=True)
    file=mapje/'vergelijking.json'
    if not file.exists():out(scores,file)
    elif read(file)!=scores:raise ValueError('De samenvatting wijkt af.')
    return scores

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--map',type=Path,required=True)
    a.add_argument('--model',action='append',required=True,metavar='MODEL:TAG')
    a.add_argument('--reeks',choices=REEKSEN,default='kort')
    a.add_argument('--context',type=int,default=8192)
    a.add_argument('--zonder-denkoptie',action='store_true')
    a.add_argument('--hervat',action='store_true')
    g=a.add_mutually_exclusive_group(required=True)
    g.add_argument('--webui')
    g.add_argument('--ollama')
    opt=a.parse_args()
    base=url(opt.webui or opt.ollama)
    sleutel=None
    if opt.webui:
        if not sys.stdin.isatty():a.error('Gebruik de eigen interactieve terminal.')
        with warnings.catch_warnings():
            warnings.simplefilter('error',getpass.GetPassWarning)
            sleutel=getpass.getpass('Eigen lokale WebUI API-sleutel (verborgen, tijdelijk) ').strip()
        if not sleutel:a.error('Geen sleutel ontvangen.')
    def stuur(pad,data):
        with connect(base,('/ollama' if opt.webui else '')+pad,data,token=sleutel,timeout=200)as f:
            raw=f.read(4*1024*1024+1)
            if len(raw)>4*1024*1024:raise ValueError('Onverwacht groot antwoord.')
            return json.loads(raw,object_pairs_hook=uniek)
    scores=beproef(opt.map,stuur,opt.model,opt.reeks,opt.context,not opt.zonder_denkoptie,bool(opt.webui),opt.hervat)
    if any(v['fouten']for v in scores):raise SystemExit(2)

if __name__=='__main__':
    try:main()
    except (ValueError,OSError)as e:raise SystemExit(str(e))
