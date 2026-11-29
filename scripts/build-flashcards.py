"""Banque de notions relue explicitement, indépendante du tirage des quiz.

Les références sont fixes : ajouter un QCM ne crée jamais une flashcard.
Les énoncés et réponses sont autonomes, sans cas client ni calcul d'application.
"""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
catalog=json.loads((ROOT/'content/catalog.json').read_text())
questions={q['id']:q for q in catalog['questions']}

# Des notions chiffrées (taux, formule, durée) restent utiles à mémoriser ;
# les exercices demandant d'appliquer ces notions à un jeu de données sont exclus.
excluded={'q049','q062','q121',
          'formation-tresorerie-05','formation-tresorerie-07'}
ids=[f'q{i:03}' for i in [*range(1,146),*range(291,334)]]
ids += [f'formation-{f}-{i:02}' for f in ['mouvement','poles','sde','ga','legal','tresorerie','prog'] for i in range(1,11)]

# questionId : (recto notionnel, verso facultatif, précision facultative).
overrides={
'q001':('Quel lien avec les enseignements fonde la valeur pédagogique d’une étude ?',),
'q003':('Qu’est-ce que le risque de subordination de l’intervenant ?', 'Le risque qu’il soit placé sous un pouvoir de direction et de contrôle de ses conditions de travail.', 'Le client comme la Junior doivent préserver son autonomie. Le suivi des livrables et l’accompagnement ne doivent pas devenir un fonctionnement salarié.'),
'q017':('Quelle condition relative au numéro de sécurité sociale faut-il vérifier avant un BV ?', 'Disposer du numéro et des justificatifs requis pour établir valablement le BV.'),
'q022':('Que vérifier dans les engagements étudiants après un avenant client ?',),
'q024':('Quel document formalise une rupture anticipée d’étude ?',),
'q030':('La mention « lu et approuvé » remplace-t-elle une signature ?',),
'q031':('Une image de signature constitue-t-elle à elle seule une signature électronique sécurisée ?',),
'q033':('Pourquoi vérifier le niveau de signature plutôt que le seul nom du prestataire ?', 'Une même solution peut proposer plusieurs niveaux ; il faut contrôler celui effectivement utilisé.'),
'q037':('Quelles précautions encadrent un prêt de licence par le client ?',),
'q042':('Les revalorisations du SMIC en cours d’année modifient-elles la référence annuelle de l’assiette des BV ?',),
'q045':('Quelles conditions cumulatives encadrent normalement la rétribution d’un intervenant ?', 'Un dossier complet, un PVR signé et la facture correspondante émise et réglée.'),
'q046':('Qui doit valider un éventuel versement exceptionnel avant paiement client ?', 'Le pôle Conseil, dans le cadre des exceptions prévues par la CNJE.'),
'q050':('Quelle différence entre assiette sociale et rétribution brute ?', 'L’assiette sociale est forfaitaire, calculée à partir des JEH et du SMIC de référence ; elle ne se confond pas avec le brut convenu.'),
'q053':('Quelles formules relient montant HT, TVA et montant TTC ?', 'TVA = HT × taux ; TTC = HT × (1 + taux) ; HT = TTC ÷ (1 + taux).', 'Le taux s’exprime sous forme décimale. Appliquer directement le taux au TTC ne permet pas de retrouver la TVA incluse.'),
'q054':('Comment calculer le solde de TVA en tenant compte d’un crédit antérieur ?', 'Solde = TVA collectée exigible − TVA déductible admissible − crédit antérieur à imputer.', 'Un solde positif est une TVA à payer ; un solde négatif constitue un crédit de TVA, selon les règles de déclaration applicables.'),
'q055':('Dans quelle situation constate-t-on un crédit de TVA ?', 'Lorsque la TVA déductible admissible et le crédit antérieur à imputer dépassent la TVA collectée exigible.', 'Un crédit de TVA est un droit fiscal à reporter ou à traiter selon les conditions applicables ; ce n’est pas un bénéfice comptable.'),
'q056':('La TVA sur le transport de personnes est-elle en principe déductible pour la Junior ?',),
'q057':('La TVA sur l’hébergement des membres est-elle en principe déductible ?',),
'q065':('À quoi correspond une charge constatée d’avance (CCA) ?', 'À une charge déjà comptabilisée qui concerne un exercice futur.'),
'q066':('À quoi correspond une facture à établir (FAE) ?', 'À un produit déjà acquis à l’exercice mais pas encore facturé.'),
'q071':('À quoi correspond une facture non parvenue (FNP) ?', 'À une charge rattachable à l’exercice dont la facture fournisseur n’est pas encore parvenue à la clôture.'),
'q070':('Quelle formule permet de calculer une CCA pour une charge répartie uniformément par mois ?', 'CCA = charge comptabilisée × nombre de mois concernant l’exercice futur ÷ durée totale couverte en mois.', 'La charge doit être rattachée à la période réellement consommée ; la seule date de paiement ne détermine pas cette répartition.'),
'q074':('Pourquoi un écart entre le relevé bancaire et le compte 512 n’est-il pas forcément une erreur ?', 'Il peut provenir d’un décalage entre la comptabilisation d’une opération et son apparition à la banque.'),
'q076':('Comment traiter les opérations comptabilisées mais pas encore apparues en banque dans un ERB ?', 'Les conserver parmi les décalages justifiés et les suivre jusqu’à leur dénouement.'),
'q078':('Une facture de solde reste-t-elle obligatoire lorsque le reste à payer est nul ?',),
'q087':('Que doit permettre de retrouver le PV d’une modification statutaire ?', 'Les modifications exactes votées et les éléments justifiant leur adoption.'),
'q088':('Comment identifier le budget réellement soumis au vote d’une assemblée ?', 'Le joindre en annexe du PV ou le désigner par une référence précise permettant de retrouver sa version.'),
'q089':('Quels dirigeants déclarer lorsque les statuts confient la gestion de l’association au CA ?',),
'q091':('Quel principe de contrôle sépare tenue de la comptabilité et signature bancaire ?', 'La séparation des fonctions : la personne qui tient les comptes ne doit pas également disposer de la signature bancaire.'),
'q092':('Comment représenter la Junior pour un contrat conclu avec son propre président ?', 'Faire intervenir une autre personne habilitée à représenter l’association, selon les règles de remplacement applicables.'),
'q093':('Quelle exigence de traçabilité encadre la sélection d’un dirigeant comme intervenant ?', 'Conserver une évaluation des candidats fondée sur les critères annoncés à l’avance.'),
'q096':('Quel lien existe entre démission et cotisation déjà due ?', 'La cotisation déjà due peut rester réclamable, mais elle n’empêche pas le membre de démissionner.'),
'q100':('Qu’est-ce qu’une donnée personnelle ?', 'Une information permettant d’identifier une personne directement ou indirectement, seule ou par recoupement.'),
'q102':('Que permet le droit de rectification ?', 'Corriger des données personnelles inexactes ou compléter des données incomplètes.'),
'q103':('Que permet le droit d’accès aux données personnelles ?', 'Obtenir confirmation du traitement et accéder aux données personnelles concernées.'),
'q105':('Quelles caractéristiques doit présenter le choix exprimant un consentement ?', 'Un choix actif et univoque ; une case précochée ne prouve pas ce consentement.'),
'q108':('Quel principe doit guider les droits d’accès aux données personnelles ?', 'Limiter les accès aux seules personnes qui en ont besoin pour la finalité du traitement.'),
'q113':('Sous quel format conserver en priorité un déclaratif reçu électroniquement ?',),
'q122':('Des commandes distinctes peuvent-elles être réalisées en parallèle sous une même convention-cadre ?',),
'q124':('Quel est l’effet de l’échéance de la convention-cadre sur un BC valablement signé avant cette échéance ?', 'Les CGE prévoient la poursuite du BC valide jusqu’à son terme ; cela n’autorise pas à signer de nouveaux BC hors délai.'),
'q128':('Quelle condition de statut doit être satisfaite pendant toute la durée du RM ?', 'L’intervenant doit conserver le statut étudiant requis ; la fin du RM ne doit pas dépasser la fin de ce statut.'),
'q129':('Le nombre de JEH attribué dans un RM peut-il être fractionnaire ?',),
'q130':('Comment formaliser une modification de mission, de délai ou de rétribution d’un RM ?',),
'q132':('Quelle chronologie respecter entre remise d’un livrable numérique et signature du PVRF ?',),
'q135':('Quelle différence entre garantie et nouvelle demande hors périmètre ?', 'La garantie vise la conformité aux engagements déjà pris ; une fonctionnalité hors cahier des charges nécessite un nouveau cadrage.'),
'q140':('Comment formaliser une sous-traitance décidée en cours d’étude ?',),
'q141':('Le règlement du sous-traitant peut-il être conditionné au paiement du client final ?',),
'q143':('Quel est le rôle de la sélection par étude par rapport au pool d’intervenants ?',),
'q291':('Que signifie le principe d’intangibilité du bilan ?', 'Le bilan d’ouverture doit reprendre le bilan de clôture de l’exercice précédent.'),
'q299':('Comment définit-on le résultat net et un déficit ?', 'Le résultat net est la différence entre les produits et l’ensemble des charges. Il est déficitaire lorsque les charges dépassent les produits.'),
'q301':('Le lettrage peut-il relier plusieurs règlements à une même facture ?', 'Oui, en vérifiant que les écritures correspondent réellement à la même dette ou créance.'),
'q308':('Pourquoi un ticket de carte bancaire seul ne suffit-il pas à justifier un remboursement ?', 'Il prouve une transaction, mais ne décrit pas suffisamment l’achat ou la prestation.'),
'q311':('Au nom de qui établir la facture justifiant des frais d’entreprise avancés par un membre ?', 'Au nom de la Junior, pour les frais relevant de ses dépenses d’entreprise.', 'Les frais d’entreprise se distinguent des frais professionnels nominatifs ; la nature de la dépense détermine les justificatifs applicables.'),
'q312':('Quel critère distingue une subvention sans contrepartie du prix d’une prestation ?', 'L’absence de service rendu au financeur et de lien direct avec le prix d’une prestation.'),
'q313':('Pourquoi examiner la contrepartie d’un financement avant son traitement TVA ?', 'Un versement rémunérant une prestation identifiable relève de son régime fiscal ; l’appellation « subvention » ne suffit pas à l’exclure de la TVA.'),
'q314':('Quel taux de TVA appliquer aux frais ordinaires refacturés comme accessoires d’une prestation française au taux normal ?',),
'q316':('Une facture d’acompte valide-t-elle à elle seule des JEH rétribuables ?',),
'q317':('Comment tenir compte d’un acompte non encore imputé lors de la facturation du solde ?', 'Le déduire du solde selon les modalités convenues, s’il n’a pas déjà été imputé aux factures intermédiaires.'),
'q318':('Comment corriger une facture émise en conservant sa traçabilité ?',),
'q320':('Quel degré de précision est attendu dans la désignation des prestations facturées ?', 'Une désignation suffisante pour identifier la prestation et la rapprocher du contrat.'),
'q323':('Quelle déclaration BRC effectuer en l’absence de BV ou d’autre somme sociale à déclarer dans une période soumise au BRC mensuel ?',),
'q326':('Le TR doit-il être transmis systématiquement en l’absence d’erreur de BRC à corriger ?',),
'q327':('Les seuls écarts d’arrondi des BRC justifient-ils un TR ?',),
'q330':('Comment actualiser la procédure d’une campagne RCI ?', 'Vérifier le calendrier et le canal de transmission annoncés pour le millésime concerné, sans recopier automatiquement un ancien tutoriel.'),
'q333':('Une gratification de stage constitue-t-elle un honoraire à déclarer en DAS2 ?',),
'formation-mouvement-01':('Quel est le principe pédagogique du modèle Junior-Entreprise présenté dans la formation ?',),
'formation-mouvement-05':('Quels critères vérifier avant d’accepter une prestation figurant dans l’offre de JLE ?', 'Le lien avec les enseignements évalués suivis par l’intervenant et l’absence de domaine interdit.'),
'formation-mouvement-08':('À quoi sert la cohésion interne selon la formation Mouvement ?', 'À faciliter les échanges, les liens entre membres et le fonctionnement collectif.'),
'formation-poles-01':('Quel rôle l’ActiCo joue-t-il dans la relation commerciale et le suivi d’étude ?',),
'formation-poles-04':('Quel est l’objectif de la qualification du besoin avant la proposition commerciale ?', 'Clarifier le projet et formaliser les informations utiles avant de construire la proposition.'),
'formation-poles-09':('Quel rôle la DSI joue-t-elle auprès des autres pôles ?', 'Faciliter leur travail grâce aux outils numériques et à l’automatisation des tâches répétitives.'),
'formation-sde-01':('Quelles informations recueillir pour préparer une proposition commerciale ?',),
'formation-sde-02':('Pourquoi compléter les échanges avant de finaliser une proposition lorsque le besoin reste flou ?', 'Pour clarifier le périmètre et les attentes avant de prendre des engagements.'),
'formation-sde-03':('Pourquoi la rentabilité ne suffit-elle pas à rendre une étude acceptable ?', 'Une étude doit aussi présenter une valeur pédagogique, avec analyse ou réflexion liées aux enseignements.'),
'formation-sde-05':('Quel rôle la Junior peut-elle jouer dans la rédaction du cahier des charges ?', 'Aider le client à préciser son besoin pour établir un cadrage partagé.'),
'formation-sde-10':('Quel principe de suivi évite de poursuivre l’étude sur une compréhension incertaine du besoin ?', 'Clarifier les attentes avec le client avant de poursuivre sur une hypothèse.'),
'formation-ga-01':('Quel document définit en priorité la répartition des pouvoirs dans l’association ?',),
'formation-ga-06':('Quel est l’objet du droit de rectification des données personnelles ?', 'Corriger des données personnelles inexactes ou incomplètes.'),
'formation-ga-07':('Quel est l’objet du droit d’accès aux données personnelles ?', 'Permettre à une personne de connaître les données que la Junior traite à son sujet et d’y accéder.'),
'formation-legal-02':('Quel risque l’autonomie de l’intervenant doit-elle prévenir ?', 'Un lien de subordination incompatible avec le modèle Junior.'),
'formation-legal-04':('Qu’est-ce qui justifie le lien pédagogique d’une prestation ?', 'Le lien avec les enseignements effectivement suivis et évalués par l’intervenant, et non le seul métier d’un alumni.'),
'formation-legal-05':('Quelles caractéristiques d’un livrable traduisent la dimension pédagogique de l’étude ?',),
'formation-legal-06':('À quelle condition une phase sans analyse propre peut-elle s’intégrer à l’étude ?',),
'formation-legal-08':('Que recouvre la cohérence des documents client et intervenant ?', 'La compatibilité de leurs missions, périmètres, délais et JEH au fil de l’étude.'),
'formation-tresorerie-04':('Demander un acompte est-il obligatoire pour toute étude ?',),
'formation-tresorerie-06':('Quelles conditions encadrent l’émission normale d’un BV ?', 'Un dossier complet et à jour, le PVR signé et la facture correspondante émise et payée.', 'Le contrôle est cumulatif. L’encaissement d’un acompte ne valide pas à lui seul les travaux à rétribuer.'),
'formation-prog-06':('Quelle mission de prospection appartient au développement commercial ?', 'Créer des contacts avec des prospects puis en assurer le suivi.'),
}

cards=[]
for id in ids:
    if id in excluded:continue
    q=questions[id]
    assert q['status']=='verified' and not q.get('family') and not q.get('caseKind')
    change=overrides.get(id,(q['prompt'],))
    answer=change[1] if len(change)>1 else next(o['text'] for o in q['options'] if o['id']==q['correctAnswer'])
    explanation=change[2] if len(change)>2 else q['explanation']
    cards.append(dict(questionId=id,prompt=change[0],answer=answer,explanation=explanation))
assert len({c['questionId'] for c in cards})==len(cards)
assert len({c['prompt'] for c in cards})==len(cards)
(ROOT/'content/flashcards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
print(f'{len(cards)} flashcards de notions, revues séparément des QCM.')
