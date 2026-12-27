"""Start een lokale WebUI en beheer een afgebakende lijst van taalmodellen."""
import argparse,os,json,subprocess,re,secrets,sys,venv,socket,urllib.request,urllib.parse
from pathlib import Path
from beest import read,plan,phases,ROOT

def geldig(p):
    p=read(p)
    return plan(p['profiel'],p['hardware'])
def auto_alias(naam):
    if not isinstance(naam,str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,80}',naam):
        raise ValueError('Gebruik de lokale WebUI-model-ID met letters, cijfers, punt, streepje of onderstreping.')
    return naam
def poort(n):
    if not 1024<=n<=65535:raise ValueError('Kies een vrije gebruikerspoort.')
    return n
def url(s):
    u=urllib.parse.urlsplit(s)
    if u.scheme!='http' or u.hostname not in ['127.0.0.1','localhost','::1'] or u.username or u.password or u.query or u.fragment or u.path not in ('','/') or not u.port:raise ValueError('Gebruik loopback met poort en zo nodig een tunnel.')
    return s.rstrip('/')
class StopRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a):raise ValueError('Geen omleiding toegestaan op lokale API.')
def connect(base,endpoint,body=None,token=None,timeout=240):
    hdr={'Content-Type':'application/json'}
    if token:hdr['Authorization']='Bearer '+token
    req=urllib.request.Request(url(base)+endpoint,None if body is None else json.dumps(body).encode(),headers=hdr)
    return urllib.request.build_opener(urllib.request.ProxyHandler({}),StopRedirect()).open(req,timeout=timeout)
def api(base,endpoint,body=None,timeout=240):
    with connect(base,endpoint,body,timeout=timeout)as f:return json.load(f)
def tagged(s):
    if not re.fullmatch(r'[\w][\w.-]*(?:/[\w][\w.-]*)?:[\w][\w.-]*',s)or 'cloud' in s.lower()or 'latest' in s.lower():raise ValueError('Controleer de lokale herkomst en vaste tag van '+s)
    return s
def modelnamen(p):return list(dict.fromkeys(tagged(p[n])for n in ('snel','diep')))
def modelactie(p,base,pull):
    tags={x['name']:x for x in api(base,'/api/tags')['models']}
    for name in modelnamen(p):
        if name.casefold() not in {k.casefold() for k in tags}:
            if not pull:raise ValueError('Ontbreekt lokaal: '+name)
            if p['profiel']['netwerk']=='offline':raise ValueError('Profiel is offline.')
            print('Ophalen',name,flush=True)
            with connect(base,'/api/pull',dict(model=name,stream=True),timeout=1200)as f:
                last=''
                for line in f:
                    if not line.strip():continue
                    o=json.loads(line)
                    if o.get('error'):raise RuntimeError('Modeldownload mislukt. Controleer tag en rechten.')
                    last=o.get('status','')
                if last!='success':raise RuntimeError('Geen bevestigde download.')
            tags={x['name']:x for x in api(base,'/api/tags')['models']}
        name=next(k for k in tags if k.casefold()==name.casefold())
        meta=api(base,'/api/show',dict(model=name))
        if meta.get('remote_model')or meta.get('remote_host')or tags[name].get('remote_host'):raise ValueError('Externe proxy geweigerd.')
        print(name,tags[name]['digest'],round(tags[name]['size']/2**30,2),'GiB',meta.get('capabilities',[]))
def vrij(port):
    with socket.socket() as test:test.bind(('127.0.0.1',poort(port)))
def versie(v):
    if not re.fullmatch(r'\d+\.\d+\.\d+',v or ''):raise ValueError('Kies een geverifieerde stabiele x.y.z-versie.')
    return v
def compose(p,web,runner,port,modelport,accelerator):
    for image,prefix in [(web,'ghcr.io/open-webui/open-webui'),(runner,'ollama/ollama')]:
        if not re.fullmatch(re.escape(prefix)+r'(?::[\w.-]+)?@sha256:[0-9a-f]{64}',image):raise ValueError('Pin beide officiële images op hun digest.')
    if port==modelport:raise ValueError('Gebruik verschillende poorten.')
    if p['hardware']['os']=='Darwin' and p['kaart'] and p['kaart']['vendor']=='apple':raise ValueError('Gebruik native Ollama voor Metal.')
    ui=dict(image=web,ports=[f'127.0.0.1:{poort(port)}:8080'],environment={'OLLAMA_BASE_URL':'http://ollama:11434','WEBUI_URL':f'http://localhost:{port}','WEBUI_AUTH':'true','ENABLE_OPENAI_API':'false','WEBUI_SECRET_KEY':'$'+'{AI_BEEST_SECRET:?Gebruik een lokale geheime waarde}'},volumes=['webdata:/app/backend/data'],depends_on=['ollama'],restart='unless-stopped')
    llm=dict(image=runner,ports=[f'127.0.0.1:{poort(modelport)}:11434'],volumes=['modeldata:/root/.ollama'],environment={'OLLAMA_NO_CLOUD':'1','OLLAMA_NUM_PARALLEL':'1'},restart='unless-stopped')
    if accelerator=='cuda':
        if not p['kaart'] or p['kaart']['vendor']!='nvidia':raise ValueError('Geen gekozen NVIDIA-kaart.')
        llm['gpus']='all'
    if accelerator=='rocm':
        if p['hardware']['os']!='Linux'or not p['kaart'] or p['kaart']['vendor']!='amd':raise ValueError('Controleer AMD-kaart en Linux.')
        llm['devices']=['/dev/kfd:/dev/kfd','/dev/dri:/dev/dri']
    return {'services':{'open-webui':ui,'ollama':llm},'volumes':{'webdata':{},'modeldata':{}}}
