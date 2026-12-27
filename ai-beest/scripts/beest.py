"""Lokale inventaris en reproduceerbaar voorstel. Geen netwerk of installatie."""
import argparse,csv,ctypes,json,os,platform,re,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODULES="basis stem web kennis documenten code pc taken beheer taal beeld foto media audio video muziek cad blender game".split()
def read(p):
    return json.loads(Path(p).read_text('utf-8-sig'))
def out(obj,p=None):
    if not p:
        print(json.dumps(obj,ensure_ascii=True,indent=2));return
    p=Path(p)
    with p.open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def cmd(*a):
    try:return subprocess.run(a,capture_output=True,timeout=12,check=True,encoding='utf-8',errors='replace',stdin=subprocess.DEVNULL).stdout.strip()
    except (OSError,subprocess.SubprocessError):return ''
def hardware(disk='.'):
    root=Path(disk).resolve()
    if not root.is_dir():raise ValueError('Kies een bestaande map op de beoogde modelschijf.')
    system=platform.system()
    ram=0;gpus=[];warnings=[]
    def add(n,b=0,kind=None):
        if not n or re.search('Remote Display|Virtual Display|Basic Render|Microsoft Basic',n,re.I):return
        vendor=kind or next((v for regex,v in [('nvidia','nvidia'),('amd|radeon','amd'),('intel|arc','intel'),('apple','apple')] if re.search(regex,n,re.I)),'overig')
        if any(x['naam'].casefold().replace('nvidia ','')==n.casefold().replace('nvidia ','') for x in gpus):return
        gpus.append({'naam':n,'vendor':vendor,'vram_gib':round(int(b or 0)/2**30,2),'gedeeld':vendor=='apple'})
    for l in cmd('nvidia-smi','--query-gpu=name,memory.total','--format=csv,noheader,nounits').splitlines():
        try:n,v=l.rsplit(',',1);add(n.strip(),int(v)*1048576,'nvidia')
        except ValueError:pass
    if system=='Windows':
        ps=r"""
$ErrorActionPreference='SilentlyContinue'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$gpu=@(Get-ChildItem 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}' |Where-Object {$_.PSChildName -match '^\d{4}$'}|ForEach-Object {$v=Get-ItemProperty $_.PSPath;[pscustomobject]@{n=$v.DriverDesc;b=$v.'HardwareInformation.qwMemorySize'}})
$ad=@(Get-CimInstance Win32_VideoController|Where-Object {$_.ConfigManagerErrorCode -eq 0}|ForEach-Object {$name=$_.Name;$v=$gpu|Where-Object {$_.n -eq $name}|Select-Object -First 1;[pscustomobject]@{n=$name;b=[uint64]$v.b}})
[pscustomobject]@{ram=[uint64](Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory;ad=$ad}|ConvertTo-Json -Compress -Depth 4
"""
        data=cmd('powershell.exe','-NoProfile','-NonInteractive','-Command',ps)
        try:
            a=json.loads(data);ram=int(a['ram'])
            for g in a['ad']:add(g['n'],g['b'])
        except (ValueError,TypeError,KeyError):warnings.append('Controleer Windows-geheugen en GPU handmatig.')
    elif system=='Darwin':
        ram=int(cmd('sysctl','-n','hw.memsize') or 0)
        if platform.machine()=='arm64':add(cmd('sysctl','-n','machdep.cpu.brand_string') or 'Apple Silicon',0,'apple')
        else:warnings.append('Controleer Metal en Intel Mac-ondersteuning voor de gekozen versie.')
    elif system=='Linux':
        try:ram=int(re.search(r'MemTotal:\s+(\d+)',Path('/proc/meminfo').read_text())[1])*1024
        except (OSError,TypeError):pass
        for d in Path('/sys/class/drm').glob('card[0-9]*/device'):
            if not d.parent.name[4:].isdigit():continue
            try:
                v={'0x1002':'amd','0x10de':'nvidia','0x8086':'intel'}.get((d/'vendor').read_text().strip())
                if not v or (v=='nvidia' and gpus and any(x['vendor']==v for x in gpus)):continue
                size=(d/'mem_info_vram_total')
                add(cmd('lspci','-s',d.resolve().name).partition(': ')[2] or v.upper(),int(size.read_text()) if size.exists() else 0,v)
            except (ValueError,OSError):pass
        if 'microsoft' in platform.release().lower():warnings.append('WSL. Controleer ook host en werkelijke GPU-doorgifte.')
    if not ram:warnings.append('RAM onbekend. Bevestig dit vóór installatie.')
    if not gpus or not any(g['vram_gib'] or g['gedeeld'] for g in gpus):warnings.append('Geen betrouwbare VRAM-meting. Controleer iGPU, driver of container.')
    folders=[Path.home()/'AppData/Local/Programs/Ollama/ollama.exe',Path(os.getenv('ProgramFiles','C:/Program Files'))/'Ollama/ollama.exe'] if system=='Windows' else [Path('/Applications/Ollama.app/Contents/MacOS/Ollama'),Path('/usr/local/bin/ollama'),Path('/opt/homebrew/bin/ollama')]
    gevonden={n:bool(shutil.which(n)) for n in ('ollama','docker','open-webui','ffmpeg','git','nvidia-smi','rocminfo','vulkaninfo','blender','godot','dotnet')}
    gevonden['ollama']=gevonden['ollama'] or any(p.is_file() for p in folders)
    return {'os':system,'arch':platform.machine(),'threads':os.cpu_count(),'ram_gib':round(ram/2**30,2),
            'vrij_gib':round(shutil.disk_usage(root).free/2**30,1),'gpu':gpus,'aanwezig':gevonden,'meldingen':warnings}
