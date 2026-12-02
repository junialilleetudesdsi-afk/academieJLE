"""Construction déterministe du lot ; python scripts/questions/build.py.

Les familles évitent d'afficher deux exercices proches dans une session courte.
Ne copie aucun PDF ni aucune transcription interne dans le dépôt public.
"""
from pathlib import Path
from itertools import combinations
from collections import Counter
import json
import hashlib
import random
from kiwi_cases import GROUPS as KIWI
from formation_cases import GROUPS as FORMATIONS
from finance_cases import cases

ROOT=Path(__file__).resolve().parents[2]
DATE='2026-11-29'
BATCH='cas-croises-2026-11-29'
catalog=json.loads((ROOT/'content/catalog.json').read_text())
articles={a['id']:a for a in catalog['articles']}
formations={f['id']:f for f in json.loads((ROOT/'content/formations.json').read_text())}
initial=[q for q in catalog['questions'] if q.get('batch')!=BATCH]
assert len(initial)==570, 'Le script doit être revu si un autre lot a été ajouté.'
new=[]
labels=['a','b','c','d']

def add(id,family,article,prompt,correct,wrong,why,**meta):
    choices=[correct]+wrong
    assert len(choices)==4 and len(set(choices))==4,(id,choices)
    # Répartition exacte des réponses, mélange des distracteurs reproductible.
    seed=int(hashlib.sha256(id.encode()).hexdigest()[:12],16)
    random.Random(seed).shuffle(wrong)
    position=len(new)%4
    choices=wrong.copy();choices.insert(position,correct)
    q=dict(id=id,articleId=article,track=articles[article]['track'],level='Intermédiaire',
           prompt=prompt,options=[dict(id=label,text=text) for label,text in zip(labels,choices)],
           correctAnswer=labels[position],explanation=why,
           origin='Kiwi Légal · '+articles[article]['source']['title']+' · cas rédigé le '+DATE,
           status='verified',family='croise-'+family,batch=BATCH,sourceCheckedAt=DATE,**meta)
    if meta.get('formationId'):
        f=formations[meta['formationId']]
        q.update(origin='Formation JLE · '+f['title']+' · pages '+', '.join(map(str,meta['formationPages'])),
                 formationCheckedAt=DATE,kiwiVerified=False)
    new.append(q)

def paired(group,formation=False):
    if formation: family,fid,title,article,decisions=group
    else: family,article,title,decisions=group
    assert len(decisions)==8 and sum(d[1] for d in decisions)==4
    # 25 paires de décisions réelles, sans permutations A/B comptées deux fois.
    pairs=[(a,b) for a,b in combinations(range(8),2) if (a,b) not in [(0,1),(4,5),(2,6)]]
    states=[(True,True),(True,False),(False,True),(False,False)]
    def verdict(state):
        return 'A : '+('à retenir' if state[0] else 'à corriger')+' ; B : '+('à retenir' if state[1] else 'à corriger')+'.'
    for index,(a,b) in enumerate(pairs):
        # Alterner l'ordre sans créer de paires supplémentaires.
        if index%2:a,b=b,a
        x,y=decisions[a],decisions[b]
        state=(x[1],y[1]);pages=sorted(set([x[3],y[3]])) if formation else []
        meta=dict(formationId=fid,formationPage=pages[0],formationPages=pages) if formation else {}
        prefix='Selon le processus ou le rôle décrit dans la formation JLE' if formation else 'Au regard de la fiche Kiwi Légal'
        prompt=f'{title} — Deux décisions indépendantes sont proposées. A : {x[0]} B : {y[0]} {prefix}, lesquelles retenir ou corriger ? Tous les autres éléments du dossier sont supposés réguliers.'
        why=f'A : '+('à retenir. ' if x[1] else 'à corriger. ')+x[2]+' B : '+('à retenir. ' if y[1] else 'à corriger. ')+y[2]
        add(('jle' if formation else 'kiwi')+'-croise-'+family+f'-{index+1:02}',family,article,prompt,verdict(state),[verdict(s) for s in states if s!=state],why,
            caseKind='decisions',decisionKeys=[family+f'-{a+1}',family+f'-{b+1}'],**meta)

for group in KIWI:paired(group)
for k in range(1,11):
    for family,article,prompt,correct,wrong,why,data in cases(k):
        add('kiwi-calcul-'+family+f'-{k:02}',family,article,prompt,correct,wrong,why,caseKind='calcul',caseData=data)
for group in FORMATIONS:paired(group,True)

# Complément indispensable pour les cas touchant la transition 2026/2027.
agp=dict(title='Changements légaux AGP du 21/11/2026',
         url='https://legal.junior-entreprises.com/a/changements-legaux-agp-du-21-11-2026',
         updated='2026-11-28',checkedAt=DATE)
for q in new:
    if q['articleId'] in ['tva','facturation-dune-etude'] and not q.get('formationId'):
        q['additionalSources']=[agp]

assert len(new)==1200
assert sum(not q.get('formationId') for q in new)==1000
assert sum(bool(q.get('formationId')) for q in new)==200
allq=initial+new
assert len({q['id'] for q in allq})==len(allq)
assert len({q['prompt'] for q in allq})==len(allq)
catalog.update(version=5,checkedAt=DATE,questions=allq)
(ROOT/'content/catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
report={'batch':BATCH,'createdAt':DATE,'added':len(new),'kiwi':1000,'formations':200,
        'families':len(set(q['family'] for q in new)),
        'byTrack':dict(Counter(q['track'] for q in new)),
        'byFormation':dict(Counter(q['formationId'] for q in new if q.get('formationId'))),
        'answerPositions':dict(Counter(q['correctAnswer'] for q in new)),
        'legacySha256':hashlib.sha256(json.dumps(initial,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),
        'familiesDetail':[{'id':f,'count':sum(q['family']==f for q in new),'articleId':next(q['articleId'] for q in new if q['family']==f)} for f in sorted(set(q['family'] for q in new))]}
(ROOT/'content/question-batch-2026-11-29.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='familiesDetail'},ensure_ascii=False,indent=2))

# La banque publiée utilise désormais les décisions séparées.
from normalize_cases import normalize
normalize(ROOT)
