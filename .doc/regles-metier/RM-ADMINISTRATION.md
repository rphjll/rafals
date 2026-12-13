# Administration de la plateforme — Règles métier (sujet 16)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Rédigé au lot 6.0 le 03/10/2026, **pendant l'absence de Raphael**. Tout ce qui est marqué 🟡 est un choix **proposé par Claude, à valider**. Ce qui existe déjà est rappelé avec son lot.

## Sans annonces (décision de Raphael du 04/10/2026 ; construit le 09/10/2026, lot 9.2)
Les annonces sont retirées (`RM-PRESTATAIRES.md` § « Sans annonces »). Après les lots 8.3 et 8.4, ce fichier se lira ainsi (choix de Claude, proposés avec le MLD `MLD-retrait-annonces.html`) :
- **On signale** un prestataire, une demande ou une conversation ; plus une annonce.
  - Exemple 1 : Mme Dupont signale le profil « Plombier pas cher » : « Photos volées sur un autre site » → l'administrateur le bloque.
  - Exemple 2 : Karim signale la demande « Travail au noir, pas de facture » → l'administrateur la cache.
- **Décisions possibles** : « Rien à faire », « Bloquer le prestataire », « Cacher la demande ». « Retirer l'annonce » disparaît, avec la règle « le prestataire ne peut pas la remettre en ligne ».
- **Tableau de bord** : le chiffre « annonces en ligne » est remplacé par « demandes ouvertes ».
- Un prestataire est visible dès que son profil est rempli ; l'administrateur agit toujours après coup.

**Construit le 09/10/2026 (lot 9.2)** : on ne signale plus une annonce ; la décision « Retirer l'annonce » a disparu ; le tableau de bord montre « Demandes ouvertes ». « Cacher la demande » n'est pas encore construit (lot 8.5 : signalements étendus aux demandes).

## À quoi ça sert
L'administrateur (Raphael) surveille rafals et règle ce que les règles automatiques ne règlent pas.
- Exemple : un client signale une annonce mensongère → l'administrateur la regarde et la retire.
- Exemple : en ouvrant « Administration », Raphael voit « 3 choses attendent une décision ».

## Ce qui existe déjà
- Accords des parents à vérifier (lot 1.3) ; comptes et rôle d'administrateur (lot 1.4).
- Prestataires : SIRET validé à la main, blocage et déblocage (lots 2.4, 2.5).
- Métiers et propositions de métiers (lot 2.2).
- Comptes suspendus par l'IA à vérifier : lever ou confirmer (lot 19.13, `RM-IA.md` § 2.1).
- Absences contestées (lot 4.5), avis signalés (retiré au lot 19.10) et mots interdits (lot 4.7), problèmes de devis (lot 5.3).

## Validation des prestataires 🟡
Pas de validation avant publication : un prestataire est visible dès sa première annonce (règle déjà en place, `RM-PRESTATAIRES.md`). L'administrateur agit **après coup** : blocage, sur signalement ou de lui-même.
- Exemple : Julie crée son profil à 10 h et publie une annonce à 10 h 05 : elle est visible tout de suite.
- Exemple : un faux profil est signalé → l'administrateur le bloque ; ses annonces disparaissent des recherches.

## Tableau de bord 🟡
Le premier onglet de l'administration montre, en chiffres : ce qui attend une décision (avec un lien vers chaque onglet), et l'activité du mois (nouveaux comptes, prestataires actifs, annonces en ligne, rendez-vous, paiements par carte, commission de rafals).
- Exemple : « À traiter : 2 accords, 1 absence contestée, 0 avis signalé ».
- Exemple : « Octobre 2026 : 14 paiements par carte · 812,00 € · commission 40,60 € ».

