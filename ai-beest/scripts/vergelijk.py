"""Vergelijk twee gelijk uitgevoerde proeven. Verandert geen model."""
import argparse,statistics as st
from beest import read,out
from lokaal import geldig
from meet import scores
def toets(p,a,b):
    if any(not x['volledig']or x['invoer_vulwoorden']for x in [a,b])or a['route']!=b['route']:
        raise ValueError('Gebruik twee voltooide proeven met dezelfde API zonder vultekst.')
    ids=lambda x:[(r['ronde'],r['nr'],r['groep'])for r in x['metingen']]
    if ids(a)!=ids(b)or a.get('opdrachten')!=b.get('opdrachten'):raise ValueError('Vergelijk dezelfde taken in dezelfde volgorde.')
    doel=p['profiel']['doel'];ma=a['metingen'];mb=b['metingen']
    eerste=scores(ma);tweede=scores(mb)
    delta=tweede['goed']-eerste['goed']
    snelheid=tweede['mediaan_s']/max(.001,eerste['mediaan_s'])
    staart=tweede['p95_s']/max(.001,eerste['p95_s'])
    advies='behouden';toelichting=[]
    if len({r['ronde']for r in ma})<3 or len({r['nr']for r in ma})<40:toelichting.append('Eerst 40 vragen in 3 rondes per kandidaat.')
    if a.get('reeks')=='nieuw':toelichting.append('Gebruik nieuwe vragen als eindcontrole en houd de eerste uitslag apart.')
    terugval=[dict(ronde=x['ronde'],nr=x['nr'],groep=x['groep'])for x,y in zip(ma,mb)if x['ok']and not y['ok']]
    if terugval:toelichting.append('Vragen die eerder slaagden zijn nu gemist. Controleer de afzonderlijke terugval.')
    if eerste['fouten']or tweede['fouten']:toelichting.append('Herstel technische fouten en herhaal beide proeven.')
    achteruit=[g for g in sorted(set(r['groep']for r in ma)) if sum(x['ok']for x in ma if x['groep']==g)>sum(x['ok']for x in mb if x['groep']==g)]
    if achteruit:toelichting.append('Controleer kwaliteitsverlies bij '+', '.join(achteruit)+'.')
    if not toelichting:
        if delta>=0 and snelheid<=.90 and staart<=1.05:advies='kandidaat voor standaard'
        elif delta>0 and snelheid<={'snel':1.05,'balans':1.30,'kwaliteit':2.0}[doel] and staart<={'snel':1.10,'balans':1.50,'kwaliteit':2.5}[doel]:advies='kandidaat voor standaard'
        elif delta>0:advies='alleen bij complexe taken toetsen'
        else:toelichting.append('Geen overtuigende winst voor dit profiel.')
    else:advies='nader toetsen'
    return dict(huidig=a['model'],kandidaat=b['model'],eerste=eerste,tweede=tweede,verschil_goed=delta,terugval=terugval,
        verschil_mediaan_pct=round(100*(snelheid-1),1),verschil_p95_pct=round(100*(staart-1),1),advies=advies,
        kanttekeningen=toelichting+['Controleer ook praktijktaken, energie, geheugen, modelwissels, context en prestaties via de echte interface.'])
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('plan');a.add_argument('huidig');a.add_argument('nieuw');a.add_argument('--uit')
    x=a.parse_args();out(toets(geldig(x.plan),read(x.huidig),read(x.nieuw)),x.uit)

