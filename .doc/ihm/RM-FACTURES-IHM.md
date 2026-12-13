# Factures — Interface

> **Changé le 12/12/2026 (audit des 70 points, `.doc/AUDIT-2026-12-12.md`)** 🔎 à vérifier par Raphael :
> - Téléphone : une facture tient en 3 ou 4 lignes (numéro et nom, date et objet, montant, [PDF]).

> **Changé le 26/11/2026** : la page s'appelle maintenant « Porte-monnaie » (26/11/2026, Raphael : « fait le 4 aussi mais enleve payement dans l'agenda […] tu vas l'aler porte monaie ») ; « Factures » en est le dernier onglet.

> **Changé le 25/11/2026** (demande de Raphael) : plus de page à part. « Mes factures » est l'onglet **« Factures »** de « Devis et factures » (`/devis?onglet=factures` ; `/factures` y mène). Contenu : `components/factures/ListeFactures.vue` (`pages/FacturesPage.vue` supprimée). Un prestataire choisit **Émises · Reçues · Commission de rafals** avec des cases collées (`AppSegment`), Émises d'abord ; un client voit ses factures reçues. Textes et tableaux inchangés. Nouveau : [Payé…] aussi dans la carte « Aujourd'hui » de « Mon activité » (`RM-MON-ACTIVITE-IHM.md`).

> Fichiers : `frontend/src/pages/FacturesPage.vue` (« Mes factures »), `frontend/src/components/factures/TableauFactures.vue`, `frontend/src/components/FenetrePayeDirect.vue` (commune aux rendez-vous et aux devis), `frontend/src/outils/factures.ts`. Construit au lot 5.6 (03/10/2026). Règles : `RM-FACTURES.md`. Maquette : `maquette-lot-5.6-factures.html`.

## Page « Mes factures » (`/factures`, menu « Mes factures »)
Pas connecté : carte « Connectez-vous pour voir vos factures. » + [Se connecter]. Titre « Mes factures ». Contenu centré, 760 px au plus.
- **Client** : un tableau, la plus récente d'abord — Numéro (« F-2026-0001 », badge orange « avoir » dessous pour un avoir) · Date (« 02/10/2026 ») · Objet (« Coupe femme, mardi 13/10/2026 à 14 h 00 », dessous « Léa Martin · carte ») · Total (« 50,00 € », « −49,00 € » pour un avoir) · [PDF]. « Les numéros sont ceux de chaque prestataire. Un avoir est une facture « en moins », après un remboursement. » Vide : « Aucune facture pour l'instant. »
- **Prestataire** : 3 onglets — « Reçues » (comme un client) ; « Émises » (`?onglet=emises` : ses ventes et avoirs, dessous « Paul Petit · carte » ; « rafals fait ces factures à votre place, à votre nom (mandat de facturation)… » ; vide : « Aucune facture pour l'instant : elles se créent toutes seules à chaque paiement. ») ; « Commission de rafals » (`?onglet=commission` : « R-2026-0001 », « Commissions d'octobre 2026 », dessous « rafals · prise automatiquement » ; vide : « Pas encore de facture de commission : en prémium, rafals vous en envoie une le 1er de chaque mois, avec la liste des commissions de vos paiements. »). Depuis le 11/12/2026 : une ligne par paiement.
- **[PDF]** : ouvre la facture dans un nouvel onglet du navigateur (à enregistrer ou imprimer). Le tableau défile sur le côté sur téléphone.

## Le PDF (fabriqué par le serveur)
Une page A4 : « FACTURE F-2026-0001 » (ou « AVOIR ») ; Date ; Vendeur (nom, adresse, SIRET « 443 061 841 00047 ») ; Client (nom, adresse) ; « Objet : … » ; tableau Désignation · Quantité · Prix unitaire · Montant (avec TVA : HT et une colonne TVA) ; Total (ou Total HT, TVA, Total TTC) ; « TVA non applicable, art. 293 B du CGI » ; « Payé par carte le 02/10/2026. » (avoir : « Remboursé par… ») ; « Facture établie par rafals au nom et pour le compte de Léa Martin (mandat de facturation). » Commission : vendeur rafals, une ligne par paiement (« 05/12 — Coiffeur, sur 50,00 € », « 08/12 — Coiffeur, en direct, sur 50,00 € »), « Commission prélevée automatiquement : rien à régler. » et, s'il y a du direct, « « En direct » (espèces, chèque, virement) : prélevée sur votre carte. » ; plusieurs pages si la facture est longue (11/12/2026).

## [Payé…] sur un rendez-vous payé en espèces (prestataire, « Mon agenda › Rendez-vous › Passés et annulés »)
Seulement avec un SIRET vérifié, pour un rendez-vous confirmé en espèces, à partir de son heure, sans absence ; le bloc « Passés et annulés » s'ouvre tout seul s'il y en a un. Fenêtre « Payé en direct ? » : « Marie Dupont vous a payé 50,00 € hors de rafals. rafals crée la facture à votre nom. » ; en prémium, « Commission de rafals : 2,50 €, prise maintenant sur votre carte Visa •••• 4242. » (pas de carte : « Enregistrez votre carte dans « Paramètres › Ma formule » pour la payer. » ; refusée : « changez-la… » ; moins de 0,50 € : « prise avec la suivante ») ; « Comment ? * » [Espèces | Chèque | Virement] ; [Confirmer] → « Paiement noté : la facture F-2026-0003 est créée. » ; [Annuler]. Ensuite, la ligne « Prix » devient « 50 € · payé en espèces le 13/10/2026 · facture F-2026-0003 » (client et prestataire) et le bouton [Facture (PDF)] apparaît chez le prestataire.

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Document (facture ou reçu adapté) créé dès que les deux ont accepté, jamais marqué « payé » avant le paiement (`RM-FACTURES.md`, 03/12/2026).
- ~~Facture de commission couvrant aussi les paiements hors Stripe~~ : abandonné le 11/12/2026 ; taux À DÉCIDER (2 ou 3 %).
