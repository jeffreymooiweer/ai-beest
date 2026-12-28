"""Geïsoleerde controles met tijdelijke opslag, een nepmodel en een nagebootste Tether-sessie."""
import asyncio
import hashlib
import io
import json
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
import bouw
import modelproef
import proefcontrole as pc

HOST='http://127.0.0.1:11434'

class Regie(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from zelftest import make
        cls.profiel=make(modules=['basis','pc','web'],bediening='bevestigen',netwerk='internet')
        cls.cfg=bouw.config(cls.profiel,regie=HOST,venster=True,denken='uit',dubbel='a'*64,hergebruik=True,
                           planners=['hulp:1='+'b'*64+'=6144','reserve:1='+'c'*64+'=2048'])
        cls.bron={f.name:s for f,s in bouw.bronnen(cls.profiel,'C:/Werkproef',cls.cfg)}
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.pad=Path(d.name)
        self.u={'id':'demo'}
        (self.pad/'beheer').write_text(hashlib.sha256(b'demo').hexdigest())
        (self.pad/'modelpc').write_text('tether:demo')
        self.aanroepen=[]
        self.online=True
        self.antw='TABLOGIN_2_3'
        async def verbinding(uid,machine):
            return self.online and uid=='demo'and machine=='tether:demo'
        async def machine(req,u,m,pad,method,body):
            self.aanroepen.append((pad,method,body))
            return dict(exit_code=0,output=[dict(data='BROWSER108_'+self.antw)])
        mock={'open_webui.utils.machines':types.SimpleNamespace(get_machine_json=machine),
              'open_webui.utils.tether':types.SimpleNamespace(get_tether_machine_connection=verbinding),
              'open_webui.utils.tool_search':types.SimpleNamespace(strip_deferred_tools_manifest=lambda t:t,build_deferred_tools_listing=lambda *a:''),
              'httpx':types.SimpleNamespace()}
        p=patch.dict(sys.modules,mock)
        p.start()
        self.addCleanup(p.stop)
        self.f,self.t=[pc.laad(self.bron[k+'85.py.in'])for k in ('compact','werkplaats')]
        for v in (self.f,self.t):
            v['STORE']=v['BASE']=self.pad
        self.obj=self.t['Tools']()
        self.filter=self.f['Filter']()
    def beurt(self,q,i='een',pc='tether:demo',*,stream=False,tool='qwen_werkplaats'):
        m=dict(model_id='qwen-auto',machine_id=pc,chat_id='draad',message_id=i,
               user_message=dict(role='user',content=q),
               tools={'specialist':dict(tool_id=tool,spec=dict(name='specialist',parameters={}),callable=lambda:None)},
               deferred_tools={'spook'})
        body=dict(messages=[m['user_message'].copy()],model=self.f['MD'][0],
                  tools=[dict(type='function',function=dict(name='spook'))])
        with redirect_stdout(io.StringIO()):
            if stream:
                body.update(stream=True,features=dict(memory=True))
                m.update(features=body['features'],params=dict(tool_approval_mode='ask'))
                body=asyncio.run(self.filter.inlet(body,m,self.u))
            antwoord=asyncio.run(self.filter.request(body,m,self.u,None))
        return m,antwoord
    def test_chat_met_geheugen(self):
        for i,(q,diep) in enumerate((
            ('Hoeveel dagen heeft februari 2024? Alleen het getal.',False),
            ('Schrijf voor SQLite één SELECT-query als antwoord. Geef alleen SQL. Tabellen a(id), b(id). Toon alle rijen uit a, ook zonder een match in b.',True),
            ('Geef alleen een JSON-object met sleutel kaart en waarde 2.',True))):
            m,a=self.beurt(q,str(i),stream=True)
            self.assertTrue(m['features']['memory'])
            self.assertFalse(m['tools'])
            self.assertNotIn('tools',a)
            self.assertEqual(a['model'],self.f['MD'][int(diep)])
            self.assertNotIn('think',a)
            self.assertNotIn('think',a['options'])
            self.assertEqual(a['options']['num_ctx'],self.cfg['context'][a['model']])
            if i==0:self.assertEqual(a['messages'][-1]['content'],'29')
            if i==1:self.assertIn('LEFT JOIN',str(a['messages']))
        self.assertFalse(self.aanroepen)

    def test_browsercontrole(self):
        for i,(q,actie) in enumerate((
            ('Staat de pagina example.com open in Chrome?', 'check'),
            ('Bekijk of example.org op dit moment open is in Opera.', 'check'),
            ('Toon het voorbeeldadres example.org in Opera op een nieuw tabblad.','tab'))):
            m,a=self.beurt(q,str(i),stream=True)
            self.assertEqual(m['plan91']['keus108']['actie'],actie)
            b=self.f['basis91'](m,self.u)
            self.assertEqual(self.t['basis91'](m,self.u),b)
            self.assertEqual(self.t['taak108'](q),m['plan91']['keus108'])
        for q in ('Open de website example.org in Edge als ik bevestig.','Toon het voorbeeldadres example.org in Opera toch niet.'):
            self.assertFalse(self.f['taak108'](q))
        q='Wat is de paginatitel van https://example.org?'
        self.assertEqual(self.t['vraagcontrole112'](q),q[:-1])
        self.assertEqual(self.t['vraagcontrole112'](q+'pagina=1'),q+'pagina=1')

    def test_meter_en_lezen(self):
        import chatproef
        taken=chatproef.reeks('basis')
        self.assertFalse(self.t['toegestaan91'](dict(route='meten112')))
        self.assertFalse(self.f['meetdoel112']('Open Paint en sluit het venster.'))
        self.assertFalse(self.f['meetdoel112']('Draait Word? Stuur een bericht.'))
        for x in (self.f,self.t):
            x['CONFIG87']={**x['CONFIG87'],'pc_stappen':['lezen','meten']}
        for naam in chatproef.REEKSEN:
            for t in chatproef.reeks(naam):
                if t['omgeving']=='chat':
                    self.assertFalse(any(self.f[n](t['q']) for n in ('aanvraag106','meetdoel112','taak108')),t['id'])
        for t in taken[400:420]:
            m,a=self.beurt(t['q'],t['id'],stream=True)
            p=m['plan91']
            if t['omgeving']=='windows':
                self.assertEqual(p['route'],'meten112')
                self.assertEqual(self.t['meetdoel112'](t['q']),p['doel112'])
                self.assertTrue(chatproef.juist(t,self.t['meetantwoord112'](p['doel112'],1)))
            else:
                self.assertEqual(p['route'],'werk106')
                self.assertEqual(self.t['aanvraag106'](t['q'])[1],p['doel106'])
            self.assertTrue(self.t['toegestaan91'](p))
        self.assertFalse(self.t['meetantwoord112']('cpu',101))
        self.assertFalse(self.t['meetantwoord112']('winword','actief'))
        self.assertFalse(self.aanroepen)

    def test_geheugen_en_alleen_tekst(self):
        m,a=self.beurt('Start Edge en zet example.org in een nieuw tabblad.',stream=True)
        # WebUI kan een verborgen geheugenresultaat toevoegen nadat request klaar is.
        a['messages'].append(dict(role='tool',name='recall_memories',content='Lege test.'))
        def stuur(delta,einde=None):
            event=dict(choices=[dict(delta=delta,finish_reason=einde)])
            return asyncio.run(self.filter.stream(event,m,self.u,a))['choices'][0]
        self.assertEqual(stuur(dict(content='Opdracht herkend.'))['delta'],{})
        verzoek=stuur({},'stop')
        self.assertEqual(verzoek['finish_reason'],'tool_calls')
        calls=verzoek['delta']['tool_calls']
        self.assertEqual(len(calls),1)
        self.assertEqual(calls[0]['function'],dict(name='specialist',arguments='{}'))
        self.assertEqual(m['params'],dict(tool_approval_mode='ask'))
        self.assertEqual(stuur({},'stop')['delta'],{})
        self.assertFalse(self.aanroepen)
        # Alleen de echte gereedschapslus mag na goedkeuring de tool uitvoeren.
        self.antw='TABOK_1_2'
        asyncio.run(self.obj.specialist(self.u,m,None))
        self.assertEqual(len(self.aanroepen),1)
        self.assertIn(' tab edge example.org ',self.aanroepen[0][2]['command'])
        chat=dict(id='een',chat_id='draad',messages=[m['user_message'],dict(id='een',role='assistant',content='Aangevraagd')])
        tekst=asyncio.run(self.filter.outlet(chat,self.u))['messages'][-1]['content']
        self.assertIn('example.org',tekst)
        self.assertIn('nieuw tabblad',tekst)
    def test_geen_herhaling_na_begin_of_fout(self):
        klaar=dict(choices=[dict(finish_reason='stop',delta={})])
        for i,e in enumerate([dict(error='fout'),dict(choices=[dict(delta=dict(tool_calls=[dict(index=0)]))]),
                              dict(choices=[dict(delta=dict(refusal='nee'))]),dict(choices=[{},{}]),
                              *(dict(choices=[dict(finish_reason=r,delta={})]) for r in ('length','content_filter','failed','incomplete'))]):
            m,a=self.beurt('Open Opera met example.org.',str(i),stream=True)
            self.assertIn('_tab110',m)
            self.assertEqual(asyncio.run(self.filter.stream(e,m,self.u,a)),e)
            self.assertEqual(asyncio.run(self.filter.stream(klaar,m,self.u,a)),klaar)
        self.assertFalse(self.aanroepen)
    def test_grenzen_bij_einde_stream(self):
        klaar=dict(choices=[dict(finish_reason='stop',delta={})])
        q='Staat example.org open in Opera?'
        for i,wijzig in enumerate([dict(tools={}),dict(task='test'),dict(automation_id='test'),dict(message_id='verschil'),
                                   dict(machine_id='tether:fout'),dict(user_message=dict(role='user',content='Start Edge')),
                                   dict(tool_approval_resume='tools'),dict(assistant_message_id='bestaand')]):
            m,a=self.beurt(q,str(i),stream=True)
            self.assertEqual(asyncio.run(self.filter.stream(klaar,{**m,**wijzig},self.u,a)),klaar)
            self.assertEqual(asyncio.run(self.filter.stream(klaar,{**m},{'id':'ander'},a)),klaar)
            self.assertEqual(asyncio.run(self.filter.stream(klaar,m,self.u,{**a,'tool_choice':'none'})),klaar)
        m,a=self.beurt(q,'stop',stream=True)
        (self.pad/'STOP').touch()
        self.assertEqual(asyncio.run(self.filter.stream(klaar,m,self.u,a)),klaar)
        self.assertFalse(self.aanroepen)
    def test_tool_id_en_uitgeschakelde_stream(self):
        q='Open Opera met example.org.'
        m,a=self.beurt(q,'andere-tool',stream=True,tool='ander')
        self.assertFalse(self.f['set99'](a))
        self.assertNotIn('_tab110',m)
        m,a=self.beurt(q,'geen-stream')
        self.assertNotIn('_tab110',m)
        cfg=bouw.config(self.profiel,regie=HOST,venster=True,werkplaats_id='eigen_tool')
        self.assertEqual(cfg['werkplaats_id'],'eigen_tool')
        with self.assertRaises(ValueError):
            bouw.config(self.profiel,regie=HOST,venster=True,werkplaats_id='niet geldig')
        self.f['CONFIG87']['werkplaats_id']='eigen_tool'
        m,a=self.beurt(q,'eigen',stream=True,tool='eigen_tool')
        self.assertIn('_tab110',m)
        self.assertFalse(self.aanroepen)
    def test_taal(self):
        self.assertEqual(pc.browsers(self.f,self.t),(276,147))
        self.assertEqual(pc.sommen(self.f['exact87']),(480,19))
        self.assertEqual(pc.sommen(pc.laad(bouw.filtertekst(self.cfg))['exact87']),(480,19))
        self.assertEqual(self.f['taak108']('Staat Hotmail open in Opera?')['actie'],'check')
    def test_koppeling(self):
        m,antw=self.beurt('Start Opera en open Hotmail in een nieuw tabblad.')
        self.assertEqual(self.f['set99'](antw),{'specialist'})
        self.assertNotIn('think',antw)
        self.assertNotIn('think',antw.get('options',{}))
        self.assertFalse(m['deferred_tools'])
        self.assertTrue(self.t['geldig91'](m,self.u))
        for veld,waarde in [('chat_id','anders'),('machine_id','tether:anders'),('user_message',dict(role='user',content='Open Edge'))]:
            self.assertFalse(self.t['geldig91']({**m,veld:waarde},self.u))
        self.assertFalse(self.t['geldig91'](m,{'id':'ander'}))
        r=asyncio.run(self.obj.specialist(self.u,m,None))
        self.assertIn('aanmeldpagina',r)
        self.assertIn('Opera',r)
        self.assertIn(' tab opera outlook.live.com ',self.aanroepen[0][2]['command'])
        chat=dict(id='een',chat_id='draad',messages=[m['user_message'],dict(id='een',role='assistant',content='onbevestigde tekst')])
        weergave=asyncio.run(self.filter.outlet(chat,self.u))
        self.assertIn('aanmeldpagina',weergave['messages'][-1]['content'])
        asyncio.run(self.obj.specialist(self.u,m,None))
        self.assertEqual(len(self.aanroepen),1)
        self.assertEqual(json.loads(self.t['rij91'](self.t['basis91'](m,self.u))['plan'])['controle108']['na'],3)
        (self.pad/'STOP').touch()
        self.assertFalse(self.t['geldig91'](m,self.u))
    def test_telling(self):
        openvraag='Open Edge met Google Maps in een nieuw tabblad.'
        statusvraag='Staat Hotmail open in Opera?'
        for i,(q,code) in enumerate([(openvraag,'TABOK_3_3'),(openvraag,'TABOK_1_4'),(statusvraag,'TABOK_1_2'),(openvraag,'SEENOK')]):
            self.antw=code
            m,_=self.beurt(q,str(i))
            r=asyncio.run(self.obj.specialist(self.u,m,None))
            self.assertIn('Niet bevestigd',r)
        self.assertEqual(len(self.aanroepen),4)
        self.antw='SEENOK'
        m,_=self.beurt(statusvraag,'laatste')
        self.assertIn('alleen het webadres',asyncio.run(self.obj.specialist(self.u,m,None)))
    def test_zonder_pc(self):
        for i,k in enumerate(['','tether:anders','tether:demo']):
            self.online=False
            m,a=self.beurt('Start Opera en open Hotmail in een nieuw tabblad.',str(i),k)
            self.assertFalse(self.f['set99'](a))
            self.assertFalse(self.t['geldig91'](m,self.u))
        for i,q in enumerate(['Open Opera met Hotmail. Toch maar niet.', 'Open Opera of Edge met Hotmail.','Website: Open Opera met Hotmail.']):
            m,a=self.beurt(q,'s'+str(i))
            self.assertFalse(self.f['set99'](a))
        self.assertEqual(self.aanroepen,[])
    def test_plannen_zonder_bediening(self):
        async def voorstel(vraag):
            inhoud=json.dumps(dict(soort='plan',stappen=['zoeken','code','beeld','opslaan','spreken']))
            return dict(done=True,message=dict(role='assistant',content=inhoud))
        self.f['post90']=voorstel
        q='Maak alleen een plan voor een rapport. Zoek eerst twee bronnen, gebruik Python, teken een illustratie en maak een PDF met gesproken samenvatting.'
        m,a=self.beurt(q,pc='')
        self.assertFalse(self.f['set99'](a))
        self.assertEqual(m['plan91']['soort'],'plan')
        self.assertEqual(m['plan91']['opzet106'][-1],'controleren')
        self.assertFalse(self.aanroepen)
    def test_voorkeur(self):
        for obj in [self.f,self.t]:obj['CONFIG87']['browser']='edge'
        m,a=self.beurt('Open Hotmail in een nieuw tabblad.')
        self.assertEqual(self.f['set99'](a),{'specialist'})
        asyncio.run(self.obj.specialist(self.u,m,None))
        self.assertIn(' tab edge outlook.live.com ',self.aanroepen[0][2]['command'])
        self.assertEqual([x for x in vars(self.t['Tools'])if not x.startswith('_')],['specialist'])
    def test_oude_beschrijvingen(self):
        meta={'tools':{},'deferred_tools':{'spook'}}
        body={'messages':[],'tools':[dict(type='function',function=dict(name='spook'))]}
        schoon=self.f['schoon99'](body,meta,{})
        self.assertFalse(self.f['set99'](schoon))
        self.assertFalse(meta['deferred_tools'])
    def test_doel(self):
        b=dict(host='example.org',ok=True,confirmed=True,link=False,links=['Lees meer'])
        self.assertEqual(self.t['kandidaat104']('Lees-meer',b,'example.org'),'Lees meer')
        b['links'].append('Lees—meer')
        self.assertFalse(self.t['kandidaat104']('Lees-meer',b,'example.org'))
        self.assertFalse(self.f['aanvraag106']('Lees de eerste regel van ../proef.txt'))
        self.assertEqual(self.f['aanvraag106']('Lees de eerste regel van proef.txt')[1]['naam'],'proef.txt')
        for p in (dict(route='web'),dict(route='venster'),dict(route='werk106'),dict(route='meerdere'),
                  dict(route='reeks',werk='pakket',install=True),dict(route='reeks',werk='export')):
            self.assertFalse(self.t['toegestaan91'](p))
    def test_plan(self):
        q=next(x['q']for x in modelproef.opgaven('extra')if x['groep']=='plannen')
        f=self.f
        volgorde=f['domeinen106'](q)+['controleren']
        tags={f['MD'][0]:'a'*64,'hulp:1':'b'*64,'reserve:1':'c'*64}
        class HTTP:
            def __init__(self,**kw):pass
            async def __aenter__(self):return self
            async def __aexit__(self,*args):pass
            async def get(self,url):
                return types.SimpleNamespace(raise_for_status=lambda:None,content=b'',json=lambda:dict(models=[dict(name=k,digest=v)for k,v in tags.items()]))
        f['httpx']=types.SimpleNamespace(AsyncClient=HTTP,Timeout=lambda *a,**kw:0)
        log=[]
        async def orden(vraag,model=None,gericht=True):
            log.append(model)
            return list(volgorde) if gericht or zelfde else [*reversed(volgorde[:-1]),'controleren']
        f['orden106']=orden
        for zelfde,verwacht in [(True,[f['MD'][0]]*2),(False,[f['MD'][0]]*2+['hulp:1'])]:
            log.clear()
            p=dict(soort='plan')
            self.assertEqual(asyncio.run(f['kies107'](q,p)),volgorde)
            self.assertEqual(log,verwacht)
        tags['hulp:1']='d'*64
        asyncio.run(f['kies107'](q,dict(soort='plan')))
        self.assertEqual(log[-1],'reserve:1')
        tags.clear()
        asyncio.run(f['kies107'](q,dict(soort='plan')))
        self.assertIsNone(log[-1])
        self.assertFalse(f['geldig106'](volgorde[:-1],volgorde))
        with self.assertRaises(ValueError):asyncio.run(f['kies107'](q,dict(soort='doen')))
        self.assertEqual(self.aanroepen,[])

class Profielen(unittest.TestCase):
    def test_opties(self):
        from zelftest import make,hw
        for kaart,ram,v,os in [('amd',64,16,'Windows'),('nvidia',64,24,'Linux'),('apple',48,0,'Darwin'),('intel',32,16,'Windows')]:
            p=make(hw(kaart,ram,v,200,os),familie='abliterated')
            self.assertTrue(p['kandidaten'])
            self.assertFalse(make(hw(kaart,ram,v,200,os))['kandidaten'])
            self.assertNotIn(108,p['fasen'])
            self.assertFalse(bouw.config(p)['regie'])
        for kw in [dict(max_gib=10),dict(netwerk='offline'),dict(gebruik='zakelijk')]:
            self.assertFalse(make(familie='abliterated',**kw)['kandidaten'])
        edge=make(modules=['basis','pc'],netwerk='internet',bediening='bevestigen',browser='edge')
        self.assertEqual(bouw.config(edge,venster=True,regie=HOST)['browser'],'edge')
        for kw in [dict(regie=HOST,browser='chrome'),dict(begrip=HOST)]:
            with self.assertRaises(ValueError):bouw.config(edge,venster=True,**kw)
        p=make(hw('cpu',8,0,60,'Linux'),opstelling='gesplitst',webui='bestaand')
        self.assertFalse(p['kandidaten'])
        with tempfile.TemporaryDirectory()as d,redirect_stdout(io.StringIO()):
            dst=Path(d)/'nieuw'
            bouw.bouw(p,dst,bouw.config(p,regie=HOST))
            self.assertEqual([x.name for x in dst.rglob('*.in')],['compact85.py.in'])
            self.assertNotIn(HOST,(dst/'ai-beest-auto.py').read_text('utf8'))
        for kw in [dict(regie='https://example.org:8080'),dict(stappen=['lezen']),dict(regie=HOST,stappen=['venster']),
                   dict(regie=HOST,planners=['niet:1=kort=8192']),dict(regie=HOST,dubbel='f'*64),
                   dict(regie=HOST,herwegen='voorbeeld/model'),dict(regie=HOST,browser='opera')]:
            with self.assertRaises(ValueError):bouw.config(p,**kw)

class Modelproef(unittest.TestCase):
    def test_beoordeling(self):
        q=list(modelproef.opgaven('volledig'))
        self.assertEqual((len(q),len({x['i']for x in q}),len({x['q']for x in q})),(500,500,500))
        self.assertEqual(sum('img'in x for x in q),50)
        self.assertEqual(sum('tools'in x for x in q),75)
        extra=list(modelproef.opgaven('extra'))
        self.assertEqual(len(extra),116)
        for x in q+extra:
            if x['z']=='herstel':
                self.assertFalse(modelproef.juist(x,'open("bestand")',[]))
                continue
            calls=[]
            antwoord=x['a']
            if x['z']=='tool':
                calls=[dict(function=dict(name=antwoord[0],arguments=antwoord[1]))]
                antwoord=''
            if x['z']=='json':antwoord=json.dumps(antwoord)
            if x['z']=='lang':antwoord=antwoord[0]+' anders'*48
            self.assertTrue(modelproef.juist(x,str(antwoord),calls),x['i'])
            self.assertFalse(modelproef.juist(x,'fout antwoord',[]),x['i'])
        self.assertTrue(modelproef.formule('max(0,x-y)',[(2,3,0),(7,4,3)]))
    def test_droge_ronde(self):
        calls=[]
        def stuur(pad,v):
            calls.append(pad)
            if pad=='/api/tags':return dict(models=[dict(name='test:1',digest='a'*64)])
            if pad=='/api/show':return dict(capabilities=[])
            self.assertEqual(pad,'/api/chat')
            self.assertNotIn('images',v['messages'][-1])
            return dict(model='test:1',done=True,message=dict(content='testantwoord'),eval_duration=10**9,eval_count=7)
        with tempfile.TemporaryDirectory()as d,redirect_stdout(io.StringIO()):
            dst=Path(d)/'proef'
            score=modelproef.beproef(dst,stuur,['test:1'])
            self.assertEqual(score[0]['aantal'],10)
            self.assertEqual(score[0]['mediaan_tok_s'],7)
            self.assertFalse(any('testantwoord'in p.read_text('utf8') for p in dst.glob('*.json')))
            self.assertEqual(score,modelproef.beproef(dst,stuur,['test:1'],hervat=True))
            self.assertEqual(calls.count('/api/chat'),10)
            with self.assertRaises(ValueError):modelproef.beproef(dst,stuur,['test:1'],context=4096,hervat=True)
if __name__=='__main__':unittest.main(verbosity=2)