def native(p,site,port,base,release,mode):
    if p['profiel']['webui']!='native':raise ValueError('Kies native alleen voor een nieuwe losse installatie.')
    release=versie(release)
    if not site or not site.is_absolute():raise ValueError('Gebruik --map met een absoluut pad in de eigen gebruikersmap.')
    if site.is_symlink():raise ValueError('Gebruik een nieuwe echte map.')
    site=site.resolve()
    if not site.is_relative_to(Path.home().resolve()) or site==Path.home().resolve():raise ValueError('Kies een submap onder de thuismap.')
    conf=site/'installatie.json';skey=site/'webui.secret';data=site/'data'
    executable=site/'venv'/('Scripts/open-webui.exe'if os.name=='nt'else 'bin/open-webui')
    py=site/'venv'/('Scripts/python.exe'if os.name=='nt'else 'bin/python')
    spec=dict(versie=release,ollama=url(base),poort=poort(port))
    if mode=='native':
        if p['profiel']['netwerk']=='offline':raise ValueError('Gebruik vooraf gecontroleerde offline pakketten.')
        if sys.version_info[:2]not in [(3,11),(3,12)]:raise ValueError('Kies Python 3.11 of 3.12 na controle van release-eisen.')
        if site.exists():raise FileExistsError('Bestaande map behouden. Gebruik start bij een afgeronde installatie.')
        vrij(port);api(base,'/api/version',timeout=6)
        site.mkdir(mode=0o700,parents=True,exist_ok=False)
        venv.EnvBuilder(with_pip=True).create(site/'venv')
        subprocess.run([str(py),'-m','pip','install','--disable-pip-version-check','--index-url','https://pypi.org/simple','open-webui=='+release],check=True)
        if not executable.is_file():raise RuntimeError('Controleer de gekozen Open WebUI-release.')
        data.mkdir(mode=0o700)
        with os.fdopen(os.open(skey,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w')as f:f.write(secrets.token_urlsafe(48))
        conf.write_text(json.dumps(spec),'utf8')
        print('Geïnstalleerd. Gebruik actie start en maak meteen lokaal de eerste beheerder.')
    else:
        if read(conf)!=spec or not executable.is_file() or not skey.is_file():raise ValueError('Startgegevens wijken af. Controleer de installatie.')
        vrij(port);api(base,'/api/version',timeout=6)
        env=dict(os.environ,WEBUI_AUTH='true',ENABLE_OPENAI_API='false',OLLAMA_BASE_URL=base,OLLAMA_BASE_URLS=base,
               DATA_DIR=str(data),WEBUI_SECRET_KEY=skey.read_text().strip(),WEBUI_URL='http://localhost:'+str(port),HOST='127.0.0.1',PORT=str(port))
        if p['profiel']['netwerk']=='offline':env.update(OFFLINE_MODE='true',HF_HUB_OFFLINE='1')
        print('Open http://localhost:'+str(port),flush=True)
        subprocess.run([str(executable),'serve','--host','127.0.0.1','--port',str(port)],cwd=site,env=env,check=True)
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('actie',choices=['overzicht','modellen','ophalen','native','start','compose'])
    a.add_argument('plan');a.add_argument('--uitvoeren',action='store_true');a.add_argument('--poort',type=int,default=3000);a.add_argument('--modelpoort',type=int,default=11435)
    a.add_argument('--ollama',default='http://127.0.0.1:11434');a.add_argument('--map',type=Path);a.add_argument('--versie')
    a.add_argument('--web-image');a.add_argument('--model-image');a.add_argument('--accelerator',choices=['cpu','cuda','rocm'],default='cpu')
    a.add_argument('--kandidaat',help='Test één extra kandidaat uit het herberekende plan.')
    x=a.parse_args();p=geldig(x.plan)
    if x.kandidaat:
        if x.actie not in ('modellen','ophalen') or x.kandidaat not in [r['model']for r in p['kandidaten']]:
            raise ValueError('Kies voor deze proef één voorgestelde kandidaat uit overzicht.')
        p={**p,'snel':x.kandidaat,'diep':x.kandidaat}
    if x.actie=='overzicht':
        print(p['backend'],modelnamen(p),p['basiscontext'])
        for r in p['kandidaten']:print('Optionele proef',r['model'],r['extra_gib'],'GiB extra begroot voor',r['proef'])
        for r in phases():
            if int(r['nr'])in p['fasen']:print(r['nr'],r['techniek'],'|',r['bewijs'])
        return
    if x.actie=='modellen':return modelactie(p,x.ollama,False)
    if p['blokkades']:raise ValueError(str(p['blokkades']))
    if x.actie=='compose':
        if p['profiel']['opstelling']!='een'or p['profiel']['webui']!='docker':raise ValueError('Deze Compose-uitvoer is uitsluitend voor een nieuwe gezamenlijke Docker-host.')
        spec=compose(p,x.web_image or '',x.model_image or '',x.poort,x.modelpoort,x.accelerator)
        print(json.dumps(spec,indent=2));return
    if not x.uitvoeren:
        print('Voorvertoning',x.actie,'WebUI',x.versie or '-',x.poort,'Ollama',url(x.ollama),modelnamen(p),'map',x.map or '-')
        return
    if x.actie=='ophalen':return modelactie(p,x.ollama,True)
    native(p,x.map,x.poort,x.ollama,x.versie,x.actie)
if __name__=='__main__':main()
