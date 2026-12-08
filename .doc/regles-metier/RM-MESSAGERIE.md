# Règle métier — Messagerie (sujet 19)

> ✅ **08/12/2026 : lot 19.2 construit** (§ « Lot 19.2 » en fin de fichier) : plus de texte libre ni de photo, messages tout faits.
> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Rédigé par Claude le 04/10/2026 sur le modèle d'AlloVoisins, corrigé avec Raphael sur la maquette `maquette-niveau-8-demandes.html` (8 versions), **validé par Raphael le 04/10/2026** (« oui »). Les lignes « (choix de Claude) » sont donc validées avec le reste.

## Objectif
Des messages privés entre un client et un prestataire, pour se mettre d'accord avant un rendez-vous et se parler après.
- Exemple 1 : Karim répond à la demande de M. Petit : « Bonjour, la fuite vient du siphon ou du robinet ? »
- Exemple 2 : Mme Dupont, sur la page de Léa : [Écrire à Léa] → « Faites-vous les chignons de mariage ? »

## Une conversation par couple client / prestataire (choix de Claude)
Tout ce que Mme Dupont et Karim se disent est dans une seule conversation, même s'il y a plusieurs demandes ou rendez-vous. La demande ou le rendez-vous dont on parle est rappelé par une carte dans le fil.
- Exemple : en mars, Karim répond à « Fuite sous l'évier » ; en juin, Mme Dupont lui écrit pour un chauffe-eau : même conversation, deux cartes.
**Pourquoi :** on retrouve tout de suite « mes échanges avec Karim » ; pas dix fils à moitié vides.

## Qui peut commencer une conversation (choix de Claude)
- **Le client**, avec n'importe quel prestataire visible : bouton [Écrire à Karim] sur sa page publique et sur ses annonces (annonces retirées le 04/10/2026 : sur sa page publique seulement, voir `RM-PRESTATAIRES.md` § « Sans annonces »).
- **Le prestataire**, seulement dans deux cas : il **répond à une demande** du client (`RM-DEMANDES.md`), ou ce client **a déjà un rendez-vous ou un devis avec lui**.
- Exemple refusé : Karim ne peut pas écrire à tous les clients de Pessac pour se faire de la publicité.
**Pourquoi :** aucun client ne reçoit de message qu'il n'a pas cherché.

## Ce qu'on peut envoyer
- Un **texte** de 1 à 2000 caractères ; jusqu'à **5 photos** par message.
- Le prestataire : une **proposition** (prix, jour, heure, durée, lieu, paiement), que le client accepte d'un clic (`RM-DEMANDES.md`).
- Même filtre que les avis (mots interdits + IA) : un message injurieux est refusé à l'envoi.

