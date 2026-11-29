// Une carte doit être explicitement rédigée et inscrite dans le registre de notions.
// Ajouter un QCM à la banque ne doit jamais créer une carte automatiquement.
export function buildFlashcards(questions, notions) {
 const byId=new Map(questions.map(q=>[q.id,q]));
 const seen=new Set();
 return notions.map(n=>{
  const q=byId.get(n.questionId);
  if(!q||q.status!=='verified'||q.caseKind||q.family||seen.has(n.questionId))throw new Error('Référence de notion invalide');
  if(!n.prompt?.trim()||!n.answer?.trim()||!n.explanation?.trim())throw new Error('Notion incomplète');
  seen.add(n.questionId);
  return {...q,kind:'notion',prompt:n.prompt,answer:n.answer,explanation:n.explanation};
 });
}
