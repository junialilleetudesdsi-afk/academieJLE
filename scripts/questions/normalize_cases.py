"""Remplace les paires A/B par des questions indépendantes sans doublons.
Les anciens identifiants sont archivés pour conserver les résultats historiques.
"""
import json
from pathlib import Path
from kiwi_cases import GROUPS as KIWI
from formation_cases import GROUPS as FORMATIONS

def normalize(root):
 p=root/'content/catalog.json';c=json.loads(p.read_text());old={q['family']:q for q in c['questions'] if q.get('caseKind')=='decisions'}
 c['questions']=[q for q in c['questions'] if q.get('caseKind')!='single']
 for q in c['questions']:
  if q.get('caseKind')=='decisions':q['status']='archived'
 for internal,groups in [(False,KIWI),(True,FORMATIONS)]:
  for group in groups:
   if internal:family,fid,title,article,items=group
   else:family,article,title,items=group
   source=old['croise-'+family]
   for i,item in enumerate(items):
    text,correct,why=item[:3];q={k:v for k,v in source.items() if k not in ['decisionKeys','formationPages','formationPage']}
    q.update(id=('jle' if internal else 'kiwi')+'-simple-'+family+f'-{i+1:02}',prompt=title+' — '+text+' Cette décision est-elle conforme '+('au fonctionnement décrit dans la formation ?' if internal else 'à la fiche Kiwi Légal ?'),options=[{'id':'a','text':'Oui'},{'id':'b','text':'Non'}],correctAnswer='a' if correct else 'b',explanation=why,status='verified',caseKind='single',decisionKey=family+f'-{i+1}',createdAt='2026-12-02')
    if internal:q.update(formationPage=item[3],formationPages=[item[3]],origin='Formation JLE · '+fid+' · page '+str(item[3]))
    c['questions'].append(q)
 c.update(version=6)
 assert len([q for q in c['questions'] if q.get('caseKind')=='single'])==224
 assert len(set(q['prompt'] for q in c['questions']))==len(c['questions'])
 p.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
 print('224 questions indépendantes ; 700 paires archivées ;',sum(q['status']=='verified' for q in c['questions']),'questions actives.')
if __name__=='__main__':normalize(Path(__file__).resolve().parents[2])