## Coordonnées masquées avant le premier rendez-vous (choix de Claude)
Tant que ce client et ce prestataire n'ont aucun rendez-vous ensemble, un numéro de téléphone ou une adresse mail écrit dans un message est remplacé par « (coordonnées masquées jusqu'à la réservation) ». Dès qu'un rendez-vous existe entre eux, les coordonnées s'écrivent librement, et le téléphone s'affiche comme le prévoit `RM-CLIENTS.md`.
- Exemple 1 : Tom écrit « appelez-moi au 06 12 34 56 78 » avant tout rendez-vous → Mme Dupont lit « appelez-moi au (coordonnées masquées jusqu'à la réservation) ».
- Exemple 2 : après avoir accepté la proposition de Tom, Mme Dupont voit son téléphone dans le rendez-vous.
**Pourquoi :** c'est déjà la règle de rafals (téléphone seulement après réservation), et sans rendez-vous il n'y a ni avis vérifié ni recours en cas de problème.

## Lu, non lu, et prévenir (choix de Claude)
- Chaque message est « envoyé » puis « lu » (quand l'autre ouvre la conversation). Un compteur rouge dans le menu « Messages » donne le nombre de conversations non lues.
- Un nouveau message prévient l'autre par le compteur rouge de l'onglet « Messages » et, si l'application est installée, par une notification (`RM-ALERTES.md`, `RM-APPLICATION.md`).
- **Mail seulement si le message n'est pas lu au bout de 15 minutes**, et au plus un mail par conversation et par heure. Le mail dit « Karim vous a écrit sur rafals » sans recopier le message.
**Pourquoi :** pas de boîte mail noyée quand on discute en direct.

## Supprimer un message (demande de Raphael du 26/11/2026, choix validés le même jour)
- **Comment** : clic droit sur son message (ordinateur), appui long (téléphone) → « Supprimer » → confirmation « Supprimer ce message pour vous deux ? ».
- **Chez les deux** : à la place du texte et des photos, les deux personnes voient « Message supprimé » (aperçu de la liste compris). On ne peut pas le faire revenir.
- **À tout moment**, même des mois après (choix de Raphael).
- **Seulement son propre message** écrit par une personne ; jamais une ligne écrite par rafals ni une proposition.
- **Gardé caché** : le texte et les photos restent dans la base. L'administrateur les lit seulement si la conversation est signalée, avec la mention « supprimé par son auteur le … ». **Pourquoi :** sinon un insulteur effacerait ses preuves avant le signalement.
- Supprimé avant les 15 minutes : pas de mail « Karim vous a écrit », et il ne compte plus dans le compteur rouge.
- « Télécharger mes données » : son auteur retrouve le texte, marqué supprimé ; l'autre ne lit que « Message supprimé ». L'effacement après 3 ans ne change pas.
- Exemple 1 : Karim écrit « Je passe demain à 9h », se trompe, le supprime et écrit « Pardon, à 10h » : Mme Dupont voit « Message supprimé » puis « Pardon, à 10h ».
- Exemple 2 : Karim écrit « Vous êtes une radine » puis le supprime ; Mme Dupont signale la conversation : l'administrateur lit encore la phrase.
- Base : rubrique `message.supprime_le` (`schema_v38.sql`, MLD `.doc/mld/MLD-supprimer-message.html`).

## Bloquer et signaler (choix de Claude)
- Chacun peut **bloquer** l'autre : plus aucun message ne passe dans les deux sens (les rendez-vous déjà pris restent).
- Chacun peut **signaler** une conversation avec une raison. **L'administrateur ne lit une conversation que si elle a été signalée** ; sinon les messages ne sont lus par personne d'autre que les deux personnes.
- Exemple : Mme Dupont signale « il insiste pour être payé avant de venir » → l'administrateur lit le fil, prévient ou bloque le prestataire (`RM-ADMINISTRATION.md`).

## Données personnelles (choix de Claude)
- Une conversation sans nouveau message depuis **3 ans** est effacée (même durée que les comptes inactifs, `RM-CLIENTS.md`).
- Compte fermé : ses messages restent chez l'autre, signés « Personne ayant quitté rafals » ; plus rien ne peut y être écrit.
- « Télécharger mes données » contient ses conversations.
- Les messages ne sortent jamais de rafals (l'IA qui les relit est installée dans rafals).

## Précisions prises au lot 8.1 (proposées par Claude, à relire par Raphael)
- **« Rendez-vous entre eux »** (fin du masquage des coordonnées) : un rendez-vous **confirmé**, passé ou à venir. Une demande encore en attente de réponse ne suffit pas.
- **Ce qui est masqué** : les numéros français (« 06 12 34 56 78 », « 0612345678 », « +33 6 12 34 56 78 ») et les adresses mail. Le texte est gardé tel quel ; il est masqué à l'affichage, y compris dans l'aperçu de la liste. Une heure, un prix ou une date ne sont pas masqués.
- **Message** : un texte, ou des photos sans texte (aperçu « Photo »), ou les deux.
- **Le prestataire voit le client** sous la forme « Marie D. » dans la messagerie, même après un rendez-vous (le nom complet et le téléphone restent sur le rendez-vous, comme le prévoit `RM-CLIENTS.md`).
- **[Écrire à Karim]** est refusé si Karim est en pause, bloqué ou arrêté (« Ce prestataire n'est pas joignable en ce moment. »), sauf si la conversation existe déjà.
- **Mail après 15 minutes** : un seul mail pour tous les messages en attente d'une conversation ; plus de mail pour un message vieux de plus de 2 jours.
- **Débloquer** : seule la personne qui a bloqué peut débloquer.
- **Signalement d'une conversation** : il rejoint les signalements de l'administrateur (`RM-ADMINISTRATION.md`). Signalée par le client, elle vise le prestataire (classer, prévenir, bloquer le prestataire) ; signalée par le prestataire, elle vise le client (classer ou **prévenir** : un mail d'avertissement avec le texte de l'administrateur). L'administrateur lit alors le fil en clair, coordonnées comprises.
- **Effacement après 3 ans** : une conversation signalée n'est pas effacée (un signalement n'est jamais effacé).
- **Effacement après 3 ans, conversation avec une proposition ou une réponse à une demande** (précision du 07/10/2026, lot 8.3) : ses messages et leurs photos sont effacés, mais la conversation reste, vide, avec ses propositions (un rendez-vous peut en venir ; une proposition n'est jamais effacée). Ex. Karim et Mme Dupont ne se sont plus écrit depuis octobre 2026 : en octobre 2029 leurs messages disparaissent, la carte « Proposition acceptée · 60,00 € » reste.
- **Compte fermé** : on ne peut plus écrire dans la conversation (« Cette personne a quitté rafals : on ne peut plus lui écrire. »).

## Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Commencer une conversation | Client | Prestataire visible, pas bloqué |
| Commencer une conversation | Prestataire | Réponse à une demande, ou rendez-vous / devis avec ce client |
| Écrire, envoyer des photos | Les deux | Conversation ouverte, pas bloquée |
| Supprimer un message | Son auteur | Son propre message, à tout moment |
| Envoyer une proposition | Prestataire | Voir `RM-DEMANDES.md` |
| Bloquer, signaler | Les deux | — |
| Lire une conversation | Administrateur | Seulement si elle est signalée |

## Valeurs par défaut (réglages)
Texte : 2000 caractères · photos par message : 5 · mail après : 15 minutes sans lecture · au plus un mail par conversation et par heure · effacement : 3 ans sans message.

## Questions ouvertes
- (aucune)

## Références
- `RM-DEMANDES.md`, `RM-ALERTES.md`, `RM-CLIENTS.md`, `RM-AVIS.md`, `RM-ADMINISTRATION.md`

## Après l'audit du 14/11/2026 (corrections de Claude, à confirmer par Raphael)
- Ouvrir une conversation avec un prestataire demande une adresse mail vérifiée.
- À 16 ou 17 ans, écrire pour la première fois à un prestataire demande l'accord des parents accepté (comme réserver ou publier).

## Décision de Raphael du 03/12/2026 — plus de conversation libre (documentation seulement, rien de construit)

> **REMPLACE** les règles plus haut sur les messages libres : textes de 1 à 2 000 caractères, 5 photos par message, négociation libre par écrit, « Écrire à … », coordonnées masquées dans les messages, suppression d'un message envoyé. Ces règles sont **DÉJÀ DÉVELOPPÉES** dans le code (lots 8.1-8.2, 26/11/2026) mais **ne sont plus validées** comme fonctionnement voulu. Rien n'est retiré du code tant qu'un lot ne l'a pas prévu.

- **Deux onglets** : « **Messagerie** » et « **Notifications** » (`RM-NOTIFICATIONS.md`).
- La Messagerie sert à **gérer les demandes et les étapes de la mise en relation**, avec des **messages préprogrammés** par rafals.
- **Aucun texte libre** envoyé par les utilisateurs dans une conversation rafals.
- Pour discuter librement : **téléphone ou e-mail**, quand les coordonnées sont disponibles (`RM-PRESTATAIRES.md` § coordonnées, `RM-CLIENTS.md`).
- Les messages préprogrammés suivent les étapes de la demande et de la réservation ; ils **ne remplacent pas** une discussion libre sur les horaires ou les questions personnelles.
- Exemples possibles (pistes, **pas des décisions**) : accepter, refuser, demander une précision, proposer un autre créneau.
- **Contenu exact et automatisation : À ÉTUDIER directement avec Claude** (Raphael ne veut pas que ces questions lui soient reposées maintenant ; aucun contenu n'est décidé).

### Ce qui reste (DÉJÀ DÉVELOPPÉ, compatible)
- Les cartes rafals dans le fil : proposition (accepter, refuser, négocier le prix), « a répondu », « a choisi un autre prestataire », « rendez-vous passé : noter ».
- Bloquer, signaler une conversation (lecture par l'administrateur seulement si signalée).

### Points à étudier (relevés par Claude)
1. **Questions avant réservation** : sans texte libre, un client ne peut poser une question (« faites-vous les chignons ? ») que par téléphone ou e-mail ; or le prestataire choisit d'afficher ou non ses coordonnées, et celles du client ne sont données qu'en cas de besoin. Si aucun des deux n'affiche ses coordonnées, **aucun moyen d'échanger** avant le rendez-vous, sauf la réponse préprogrammée « demander une précision ». À traiter dans l'étude des messages préprogrammés.
2. **Messages existants** dans la base (conversations de test) : gardés, lecture seule ? À DÉCIDER le moment venu.
3. **Filtre des coordonnées** et **suppression d'un message** : deviennent inutiles sans texte libre.
4. Signalement d'une conversation : il reste utile pour les choix préprogrammés ? À DÉCIDER.

### Poser une question avant de réserver — DÉCIDÉ le 03/12/2026 (réponse au point 1 ci-dessus)
Raphael, mot pour mot : « question toute fait comme par exemple pouvez vous me donner votre contact pour que l'ont puisse communiquer ou un truc comme ca ».
- On pose une question avant de réserver **seulement avec des questions toutes faites** proposées par rafals, jamais en texte libre.
- Parmi elles, une demande de coordonnées : « **Pouvez-vous me donner votre contact pour que l'on puisse communiquer ?** ».
- Exemple 1 : Mme Dupont veut savoir si Léa fait les chignons de mariage → elle envoie « Pouvez-vous me donner votre contact… ? » ; Léa accepte ; Mme Dupont reçoit son téléphone et l'appelle.
- Exemple 2 : Léa refuse → Mme Dupont lit « Léa M. préfère ne pas donner ses coordonnées pour l'instant » et peut toujours réserver ou demander un devis.
- **Choix de Claude, à confirmer** : le prestataire répond par [Donner mon téléphone], [Donner mon e-mail] ou [Refuser] (il garde la main sur ses coordonnées, comme décidé) ; la même question existe dans l'autre sens (le prestataire demande le contact du client, qui accepte ou refuse) ; les coordonnées données restent visibles 3 mois, comme celles d'un rendez-vous.
- La liste complète des questions toutes faites reste À ÉTUDIER avec Claude.

## Lot 19.2 — Messages tout faits (CONSTRUIT le 08/12/2026)
Raphael, mot pour mot (08/12/2026) : « non je ne veux plus de messagerie a text libre et le mini onglet notif que tu m'a mis je veux que ca soit un sous onglet de la messagerie », puis « bah fait tout » (décisions laissées à Claude).

**Ce que ça fait**
- Personne n'écrit de texte libre ni n'envoie de photo. L'ancienne adresse d'envoi répond « Les messages libres n'existent plus : choisissez un message dans la liste. »
- On choisit un message dans une liste écrite par rafals. Trois sortes :
  - **question** : attend une réponse en un clic, donnée par l'autre (une seule réponse par question ; on ne repose pas la même question tant qu'elle n'a pas de réponse) ;
  - **réponse** : seulement sous une question de l'autre, parmi les réponses prévues ;
  - **mot simple** : sans réponse.
- **Contact** : à la question « Pouvez-vous me donner votre contact pour que l'on puisse communiquer ? », l'autre répond [Voici mon téléphone.], [Voici mon e-mail.] ou [Je préfère ne pas donner mes coordonnées pour l'instant.]. Le numéro ou l'adresse est joint à la réponse et **visible 3 mois** (réglage `COORDONNEE_DONNEE_VISIBLE`), comme les coordonnées après un rendez-vous. Sans numéro dans « Mes informations » : refus « Ajoutez d'abord votre numéro… ou donnez votre e-mail. » La question existe dans les deux sens (choix de Claude du 03/12 confirmé par le « ok » du 08/12).
- Les **anciens messages libres** restent lisibles (lecture seule), avec leurs photos et le masquage des coordonnées avant un rendez-vous ; on peut toujours les supprimer.
- Inchangé : une conversation par couple, qui peut commencer, cartes de proposition, « a répondu », notes, bloquer, signaler (l'administrateur lit le fil signalé, coordonnée donnée comprise), mail après 15 minutes (aussi pour un message tout fait), effacement après 3 ans, « Télécharger mes données » (avec la coordonnée que j'ai donnée).
- Le filtre des mots injurieux ne sert plus ici (aucun texte libre) ; les menaces écrites ailleurs (demandes, avis…) suspendent toujours (`RM-IA.md` § 2.1).

**La liste (choix de Claude, 08/12/2026)**
| Code | Texte | Qui l'envoie | Réponses |
|---|---|---|---|
| contact | Pouvez-vous me donner votre contact pour que l'on puisse communiquer ? | les deux | Voici mon téléphone. / Voici mon e-mail. / Je préfère ne pas donner mes coordonnées pour l'instant. |
| disponible | Êtes-vous disponible dans les prochains jours ? | client | Oui : choisissez un créneau dans mon agenda. / Pas dans les prochains jours, désolé. |
| deplacement | Vous déplacez-vous jusqu'à chez moi ? | client | Oui, je me déplace chez vous. / Non, je reçois seulement à mon adresse. |
| devis | Pouvez-vous me faire un devis ? | client | Oui, je vous prépare un devis. / Non, désolé, pas de devis pour cela. |
| photos | Pouvez-vous ajouter des photos à votre demande ? | prestataire | C'est fait : j'ai ajouté des photos à ma demande. / Je n'ai pas de photo à ajouter. |
| details | Pouvez-vous ajouter des détails à votre demande ? | prestataire | C'est fait : j'ai complété ma demande. / Je n'ai rien à ajouter. |
| autre_creneau | Ce créneau ne me convient pas : pouvez-vous en proposer un autre ? | les deux | D'accord, je vous propose un autre créneau. / Désolé, je n'ai pas d'autre créneau pour l'instant. |
| merci | Merci ! | les deux | — |
| bien_recu | Bien reçu, merci. | les deux | — |
| en_route | Je suis en route. | les deux, après un rendez-vous confirmé | — |
| retard | J'aurai un peu de retard, j'arrive dès que possible. | les deux, après un rendez-vous confirmé | — |

Pour ajouter ou changer un message : une ligne dans `backend/app/services/messages_tout_faits.py`.

- Exemple 1 : Mme Dupont demande à Léa « Vous déplacez-vous jusqu'à chez moi ? » ; Léa clique [Oui, je me déplace chez vous.] ; la question porte « Répondu ».
- Exemple 2 : Karim demande le contact de Marie D. ; elle clique [Voici mon téléphone.] ; Karim voit « 06 12 34 56 78 » en lien d'appel jusqu'au 08/03/2027.

**Points à étudier du 03/12 : tranchés par Claude** — (1) questions avant réservation : la liste ci-dessus ; (2) anciens messages : gardés en lecture seule ; (3) filtre des coordonnées et suppression : gardés pour les anciens messages ; (4) signaler une conversation : gardé.

**Base** (`schema_v47.sql`) : `message.genre` accepte `tout_fait` ; nouvelles rubriques `code` (lequel), `repond_a_id` (la question, une seule réponse par question), `coordonnee` (téléphone ou e-mail donné). Ex. ligne 1 : Mme Dupont, `tout_fait`, `contact`, « Pouvez-vous me donner votre contact… ? » ; ligne 2 : Léa, `tout_fait`, `donner_telephone`, `repond_a_id` = la ligne 1, `0612345678`.
