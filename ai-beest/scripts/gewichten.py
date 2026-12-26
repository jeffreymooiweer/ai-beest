"""Pin en controleer geselecteerde publieke Hugging Face-modelbestanden. Geen volledige repositories."""
from pathlib import Path
import argparse,hashlib,os,re,shutil,stat,sys
from beest import out,read
from lokaal import geldig
EXT={'.safetensors','.gguf','.onnx','.json','.model','.txt','.tiktoken','.yaml','.vocab','.merges','.onnx_data'}
def veilig(s):
    if not isinstance(s,str)or len(s)>230 or not all(re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9_.-]*',v) and not re.fullmatch('(?i)(?:aux|prn|nul|con|com[0-9]|lpt[0-9])',v.split('.')[0])and not v.endswith('.') for v in s.split('/')) or Path(s).suffix.lower() not in EXT:
        raise ValueError('Gebruik expliciet gekozen, ondersteunde gewichten en databestanden zonder wildcards.')
    return s
def controle(p,x):
    if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*/[A-Za-z0-9_][A-Za-z0-9_.-]*',x['repo'])or '..' in x['repo']:raise ValueError('Verwacht een uitgever/model.')
    if x['module'] not in p['modules']:raise ValueError('Kies eerst de bijbehorende module.')
    if not re.fullmatch(r'[a-f0-9]{40}',x['revisie']):raise ValueError('Gebruik de volledige revisie.')
    names=x['bestanden']
    if not 1<=len(names)<=500 or len(set(veilig(file).casefold() for file in names))!=len(names):raise ValueError('Kies unieke bestandsnamen.')
    for info in names.values():
        if type(info['bytes'])!=int or info['bytes']<1 or not re.fullmatch('(?:[a-f0-9]{64}|[a-f0-9]{40})',info['hash']):raise ValueError('Controleer bestandsgrootte en hashes.')
    return sum(v['bytes'] for v in names.values())
def bron(p,repo,module,rev,namen):
    if p['profiel']['netwerk']=='offline':raise ValueError('Geen netwerk in dit profiel. Gebruik de lokale controle.')
    x=dict(repo=repo,module=module,revisie=rev,bestanden={n:{'hash':'0'*64,'bytes':1}for n in namen})
    controle(p,x)
    from huggingface_hub import HfApi
    meta=HfApi(endpoint='https://huggingface.co',token=False).model_info(repo,revision=rev,files_metadata=True,token=False)
    if meta.sha!=rev or meta.private or meta.gated:raise ValueError('Revisie wijkt af of toegang vereist toestemming. Sla over.')
    index={f.rfilename:f for f in meta.siblings}
    for n in namen:
        if n not in index:raise ValueError('Bestand ontbreekt in deze revisie.')
        f=index[n];x['bestanden'][n]=dict(bytes=f.size,hash=f.lfs.sha256 if f.lfs else f.blob_id)
    controle(p,x);return x
def checkfile(d,n,info):
    f=d/veilig(n)
    for k in (f,*f.parents):
        if k.is_symlink()or getattr(k.lstat(),'st_file_attributes',0)&0x400:raise ValueError('Koppeling in modelmap.')
        if k==d:break
    if not f.is_file()or f.stat().st_size!=info['bytes']:raise ValueError('Verkeerde omvang voor '+n)
    h=hashlib.sha256()
    if len(info['hash'])==40:h=hashlib.sha1(b'blob '+str(info['bytes']).encode()+b'\0',usedforsecurity=False)
    with f.open('rb') as src:
        for blok in iter(lambda:src.read(4*1024*1024),b''):h.update(blok)
    if h.hexdigest()!=info['hash']:raise ValueError('Hash wijkt af. Gebruik deze map niet. Bestand '+n)
def live(p,x,d):
    total=controle(p,x)
    if p['blokkades']:raise ValueError('Los de opslagblokkades op.')
    if total>p['profiel'].get('opslag_gib',{}).get(x['module'],0)*2**30:raise ValueError('Begroot dit pakket bij opslag_gib onder de modulenaam en maak een nieuw plan.')
    if not d.is_absolute()or not d.parent.is_dir()or d.exists()or d.is_symlink():raise ValueError('Gebruik een nieuwe absolute map onder een bestaande private map.')
    if shutil.disk_usage(d.parent).free<total+12*2**30:raise ValueError('Te weinig vrije opslag inclusief reserve.')
    origin=bron(p,x['repo'],x['module'],x['revisie'],list(x['bestanden']))
    if origin!=x:raise ValueError('De bron komt niet overeen met het manifest.')
    from huggingface_hub import hf_hub_download
    d.mkdir(mode=0o700)
    for name,info in x['bestanden'].items():
        hf_hub_download(repo_id=x['repo'],filename=name,revision=x['revisie'],local_dir=d,endpoint='https://huggingface.co',token=False)
        checkfile(d,name,info)
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('actie',choices=['raming','ophalen','toets'])
    a.add_argument('plan');a.add_argument('manifest',type=Path);a.add_argument('--repo');a.add_argument('--revisie')
    a.add_argument('--module');a.add_argument('--bestand',action='append');a.add_argument('--map',type=Path);a.add_argument('--uitvoeren',action='store_true')
    o=a.parse_args();p=geldig(o.plan)
    os.environ.update(HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_DISABLE_IMPLICIT_TOKEN='1')
    if o.actie=='raming':
        if not (o.repo and o.revisie and o.module and o.bestand)or o.manifest.exists():a.error('Kies een nieuw manifest en geef repo, revisie, module en elk bestand afzonderlijk op.')
        x=bron(p,o.repo,o.module,o.revisie,o.bestand);out(x,o.manifest)
    else:x=read(o.manifest)
    print(x['repo'],len(x['bestanden']),'bestanden,',round(controle(p,x)/2**30,4),'GiB')
    if o.actie=='raming':return
    if not o.map:a.error('Geef --map op.')
    if o.actie=='ophalen':
        if not o.uitvoeren:return print('Voorvertoning. Controleer licentie en benodigde ruimte vóór --uitvoeren.')
        live(p,x,o.map)
    else:
        for n,i in x['bestanden'].items():checkfile(o.map,n,i)
    print('Alle geselecteerde bestanden gecontroleerd.')
if __name__=='__main__':main()

