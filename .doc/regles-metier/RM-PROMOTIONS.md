# Promotions, réductions et abonnements payants — Règles métier (sujet 29)

> Créé le 03/12/2026 à partir des décisions de Raphael du même jour. **Les réductions (§ 3) sont CONSTRUITES depuis le lot 18.4 (11/12/2026)** : voir § 3.6.
> Légende : **DÉJÀ DÉVELOPPÉ** · **PRÉVU** (décidé, pas construit) · **À ÉTUDIER / À DÉCIDER** · **REMPLACÉ** · **ABANDONNÉ**.

## 1. Abonnements payants des prestataires
- **Aucun abonnement payant au lancement.** DÉCIDÉ.
- L'idée « CESU à 5 €/mois » est **ABANDONNÉE** (déjà le 27/11/2026, confirmé le 03/12/2026).
- L'**avance immédiate de l'URSSAF** (services à la personne) est **À ÉTUDIER à part** (lot 15.2).
- À ne pas confondre avec « S'abonner à un prestataire » (suivre un prestataire, gratuit, `RM-ABONNEMENTS.md`, DÉJÀ DÉVELOPPÉ).

## 2. Mise en avant payante
- **Pas au lancement** ; prévue pour une version ultérieure (lot 10.5, tuile « Être mis en avant » marquée « bientôt »).
- Toujours étiquetée **« Sponsorisé »**.
- Prix, durée, emplacement : **À DÉCIDER** plus tard.

## 3. Réductions — CONSTRUIT au lot 18.4 (décidé le 03/12/2026, construit le 11/12/2026)
Ouvertes à **tous les prestataires**, professionnels et particuliers, selon les règles de leur statut.

### 3.1 Deux sortes
- **Pourcentage** : ex. −10 % sur un ménage à 60 € → 54 €.
- **Montant fixe** : ex. −5 € sur une coupe à 30 € → 25 €.

### 3.2 Qui paie
- Le prestataire **finance entièrement** la réduction ; rafals ne finance rien.
- Le client paie le prix réduit ; le prestataire reçoit le prix réduit.
- **Conséquence** (déduction de Claude, à confirmer) : la commission de rafals se calcule sur le prix réduit réellement payé.

### 3.3 Règles
1. **Une seule réduction active par métier** ; pas plusieurs réductions concurrentes pour le même métier.
2. **Une seule réduction par prestation**, pas de cumul.
3. Date de début facultative ; **date de fin obligatoire**.
4. **Nombre maximum d'utilisations** facultatif (ex. 20 premières réservations).
5. À l'expiration, elle **disparaît toute seule** des offres visibles.
6. Le prestataire peut la **désactiver** avant sa fin. Désactivée **avant la confirmation du client** : elle est retirée ; le client choisit une autre offre ou paie le prix normal.
7. **Tous les clients** y ont droit (pas de ciblage nouveaux clients ou clients réguliers).
8. Parcours : le prestataire choisit son métier → **[Ajouter une réduction ou une promo]** → la réduction est liée à ce métier. Il peut la modifier ou la remplacer.
9. **Affichage** : prix initial barré, économie affichée, nouveau prix visible. Ex. « ~~60 €~~ **54 €** · −6 € (−10 %) ».
- Exemple 1 : Julie, ménage, −10 % du 01/12 au 31/12, 20 utilisations au plus → à la 21e réservation, la réduction disparaît.
- Exemple 2 : Karim, plombier et électricien : −5 € sur « Plombier » seulement ; « Électricien » reste au prix normal.

### 3.4 Pas inclus (À ÉTUDIER plus tard)
Codes promo, réduction de première prestation (essayée puis retirée le 11/12/2026 : Raphael veut la réduction à chaque réservation), autres offres spéciales.