def phases():
    with (ROOT/'references/fasen.psv').open(encoding='utf-8-sig')as f: return list(csv.DictReader(f,delimiter='|'))
def validate(p):
    if not isinstance(p,dict):raise ValueError('Een profiel is een JSON-object.')
    if p.get('modelproef','kort') not in ('kort','volledig','extra'):raise ValueError('Kies een bekende modelproef.')
    if p.get('browser','vragen') not in ('vragen','edge','opera','chrome','anders'):raise ValueError('Onbekende browservoorkeur.')
    if p.get('intake_nodig'):raise ValueError('Vraag eerst de eigen modelnamen en omvang, vul snel, diep en gewichten_gib in en verwijder intake_nodig.')
    posten=p.get('opslag_gib',{})
    if not isinstance(posten,dict)or not all(type(v)in (int,float) and 0<=v<=100000 for v in posten.values()):raise ValueError('Geef per aanvullende opslagpost de benodigde GiB.')
    for k,options in {'opstelling':['een','gesplitst'],'webui':['native','docker','bestaand'],'doel':['snel','balans','kwaliteit'],'familie':['standaard','abliterated','eigen'],'toegang':['lokaal','lan','vpn','domein'],'gebruik':['prive','zakelijk'],'bediening':['uit','bevestigen'],'netwerk':['offline','download','internet']}.items():
        if p.get(k) not in options:raise ValueError(k+' vraagt een keuze uit '+', '.join(options))
    if type(p.get('modules'))!=list or any(k not in MODULES for k in p['modules']):raise ValueError('Onbekende module.')
    if ('pc'in p['modules'])!=(p['bediening']=='bevestigen'):raise ValueError('Kies expliciet de pc-module met bevestiging of schakel hem uit.')
    if p['netwerk']!='internet' and 'web' in p['modules']:raise ValueError('Online zoeken vereist internet tijdens gebruik. Bespreek de keuze.')
    if type(p.get('max_gib'))!=int or not 1<=p['max_gib']<=100000:raise ValueError('Geef het maximale aantal GiB op.')
    if type(p.get('gebruikers'))!=int or not 1<=p['gebruikers']<=10000:raise ValueError('Aantal gelijktijdige gebruikers ontbreekt.')
    if p['familie']=='eigen':
        for k in ['snel','diep']:
            if not re.fullmatch(r'[\w][\w.-]*(?:/[\w][\w.-]*)?:[\w][\w.-]*',p.get(k,'')) or '..' in p[k] or any(t in p[k].lower() for t in ('cloud','latest')):raise ValueError('Geef een lokaal model met expliciete tag bij '+k)
        if not isinstance(p.get('gewichten_gib'),(int,float)) or not 0<p['gewichten_gib']<100000:raise ValueError('Meet de totale modelomvang.')
