'use client';
import type {Flashcard} from '../lib/content-types';
import {useAcademyContent} from './content-provider';
import {useEffect,useRef,useState} from 'react';
import {BookOpen,RotateCcw,Layers,LogOut} from 'lucide-react';

import {selectFlashcards,filterQuestions} from '../lib/training.mjs';

import {QuestionSource} from './question-source';

export default function Flashcards({requested,onConsumed,onActiveChange}:{onActiveChange:(active:boolean)=>void;requested:{formationId:string;nonce:number}|null;onConsumed:()=>void}){
 const {catalog,formations,flashcards}=useAcademyContent();
 const [track,setTrack]=useState('Tous les thèmes'),[topic,setTopic]=useState(''),[formationId,setFormationId]=useState(''),[size,setSize]=useState('20'),[deck,setDeck]=useState<Flashcard[]>([]),[index,setIndex]=useState(0),[flipped,setFlipped]=useState(false),[answers,setAnswers]=useState<Record<string,boolean>>({}),[error,setError]=useState(''),[sourcesOpen,setSourcesOpen]=useState(false);
 useEffect(()=>{if(!requested)return;if(deck.length>0&&index<deck.length){setError('Une série est déjà en cours. Terminez-la ou quittez-la pour changer de formation.')}else{setFormationId(requested.formationId);setTrack('Tous les thèmes');setTopic('');setDeck([]);setAnswers({});setError('')}onConsumed()},[requested,onConsumed,deck.length,index]);
 const flipButton=useRef<HTMLButtonElement>(null),workspace=useRef<HTMLElement>(null);
 const active=deck.length>0&&index<deck.length;
 useEffect(()=>{onActiveChange(active)},[active,onActiveChange]);
 const available=filterQuestions(flashcards,track,topic,formationId);
 useEffect(()=>{if(active)flipButton.current?.focus({preventScroll:true})},[active,index]);
 useEffect(()=>{if(active)window.scrollTo({top:0,behavior:'instant'})},[active]);
 useEffect(()=>{if(!active)return;const key=(e:KeyboardEvent)=>{if(e.repeat||sourcesOpen||!workspace.current?.getClientRects().length)return;const target=e.target as HTMLElement;if(target.closest('input,textarea,select,[contenteditable=true]')||(target.closest('button')&&target!==flipButton.current))return;if(e.code==='Space'){e.preventDefault();setFlipped(v=>!v)}else if(flipped&&(e.key==='ArrowRight'||e.key==='ArrowLeft')){e.preventDefault();rate(e.key==='ArrowRight')}};window.addEventListener('keydown',key);return()=>window.removeEventListener('keydown',key)},[active,flipped,index,sourcesOpen]);
 function start(ids?:string[]){
  const pool=ids?flashcards.filter(q=>ids.includes(q.id)):filterQuestions(flashcards,track,topic,formationId);
  const selected=selectFlashcards(pool,ids||size==='all'?pool.length:Number(size));
  if(!selected.length){setError('Aucune carte pour cette sélection.');return;}
  setDeck(selected);setIndex(0);setFlipped(false);setAnswers({});setError('');
 }
 function rate(value:boolean){const q=deck[index];setAnswers({...answers,[q.id]:value});setFlipped(false);setIndex(index+1);}
 if(active){
  const q=deck[index];
  return <section ref={workspace} className="flash-workspace">{error&&<p role="alert">{error}</p>}<div className="section-title"><h2>Carte {index+1} / {deck.length}</h2><span>{q.track}</span></div><progress value={index} max={deck.length}/><button ref={flipButton} className={'flashcard '+(flipped?'flipped':'')} aria-label={flipped?'Revoir la question':'Retourner la carte pour voir la réponse'} onClick={()=>setFlipped(!flipped)}><span className="eyebrow">{flipped?'LA RÉPONSE':'LA QUESTION'}</span><strong>{flipped?q.answer:q.prompt}</strong>{flipped&&<span className="flash-explanation">{q.explanation}</span>}</button><div className="flash-ratings"><button className="secondary" disabled={!flipped} onClick={()=>rate(false)}>À revoir</button><button className="primary" disabled={!flipped} onClick={()=>rate(true)}>Je savais</button></div><div className="flash-bottom"><button className="secondary" onClick={()=>setSourcesOpen(true)}><BookOpen size={17}/>Sources</button><button className="secondary" onClick={()=>{if(window.confirm('Quitter cette session de flashcards ?')){setDeck([]);setAnswers({})}}}><LogOut size={17}/>Quitter</button></div>{sourcesOpen&&<div className="overlay"><section className="modal" role="dialog" aria-modal="true" aria-label="Sources de la carte"><QuestionSource question={q}/><button autoFocus className="secondary" onClick={()=>setSourcesOpen(false)}>Fermer</button></section></div>}</section>
 }
 if(deck.length){const good=Object.values(answers).filter(Boolean).length,bad=Object.keys(answers).filter(id=>!answers[id]);return <section className="library setup"><Layers size={32}/><h2>Votre série est terminée.</h2><div className="result-score">{good}<span> / {deck.length} maîtrisées</span></div><p>{bad.length} carte(s) à retravailler selon votre auto-évaluation.</p><div className="quiz-actions">{bad.length>0&&<button className="primary" onClick={()=>start(bad)}>Revoir ces {bad.length} cartes</button>}<button className="secondary" onClick={()=>{setDeck([]);setAnswers({})}}>Nouvelle série</button></div></section>}
 return <section className="library setup"><BookOpen size={32}/><h2>Le bon réflexe, de mémoire.</h2><p>Définitions, règles et formules à mémoriser. {available.length} notion(s) dans votre sélection.</p><div className="setup-fields"><label>Domaine<select value={track} onChange={e=>{setTrack(e.target.value);setTopic('');setFormationId('')}}>{['Tous les thèmes','Organisation','Trésorerie'].map(t=><option key={t}>{t}</option>)}</select></label><label>Formation<select value={formationId} onChange={e=>{setFormationId(e.target.value);setTopic('')}}><option value="">Toute la banque</option>{formations.filter(f=>track==='Tous les thèmes'||f.track===track).map(f=><option key={f.id} value={f.id}>{f.title}</option>)}</select></label><label>Fiche<select value={topic} onChange={e=>setTopic(e.target.value)}><option value="">Toutes les fiches</option>{catalog.articles.filter(a=>track==='Tous les thèmes'||a.track===track).map(a=><option key={a.id} value={a.id}>{a.title}</option>)}</select></label><label>Nombre de cartes<select value={size} onChange={e=>setSize(e.target.value)}>{[10,20,50,100].map(n=><option key={n} value={n}>{n} cartes</option>)}<option value="all">Toutes les notions ({available.length})</option></select></label></div><p className="fineprint">La série s’adapte au nombre de cartes disponibles dans votre sélection. Pas de chronomètre.</p>{error&&<p role="alert">{error}</p>}<button className="primary" onClick={()=>start()}>Commencer les flashcards <RotateCcw size={16}/></button></section>
}
