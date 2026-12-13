# Intelligence artificielle — Règles métier (sujet 28)

> Créé le 03/12/2026 à partir des décisions de Raphael du même jour. **Documentation seulement : rien n'est construit, sauf ce qui est marqué DÉJÀ DÉVELOPPÉ.**
> Ce fichier **remplace** toutes les anciennes règles sur l'IA qui le contredisent (audit du 30/11/2026 § 10.3 ; « recommandations, analyses » restées vagues).
> Légende : **DÉJÀ DÉVELOPPÉ** · **PARTIELLEMENT DÉVELOPPÉ** · **À VÉRIFIER** · **PRÉVU** (décidé, pas construit) · **À ÉTUDIER / À DÉCIDER** · **REMPLACÉ**.

## 0. Ce qui existe aujourd'hui (vérifié dans le code le 30/11/2026)
- **Une seule IA : Detoxify** (conteneur `moderation`, libre, gratuite, installée dans rafals). Elle note la toxicité d'un texte de 0 à 1 ; à 0,7 ou plus, le texte est refusé. Textes contrôlés : avis et réponses, avis sur les clients, messages, demandes, petite phrase de la carte de visite, retours (marqués « injurieux » sans refus). **DÉJÀ DÉVELOPPÉ.**
- Le « métier trouvé » de « Publier une demande » n'est **pas** une IA : une liste de mots-clés dans le navigateur (65 métiers). **DÉJÀ DÉVELOPPÉ (sans IA).**
- Depuis le lot 19.13, un texte refusé peut suspendre le compte (§ 2.1). Aucune IA ne produit d'alerte, ne conseille ni ne recommande.

## 1. Coût — DÉCIDÉ
- Le **moins d'IA possible**, tout en gardant les fonctions nécessaires.
- Plusieurs **IA spécialisées** si besoin (une par tâche), plutôt qu'une grosse IA générale.
- Coût **très faible, idéalement gratuit** : IA libres installées dans rafals d'abord. **Aucune API payante sans justification écrite** (coût par mois estimé, raison).
- Exemple 1 : la modération reste Detoxify (gratuit, ~1,5 Go de mémoire).
- Exemple 2 : la détection du métier pourrait utiliser un petit modèle libre (piste notée au lot 12 : `paraphrase-multilingual-MiniLM-L12-v2`, ~500 Mo) : **À ÉTUDIER**.

## 2. Les IA spécialisées

### 2.1 Modération — CONSTRUIT au lot 19.13 (08/12/2026), sauf la notification sur le téléphone
**Ce qui est construit** (choix de Claude, Raphael ayant demandé de tout faire sans question ; `services/suspensions.py`) :
- **Cas « suffisamment graves »** (question ouverte n° 3, tranchée) : (1) une **menace**, repérée par une courte liste d'expressions et non par l'IA (Detoxify ne voit pas une menace polie) : « je vais te tuer / buter / égorger… », « je sais où tu habites », « t'es un homme mort », « va crever », « je vais brûler ta voiture », « je vais te retrouver… tu vas le regretter » ; (2) la **récidive** : **3 textes refusés en 24 h** (mots interdits ou IA ; réglages `SUSPENSION_REFUS_MAX`, `SUSPENSION_REFUS_FENETRE`). Liste volontairement étroite : « mon pneu est crevé » ou « je vais vous retrouver à 10 h » ne comptent pas, car une suspension annule les rendez-vous d'un prestataire.
  - Ex. 1 : Marc écrit « Je sais où tu habites » à Karim → message refusé, compte de Marc « En attente de vérification ».
  - Ex. 2 : Léa voit 2 avis refusés pour injure lundi à 20 h : rien ; un 3e à 21 h → compte en attente.