def proefmodellen(p,ram,v,ruimte,fast,deep):
    """Alternatieven per stuk. Voer geen extra download uit op basis van een schatting."""
    if p['familie']!='abliterated' or p['netwerk']=='offline' or p['gebruik']!='prive':return []
    opties=[
        ('huihui_ai/gemma-4-abliterated:12b-qat',12,10,20,'planning en rekenherstel'),
        ('huihui_ai/Qwen3.8-abliterated:27b-q3_K',18,15,30,'plancontrole en complexe taken'),
        ('huihui_ai/qwen3.5-abliterated:9b-q8_0',12,12,16,'hogere precisie bij korte antwoorden'),
        ('mesakh123/nemotron-3.5-bolt-abliterated:e4b',11,10,16,'doorvoer bij korte antwoorden')]
    if p['doel']=='snel':opties=opties[-1:]
    return [dict(model=m,extra_gib=g,proef=taak)for m,g,kaart,geheugen,taak in opties
            if m not in (fast,deep) and ruimte>=g and ram>=geheugen and v>=kaart]

def plan(p,h):
    validate(p)
    mods=sorted(set(['basis']+p['modules']),key=MODULES.index)
    rows=phases()
    if [int(r['nr'])for r in rows]!=list(range(1,109)):raise ValueError('Onvolledige fasenlijst.')
    gpus=h['gpu'];ram=float(h['ram_gib']);free=float(h['vrij_gib'])
    g=max(gpus,key=lambda x:ram*.65 if x.get('gedeeld') else x['vram_gib'],default=None)
    if 'gpu_index' in p:
        if type(p['gpu_index'])!=int or not 0<=p['gpu_index']<len(gpus):raise ValueError('Kies een bestaande GPU-index.')
        g=gpus[p['gpu_index']]
    vendor=g['vendor'] if g else 'cpu'
    unified=bool(g and g.get('gedeeld'))
    v=ram*.60 if unified else float(g['vram_gib'] if g else 0)
    backend={'apple':'Metal op de host','nvidia':'CUDA, controleer driver en eventueel container-runtime','amd':'ROCm indien ondersteund, anders Vulkan-proef op de host','intel':'Vulkan-proef op de host, anders CPU','cpu':'CPU'}.get(vendor,'controleer runtime')
    note=list(h.get('meldingen',[]));blokkades=[]
    if ram<7:blokkades.append('RAM onbekend of onder 7 GiB. Eerst handmatig controleren en klein proefmodel kiezen.')
    if free<10:blokkades.append('Te weinig vrije opslag voor een nieuwe standaardinstallatie.')
    if len(gpus)>1:note.append('VRAM wordt niet opgeteld. Bevestig actieve kaart, runtime en verdeling.')
    if p['gebruikers']>1:note.append('Meet gelijktijdige sessies en contextkosten per gebruiker. Start met één actieve inferentie.')
    if 'pc' in mods:
        if h['os']!='Windows':note.append('De Windows-hulpen zijn hier niet geschikt. Beoordeel een afzonderlijke ondersteunde pc-koppeling.')
        elif p.get('browser','vragen') in ('opera','edge','chrome'):note.append('Controleer de gekozen browser op Windows vóór koppeling: '+p['browser'])
        else:note.append('Vraag naar de gewenste browser. Gebruik geen vervangende browser zonder overleg.')
    if p.get('modelproef') in ('volledig','extra'):note.append('Begroot de meettijd na een korte proef en bespreek welke modellen je wilt vergelijken.')
    if p['opstelling']=='gesplitst':note.append('Dit rapport hoort bij de modelhost. Meet de WebUI-host apart. Koppel via privéroute.')
    if vendor=='apple':note.append('Systeem en GPU delen RAM. Draai Ollama op de Mac buiten Docker.')
    if p['toegang']!='lokaal':note.append('Begin op loopback, verifieer HTTPS en toegang voordat je clients toevoegt.')
    if p['netwerk']=='offline':note.append('Alle modellen en pakketten moeten al geverifieerd aanwezig of meegebracht zijn.')
    if p['gebruik']=='zakelijk':note.append('Controleer per gewicht, runtime, stem en uitvoer de zakelijke gebruiksrechten.')
    if p['familie']=='abliterated':note.append('Communityvariant op verzoek. Controleer herkomst, gebruiksrechten en extra afscherming voor tools.')
    extra=sum(p.get('opslag_gib',{}).values())
    ruimte=min(p['max_gib'],free-12)-extra
    if not p.get('opslag_gib'):note.append('Begroot aanvullende software, gewichten, tijdelijke bestanden en caches via opslag_gib voordat je installeert.')
    if p['familie']=='eigen':
        fast,deep=p['snel'],p['diep'];weight=float(p['gewichten_gib'])
    else:
        prefix='huihui_ai/qwen3.5-abliterated:' if p['familie']=='abliterated' else 'qwen3.5:'
        cap=9 if (v>=9 and ram>=14) or (ram>=28 and p['doel']=='kwaliteit') else 4 if v>=5 and ram>=10 or ram>=14 else 2
        if p['doel']=='snel' and v<5:cap=2
        fast=prefix+str(cap)+('B' if cap<9 and p['familie']=='abliterated' else 'b');deep=fast
        weight={2:3.1,4:4,9:7.5}[cap]
        if p['doel']!='snel':
            if (ram>=60 and v>=12) or (unified and ram>=48) or (v>=32 and ram>=30):
                special=p['familie']=='abliterated' and ((ram>=60 and not unified and v>=12) or v>=44) and ruimte>=weight+37
                if ruimte>=weight+25:
                    deep='huihui_ai/Qwen4-abliterated:35b-a3b-UD-Q4_K_M' if special else prefix+'35b'
                    weight+=37 if special else 25
            elif cap<9 and ram>=20 and ruimte>=weight+7.5:
                deep=prefix+'9b';weight+=7.5
        if weight>ruimte and ruimte>=3.1:
            maat=4 if ruimte>=4 and cap>=4 else 2
            fast=deep=prefix+str(maat)+('B' if p['familie']=='abliterated' else 'b')
            weight=4 if maat==4 else 3.1;note.append('Kleinere keuze door de ingestelde opslaggrens.')
    if weight>ruimte:blokkades.append('Opslaggrens bereikt, inclusief extra posten en 12 GiB vrije werkreserve. Meet al aanwezige bestanden apart.')
    if fast!=deep:note.append('Meet koude wissels en gedeeltelijke CPU-uitvoering. Zet het tweede model pas standaard in bij kwaliteitswinst.')
    if fast==deep:note.append('Eén taalmodel met twee profielen. Overweeg een groter model pas na meting.')
    ctx=4096 if ram<12 or v<4 else 8192 if v<10 else 16384 if v<20 else 32768
    if p['gebruikers']>1:ctx=max(4096,ctx//2)
    if p['doel']=='snel':ctx=min(ctx,8192)
    if p['familie']=='eigen':ctx=min(ctx,4096)
    if p['doel']=='kwaliteit' and v>=14:ctx=max(ctx,16384)
    required=[r for r in rows if set(r['modules'].split(','))&set(mods)]
    kandidaten=[] if blokkades else proefmodellen(p,ram,v,ruimte-weight,fast,deep)
    if kandidaten:note.append('Vergelijk optionele kandidaten één voor één. De extra ruimte staat los van de basistelling. Meet opnieuw na iedere download.')
    if set(mods)&set('beeld foto media audio muziek video blender'.split()):note.append('Media en renders na elkaar starten. Meet echte extra schijfruimte inclusief encoder, VAE en tijdelijke uitvoer.')
    if p['opstelling']=='gesplitst' and p['webui']=='docker':note.append('Gebruik een privéroute vanuit de container. Geen gepubliceerde Ollama-poort.')
    return dict(schema=1,profiel=p,modules=mods,hardware=h,backend=backend,kaart=g,snel=fast,diep=deep,kandidaten=kandidaten,
       taalmodellen_gib_schatting=round(weight,2),overige_gib_schatting=round(extra,2),totaal_gib_schatting=round(extra+weight,2),resterend_gib=round(ruimte-weight,2),basiscontext=ctx,contextproeven=[ctx,ctx*2,ctx*4],keuzes=note,
       blokkades=blokkades,fasen=[int(r['nr']) for r in required],proeven=[int(r['nr'])for r in required if r['aanpak'].startswith(('proef ','toegang '))],
       status='Voorstel. Controleer rechten, versies, extra opslag en prestaties vóór ingebruikname.')
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('actie',choices=['scan','plan','fasen'])
    for k in ('profiel','hardware','uit'):a.add_argument('--'+k)
    a.add_argument('--schijf',default='.')
    args=a.parse_args()
    if args.actie=='scan':x=hardware(args.schijf)
    elif args.actie=='fasen':x=phases()
    else:
        if not args.profiel:a.error('Kies --profiel.')
        x=plan(read(args.profiel),read(args.hardware)if args.hardware else hardware(args.schijf))
    out(x,args.uit)
if __name__=='__main__':main()