### 3.5 À étudier avant de construire
- Sur quel prix elle s'applique : prix de l'heure affiché (réservation directe), proposition envoyée après une demande, devis ? (aujourd'hui le prix réel est fixé dans chaque proposition ou devis).
- Prestataire sans SIRET : la limite de 100 € par rendez-vous et de 2 000 € sur 12 mois se mesure-t-elle sur le prix réduit (proposition de Claude : oui, c'est l'argent reçu) ?
- Moment exact de la « confirmation du client » (règle 6) pour chaque chemin (réservation immédiate, sur demande, proposition, devis).
- Mention sur la facture ou le reçu (ligne de remise).
- Gestion par l'administrateur (écran « Promotions », `RM-ADMINISTRATION.md`).
- Changement de la base : nouvelle table, **MLD à valider par Raphael**.

## Références
`RM-PRESTATAIRES.md` (prix de l'heure), `RM-PAIEMENTS.md` (commission), `RM-FACTURES.md`, `RM-ADMINISTRATION.md`.

### 3.6 Ce qui est construit (lot 18.4, 11/12/2026)
Raphael, le 11/12/2026 : « oui » à deux sortes de réductions (pourcentage ou montant), puis « doit y avoir toujours la réduction » : **le client a la réduction à chaque réservation**, plus d'option « première fois ». Décisions de Claude (règle « trancher soi-même ») :
- **Base** : table `promotion` (`db/schema_v58.sql`) : métier, `genre` (pourcentage ou montant), `valeur` (5 à 90 %, ou 1 € à 1 000 €), `premiere_fois` (toujours faux depuis le 11/12/2026 : colonne gardée, aucune donnée effacée), date de début facultative, **date de fin obligatoire** (dans moins d'un an), nombre de réservations au plus facultatif, `arretee_le`. Une seule réduction non arrêtée par métier (index unique) : une nouvelle **remplace** l'ancienne. Le rendez-vous garde `promotion_id` et `prix_avant_reduction_centimes`.
- **Tous les clients, à chaque réservation** (règle 7 gardée) : la même cliente qui réserve 3 fois a la réduction 3 fois, tant qu'elle est en cours.
- **Où elle s'applique (§ 3.5 tranché)** : la **réservation directe** (prix de l'heure × durée), au moment où le client réserve. **Pas** sur une proposition, un devis ou un prix proposé par le client : là, le prix est écrit à la main par l'un des deux.
- **Moment de la « confirmation du client » (règle 6)** : le clic sur [Réserver]. Une réduction arrêtée ensuite ne change pas les réservations déjà faites.
- **Nombre de réservations** : une réservation refusée, expirée ou annulée rend sa place.
- **Prix** : jamais moins de 1 € après réduction. Commission, limites des particuliers (100 € par rendez-vous, 2 000 € sur 12 mois) et paiement par carte : sur le **prix réduit** (l'argent réellement payé).
- **Facture** : une ligne au prix réduit, avec la mention « (réduction de … déduite) ». Ex. « Électricien (réduction de 22,00 € déduite) ».
- **Écrans** : « Mon profil › Mes réductions » ([Ajouter une réduction], [Arrêter]) ; page publique : pastille « 🏷️ −20 % · jusqu'au 31/12 » et prix de l'heure barré ; fenêtre « Réserver » : prix d'avant barré, nouveau prix, texte de la réduction ; cartes de « Trouver » et de la recherche : pastille « 🏷️ −20 % » et prix de l'heure barré.
- **Administration › Promotions** : toutes les réductions en cours (prestataire, métier, prix de l'heure, utilisations), [Voir sa page], [Arrêter…] avec un motif obligatoire (5 caractères au moins) ; le prestataire reçoit une notification « Réduction arrêtée » avec le motif ; l'action est écrite au journal. But : arrêter une réduction trompeuse (prix de l'heure gonflé juste avant « −50 % »).
- Exemple 1 : Karim, électricien à 55 €/h, « −20 % » : Marion réserve 2 h → ~~110 €~~ **88 €** ; sa 2ᵉ réservation : 88 € aussi.
- Exemple 2 : Léa, « −10 € », 1 réservation au plus : Marion paie 100 € au lieu de 110 € ; Paul, ensuite, paie 110 €.
