import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {buildFlashcards} from '../lib/flashcards.mjs';
import {filterQuestions,selectFlashcards,selectQuestions} from '../lib/training.mjs';
const read=name=>JSON.parse(readFileSync(new URL('../content/'+name,import.meta.url),'utf8'));
const catalog=read('catalog.json'),notions=read('flashcards.json');
const cards=buildFlashcards(catalog.questions,notions);

test('Les flashcards proviennent uniquement du registre de notions et conservent leurs références',()=>{
 assert.equal(cards.length,253);assert.equal(new Set(cards.map(c=>c.id)).size,cards.length);
 assert.equal(new Set(cards.map(c=>c.prompt)).size,cards.length);
 assert.deepEqual(new Set(cards.map(c=>c.articleId)),new Set(catalog.articles.map(a=>a.id)));
 for(const card of cards){
  const q=catalog.questions.find(q=>q.id===card.id);
  assert.equal(card.kind,'notion');assert.equal(card.status,'verified');assert.ok(card.prompt&&card.answer&&card.explanation);
  assert.equal(card.articleId,q.articleId);assert.equal(card.track,q.track);
  assert.equal(card.formationId,q.formationId);assert.equal(card.formationPage,q.formationPage);
  assert.ok(!card.caseKind&&!card.family);
  assert.doesNotMatch(card.prompt+' '+card.answer+' '+card.explanation,/cas fictif|exercice pédagogique|deux décisions indépendantes|A : à (retenir|corriger)|\d[\d ]* €.*\d[\d ]* €/i);
 }
});

test('Les anciennes applications chiffrées retenues ont été réécrites en formules sans jeu de données',()=>{
 for(const id of ['q053','q054','q055','q070']){
  const card=cards.find(c=>c.id===id),q=catalog.questions.find(q=>q.id===id);
  assert.ok(card);assert.notEqual(card.prompt,q.prompt);assert.notEqual(card.answer,q.options.find(o=>o.id===q.correctAnswer).text);
  // Le 1 de la formule (1 + taux) est une constante, pas un jeu de données.
  assert.doesNotMatch(card.prompt+card.answer+card.explanation,id==='q053'?/[2-9]|\d\s*€/ : /\d/);
 }
 assert.deepEqual(selectFlashcards(catalog.questions,100),[]);
});

test('Chaque formation dispose de notions ; domaine, fiche et reprise restent fonctionnels',()=>{
 for(const f of read('formations.json')){
  const pool=filterQuestions(cards,'Tous les thèmes','',f.id);assert.ok(pool.length>=8);
  assert.ok(pool.every(c=>c.formationId===f.id&&c.track===f.track));
  const deck=selectFlashcards(pool,100);assert.equal(deck.length,pool.length);
  assert.equal(new Set(deck.map(c=>c.id)).size,deck.length);
 }
 const targeted=filterQuestions(cards,'Organisation','esign');assert.ok(targeted.length>0&&targeted.every(c=>c.articleId==='esign'));
 assert.deepEqual(filterQuestions(cards,'Trésorerie','','sde'),[]);
 const retryIds=cards.slice(0,3).map(c=>c.id);const retry=selectFlashcards(cards.filter(c=>retryIds.includes(c.id)),100);
 assert.deepEqual(new Set(retry.map(c=>c.id)),new Set(retryIds));
});

test('Un nouveau QCM ne crée pas de flashcard ; les exemples restent disponibles dans les quiz',()=>{
 const source={...catalog.questions[0],id:'question-nouvelle',prompt:'Cas pratique non relu pour les cartes.'};
 assert.equal(buildFlashcards([...catalog.questions,source],notions).length,cards.length);
 const cases=catalog.questions.filter(q=>q.caseKind);assert.equal(selectQuestions(cases,'Quiz express').length,10);
 assert.equal(selectFlashcards(cards,100).length,100);
 assert.equal(selectFlashcards(cards,cards.length).length,cards.length);
});

test('Le registre refuse les cas pratiques, références inconnues et notions incomplètes',()=>{
 const spec=notions[0],practice=catalog.questions.find(q=>q.caseKind);
 for(const defs of [[{...spec,questionId:'inconnu'}],[{...spec,questionId:practice.id}],[spec,spec],[{...spec,answer:''}]])assert.throws(()=>buildFlashcards(catalog.questions,defs));
});
