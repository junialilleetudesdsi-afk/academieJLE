import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {selectQuestions,selectFlashcards,grade} from '../lib/training.mjs';
const catalog=JSON.parse(readFileSync(new URL('../content/catalog.json',import.meta.url),'utf8'));
const report=JSON.parse(readFileSync(new URL('../content/question-batch-2026-11-29.json',import.meta.url),'utf8'));
const batch=catalog.questions.filter(q=>q.batch===report.batch);
const answer=q=>q.options.find(o=>o.id===q.correctAnswer).text;
const money=n=>new Intl.NumberFormat('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2,useGrouping:false}).format(n)+' €';
const normalize=s=>s.replace(/[ \u00a0\u202f]/g,'');

test('Lot : 1 000 Kiwi, 200 formations, 78 familles et positions équilibrées',()=>{
 assert.equal(batch.length,1200);
 const kiwi=batch.filter(q=>!q.formationId);
 assert.equal(kiwi.length,1000);assert.equal(kiwi.filter(q=>q.track==='Organisation').length,500);
 assert.equal(kiwi.filter(q=>q.track==='Trésorerie').length,500);
 assert.equal(new Set(batch.map(q=>q.family)).size,78);
 for(const id of ['a','b','c','d'])assert.equal(batch.filter(q=>q.correctAnswer===id).length,300);
 for(const [id,count] of Object.entries(report.byFormation))assert.equal(batch.filter(q=>q.formationId===id).length,count);
});

test('Les 570 questions antérieures restent strictement identiques',()=>{
 const initial=catalog.questions.filter(q=>q.batch!==report.batch);
 assert.equal(initial.length,570);
 const hash=createHash('sha256').update(JSON.stringify(initial)).digest('hex');
 assert.equal(hash,'9d5e333299f82bd77b9e51f0ef9a142eae0c52348995840d34c26e9ce2dd9c0b');assert.equal(hash,report.legacySha256);
});

test('Chaque diagnostic a deux décisions distinctes ; aucune paire inverse n’est comptée deux fois',()=>{
 const seen=new Set();
 for(const q of batch.filter(q=>q.caseKind==='decisions')){
  assert.equal(q.decisionKeys.length,2);assert.notEqual(...q.decisionKeys);
  const key=[...q.decisionKeys].sort().join('|');assert.ok(!seen.has(key));seen.add(key);
  assert.match(q.explanation,/A : (à retenir|à corriger)\./);
  assert.match(q.explanation,/B : (à retenir|à corriger)\./);
  assert.ok(q.options.every(o=>/^A : (à retenir|à corriger) ; B : (à retenir|à corriger)\.$/.test(o.text)));
 }
 assert.equal(seen.size,700);
});

test('Les 500 calculs ont quatre résultats distincts et une correction argumentée',()=>{
 const calculations=batch.filter(q=>q.caseKind==='calcul');assert.equal(calculations.length,500);
 assert.equal(new Set(calculations.map(q=>q.family)).size,50);
 for(const q of calculations){
  assert.equal(new Set(q.options.map(o=>normalize(o.text))).size,4);
  assert.ok(q.explanation.length>=120);
 }
});

test('Contrôles indépendants : solde, FAE et plafonds, pour toutes les variantes',()=>{
 for(const q of batch){
  const d=q.caseData;
  if(q.family==='croise-solde-et-impayes')assert.equal(normalize(answer(q)),normalize(money(d.total-d.advance-d.intermediate)+' HT'));
  if(q.family==='croise-fae-avec-4191'){
   // Le produit déjà comptabilisé, jamais le compte d’avance, diminue la FAE.
   assert.equal(normalize(answer(q)),normalize(money(d.price*d.progress-d.interim)+' HT'));
   assert.notEqual(d.expected,d.price*d.progress-d.interim-d.advance);
  }
  if(q.family==='croise-plafond-jeh-minimum'){
   const jeh=parseInt(answer(q),10);assert.ok(jeh*320>=d.gross);assert.ok((jeh-1)*320<d.gross);
  }
 }
});

test('Les sources de transition sont accessibles et chaque page de formation est renseignée',()=>{
 const formations=JSON.parse(readFileSync(new URL('../content/formations.json',import.meta.url),'utf8'));
 for(const q of batch){
  assert.equal(q.sourceCheckedAt,'2026-11-29');
  if(q.formationId){const f=formations.find(f=>f.id===q.formationId);assert.ok(f);assert.equal(q.kiwiVerified,false);assert.ok(q.formationPages.includes(q.formationPage));for(const page of q.formationPages)assert.ok(Number.isInteger(page)&&page>=1&&page<=f.pages);}
  if(!q.formationId&&['tva','facturation-dune-etude'].includes(q.articleId))assert.ok(q.additionalSources.some(s=>s.url.endsWith('/changements-legaux-agp-du-21-11-2026')&&s.updated==='2026-11-28'));
 }
});

test('Les nouveaux cas sont notés ; une série courte diversifie les familles en quiz et cartes',()=>{
 for(let i=0;i<15;i++){
  for(const selected of [selectQuestions(batch,'Quiz express'),selectFlashcards(batch,20)]){
   assert.equal(new Set(selected.map(q=>q.family)).size,selected.length);
   assert.equal(grade(catalog.questions,selected.map(q=>({questionId:q.id,answer:q.correctAnswer}))).score,selected.length);
  }
 }
 const all=selectFlashcards(batch,batch.length);assert.equal(all.length,batch.length);assert.equal(new Set(all.map(q=>q.id)).size,batch.length);
 const retry=selectFlashcards(batch.slice(0,3),3);assert.equal(retry.length,3);
});
