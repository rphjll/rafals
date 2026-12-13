# Règle métier — Rendez-vous (sujet 08)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

## Réservation directe (règles et MLD validés par Raphael le 26/11/2026, maquette validée le même jour) — passe avant « Sans annonces » plus bas
Demande de Raphael, mot pour mot : « je veux que tu ajoute une pastille en fonction de si quand le client prend rdv ca accepte direct ou si le prestatairee doit accepter la demande et tu vas appeler cfa immédiat avec un petit éclaire ou sur demande », puis choix « Créer la réservation directe ». MLD : `.doc/mld/MLD-reservation-directe.html` ; `schema_v37.sql` ; maquette : `.doc/ihm/maquette-reservation-directe.html`. Code : `services/reservations.py`, `routes/reservations.py`.
- **Deux chemins vers un rendez-vous** : la proposition acceptée (inchangée) et, de nouveau, la **réservation directe** depuis la fiche du prestataire ([📅 Réserver]). Un rendez-vous réservé directement n'a pas de proposition (`proposition_id` vide).
- **Réglage du prestataire** (« Mon agenda › Réglages ») : « ⚡ Réservation immédiate » (confirmé aussitôt) ou « Sur demande » (il accepte chaque réservation). Tous les prestataires d'avant le 26/11/2026 et tous les nouveaux partent sur « Sur demande ».
- **Réservable** : seulement un métier qui a un prix de l'heure et au moins une plage dans sa semaine type (et, sans SIRET, un métier permis). Sinon pas de [Réserver] ni de pastille : [Écrire à …] comme avant. Ex. Karim, Électricien à 55 €/h, ouvert du lundi au vendredi → réservable ; Domotique sans prix → non.
- **Ce que choisit le client** : le métier (s'il y en a plusieurs de réservables), la durée (1 h, 1 h 30, 2 h, 3 h ou 4 h), le jour (14 prochains jours), une **heure libre** de l'agenda pour cette durée (même calcul que l'agenda : pas de 15 min, délais au plus tôt / au plus tard, fermetures, autres rendez-vous et leur pause), le lieu (selon ce que propose le prestataire) et le paiement (sur place, ou par carte si elle est activée).
- **Prix** = prix de l'heure × durée, arrondi au centime. Ex. 55 €/h × 1 h 30 = 82,50 €.
- **⚡ Immédiat** : confirmé aussitôt, mail aux deux. **Sur demande** : « en attente », l'horaire est gardé ; **24 h** pour [Accepter] / [Refuser] (ou jusqu'à l'heure du rendez-vous si elle arrive avant) ; rappel 2 h avant la fin ; sans réponse, « expiré » et l'horaire se libère. Les demandes à accepter s'affichent dans la carte « Aujourd'hui » de « Mon activité ». Le client peut annuler une demande à tout moment.
- **Règles déjà en place qui s'appliquent** : délai d'annulation gratuite, absences et suspension de 1 mois, avis, factures, carte (payée à la réservation, remboursée en entier si refus ou expiration), sans SIRET (métier permis, 100 € au plus par rendez-vous, 2 000 € sur 12 mois), un seul rendez-vous à la fois pour le client, jamais soi-même.
- Ex. 1 : Marion réserve Karim (⚡ Immédiat), mardi 01/12 à 14 h, 2 h, chez elle, sur place → confirmé, 110 €.
- Ex. 2 : Olivier réserve Sophie (Sur demande), jeudi 03/12 à 9 h, 3 h de ménage → en attente jusqu'au lendemain même heure ; Sophie accepte → confirmé.

> Validé et formalisé le 30/09/2026 (lot 4.0).

## Sans annonces (décision de Raphael du 04/10/2026 ; construit le 09/10/2026, lot 9.2)
Les annonces sont retirées (`RM-PRESTATAIRES.md` § « Sans annonces »). Après les lots 8.3 et 8.4, ce fichier se lira ainsi (choix de Claude, proposés avec le MLD `MLD-retrait-annonces.html`) :
- **Un rendez-vous naît seulement d'une proposition acceptée** (`RM-DEMANDES.md`). Le client ne réserve plus lui-même un horaire libre.
  - Exemple 1 : Mme Dupont accepte « 35 € · samedi 10/10 à 10 h » de Tom → rendez-vous confirmé aussitôt.
  - Exemple 2 : M. Petit écrit à Karim depuis son profil ; Karim propose « 60 € · lundi 12/10 à 8 h 30 » ; M. Petit accepte → rendez-vous confirmé.
- **Le titre, le prix, la durée et le métier** sont recopiés de la proposition (et non plus de l'annonce). Le métier dit dans quel calendrier tombe le rendez-vous.
- **Ne servent plus** : « Confirmation : au choix du prestataire » et « Demande sans réponse : annulée après 24 h » (le rendez-vous est confirmé dès que le client accepte la proposition).
- **Ne changent pas** : l'annulation et son délai, les absences et leur compteur, le déplacement, le rappel, les coordonnées montrées après le rendez-vous.

**Précisions prises au lot 9.2 (09/10/2026, choix de Claude, Raphael ayant demandé de « terminer tout ce qui est en cours »)** :
- **Le déplacement par le client disparaît** (contrairement à la ligne « ne changent pas » ci-dessus) : le client ne voit plus les horaires libres, il ne peut donc plus en choisir un autre. Il écrit au prestataire, qui annule et fait une nouvelle proposition.
  - Exemple 1 : Mme Dupont ne peut plus mardi à 10 h → elle écrit à Léa « plutôt jeudi ? » ; Léa annule et propose « jeudi 16/10 à 14 h ».
  - Exemple 2 : dans « Mon agenda », la ligne d'un rendez-vous à venir ne montre plus que [Annuler…].
- Les états « en attente », « refusé », « expiré » et « déplacé » ne sont plus donnés à un nouveau rendez-vous ; les anciens rendez-vous qui les portent restent lisibles.
- Le réglage « Annulation gratuite jusqu'à » reste. Le réglage « Quand un client réserve » n'a plus d'effet (voir la question posée à Raphael le 09/10/2026).
- Le titre d'un rendez-vous sans demande publiée est le nom du métier (ex. « Coiffeur / Coiffeuse »).

## Objectif
Réserver un horaire, le confirmer, l'annuler, et ce qui se passe si quelqu'un ne vient pas.

## Déjà décidé (sujets 03, 05, 06)
- Réserver demande une **adresse mail vérifiée** (et l'accord des parents avant 18 ans) : `RM-COMPTES.md`.
- On réserve une **annonce** à prix fixe ou à l'heure, sur un **horaire libre** de l'agenda (`RM-AGENDA.md`) ; « sur devis » = demande écrite, pas de rendez-vous.
- Le **titre, le prix et la durée** sont recopiés sur le rendez-vous au moment de la réservation (`archives/RM-ANNONCES.md`).
- « Chez le client » : l'adresse est demandée à la réservation, puis gardée (`RM-CLIENTS.md`).
- Après réservation, le client voit le **téléphone** du prestataire et la **rue du local** ; le prestataire voit ceux du client jusqu'à 3 mois après le dernier rendez-vous (`RM-CLIENTS.md`).
- Toute annulation par le prestataire (blocage, changement d'horaires, date de fin d'un métier, blocage par l'administrateur) : client prévenu par mail et **remboursé** s'il a payé en ligne (`RM-AGENDA.md`, `RM-PRESTATAIRES.md`).
- Un client ne peut pas fermer son compte avec un rendez-vous à venir (`RM-CLIENTS.md`).

## Confirmation : au choix du prestataire (décidé le 30/09/2026)
Chaque prestataire choisit dans ses réglages : **« confirmation automatique »** (l'horaire libre est réservé aussitôt) ou **« j'accepte chaque demande »** (le rendez-vous attend qu'il clique [Accepter]).
- Exemple 1 : Léa, confirmation automatique → Mme Dupont réserve mardi 14/10 à 10 h : confirmé aussitôt, mail aux deux.
- Exemple 2 : Karim accepte chaque demande → la réservation de M. Petit est « en attente » jusqu'à ce que Karim accepte.

## Demande sans réponse : annulée après 24 h (décidé le 30/09/2026)
Pendant l'attente, l'horaire est gardé pour le client. Sans réponse après 24 h, la demande est annulée, le client reçoit « Karim n'a pas répondu » et l'horaire redevient libre. Le prestataire reçoit un rappel 2 h avant la fin du délai.
- Exemple : M. Petit demande jeudi 16/10 à 9 h le lundi 13/10 à 18 h → rappel à Karim mardi 14/10 à 16 h → annulée mardi 14/10 à 18 h.
- Cas limite (proposé par Claude, validé) : si le rendez-vous commence avant la fin des 24 h, la demande est annulée à l'heure du rendez-vous.

## Annulation par le client : délai choisi par le prestataire (décidé le 30/09/2026)
Le prestataire règle « annulation gratuite jusqu'à X avant » : 2 h, 12 h, 24 h ou 48 h (24 h au départ). Avant ce délai, le client annule lui-même d'un clic ; après, le bouton [Annuler] est verrouillé 🔒 avec la raison : « Moins de 24 h avant : appelez Léa au 06 12 34 56 78. »
- Exemple : Léa (24 h), rendez-vous mardi 14/10 à 10 h → Mme Dupont peut annuler jusqu'au lundi 13/10 à 10 h.
- Remboursement d'un paiement en ligne : détail avec le sujet 12 (Paiements).

## Client absent : marqué, compté, visible (décidé le 30/09/2026)
Réponse de Raphael, mot pour mot : « la marquer absente compteur et y'aura ecrit dans son compte en vers les clients » ; précisé : visible par la cliente ET par les prestataires.
- Après l'heure du rendez-vous, le prestataire clique [Client absent] ; le client reçoit un mail.
- **Compteur** : « 2 absences sans prévenir en 6 mois » écrit dans « Mon compte » du client, et montré à chaque prestataire qui reçoit une réservation de lui.
- **3 absences en 6 mois** → le client ne peut plus réserver pendant 1 mois (réglages).
- Exemple : Mme Dupont ne vient pas chez Léa mardi 14/10 à 10 h → Léa clique [Client absent] → Mme Dupont voit « 1 absence sans prévenir en 6 mois » ; Karim, qui reçoit sa prochaine demande, voit aussi « 1 absence ».

## Prestataire absent : signalé par le client, visible de tous (décidé le 30/09/2026)
Réponse de Raphael, mot pour mot : « bah c'est le client qui le met et a ce moment la c'est ecrit dans son compte donc tout le monde pourras voir ca ».
- Après l'heure du rendez-vous, le client clique [Karim n'est pas venu] ; il est remboursé s'il avait payé en ligne (détail : sujet 12).
- **Compteur** « 2 absences sans prévenir en 6 mois » affiché sur la **page publique** du prestataire, vu de tous.
- Exemple : Karim ne vient pas chez Mme Dupont mardi 14/10 à 10 h → elle clique [Karim n'est pas venu] → la page de Karim affiche « 1 absence sans prévenir ».

## Contester une absence : l'administrateur tranche (décidé le 30/09/2026)
La personne marquée absente (client ou prestataire) peut cliquer [Je suis venu] sous 7 jours, avec une explication. Pendant ce temps, l'absence n'est ni affichée ni comptée. L'administrateur lit les deux versions et décide si l'absence compte.
- Exemple : Mme Dupont clique [Karim n'est pas venu] ; Karim répond « Je suis venu à 10 h, personne n'a ouvert, j'ai appelé 2 fois » → rien n'est affiché ; l'administrateur tranche.
- Sans contestation au bout de 7 jours, l'absence compte.

## Déplacer un rendez-vous : oui, dans le délai d'annulation (décidé le 30/09/2026)
Tant que le client peut annuler gratuitement, [Déplacer] lui montre les horaires libres ; le nouvel horaire remplace l'ancien, qui se libère. Si le prestataire accepte chaque demande, le nouvel horaire attend son accord et l'ancien est gardé jusque-là. Le prix recopié ne change pas.
- Exemple : Mme Dupont déplace mardi 14/10 10 h → jeudi 16/10 14 h (Léa, confirmation automatique) : fait aussitôt, mail aux deux.

## Annulation par le prestataire : à tout moment, avec un motif (décidé le 30/09/2026)
Le prestataire peut annuler un rendez-vous à tout moment, avec un **motif obligatoire** envoyé au client par mail ; le client est remboursé s'il avait payé en ligne. Chaque annulation à moins de 24 h est comptée et visible par l'administrateur.
- Exemple : Léa, malade, annule mardi 14/10 à 8 h le rendez-vous de 10 h : « Malade, désolée » → Mme Dupont reçoit le mail avec le motif.

## Précisions proposées par Claude (validées par Raphael le 30/09/2026)
- **États d'un rendez-vous** : en attente (demande à accepter) → confirmé → passé ; ou refusé (par le prestataire), expiré (24 h sans réponse), annulé (par le client ou le prestataire), client absent, prestataire absent. Un rendez-vous n'est jamais effacé.
- **Refuser une demande** : le prestataire qui accepte chaque demande peut aussi [Refuser], avec un motif facultatif ; l'horaire redevient libre.
- **Rappel** : mail au client et au prestataire la veille à 18 h (ou 2 h avant pour un rendez-vous pris le jour même).
- **Réserver** : le client voit le récapitulatif (titre, date, heure, durée, prix, lieu, paiement) puis clique « Réserver mardi 14/10 à 10 h 00 ». Si l'horaire vient d'être pris : « Cet horaire vient d'être pris, choisissez-en un autre. »
- **Un client ne peut pas réserver chez lui-même** (Julie prestataire ne réserve pas sa propre annonce).
- **Chevauchement côté client** : autorisé (Mme Dupont peut avoir la coiffeuse et le plombier à la même heure, chez elle) ; rafals affiche seulement un avertissement.
- **Délais et compteurs** (réglages) : 24 h de réponse ; 3 absences en 6 mois → 1 mois sans réserver ; 7 jours pour contester.

## Précisions prises au lot 4.3 (proposées par Claude, validées par Raphael le 30/09/2026)
- **Paiement** : pour l'instant, espèces seulement ; « carte » répond « Le paiement par carte sur rafals arrive bientôt » (niveau 5).
- **Demande en attente** : elle garde l'horaire ; le client peut l'annuler à tout moment ; elle expire à la fin des 24 h, ou à l'heure du rendez-vous si c'est plus tôt.
- **Déplacer** : seulement un rendez-vous confirmé, un déplacement en attente à la fois ; son propre ancien horaire ne le gêne pas (ex. 10 h 00 → 10 h 15).
- **Pause du prestataire** : autour de chaque rendez-vous, avant et après (ex. pause 30 min, rendez-vous 10 h-10 h 45 : pas de nouveau début avant 11 h 15, et un rendez-vous précédent doit finir avant 9 h 30).
- **Coordonnées** : le client voit le téléphone du prestataire (et la rue du local) une fois le rendez-vous **confirmé** ; le prestataire voit le nom, le téléphone et l'adresse du client dès la demande (pour décider), puis jusqu'à 3 mois après le dernier rendez-vous (RM-CLIENTS).
- **Annulation par le prestataire** : impossible une fois le rendez-vous terminé.
- **Tâche automatique** toutes les 5 minutes : demandes expirées, rappels.

## Précisions prises au lot 4.5 (proposées par Claude, validées par Raphael le 01/10/2026)
- **Signaler une absence** : seulement sur un rendez-vous confirmé, après son heure de début ; une seule absence par rendez-vous.
- **Pendant les 7 jours** laissés pour contester, une absence n'est **pas encore comptée** ni affichée ; elle compte au bout des 7 jours, ou quand l'administrateur décide qu'elle compte.
- **Contester** : seulement la personne marquée absente, avec une explication d'au moins 10 caractères ; l'administrateur tranche une seule fois (« compte » ou « ne compte pas »), les deux sont prévenus.
- **1 mois sans réserver** : à partir du moment où la 3e absence (en 6 mois) a compté. Ex. 3e absence comptée le 10/11 → plus de réservation jusqu'au 10/12 : « Vous ne pouvez plus réserver jusqu'au 10/12/2026 : 3 absences sans prévenir en 6 mois. »
- **Annulations côté prestataire branchées** : bloquer une période ou changer de semaine type avec des rendez-vous touchés → refus tant qu'il n'a pas choisi « annuler » ou « garder » ; date de fin d'un métier → les rendez-vous de ce métier après la date sont annulés aussitôt ; blocage par l'administrateur → tous ses rendez-vous à venir annulés. Chaque client reçoit le motif (ex. « Le prestataire n'est pas disponible à cette date. »).
- **Arrêter son activité** (définitif) : refusé tant qu'il reste des rendez-vous à venir (« annulez-les d'abord »), comme la fermeture de compte d'un client (RM-CLIENTS).
- **Fermer son compte** (client) : refusé avec un rendez-vous à venir : « Annulez d'abord votre rendez-vous du 05/11/2026 (page « Mes rendez-vous »). » ; un compte inactif dans ce cas n'est pas fermé automatiquement.

## Précisions prises au lot 4.6 (validées par Raphael le 01/10/2026, avec la maquette)
- **Signaler une absence** : possible de l'heure de début jusqu'à 7 jours après la fin du rendez-vous ; après : « Le délai de 7 jours pour signaler une absence est passé. » Exception (niveau 5) : rendez-vous payé par carte, le client a 48 heures pour signaler l'absence du prestataire (`RM-PAIEMENTS.md`).
- **Annulations de dernière minute** (par le prestataire, moins de 24 h avant) : listées dans « Administration › Absences contestées », par prestataire, sur 6 mois (ex. « Léa Martin · 2 »).

## Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Réserver | Client | Peut réserver (`RM-COMPTES.md`) ; horaire libre ; pas en « 1 mois sans réserver » |
| Accepter / refuser une demande | Prestataire | Sa demande, pas encore expirée |
| Annuler, déplacer | Client | Avant le délai d'annulation du prestataire |
| Annuler | Prestataire | À tout moment, motif obligatoire |
| Marquer « client absent » / « prestataire absent » | L'autre partie | Après l'heure du rendez-vous |
| Trancher une contestation | Administrateur | — |

## Questions ouvertes
- (aucune)

## Références
- `RM-AGENDA.md`, `archives/RM-ANNONCES.md`, `RM-CLIENTS.md`, `RM-COMPTES.md`, `RM-PRESTATAIRES.md`

## Après l'audit du 14/11/2026 (corrections de Claude, à confirmer par Raphael)
- [Payé] refusé si une absence est signalée sur le rendez-vous ; [Client absent] refusé si le rendez-vous est noté payé ; un rendez-vous noté payé ne s'annule plus (sa facture est faite).

## Décisions de Raphael du 30/11/2026 : fin d'un rendez-vous et réclamation (pas encore construites)
> Détail : `RM-PAIEMENTS.md` § N13.4 ; `RM-RECLAMATIONS.md`. **Rien n'est construit.**
- **DÉCIDÉ ET VALIDÉ** : le client peut cliquer **[Prestation terminée]** pour confirmer que tout s'est bien passé. Le clic **enregistre une confirmation** ; il **ne déclenche pas** de versement anticipé. PRÉVU MAIS NON DÉVELOPPÉ.
- **DÉCIDÉ ET VALIDÉ** : le versement (paiement par carte) part automatiquement **48 h après l'heure de fin prévue**, même sans clic. DÉJÀ DÉVELOPPÉ (`services/paiements.py`, `_que_faire`), testé avec un faux Stripe seulement.
- **DÉCIDÉ ET VALIDÉ** : une **réclamation** faite avant le versement le **suspend** pendant le traitement. PRÉVU MAIS NON DÉVELOPPÉ (aujourd'hui seule une absence signalée suspend).
- Ex. : coupe mardi de 10 h à 11 h, payée par carte → versement jeudi à 11 h ; si Paul fait une réclamation mercredi, rien n'est versé jeudi tant qu'elle est ouverte.
- **À VÉRIFIER TECHNIQUEMENT** : un rendez-vous payé par carte plus de ~85 jours à l'avance dépasse la limite de garde de Stripe (90 jours ; `RM-PAIEMENTS.md` § N13.8). Aujourd'hui une proposition peut aller jusqu'à 1 an à l'avance.
- Les absences (§ plus haut) restent inchangées.

## Décisions de Raphael du 03/12/2026 (documentation seulement, rien de construit)

### Annulations — GARDÉES (DÉJÀ DÉVELOPPÉ)
Client : gratuit jusqu'au délai du prestataire (2 à 48 h) ; prestataire : à tout moment avec motif ; remboursement par carte selon qui annule ; annulations tardives suivies ; rendez-vous déjà marqué payé : plus annulable.

### Absences — nouvelles règles (PRÉVU)
- Le client ou le prestataire peut signaler l'absence de l'autre (DÉJÀ DÉVELOPPÉ) ; une **contestation** reste possible (DÉJÀ DÉVELOPPÉ : 7 jours).
- **Cas simples : règles automatiques** ; **cas complexes : service humain externe spécialisé** (`RM-RECLAMATIONS.md`, 03/12/2026). **Raphael ne tranche pas** les absences.
- **REMPLACÉ** : « Contester une absence : l'administrateur tranche » (30/09/2026). Le code fait encore trancher l'administrateur (onglet « Absences contestées », DÉJÀ DÉVELOPPÉ).
- **REMPLACÉ (supprimé)** : « 3 absences en 6 mois → 1 mois sans réserver ». **Construit au lot 19.12 (08/12/2026)** : sanction retirée (réservation, proposition, demande de devis), réglages `ABSENCES_AVANT_SUSPENSION` et `SUSPENSION_MOIS` retirés ; `ABSENCES_FENETRE_MOIS = 6` reste pour les pastilles. Ex. Mme Dupont, 3 absences comptées en octobre, réserve Karim le 15/11 : accepté.
- **À DÉCIDER (contradiction signalée)** : les compteurs publics « N absences sans prévenir » (page du prestataire, et compteur du client montré aux prestataires) sont des avertissements négatifs ; or les pastilles de comportement du 03/12/2026 doivent être **positives uniquement** (`RM-AVIS.md`).
  - **TRANCHÉ par Raphael le 03/12/2026 : « Les retirer partout »**. Plus aucun compteur d'absences visible : ni sur la page publique du prestataire, ni pour le prestataire qui reçoit une réservation, ni dans « Mon compte ». Ex. Karim, absent 2 fois : sa fiche ne dit rien de négatif, il n'a simplement pas la pastille « Respecte ses rendez-vous ». Les absences restent enregistrées (réclamations, remboursements). **Construit au lot 19.11 (08/12/2026)** : compteurs retirés de la page publique du prestataire et de la ligne de rendez-vous du prestataire, remplacés par les pastilles positives (`RM-AVIS.md`). « Mon compte › Absences » (le compteur privé) : retiré au lot 19.12 (adresse `/api/moi/absences` retirée).
- **Construit au lot 19.12 (08/12/2026)**, sans attendre le lot 17.9 : le cas simple « absence signalée et **non contestée** dans les 7 jours → elle compte » (c'était déjà le cas). **En attendant le lot 17.9** (service externe et bouton [Prestation terminée], la preuve objective), une absence contestée reste tranchée par l'administrateur (onglet « Absences contestées ») : sinon un paiement par carte contesté resterait bloqué sans personne pour décider du remboursement. Ce choix de Claude disparaîtra avec le 17.9.
- Propositions de « cas simples » (Claude, **pas des décisions**) : absence signalée et **non contestée** dans le délai → elle compte, remboursement automatique si payé par carte ; absence contestée **avec** une preuve objective (ex. [Prestation terminée] cliqué par le client) → l'absence ne compte pas ; deux versions qui s'opposent sans preuve → cas complexe.

### Confirmation et document — CONSTRUIT au lot 19.6 (09/12/2026, `RM-FACTURES.md` § « Lot 19.6 »)
- Quand le client et le prestataire ont **tous deux cliqué « Accepter »**, le rendez-vous est confirmé et rafals **crée le document** (facture ou document adapté) dans le compte du prestataire (`RM-FACTURES.md`, 03/12/2026).
- **À ÉTUDIER** : avec la réservation « ⚡ Immédiat », le prestataire ne clique pas (confirmé aussitôt) ; avec une proposition, c'est le prestataire qui propose et le client qui accepte. Préciser ce que veut dire « les deux cliquent Accepter » pour chaque chemin.
  - **TRANCHÉ par Raphael le 03/12/2026 : « Dès la réservation »**. Règle unique : le document est créé **quand le rendez-vous devient confirmé**, quel que soit le chemin. « ⚡ Immédiat » : le prestataire a accepté à l'avance en choisissant ce réglage → document créé dès que le client réserve. « Sur demande » : quand le prestataire clique [Accepter]. Proposition : quand le client l'accepte. Ex. Mme Dupont réserve Karim (⚡ Immédiat) mardi à 10 h → facture créée aussitôt.

### [Prestation terminée] et réclamation — confirmé (`RM-PAIEMENTS.md` § N14.4)

### Heures en outre-mer — PRÉVU
- Deux heures affichées : **en gras, d'abord, l'heure du lieu de la prestation** ; en dessous, « Votre heure locale » (ou « Heure locale du client / du prestataire »).
  - Ex. **Heure du lieu de la prestation : 15 h 00** — Votre heure locale : 14 h 00.
  - Ex. Mme Hoarau, en vacances à Paris, a un ménage à Saint-Denis de La Réunion : « **Heure du lieu de la prestation : 9 h 00** — Votre heure locale : 6 h 00 » (La Réunion a 3 h d'avance sur Paris en hiver).
- Aujourd'hui tout est à l'heure de Paris (`reglages.FUSEAU_AFFICHAGE`, problème P2 de l'audit). Les rappels « la veille à 18 h », « à 8 h » devront suivre l'heure du lieu.
- **À ÉTUDIER** : où ranger le fuseau (commune, compte) → changement de la base, MLD à valider. Fuseaux concernés : Réunion, Mayotte, Guadeloupe, Martinique, Guyane, Saint-Pierre-et-Miquelon, et, si couvertes, Polynésie, Nouvelle-Calédonie, Wallis-et-Futuna.

## Réservation directe : quand le bouton [Réserver] existe, et la réservation dans « Messages » (11/12/2026) — CONSTRUIT, À VÉRIFIER
**Quand [📅 Réserver] apparaît** (rappel de la règle du 26/11/2026, question de Raphael du 11/12/2026 : « des fois il y a un bouton réservé et des fois il n'y en a pas ») : pour un métier, il faut **un prix de l'heure** ET **au moins une plage d'horaires** dans la semaine type de l'agenda de ce métier (et un profil actif, un métier montré). Sinon le client peut seulement poser une question.
- Ex. Karim, électricien, 55 €/h, ouvert du lundi au vendredi → [Réserver]. Julien, chauffagiste, sans prix de l'heure → pas de [Réserver].
- Compté sur la base le 11/12/2026 : 23 prestataires actifs réservables, 7 sans horaires, 3 sans prix de l'heure.

**La réservation dans « Messages »** (demande de Raphael du 11/12/2026, mot pour mot : « quand je réserve quelqu'un […] j'aimerais que ça apparaisse dans une page message […] et pareil quand je suis client, il faut que je puisse proposer dans le message aussi à un prestataire […] Et si c'est en immédiat, ben, ça doit être immédiat ») :
- Une réservation directe **crée la conversation** client / prestataire si elle n'existe pas (même sans message avant), et y écrit une ligne de rafals : « Réservation demandée : Ménage, mardi 01/12 à 14 h. Réponse avant le lundi 30/11 à 18 h. » (Sur demande) ou « Réservation confirmée : … » (⚡ Immédiat). Puis « Réservation acceptée / refusée (« motif ») / expirée sans réponse : … ». Ces lignes donnent l'aperçu de la liste des conversations et comptent comme non lues ; pas de mail en plus (les mails de la réservation partent déjà).
- Dans le fil, chaque réservation est une **carte** (métier, jour, heure, durée, lieu, prix, paiement, état). Le prestataire y a [Accepter] et [Refuser…] (motif facultatif) tant qu'elle attend ; le client y lit « En attente de la réponse de Karim, au plus tard le … ».
- Le client a un bouton **[📅 Réserver Karim…]** dans la conversation, seulement si Karim est réservable : la même fenêtre que sur sa page. ⚡ Immédiat → confirmé tout de suite ; Sur demande → Karim doit accepter.
- Payé par carte : la ligne et la carte n'apparaissent qu'une fois le paiement fait (avant, le prestataire ne voit pas la réservation).
- Une proposition acceptée a déjà sa carte : rien de plus n'est écrit.
- Code : `services/rendez_vous.py` (`ecrire_dans_la_conversation`), `services/reservations.py` (`de_la_conversation`), `routes/reservations.py` (`GET /api/conversations/{id}/reservations`, `conversation_id` dans la réponse de [Réserver]).

## Proposition du client dans « Messages » (décision de Raphael du 11/12/2026) — CONSTRUIT, À VÉRIFIER
- Raphael : « S'il n'a pas rempli le prix, c'est le client qui met un prix et ensuite il négocie. » et « le client peut de toute façon faire une proposition ».
- Dans toute conversation, le client a toujours un bouton : **[📅 Proposer un rendez-vous…]** (prestataire non réservable : sans prix de l'heure, sans horaires ou réservation directe fermée) ; sinon [📅 Réserver Karim…] et, en dessous, le lien « Proposer un autre jour ou un autre prix… ».
- Le client choisit : métier (parmi ceux que le prestataire montre), jour, heure, durée (1 h à 4 h), **son prix** (pré-rempli avec prix de l'heure × durée s'il existe), lieu, paiement. Ex. Marion propose à Karim « Électricien, vendredi 12/12 à 15 h, 1 h, 40 € ».
- Règles : l'heure est au moins **1 h** après maintenant ; prix de 1 € à 50 000 € ; refusé si le prestataire a déjà un rendez-vous (en attente ou confirmé) qui chevauche. Les horaires de l'agenda ne bornent pas l'heure choisie : le prestataire décide en acceptant.
- C'est **toujours à accepter**, même si le prestataire est en « ⚡ Immédiat » : le prix ou l'heure viennent du client. Même délai de réponse et même expiration qu'une réservation « Sur demande ».
- **Négocier** : sur la carte en attente, le prestataire a [Accepter], [Refuser…] et **[Proposer un autre prix…]**. Ce dernier ouvre sa fenêtre de proposition habituelle ; une fois envoyée, la demande du client est refusée avec le motif « Je vous propose un autre prix : voir ma proposition. » Le client accepte ou refuse la nouvelle proposition comme d'habitude, ou en refait une.
- Code : `services/reservations.py` (`reserver`, paramètre `prix_propose_centimes`), `reglages.PROPOSITION_CLIENT_DELAI_MIN`, `components/rendez-vous/FenetreProposerRendezVous.vue`, `components/messagerie/CarteReservation.vue`. Tests : `tests/test_proposition_client.py`.

## Heures locales en outre-mer — CONSTRUIT (lot 18.5, 11/12/2026)
- Raphael : « il faudrait qu'il y ait […] son heure, et l'heure de l'autre. Mais en gras […] la sienne et l'autre pas en gras ».
- Un prestataire travaille **à l'heure de sa ville** : ses horaires, fermetures et créneaux sont lus dans son fuseau (`services/fuseaux.py` : départements 971 à 988 → fuseau ; partout ailleurs, Paris). Une heure envoyée sans fuseau est lue à l'heure du prestataire.
- Chaque compte voit les dates **à son heure** : ville de son profil de prestataire, sinon de son adresse, sinon Paris (`/api/moi` → `fuseau`). Sous mon heure (en gras), l'heure de l'autre personne, pas en gras, quand elle diffère.
- Exemple 1 : Karim, électricien à Saint-Denis de La Réunion, ouvert 8 h-20 h : son premier créneau est 8 h heure de La Réunion, que Marion, à Pessac, voit « 5 h 00 » en gras (hiver), avec dessous « 8 h 00 pour Karim B. (heure de La Réunion) ». Exemple 2 : deux personnes à Paris et Bordeaux : une seule heure, rien dessous.
