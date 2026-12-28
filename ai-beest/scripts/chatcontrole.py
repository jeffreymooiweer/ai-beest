"""Lokale regressietests. Geen netwerk, Windows-bediening of echte chats."""
import asyncio
import json
import unittest

import chatproef as cp


class Chatcontrole(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from zelftest import code,make
        cls.profiel=make()
        cls.licht=code(cls.profiel)
        cls.taken=cp.reeks('basis')

    def test_onafhankelijke_reeksen(self):
        alle=[x for naam in cp.REEKSEN for x in cp.reeks(naam)]
        self.assertEqual(len(set(x['id'] for x in alle)),580)
        self.assertEqual(len(set(x['q'] for x in alle)),580)
        self.assertEqual(len(set(x['grp'] for x in self.taken)),25)
        self.assertEqual(len(set(x['gesprek'] for x in self.taken)),451)
        self.assertEqual(sum(t['omgeving']=='chat' for t in self.taken),460)
        self.assertFalse(any('w' in x or 'k' in x for x in cp.taaklijst(alle)))
        self.assertEqual(self.taken[32]['w'],'cafés')

    def test_alle_filters_zonder_model(self):
        f=self.licht['Filter']()
        vast=0
        for naam in cp.REEKSEN:
            for t in cp.reeks(naam):
                with self.subTest(id=t['id']):
                    q=t['q']
                    if t['gesprek']==t['id']:
                        ms=[dict(role='system',content='Synthetische voorkeur')]
                    ms.append(dict(role='user',content=q))
                    meta=dict(model_id='ai-beest-auto',features=dict(memory=True),user_message=ms[-1])
                    b=dict(model='ai-beest-auto',messages=ms)
                    resultaat=asyncio.run(f.request(b,meta))
                    mode=self.licht['opdracht'](q,meta)
                    if t['k']=='sql':
                        self.assertEqual(mode,'techniek87')
                        self.assertEqual(resultaat['model'],self.profiel['diep'])
                    if t['omgeving']=='chat':
                        self.assertNotEqual(mode,'browser')
                    val=(self.licht['nakijken112'](mode,q,ms,len(ms)-1) or
                         self.licht['vervolg'](q,ms,meta) or
                         (self.licht['exact87'](q) if mode=='exact87' else ''))
                    if val:
                        self.assertTrue(cp.juist(t,val))
                        vast+=1
                    ms.append(dict(role='assistant',content=str(t['w'])))
        self.assertGreaterEqual(vast,40)

    def test_geheugen_en_rolverdeling(self):
        f=self.licht['Filter']()
        ms=[dict(role='system',content='Ingevoegde voorkeur'),
            dict(role='user',content='Pim staat links en Els staat rechts. Wie staat links?'),
            dict(role='assistant',content='Pim'),
            dict(role='user',content='Pim en Els ruilen van plaats. Wie staat links? Alleen de naam.')]
        meta=dict(model_id='ai-beest-auto',features=dict(memory=True))
        b=dict(model='ai-beest-auto',messages=ms,tools=[dict(type='function')])
        z=asyncio.run(f.request(b,meta))
        self.assertEqual(z['model'],self.profiel['diep'])
        self.assertNotIn('tools',z)
        self.assertTrue(all(x in z['messages'] for x in ms))
        self.assertIn('gelijktijdig',str(z['messages']))
        andere=[*ms[:2],dict(role='tool',content='Antwoord X.'),*ms[2:]]
        self.assertFalse(self.licht['verloop112'](ms[-1]['content'],andere,4))
        self.assertIsNone(self.licht['verloop112'](ms[-1]['content'],ms[-1:],0))

    def test_taal_en_beperking(self):
        f=self.licht
        q='Vertaal naar het Engels, alleen de zin. “Hij vertrekt niet.”'
        self.assertTrue(f['negatie112'](q,'He leaves.'))
        self.assertFalse(f['negatie112'](q,'He does not leave.'))
        self.assertIn('ontkenning',f['opmaak87']('vorm87',q,'He leaves.'))
        self.assertFalse(f['negatie112']('Vertaal naar het Engels, zonder uitleg. “Goedemorgen.”','Good morning.'))
        self.assertEqual(f['exact87']('Welke datum valt drie dagen na 27 februari 2024? Alleen DD-MM-JJJJ.'),'01-03-2024')
        self.assertFalse(f['exact87']('Wat geeft in Python open("voorbeeld")? Alleen de uitkomst.'))
        self.assertFalse(f['exact87']('Begin om 10:00. Pauze om 10:30. Klaar na 2 uur. Alleen UU:MM.'))
        self.assertFalse(f['tekstprofiel87']('[snel] Geef alleen een JSON-object.',{},'standaard',[],True))
        self.assertFalse(f['tekstprofiel87'](q,{'features':{'voice':True}},'standaard',[],True))

    def test_sql(self):
        sql=[x for x in self.taken if x['k']=='sql']
        self.assertEqual(len(sql),20)
        for t in sql:
            self.assertTrue(cp.juist(t,t['w']))
            self.assertFalse(cp.juist(t,'SELECT 42'))
        for verboden in ("ATTACH 'x' AS b",'SELECT 1; DELETE FROM koop','PRAGMA table_list',
                         'SELECT random()','SELECT * FROM sqlite_schema','WITH RECURSIVE x AS (SELECT 1) SELECT * FROM x'):
            self.assertFalse(cp.toets_sql(verboden,'SELECT 1'))

    def test_waarnemingen(self):
        t=self.taken[0]
        r=dict(id=t['id'],gesprek=t['gesprek'],ronde='eerste',profiel='test',bron='interface',
               geheugen=True,antwoord=t['w'],tijd_s=1.5,klaar=True,fout=False,oproepen=0)
        scores=cp.controleer(self.taken,[r])
        v=cp.verslag(self.taken,scores,'interface')
        self.assertEqual((v['goed'],v['overgeslagen'],v['p95_s']),(1,499,1.5))
        self.assertNotIn('antwoord',json.dumps(v['nakijken']))
        self.assertFalse(v['volledig'])
        for regels in ([r,r],[dict(r,geheugen=False)],[dict(r,id='p342',gesprek='p341')],
                       [r,dict(r,id='p002',gesprek='p002',profiel='twee')]):
            with self.assertRaises(ValueError):
                cp.controleer(self.taken,regels)
        self.assertNotEqual(cp.beoordeling(t,dict(r,oproepen=1)),'goed')
        self.assertNotEqual(cp.beoordeling(t,dict(r,klaar=False)),'goed')
        self.assertFalse(cp.juist(dict(k='json',w={'a':1}),'{"a":2,"a":1}'))
        self.assertFalse(cp.juist(dict(k='json',w={'a':1}),'{"a":true}'))

    def test_bewijs_van_tabblad(self):
        t=self.taken[439]
        r=dict(klaar=True,fout=False,oproepen=1,bewijs=True,
               antwoord='Opera toont example.org in een nieuw tabblad.')
        self.assertNotEqual(cp.beoordeling(t,r),'goed')
        r.update(voor=2,na=3,doel_zichtbaar=True)
        self.assertEqual(cp.beoordeling(t,r),'goed')
        for wijzig in (dict(na=2),dict(oproepen=2),dict(bewijs=False),dict(doel_zichtbaar=False)):
            self.assertNotEqual(cp.beoordeling(t,{**r,**wijzig}),'goed')

    def test_rondes_apart(self):
        voor={'p001':('goed',2),'p002':('fout',3)}
        na={'p002':('goed',2),'p001':('fout',1)}
        v=cp.vergelijk(voor,na)
        self.assertEqual(v['verbeterd'],['p002'])
        self.assertEqual(v['achteruit'],['p001'])
        self.assertEqual(v['mediaan_verschil_s'],-1)
        with self.assertRaises(ValueError):
            cp.vergelijk(voor,{'p001':('goed',1)})

    def test_api_zonder_pc(self):
        lengte=[]
        def stuur(b):
            self.assertTrue(b['features']['memory'])
            self.assertEqual(b['tools'],[])
            self.assertFalse(b.get('machine_id'))
            lengte.append(len(b['messages']))
            return dict(choices=[dict(finish_reason='stop',message=dict(role='assistant',content='Demo'))])
        taken=self.taken[340:343]+self.taken[400:440]+self.taken[:1]
        scores=cp.api_proef(taken,stuur,'lokaal')
        self.assertEqual(lengte,[1,3,5,1])
        self.assertEqual(len(scores),4)
        with self.assertRaises(ValueError):
            cp.api_proef(taken,lambda b:dict(choices=[dict(finish_reason='tool_calls')]),'lokaal')