- **Pendant l'attente** (question tranchée) : la personne se connecte, lit, télécharge ses données, ferme son compte ; elle **ne peut plus écrire** (messages, avis, réponses, demandes, petite phrase) **ni réserver, proposer, demander un devis ou devenir prestataire** (message : « Votre compte est en attente de vérification : vous ne pouvez ni écrire, ni réserver, ni publier pour le moment… »). Ses rendez-vous de **client** restent (le prestataire peut annuler). Un **prestataire** est retiré de la recherche et ses rendez-vous à venir sont annulés tout de suite (`RM-NOTIFICATIONS.md` § 3).
- **Textes refusés gardés** (table `refus_texte`, schema_v43) pour compter la récidive et pour que l'administrateur lise ce qui a été écrit ; effacés après 24 h s'ils n'ont mené à rien, et dès que l'administrateur a décidé ; visibles dans « Télécharger mes données ».
- **Décision humaine** : Administration › « Comptes à vérifier » : **[Lever la suspension]** (tout redevient normal ; un prestataire redevient visible ; les rendez-vous annulés ne reviennent pas) ou **[Confirmer la suspension]** (le compte reste suspendu, sans limite de durée). E-mail à la personne dans les deux cas. Délai pour décider : aucun délai imposé.
- **Pas construit** : la notification sur le téléphone (Web Push, § 6) ; la suspension manuelle d'un client par l'administrateur (lot 19.17, fiches de comptes).

