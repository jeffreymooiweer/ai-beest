"""Offline pakketcontrole. Synthetische machines, geen echte installatie of externe verzoeken."""
import asyncio,unittest,sys,ast,tempfile,io,json,hashlib
from unittest.mock import patch
from pathlib import Path
from contextlib import redirect_stdout
import beest,lokaal,bouw,meet,vergelijk,keuze,gewichten
import proefcontrole
from regieproef import Regie,Profielen,Modelproef
from chatcontrole import Chatcontrole
def profiel(**extra):
    return dict(dict(opstelling='een',webui='native',doel='balans',familie='standaard',toegang='lokaal',gebruik='prive',bediening='uit',netwerk='download',modules=['basis'],max_gib=80,gebruikers=1),**extra)
def hw(v='amd',ram=128,vr=16,free=200,os='Windows'):
    return dict(os=os,ram_gib=ram,vrij_gib=free,gpu=[] if v=='cpu'else [dict(naam=v,vendor=v,vram_gib=vr,gedeeld=v=='apple')])
def make(h=None,**extra):return beest.plan(profiel(**extra),h or hw())
def code(p,**extra):
    scope={};exec(bouw.filtertekst(bouw.config(p,**extra)),scope);return scope
class Pakket(unittest.TestCase):
    def test_bedoeling(self):
        proefcontrole.betekenis(make(modules=['basis','pc'],bediening='bevestigen',netwerk='internet'))
        with self.assertRaises(ValueError):bouw.config(make(),begrip='http://127.0.0.1:11434')
    def test_antwoordstroom(self):
        proefcontrole.antwoordstroom(make())
    def test_praktijk_en_filters(self):
        licht=proefcontrole.filters(make())
        proefcontrole.filters(make(hw('cpu',8,0,100,'Linux'),doel='snel'))
        proefcontrole.reeksen(licht)
        self.assertEqual(proefcontrole.rekenen(licht),375)
        with self.assertRaises(ValueError):bouw.config(make(),venster=True)
        with self.assertRaises(ValueError):bouw.config(make(modules=['basis','pc'],bediening='bevestigen'),venster=True)
        with self.assertRaises(ValueError):bouw.config(make(),alias='../fout')
        proef=code(make(),alias='ai-beest-proef')
        self.assertTrue(proef['actief']({'model':'ai-beest-proef'},{}))
        self.assertFalse(proef['actief']({'model':'ai-beest-auto'},{}))
        uitgebreid=proefcontrole.referentie(make(modules=['basis','pc'],bediening='bevestigen',netwerk='internet'))
        self.assertEqual(proefcontrole.browser((licht,*uitgebreid)),649)
        self.assertEqual(proefcontrole.tabbladen((licht,*uitgebreid)),140)
    def test_fases(self):
        r=beest.phases()
        self.assertEqual(list(range(1,109)),[int(x['nr'])for x in r])
        self.assertEqual(set(beest.MODULES),set(m for x in r for m in x['modules'].split(',')))
        self.assertTrue(all(x['bewijs']and x['aanpak']and None not in x for x in r))
        self.assertEqual(len(make(modules=beest.MODULES,netwerk='internet',bediening='bevestigen')['fasen']),108)
    def test_cpu(self):
        a=make(hw('cpu',8,0,100,'Linux'),doel='snel')
        self.assertEqual(a['snel'],'qwen3.5:2b');self.assertEqual(a['diep'],a['snel'])
        self.assertNotIn(6,a['fasen']);self.assertNotIn(49,a['fasen'])
    def test_amd(self):
        a=make(familie='abliterated')
        self.assertIn('9b',a['snel']);self.assertIn('Qwen4',a['diep'])
    def test_intel(self):
        a=make(hw('intel',16,0),doel='snel',familie='abliterated')
        self.assertIn('Vulkan',a['backend']);self.assertIn(':2B',a['snel'])
    def test_nvidia(self):
        a=make(hw('nvidia',64,24,150,'Linux'),webui='bestaand',opstelling='gesplitst')
        self.assertIn('CUDA',a['backend']);self.assertIn('35b',a['diep'])
    def test_mac(self):
        a=make(hw('apple',24,0,120,'Darwin'));self.assertIn('Metal',a['backend']);self.assertIn('9b',a['snel'])
        with self.assertRaises(ValueError):self.compose(a)
    def test_ruimte(self):
        self.assertTrue(make(hw(free=8))['blokkades'])
        self.assertTrue(make(max_gib=2)['blokkades'])
        self.assertTrue(make(hw(ram=0))['blokkades'])
        self.assertEqual(make(max_gib=5)['snel'],make(max_gib=5)['diep'])
    def test_extra_opslag(self):
        p=make(max_gib=40,opslag_gib={'software':4,'foto':32})
        self.assertEqual(p['snel'],'qwen3.5:4b');self.assertEqual(p['totaal_gib_schatting'],40)
        self.assertTrue(make(max_gib=40,opslag_gib={'media':39})['blokkades'])
        with self.assertRaises(ValueError):make(opslag_gib={'test':-2})
        with self.assertRaises(ValueError):make(intake_nodig=True)
    def test_profiel(self):
        for obj in [dict(modules=['pc']),dict(modules=['web']),dict(modules=['verzonnen']),dict(gebruikers=0),dict(max_gib=False),dict(gpu_index=5),dict(familie='eigen',snel='x:cloud',diep='x:y',gewichten_gib=1),dict(familie='eigen',snel='x',diep='z:j',gewichten_gib=8)]:
            with self.assertRaises(ValueError):make(**obj)
        self.assertEqual(make(familie='eigen',snel='abc:1',diep='xyz:2',gewichten_gib=3)['diep'],'xyz:2')
    def test_loopback(self):
        for s in ['https://example.org','http://localhost:80@a.invalid:45','http://localhost:5000/path','http://0.0.0.0:90','http://a.localhost:80','file:///abc','http://localhost']:
            with self.assertRaises(ValueError):lokaal.url(s)
        self.assertEqual(lokaal.url('http://127.0.0.1:8000/'),'http://127.0.0.1:8000')
    def test_geen_download(self):
        with patch.object(lokaal,'api',return_value={'models':[]}),patch.object(lokaal,'connect')as net:
            with self.assertRaises(ValueError):lokaal.modelactie(make(netwerk='offline'),'http://127.0.0.1:11434',True)
            net.assert_not_called()
    def test_bestanden(self):
        x={'repo':'test/voorbeeld','revisie':'a'*40,'module':'foto','bestanden':{'model.gguf':{'bytes':4,'hash':hashlib.sha256(b'test').hexdigest()}}}
        self.assertEqual(4,gewichten.controle(make(modules=['foto']),x))
        with self.assertRaises(ValueError):gewichten.controle(make(),x)
        with self.assertRaises(ValueError):gewichten.bron(make(netwerk='offline'),'a/b','basis','1'*40,['a.json'])
        for n in ('../bestand.gguf','toets.exe','NUL.json','C:/extern.json','b/COM2.json','folder/*.gguf','map\\nieuw.gguf','nieuw.py'):
            with self.assertRaises(ValueError):gewichten.veilig(n)
    def test_hash(self):
        with tempfile.TemporaryDirectory()as d:
            p=Path(d); (p/'test.onnx').write_bytes(b'test')
            for h in (hashlib.sha256(b'test'),hashlib.sha1(b'blob 4\0test',usedforsecurity=False)):
                gewichten.checkfile(p,'test.onnx',{'bytes':4,'hash':h.hexdigest()})
            with self.assertRaises(ValueError):gewichten.checkfile(p,'test.onnx',{'bytes':4,'hash':'7'*64})
    def compose(self,p,acc='cpu'):
        return lokaal.compose(p,'ghcr.io/open-webui/open-webui@sha256:'+'1'*64,'ollama/ollama@sha256:'+'2'*64,3300,11436,acc)
    def test_docker(self):
        for a,v in [('rocm','amd'),('cuda','nvidia'),('cpu','cpu')]:
            c=self.compose(make(hw(v,64,16,130,'Linux'),webui='docker'),a)
            self.assertTrue(all(x['ports'][0].startswith('127.0.0.1:')for x in c['services'].values()))
            self.assertEqual(c['services']['open-webui']['environment']['WEBUI_AUTH'],'true')
        with self.assertRaises(ValueError):self.compose(make(),'cuda')
        with self.assertRaises(ValueError):lokaal.compose(make(),'a:latest','b',3000,3500,'cpu')
    def test_filter(self):
        p=make();o=code(p);f=o['Filter']()
        def req(q,alias='ai-beest-auto',meta=None):
            return asyncio.run(f.inlet({'model':alias,'messages':[dict(role='user',content=q)]},meta)) 
        self.assertIs(req('Hallo')['think'],False)
        self.assertEqual(req('Bewijs dat 2 steeds even is')['model'],p['diep'])
        self.assertEqual(req('[snel] Analyseer en herstel de race condition')['model'],p['snel'])
        self.assertEqual(req('[diep] Hallo')['model'],p['diep'])
        self.assertEqual(req('Hoe gaat het?','ander')['model'],'ander')
        self.assertEqual(req('hoi',meta={'automation_id':'x'})['model'],'ai-beest-auto')
        self.assertEqual(req('hoi',meta={'files':[{'name':'foto.jpg'}]})['model'],'ai-beest-auto')
        self.assertEqual(o['beslis']('Maak een afbeelding van een huis')[2],0)
    def test_routes(self):
        p=make(modules=['game']);o=code(p,routes=['66=specialist'])
        q='Maak een 3D-verzamelspel met vijf kristallen'
        self.assertEqual(o['beslis'](q)[2],66)
        self.assertFalse(o['beslis']('Geef alleen uitleg. '+q)[2])
        self.assertEqual(o['beslis']('Maak een afbeelding van een huis')[2],0)
        with self.assertRaises(ValueError):bouw.config(p,routes=['49=specialist'])
        for q in ['hoi','Teken een auto','Vertaal dit naar het Duits: kat','Maak een afbeelding van een olifant',q,'Maak een podcast','Maak de achtergrond transparant','Zoek op internet','Maak originele muziek','Maak een mooi 3D model','Geen actie']:
            for meta in [{},{'files':[{'name':'test.png'}]},{'features':{'web_search':True}}]:
                self.assertIsInstance(keuze.keuze85(q,meta),tuple)
    def test_kennis(self):
        p=make(modules=['kennis'])
        self.assertFalse(set((12,19))&set(p['fasen']))
        f=code(p)['Filter']()
        r=f.toepassen({'model':'ai-beest-auto','messages':[dict(role='user',content='Geef de kleur uit dit document')]},{'files':[{'name':'naam.txt'}]})
        self.assertEqual(r['model'],p['snel']);self.assertEqual(r['options']['num_ctx'],4096)
    def test_foto(self):
        p=make(modules=['foto']);o=code(p,routes=['34=specialist'],vision=[p['snel']])
        m={'files':[{'name':'foto.jpg'}]}
        self.assertEqual(o['beslis']('Verwijder de achtergrond van deze foto',m)[2],34)
        for q in ['Verwijder de bestanden en verwijder de achtergrond','Verwijder geen achtergrond','Verwijder de achtergrond en wis de bestanden']:
            self.assertEqual(o['beslis'](q,m)[2],0)
    def test_compact(self):
        o=code(make());c={'role':'tool','content':'start'+('x'*8000)+'einde'}
        k=o['compact'](c,1700)
        self.assertTrue(len(k['content'])<1800 and k['content'].endswith('einde')and k['content'].startswith('start'))
        self.assertGreater(len(c['content']),8000)
        self.assertEqual(o['compact']({**c,'role':'user'},1024)['content'],c['content'])
    def test_sjablonen(self):
        p=make()
        with tempfile.TemporaryDirectory()as d,redirect_stdout(io.StringIO()):
            target=Path(d)/'uit'
            bouw.bouw(p,target,bouw.config(p),'C:/AI-Beest')
            self.assertEqual(len(list(target.rglob('*.in'))),116)
            for x in target.rglob('*.in'):
                s=x.read_text('utf8')
                self.assertNotIn('__APP',s);self.assertNotIn('__WERK',s)
                if x.name.endswith('.py.in'):ast.parse(s)
            with self.assertRaises(FileExistsError):bouw.bouw(p,target,bouw.config(p))
            with self.assertRaises(ValueError):list(bouw.bronnen(p,'C:/../etc'))
    def test_proeven(self):
        t=list(meet.proeven());self.assertEqual((len(t),len(set(x[0]for x in t))),(40,8))
        for _,q,v in t:
            self.assertTrue(meet.goed(v if isinstance(v,str)else json.dumps(v),v))
            self.assertFalse(meet.goed('geen antwoord',v))
        self.assertFalse(meet.goed('{"x":0,"x":1}',{'x':1}))
    def test_apis(self):
        for web in (True,False):
            raw=(b'data: {"choices":[{"delta":{"content":"hi"}}]}\n\ndata: [DONE]\n' if web else b'{"message":{"content":"hi"}}\n{"done":true,"eval_count":4,"eval_duration":200000000}\n')
            with patch.object(meet,'connect',return_value=io.BytesIO(raw)):
                ans,stats=meet.vraag('test','a','q',web)
                self.assertEqual(ans,'hi')
                if not web:self.assertEqual(stats['tok_s'],20)
        with patch.object(meet,'connect',return_value=io.BytesIO(b'')):
            with self.assertRaises(ValueError):meet.vraag('test','a','q')
    def test_advies(self):
        def run(sec):
            def antwoord(h,n,q,*args):
                v=next(x for _,b,x in meet.proeven()if b==q)
                return (v if isinstance(v,str)else json.dumps(v)),dict(tijd_s=sec)
            with patch.object(meet,'vraag',side_effect=antwoord),redirect_stdout(io.StringIO()):
                return meet.meten('test','a',False,None,4096,False,3,5,20)
        a,b=run(1),run(.7)
        self.assertIn('kandidaat',vergelijk.toets(make(),a,b)['advies'])
        b['metingen'][1]['ok']=False
        self.assertEqual('nader toetsen',vergelijk.toets(make(),a,b)['advies'])
    def test_plan_opnieuw(self):
        with tempfile.TemporaryDirectory()as d:
            f=Path(d)/'plan.json';a=make();a['snel']='anders:1';beest.out(a,f)
            self.assertNotEqual(lokaal.geldig(f)['snel'],'anders:1')
            with self.assertRaises(FileExistsError):beest.out(a,f)
if __name__=='__main__':unittest.main(verbosity=2)

