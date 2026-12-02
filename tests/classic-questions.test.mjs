import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {selectQuestions,grade} from '../lib/training.mjs';
const {questions}=JSON.parse(readFileSync(new URL('../content/catalog.json',import.meta.url)));
test('Les 700 paires restent archivées et 224 questions indépendantes les remplacent sans doublons',()=>{
 const archived=questions.filter(q=>q.caseKind==='decisions');assert.equal(archived.length,700);assert.ok(archived.every(q=>q.status==='archived'));
 const single=questions.filter(q=>q.caseKind==='single');assert.equal(single.length,224);assert.equal(new Set(single.map(q=>q.decisionKey)).size,224);
 assert.equal(single.filter(q=>q.correctAnswer==='a').length,112);
 assert.equal(questions.filter(q=>q.status==='verified').length,1294);
 for(const q of single){assert.equal(q.options.length,2);assert.ok(q.explanation.length>30);assert.ok(q.articleId);assert.doesNotMatch(q.prompt,/Deux décisions indépendantes|A :|B :/);assert.equal(grade(questions,[{questionId:q.id,answer:q.correctAnswer}]).score,1)}
});
test('Aucune paire archivée dans les nouveaux tests ; un ancien test peut encore être noté',()=>{
 for(const mode of ['Quiz express','Par thème','Par formation','Examen blanc','Mes erreurs']){
  const selected=selectQuestions(questions,mode,'Tous les thèmes','',questions.map(q=>q.id));assert.ok(selected.length>0);assert.ok(selected.every(q=>q.status==='verified'&&q.caseKind!=='decisions'));
 }
 const old=questions.find(q=>q.status==='archived');assert.equal(grade(questions,[{questionId:old.id,answer:old.correctAnswer}]).score,1);
});