**Règle d'origine (03/12/2026)** : l'IA peut
**Ce qui change (PRÉVU)** : l'IA peut
- **bloquer automatiquement** un contenu problématique (déjà le cas pour les textes refusés à l'envoi) ;
- **suspendre ou bloquer un compte** quand le problème est **suffisamment grave** (construit au lot 19.13, ci-dessus).

Chaque blocage ou suspension par l'IA déclenche :
1. un **e-mail** à la personne ;
2. une **notification sur le téléphone** (Web Push, si activé ; voir § 6) ;
3. le message **« En attente de vérification »** quand la personne ouvre rafals.
- Pas de bouton d'appel automatique pour l'instant.
- La situation est **vérifiée par un humain avant une décision définitive** (qui vérifie : l'administrateur ; délai : À DÉCIDER).
- Exemple 1 : un message contient une menace de mort et une insulte → le message est refusé ; le compte passe « En attente de vérification » ; e-mail + notification ; l'administrateur regarde et lève ou confirme.
- Exemple 2 : un avis contient « connard » → **seul l'avis est bloqué** (§ 2.2) ; le compte n'est pas touché.
- ~~À DÉCIDER~~ : tranché au lot 19.13 (ci-dessus).
- **Limite connue** : Detoxify ne repère pas une menace polie (« je vais te retrouver et tu vas le regretter » = 0,01). Une suspension automatique fiable demandera sans doute une 2e IA ou des règles : **À ÉTUDIER**.

### 2.2 Filtre des insultes dans les avis et les réponses — CONSTRUIT au lot 19.10 (08/12/2026)
- Une **critique négative reste autorisée** (« travail bâclé, en retard d'une heure »).
- Si une injure est détectée : pictogramme ⚠️ + « **Votre avis contient des mots injurieux. Veuillez modifier votre texte avant de le publier.** » ; publication bloquée jusqu'à correction ; l'auteur modifie et réessaie.
- **L'IA ne supprime pas l'avis et ne sanctionne pas le compte** pour cela.
- Même règle pour les réponses aux avis.
- Construit au lot 19.10 : un seul message, que l'injure vienne de la liste de mots ou de l'IA ; « Votre avis… », « Votre réponse… », et le même pour les messages et les demandes (« Votre message contient des mots injurieux… ») puisque le filtre est commun (`services/avis.py`, `verifier_texte`). Ancien message (remplacé) : « Votre avis semble injurieux : reformulez-le calmement ».

### 2.3 Détection du métier — CONSTRUIT aux lots 12.1 et 12.2 (11/12/2026)
- **Comment** : IA libre et gratuite `intfloat/multilingual-e5-small` (licence MIT, environ 470 Mo, sur le processeur), dans le conteneur `moderation` (`POST /vecteurs`). Elle transforme une phrase en 384 nombres ; deux phrases de même sens donnent des nombres proches. Chaque métier actif est résumé en une phrase « nom : mots-clés » ; le serveur (`services/devine_metier.py`, `GET /api/metiers/deviner?texte=`) compare la phrase du client à chaque métier. Aucun service payant, aucun texte envoyé hors de nos serveurs.
- **Ordre** : l'écran essaie d'abord les mots-clés (`outils/devineMetier.ts`, immédiat) ; l'IA n'est interrogée que s'ils ne trouvent rien, 0,7 s après la dernière frappe, à partir de 8 caractères.
- **Sûr** (1er métier à au moins 0,80 et 0,025 devant le 2ᵉ) → « Métier trouvé : Plombier · [Changer] ». **Pas sûr** → « C'est peut-être : » + jusqu'à 3 boutons (score d'au moins 0,80) + [Autre métier]. **Rien d'assez proche** → « Nous n'avons pas reconnu le métier » + [Choisir le métier].
- Exemple 1 : « mon pc est très lent et plein de virus » → trouvé : Dépannage informatique. Exemple 2 : « garder mes deux enfants le mercredi » → C'est peut-être : Assistante maternelle · Garde d'enfants / Baby-sitting · Psychomotricien.
- **Essai du 11/12/2026** (`backend/tests/donnees/phrases_metiers.json`, 50 phrases écrites comme un client) : 15 trouvées sûres sans aucune erreur, 31 avec le bon métier parmi les boutons, 4 manquées. Le premier modèle essayé (`paraphrase-multilingual-MiniLM`) ne trouvait que 31 sur 50 au premier rang et se trompait en étant « sûr » (« les toilettes sont bouchées » → Toiletteur) : écarté. Seuils dans `reglages.py` (`DEVINE_*`).
- **Panne** : si l'IA ne répond pas (20 s au plus), rien n'est proposé et le client choisit lui-même ; la publication n'est jamais bloquée.
- Texte d'origine (décision) :
- Comprendre une demande écrite naturellement et trouver le métier. Ex. « tondre ma pelouse » → Jardinage / tonte de pelouse ; « le siphon goutte » → Plombier.
- **Si l'IA n'est pas sûre, elle ne choisit pas au hasard** : elle propose 2 ou 3 métiers, ou laisse le client choisir.
- Une panne de l'IA ne bloque jamais la publication (règle du lot 12, gardée).

### 2.4 Recherche intelligente — PRÉVU (fait partie de l'agent côté client, § 3.3)

## 3. Agent personnel facultatif — PRÉVU, NON DÉVELOPPÉ

### 3.1 Principes — DÉCIDÉ
- **Gratuit** pour les utilisateurs ; **désactivé par défaut** ; activable et désactivable à tout moment (Paramètres).
- Limites raisonnables possibles pour maîtriser le coût (ex. nombre de questions par jour : **À DÉCIDER**).
- Désactivé : il arrête les analyses et les messages spontanés.
- Il **analyse, conseille, explique, accompagne**.
- Il **ne modifie jamais** le compte et **n'agit jamais** à la place de l'utilisateur : ni rendez-vous, ni contact, ni publication, ni envoi.
- Il n'accède **qu'aux données strictement nécessaires** à la fonction utilisée, jamais à tout le compte.

### 3.2 Mémoire — DÉCIDÉ
- Il mémorise peu à peu : préférences, habitudes, objectifs ; pour un prestataire : tarifs et façons de travailler.
- Il apprend des remarques de l'utilisateur. Ex. « arrête de me conseiller de baisser mes prix » → il ne le propose plus.
- L'utilisateur peut **consulter, gérer et supprimer complètement** cette mémoire à tout moment ; après suppression, **plus aucune ancienne information n'est utilisée**.
- **À ÉTUDIER** : où la mémoire est rangée (table dédiée : MLD à valider), durée de conservation, place dans « Télécharger mes données ».

### 3.3 Côté client — DÉCIDÉ
- Chercher des prestataires à partir d'une phrase : « quelqu'un pour monter une armoire samedi à Pessac, pas trop cher ».
- Comparer prix, disponibilités, distance, avis, notes, compétences ; **expliquer** ses recommandations.
- Aider à écrire une demande en posant des questions.
- **Le client choisit et réserve lui-même.**
- Après réservation : rappel de la date, l'heure, le lieu, les conditions, ce qu'il faut préparer.
- Après la prestation : aide pour laisser un avis ou signaler un problème.
- **Pas de modification de réservation.**

### 3.4 Côté prestataire — DÉCIDÉ
- Comparaison avec des **tendances agrégées et anonymes** du secteur ; **jamais** de donnée personnelle ou confidentielle d'un autre prestataire.
  - Exemple : « Les coiffeurs de votre zone affichent en général 30 à 45 €/h » (même principe que le « prix habituel » du lot 16.2 : au moins 5 propositions de 3 prestataires, sinon rien).
- Détection d'une **baisse inhabituelle** de demandes, réservations, revenus ou visibilité ; explication et conseils, **sans multiplier les alertes**.
- Idées spontanées, sans agir sur le compte.
- Fréquence des conseils ordinaires au choix : **immédiat, résumé quotidien ou hebdomadaire**. Les alertes de sécurité importantes restent **immédiates et à part**.
- **Pas pour l'instant** : aide à rédiger messages, réponses aux avis, devis ou réclamations ; analyses avancées (le tableau de bord « Mon activité » suffit).

### 3.5 Sécurité et support — DÉCIDÉ
- Repérer les connexions inhabituelles et les activités suspectes ; prévenir vite, **sans affirmer une fraude sans preuve**.
- Aider à comprendre un problème avec rafals ; relire les anciennes conversations de support pour ne pas faire répéter ; résumer ; proposer un **conseiller humain** si nécessaire.
- **Toute transmission d'informations au support demande l'accord de l'utilisateur** ; l'agent ne transmet rien de lui-même.
- Ton neutre ; il reconnaît ses limites.
- **Constat** : il n'existe aujourd'hui **aucun support** ni conversation de support dans rafals (NON DÉVELOPPÉ) ; « Un problème ? Une idée ? » sert seulement aux bugs et idées.

## 4. Chatbot général intégré — REPORTÉ
- Reporté **après** une clientèle et des revenus suffisants.
- À ne pas confondre avec l'agent personnel (§ 3) ni avec les IA spécialisées (modération, métier, recherche).

## 5. L'IA ne décide jamais seule (rappel transversal)
- Elle ne décide jamais qu'une personne ment, ni d'un remboursement (`RM-RECLAMATIONS.md`).
- Une suspension par l'IA reste « En attente de vérification » jusqu'à la vérification humaine.

## 6. Questions ouvertes
1. Quelles IA concrètement (taille, langue française, mémoire du serveur OVH) pour : métier, agent, sécurité. Le serveur prévu (VPS-1, ~7,79 €/mois) a peu de mémoire : à vérifier.
2. « Notification par téléphone » : Web Push seulement (pas de SMS, décision de sécurité du 03/12/2026) ? Si l'utilisateur n'a pas activé les notifications, seul l'e-mail part.
3. ~~Liste des cas « suffisamment graves »~~ : tranchée au lot 19.13 (§ 2.1).
4. Seuils de « baisse inhabituelle ».
5. Stockage, durée et export de la mémoire de l'agent (MLD).

## Références
`RM-AVIS.md`, `RM-NOTIFICATIONS.md`, `RM-RECLAMATIONS.md`, `RM-RETOURS.md` (routine du soir), `RM-COMPTES.md` (sécurité), audit `AUDIT-COMPLET-2026-11-30.md` § 10 et § 18.
