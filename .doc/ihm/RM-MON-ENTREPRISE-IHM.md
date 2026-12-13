# Mon entreprise — Interface

> **Changé le 13/12/2026** (Raphael : « tu me remete comme avant […] faut que ca soit les meme regles qu'avant ») 🔎 à vérifier par Raphael. Revenus comme avant l'audit du 12/12/2026 : l'onglet « Documents » (pastilles, dossiers, place utilisée), les cases « — » des concurrents, la case « Mes avis ».
> - La tuile n'existe dans « Mon activité » qu'avec un SIRET vérifié ET le prémium ; sinon la page et le serveur refusent, comme avant.
> - Gardé de l'audit, sans changer l'organisation : l'onglet « Tableau de bord » ne se bloque plus après [Mes clients] ; sur téléphone, plus rien ne dépasse de l'écran ; la case « Mes avis » mène aux avis de ses clients ; [Ajouter mon SIRET] ouvre le formulaire.

> **Changé le 11/12/2026** (chargement, choix de Raphael, `CHARTE-VISUELLE.md` § Chargement) : tableau de bord : les cases grises brillent comme partout (`AppSquelette` forme bloc) ; Documents et À faire : 4 lignes grises au lieu de « Chargement… » ; Concurrents : les 3 points « Calcul en cours… » ; fenêtre d'un devis : les 3 points.

Demande de Raphael du 08/12/2026 (niveau 20). Règles : `RM-ENTREPRISE.md` (accès) et `RM-ENTREPRISE-TABLEAU.md`, `-PROSPECTS.md`, `-TACHES.md`, `-DOCUMENTS.md`, `-CONCURRENTS.md`.

🔎 **À vérifier à l'écran par Raphael.** Construit le 08 et le 09/12/2026, sans maquette (demande de Raphael : « fait tout en meme temps »). Aucun écran n'a été regardé dans un navigateur par Claude.

## Accès et page

- Adresse `/mon-entreprise` ; tuile « Mon entreprise » (« Mes chiffres, mes tâches, mes documents ») dans « Mon activité › Gérer mon activité », avec le cadenas prémium.
- Il faut un SIRET vérifié **et** rafals prémium (Raphael, 08/12/2026). Sinon une seule carte : SIRET pas vérifié → « Cet espace s'ouvre quand votre SIRET est vérifié… » [Ajouter mon SIRET] (→ `/profil`) ; gratuit → « Cet espace fait partie de rafals prémium… » [Voir rafals prémium] (→ Paramètres › Ma formule). Un client : « Cet espace est réservé aux prestataires. » [Proposer mes services].
- En-tête « ‹ Mon activité », « Mon entreprise », « Vos chiffres, vos clients, vos tâches et vos documents, au même endroit. » puis 5 onglets (`AppOnglets`, l'onglet est dans l'adresse ; `?onglet=documents&dossier=devis&vue=demandes` ouvre un dossier de Documents) : Tableau de bord · Clients · À faire · Documents · Concurrents.
- **Changé le 10/12/2026** (Raphael : « enlève moi les doubles onglet […] le porte monai ne doit plus exister pour les siret UNIQUEMENT et les trucs genre facture et tout y'a dans document », puis choix « A ») : qui ouvre « Mon entreprise » (SIRET vérifié + prémium) n'a plus de Porte-monnaie ni de tuile « Mes clients ». Pas d'onglet en plus (Raphael : « je t dis de les mettre dans document pas de faire des nouveau onglets ça doit être des espèces de sous-dossiers ») : en haut de **Documents**, les dossiers Tout · Mes fichiers · Factures · **Devis** · **Paiements**. « Devis » montre les mêmes cartes que « Tout » (Raphael : « les devis doivent apparaître pareil que dans tout ») : ses devis et ceux reçus comme client (« Devis reçu D-2026-0004 · Léa Martin ») ; au-dessus, « À répondre (2) » : les demandes de ses clients qui attendent encore un devis, avec [Écrire le devis] / [Décliner]. Clic sur une carte de devis = grande fenêtre avec le devis et ses boutons. « Paiements » montre ce qui était dans le Porte-monnaie (bloqué chez Stripe, versé ce mois-ci, chaque paiement). La barre de recherche reste dans tous les dossiers (Raphael : « quand je vais dans devis et payement bah la barre de recherche disparaît ») et pardonne les petites fautes (« devie », « juli ») ; dans « Paiements », elle filtre les lignes. La jauge de place (« 0 fichier · 1 Ko utilisés sur 500 Mo ») reste aussi dans tous les dossiers (Raphael : « l'onglet paiement cache le 1 Mo sur 100 avec la barre »). Dossier vide sans recherche : « Rien dans « Factures » pour l'instant ». Factures : toutes, y compris celles reçues comme client (« Facture reçue F-2026-0012 · Léa Martin »). Les anciennes adresses `/devis?onglet=…` mènent au bon dossier : paiements → Paiements, recus → Devis, demandes → Devis « Demandés », factures → Factures (`outils/devis.ts` `ongletEntreprise`) ; retour de Stripe (`?paiement=`) : on reste sur le Porte-monnaie pour voir le résultat. Prestataire sans SIRET, ou avec SIRET en gratuit : Porte-monnaie et « Mes clients » inchangés. Les rendez-vous restent dans « Mon agenda ».
- Fichiers : `pages/MonEntreprisePage.vue`, `components/entreprise/`, `outils/entreprise_*.ts`.

## Onglet « Tableau de bord » (lot 20.1)

- Bandeau vert en dégradé : « Encaissé en décembre », le montant en grand, pastille « ↗ +18 % » comparée à la même période du mois d'avant (du 1er au 8 si on est le 8). À droite : total de l'année, hors rafals, « Par carte, bientôt versé ». Raccourcis : [Mes clients] [À faire] (onglets), [Paiements] (dossier Paiements de Documents ; remplace [Porte-monnaie] le 10/12/2026), [Mon agenda].
- 4 cartes cliquables : Devis en attente (→ `/devis?onglet=recus`), À encaisser (→ `/mon-agenda`), Prochain rendez-vous (pastille « 2 cette semaine »), Mes avis (note / 5 → `/mes-avis-recus`).
- « Évolution de mon activité » : barres des 12 derniers mois, bascule [Encaissé | Rendez-vous] ; vert = sur rafals, orange = hors rafals, légende ; survol ou Tab = bulle avec la valeur exacte (`GraphiqueBarres.vue`).
- « À savoir » : les informations importantes, la plus urgente d'abord ; sinon « Tout est à jour. Rien ne vous attend. »
- « Mes devis » : taux d'acceptation, barre des devis des 12 derniers mois (acceptés / en attente / refusés / expirés), [Voir mes devis] (`GraphiqueRepartition.vue`).
- « Activité récente » : les 8 derniers faits avec icône, texte, « il y a 3 h » et montant ; clic = la page concernée.
- Chargement : cases grises animées ; erreur : bandeau rouge [Réessayer]. Animations coupées si l'appareil le demande.

## Onglet « Clients » (lot 20.2)

- En haut (ajout du 09/12/2026), encadré repliable « Évolution de mes clients » avec, même replié, la ligne « 12 clients · +3 en décembre · 5 fidèles ». Ouvert : 3 petits chiffres (Clients en tout ; Nouveaux en décembre, avec le mois d'avant entre parenthèses ; Fidèles, venus 2 fois ou plus) et un graphique en barres de 12 mois, 150 px de haut : vert = nouveaux clients, orange = clients qui reviennent ; survol = la bulle des valeurs. Replié ou ouvert : retenu sur l'appareil. Caché tant qu'il n'y a aucun client rafals. Composant `entreprise/ClientsEvolution.vue` (réutilise `GraphiqueBarres.vue`, option `hauteur`).

- « Clients et prospects », [+ Ajouter un prospect]. Pastilles avec leur nombre : Tous · À contacter · En discussion · Clients · Perdus ; recherche (nom, ville, source, e-mail, téléphone, sans tenir compte des accents).
- Une carte par personne, sans doublon : initiales colorées, nom, étiquette « rafals » pour un client du site, « Pessac · Ajouté à la main · voisin de Mme Petit » ou « Client rafals · 2 rendez-vous · 1 devis », dernière note en italique ; pastille d'état à droite (À contacter orange pâle, En discussion orange, Client vert, Perdu gris). La dernière nouvelle d'abord, 30 par 30.
- Clic = la ligne s'ouvre : [téléphone] [e-mail] ; pour un client rafals [Écrire sur rafals] [Voir sa fiche client] ; « Noter un échange » [+ Ajouter la note du 09/12/2026] ; les notes, la plus récente en haut, [Corriger] [Effacer] ; pour une fiche ajoutée à la main [Modifier] [Supprimer…] (la fenêtre dit combien de notes partent).
- Fenêtre « Ajouter un prospect » : Nom*, Téléphone, E-mail, Ville, « D'où vient-il ? », « Où en êtes-vous ? ».

## Onglet « À faire » (lot 20.3)

- Ajout rapide « Ajouter une tâche… » + pastilles [Aujourd'hui] [Demain] [Lundi] [Urgent] et « Autre jour, heure, client… › ». Résumé : « 1 en retard · 2 pour aujourd'hui · 5 à venir ».
- Rubriques : En retard (rouge), Aujourd'hui (orange), Cette semaine (vert), Plus tard (gris), Faites ; une rubrique vide est cachée. Urgentes d'abord.
- Ligne : case ronde, titre, jour en clair (« Demain · 9 h 30 »), « Urgent », client / prospect / devis lié. Cocher : le rond se remplit en vert, le titre se barre, la tâche glisse vers « Faites ».
- Clic = fenêtre : titre, quand, priorité, « Lier à » (un client, un prospect ou un devis), détail ; [Enregistrer] [Fermer] [Retirer].

## Onglet « Documents » (lot 20.4)

- Recherche, [+ Ajouter un document], glisser-déposer sur l'onglet. Jauge « 12 fichiers · 34,5 Mo utilisés sur 500 Mo ».
- Pastilles : Tout · Mes fichiers · Factures · Devis, puis les dossiers (Administratif, Chantiers, Clients, Autre, dossiers libres).
- Grille de cartes (2 colonnes sur téléphone, 24 par page) : vignette ou dessin coloré selon le format, nom, « PDF · 240 Ko · 08/12/2026 », dossier et liens. Clic = ouvrir ; [Télécharger] ; pour un fichier déposé [Ranger] [Supprimer].
- Fenêtre : fichier, nom, dossier, « Relier à un client, un prospect ou une tâche (facultatif) ».

## Onglet « Concurrents » (lot 20.5)

- « Vos concurrents sur rafals », choix 10 km | 20 km | 50 km (20 au départ). « Votre note : 4,6 ★ · 12 avis ».
- Une carte par métier exercé : Concurrents, Prix de l'heure « 45 à 70 €/h », Prix du milieu, Note moyenne (« — » s'il y en a moins de 3) ; phrase « À moins de 20 km : 45 à 70 €/h, la moitié demandent 55 € ou moins ; vous êtes à 55 €. » ; graphique des prix avec sa tranche en orange et le repère « Vous » ; conseil 💡 en une phrase.
- « Les plus proches » : 5 lignes (nom, ville · distance · note, ⚡, prix) vers leur page publique. En bas : comment c'est calculé.