## Suivi des paiements 🟡
Un onglet « Paiements » liste tous les paiements par carte (le plus récent d'abord) : date, prestataire, client, montant, commission, état. Lecture seule : les remboursements et les versements restent automatiques.
- Exemple : « 02/10 · Léa Martin · Paul Petit · 50,00 € · 2,50 € · versé ».
- Exemple : un paiement resté « payé » longtemps après son rendez-vous se repère d'un coup d'œil (Stripe en panne ?).

## Signalements 🟡 (à construire après validation : il faut une table de plus)
Tout utilisateur connecté peut signaler une annonce ou un prestataire, avec un motif d'au moins 10 caractères. L'administrateur voit le signalement et choisit : « rien à faire », ou agir (retirer l'annonce, bloquer le prestataire) ; celui qui a signalé n'est pas nommé au prestataire.
- Exemple : Paul signale l'annonce « Plomberie — 5 € » : « Prix mensonger, il demande 80 € sur place » → l'administrateur met l'annonce hors ligne avec un motif.
- Exemple : un signalement abusif → « rien à faire », le signalement est classé.

## Litiges 🟡
rafals ne tranche que ce qui est prévu : une absence contestée (lot 4.5), un avis signalé (lot 4.7), un problème sur des travaux (lot 5.3). Pour le reste (malfaçon, retard), rafals met en relation mais ne décide pas d'un remboursement à la place des deux personnes.
- Exemple : « le muret penche » → l'administrateur contacte Paul et Mme Dupont ; il n'impose pas de remboursement.
- Exemple : « Léa n'est pas venue » → règle des absences : remboursement automatique si l'absence compte.

## Journal 🟡
Chaque décision de l'administrateur est déjà inscrite au journal des actions (qui, quoi, quand). Un onglet « Journal » pour le lire viendra si besoin.

## Questions pour Raphael
1. Les signalements d'annonces et de prestataires : on les construit (une table de plus) ?
2. Le tableau de bord et le suivi des paiements te conviennent-ils tels quels ?

## Mise en œuvre des signalements (lots 6.3 et 6.4, 04/10/2026 ; validé par Raphael : « Oui, on ajoute »)
- Un même utilisateur ne peut pas signaler deux fois la même annonce (ou le même prestataire) tant que son signalement n'est pas traité : « Vous l'avez déjà signalé : l'administrateur va regarder. » On ne se signale pas soi-même.
- L'administrateur choisit : **Rien à faire** (classé), **Retirer l'annonce** ou **Bloquer le prestataire**, avec un motif d'au moins 5 caractères envoyé par mail au prestataire. Le nom de celui qui a signalé n'y figure jamais.
  - Exemple : « L'administrateur de rafals a retiré votre annonce « Plomberie ». Motif : « Prix mensonger ». »
  - Exemple : bloquer annule aussi les rendez-vous à venir du prestataire (règle déjà en place, `RM-PRESTATAIRES.md`).
- L'administrateur voit combien de fois le prestataire a déjà été signalé (« déjà signalé 1 fois »).
- Une annonce retirée par l'administrateur n'est plus visible ; rien n'est effacé. **Le prestataire ne peut pas la remettre en ligne** (correction demandée par Raphael le 04/10/2026 : « j'ai suprimé l'annonce de paul mais il peut la remettre en ligne »).
  - Exemple : Paul clique [Republier] sur « Plomberie — 5 € » retirée par l'administrateur → bouton 🔒 : « Cette annonce a été retirée par l'administrateur de rafals : vous ne pouvez pas la remettre en ligne. »
  - Exemple : une annonce que Paul a retirée lui-même reste republiable comme avant.


## Décisions de Raphael du 30/11/2026 (pas encore construites)
- **Litiges — contradiction signalée** : le § « Litiges » plus haut dit « rafals met en relation mais ne décide pas d'un remboursement ». **Règle retenue désormais : `RM-RECLAMATIONS.md`** (réclamations simples traitées par des règles automatiques écrites ; litiges complexes transmis à un professionnel externe ; Raphael n'intervient pas personnellement ; l'IA ne décide jamais seule). PRÉVU MAIS NON DÉVELOPPÉ.
- **Bloquer ou suspendre un client — DÉCIDÉ ET VALIDÉ** : l'administrateur pourra bloquer ou suspendre un compte client, notamment après plusieurs signalements (mêmes règles de respect pour tous). PRÉVU MAIS NON DÉVELOPPÉ : aujourd'hui seul un prestataire peut être bloqué ; demande un changement de la base (MLD à valider). **À DÉCIDER PLUS TARD** : seuil de signalements, durée, effet sur ses demandes et rendez-vous en cours.
- **Outils d'administration des paiements — DÉCIDÉ (direction A, `RM-PAIEMENTS.md` § N2 et N8)** : contestations bancaires, versements échoués, remboursements échoués, **remboursement manuel** (total ou partiel, motif, journal), suspension d'un versement, historique de chaque paiement. PRÉVU MAIS NON DÉVELOPPÉ. L'onglet « Paiements » actuel ne fait que lister (DÉJÀ DÉVELOPPÉ).
- **Écrans encore absents** (constat de l'audit du 30/11/2026) : lire une conversation signalée (le serveur sait le faire), lire les retours « Un problème ? Une idée ? », lire le journal des actions.

## Décisions de Raphael du 03/12/2026 (documentation seulement, rien de construit)

> Légende : **DÉJÀ DÉVELOPPÉ** · **PARTIELLEMENT DÉVELOPPÉ** · **PRÉVU** · **À ÉTUDIER**. Règle de travail : ne pas recréer une fonction qui existe déjà.

### Principes
- L'administrateur **ne prend pas lui-même les décisions de remboursement** dans les litiges complexes (`RM-RECLAMATIONS.md`) ; il ne tranche plus les absences.
- **REMPLACÉ** : « Litiges 🟡 » (03/10/2026) et l'onglet « Absences contestées » comme lieu de décision.

### Signalements de clients — DÉCIDÉ
- 5 signalements **ne suspendent pas** automatiquement.
- À partir de **5 signalements venant de 5 comptes différents**, l'administrateur reçoit une notification ; il examine et décide.
- Plusieurs signalements d'**une même personne** comptent pour un seul.
- L'IA peut toutefois suspendre ou bannir si le problème est assez grave (`RM-IA.md` § 2.1).
- Ex. Marie D. est signalée 3 fois par Karim et 2 fois par Léa → 2 comptes différents → pas encore de notification.
- **À ÉTUDIER** : comment on signale un client aujourd'hui (seulement via une conversation signalée ; il n'y a pas de bouton « Signaler ce client ») ; « Bloquer un client » n'existe pas (PRÉVU, MLD).
- **REMPLACE** la décision du 30/11/2026 « bloquer un client après plusieurs signalements » sur le seuil : notification à 5 comptes différents, décision humaine.

### Espaces de l'administrateur : ce qui existe et ce qui manque
| Espace | Existe (vérifié le 30/11/2026) | Manque | État |
|---|---|---|---|
| Comptes : fiches détaillées, suspension, blocage | Liste des comptes + rôle administrateur ; blocage d'un **prestataire** ; **lot 19.13** : « en attente de vérification » ; **lot 19.17** : suspendre / lever n'importe quel compte, client compris, avec un motif | Fiche détaillée (historique d'un compte sur une page) | PARTIELLEMENT DÉVELOPPÉ |
| Demandes et réservations | « Cacher une demande » (signalement) ; absences contestées ; **lot 19.17** : onglet « Réservations » (liste, recherche) | Onglet des demandes ; détail d'une réservation | PARTIELLEMENT DÉVELOPPÉ |
| Statistiques détaillées | Tableau de bord (chiffres du mois) ; **09/12/2026** : « Les 12 derniers mois » (voir § « Statistiques détaillées » en bas) | — | CONSTRUIT, À VÉRIFIER par Raphael |
| Promotions et réductions | Rien | Liste des réductions, retrait (`RM-PROMOTIONS.md`) | PRÉVU |
| Litiges | « Problèmes de devis » (marquer traité) | Suivi des dossiers : état, échanges avec le service humain externe | PRÉVU |
| Conversations signalées | **Lot 19.17** : [Lire la conversation] dans « Signalements » | — | DÉVELOPPÉ |
| Retours « Un problème ? Une idée ? » | **Lot 19.17** : onglet « Retours » (lecture seule) | Marquer traité (avec la routine du soir, lot 19.19) | DÉVELOPPÉ |
| Alertes IA et textes marqués injurieux | **Lot 19.13** : onglet « Comptes à vérifier » (textes refusés gardés 24 h, suspensions de l'IA) | Statistiques des refus | DÉVELOPPÉ |
| Journal des actions | **Lot 19.17** : onglet « Journal » (recherche, 50 par page) | — | DÉVELOPPÉ |
| Communications aux utilisateurs | **Lot 19.4** : onglet « Communications » (envoi, historique) | — | DÉVELOPPÉ |
| Avis signalés | Onglet existant | **Retiré au lot 19.10 (08/12/2026)** : plus de signalement des avis (`RM-AVIS.md`, 03/12/2026) | REMPLACÉ |
| Paiements | Liste en lecture seule | Contestations, versements échoués, outil pour **appliquer** un remboursement décidé | PARTIELLEMENT DÉVELOPPÉ |

### Notifications des clients d'un prestataire suspendu
Dans l'onglet Notifications (`RM-NOTIFICATIONS.md` § 3).

## Statistiques détaillées (CONSTRUIT le 09/12/2026, À VÉRIFIER par Raphael)
Raphael : « 7 ok » (« les statistiques détaillées, et le calcul exact de la moyenne des avis ») puis « fait tout en autonomie sans t'arreter » : la liste est choisie par Claude, pour piloter rafals sans montrer une personne en particulier.
- Dans « Tableau de bord », sous le mois en cours : un tableau **« Les 12 derniers mois »**, le plus récent en haut, mois en cours compris (heure de Paris). Par mois : nouveaux comptes (dont prestataires) ; demandes publiées ; rendez-vous pris (dessous : combien ont été annulés ce mois-là) ; payé par carte (gardé : ni abandonné, ni remboursé) ; commission de rafals (touchée sur ces paiements, 11/12/2026) ; nombre d'avis et leur moyenne.
- Exemple 1 : « Décembre 2026 · 14 (dont 3 prestataires) · 9 · 22 (2 annulés) · 812,00 € · 40,60 € · 6 (4,7 ★) ».
- Exemple 2 : un mois sans paiement par carte : « 0,00 € · 0,00 € », même s'il y a eu des paiements en espèces.
- Lecture seule, calculé à la demande ; rien n'est enregistré. Code : `services/tableau_de_bord.py` (`douze_mois`). Test : `test_services_en_plus.py`.

## Compte signalé plusieurs fois — CONSTRUIT (lot 18.2, 11/12/2026)
- Quand **5 personnes différentes** ont signalé le même compte (client ou prestataire ; signalements classés sans suite exclus), chaque administrateur reçoit une notification « Compte signalé plusieurs fois » et un e-mail. **Rien n'est suspendu tout seul** (l'IA et les calculs ne décident jamais seuls).
- Dans « Signalements », chaque signalement montre « Signalé en tout : N » (rouge à partir de 5) et un bouton **[Suspendre le compte…]** qui suspend la personne visée, avec un motif (même suspension que le lot 19.13).
- Exemple 1 : Karim est signalé par 4 clients : rien ; le 5ᵉ client signale : les administrateurs sont prévenus. Exemple 2 : la même cliente signale deux fois : elle ne compte qu'une fois.
