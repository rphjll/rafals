# Promotions, réductions et abonnements payants — Règles métier (sujet 29)

> Créé le 03/12/2026 à partir des décisions de Raphael du même jour. **Rien n'est construit** (aucune table, aucun écran).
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

## 3. Réductions — PRÉVU (décidé le 03/12/2026)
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
Codes promo, réduction de première prestation, autres offres spéciales.

### 3.5 À étudier avant de construire
- Sur quel prix elle s'applique : prix de l'heure affiché (réservation directe), proposition envoyée après une demande, devis ? (aujourd'hui le prix réel est fixé dans chaque proposition ou devis).
- Prestataire sans SIRET : la limite de 100 € par rendez-vous et de 2 000 € sur 12 mois se mesure-t-elle sur le prix réduit (proposition de Claude : oui, c'est l'argent reçu) ?
- Moment exact de la « confirmation du client » (règle 6) pour chaque chemin (réservation immédiate, sur demande, proposition, devis).
- Mention sur la facture ou le reçu (ligne de remise).
- Gestion par l'administrateur (écran « Promotions », `RM-ADMINISTRATION.md`).
- Changement de la base : nouvelle table, **MLD à valider par Raphael**.

## Références
`RM-PRESTATAIRES.md` (prix de l'heure), `RM-PAIEMENTS.md` (commission), `RM-FACTURES.md`, `RM-ADMINISTRATION.md`.
