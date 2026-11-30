# rafals — Suivi de l'écriture des règles métier

À lire en premier avant toute discussion sur une règle.

## Méthode
1. Un sujet à la fois, par questions / réponses (une question à la fois pour Raphael).
2. Sujet validé → écrit dans `regles-metier/RM-<SUJET>.md` (et `ihm/RM-<SUJET>-IHM.md` si besoin).
3. Tout brouillon venu d'une autre IA est un point de départ à interroger, jamais une décision.
4. Pour le plan (phase 8), il faut les règles **validées** des niveaux 1 et 2 ; les autres sujets sont traités plus tard, juste avant leurs lots.

## Statuts
à faire · à vérifier ou compléter · validé et formalisé

## Avancement (liste validée par Raphael le 27/09/2026)
| # | Niveau | Sujet | Ce que ça couvre | Statut | Fichier produit |
|---|---|---|---|---|---|
| 01 | 1 — Fondations | Comptes et connexion | Inscription, connexion, mot de passe oublié, un seul compte client + prestataire, rôle administrateur | validé et formalisé (27/09/2026) | `regles-metier/RM-COMPTES.md` |
| 02 | 2 — Objets communs | Prestataires | Profil, SIRET, « en création », visibilité, désactivation | validé et formalisé (28/09/2026) | `regles-metier/RM-PRESTATAIRES.md` |
| 03 | 2 — Objets communs | Clients et données personnelles | Profil du particulier, ce qu'on garde, effacement (RGPD) | validé et formalisé (28/09/2026) | `regles-metier/RM-CLIENTS.md` |
| 04 | 2 — Objets communs | Métiers et catégories | La grande liste, les dossiers, la recherche par lettres | validé et formalisé (28/09/2026) | `regles-metier/RM-METIERS.md` |
| 05 | 3 — Cœur | Annonces | Contenu, prix, ville, modes de paiement (espèces seulement sans SIRET) | validé et formalisé (29/09/2026) ; **annonces retirées par Raphael le 04/10/2026**, tables supprimées et règle **archivée le 17/10/2026** (lot 9.4) : remplacées par `RM-PRESTATAIRES.md` § « Sans annonces » et § « Repris de RM-ANNONCES.md » | `regles-metier/archives/RM-ANNONCES.md` |
| 06 | 3 — Cœur | Agenda et disponibilités | Horaires, congés, créneaux libres | validé et formalisé (29/09/2026), modifié le 03/10/2026 (un calendrier par métier, ouvertures exceptionnelles) | `regles-metier/RM-AGENDA.md` |
| 07 | 4 — Action principale | Recherche | Métier + ville, ordre des résultats | validé et formalisé (30/09/2026) ; **07/10/2026** : sans annonces + une rubrique par dossier (demande et maquette validées par Raphael ; détails proposés par Claude, à valider) ; **26/11/2026** : plan de « Trouver », repère sur l'adresse du compte à 10 m près (décision de Raphael, `schema_v36`) | `regles-metier/RM-RECHERCHE.md` |
| 08 | 4 — Action principale | Rendez-vous | Réservation, confirmation, annulation, absence | validé et formalisé (30/09/2026) ; **26/11/2026** : réservation directe de retour (« ⚡ Immédiat » / « Sur demande », 24 h pour accepter), règles et MLD validés par Raphael, `schema_v37` | `regles-metier/RM-RENDEZ-VOUS.md` |
| 09 | 4 — Action principale | Avis | Qui note, quand, modération | validé et formalisé (30/09/2026) | `regles-metier/RM-AVIS.md` |
| 10 | 5 — Argent | Devis | Création, acceptation, passage en facture | validé et formalisé (02/10/2026) | `regles-metier/RM-DEVIS.md` |
| 11 | 5 — Argent | Factures | Numérotation, mentions obligatoires, facture électronique / e-reporting | validé et formalisé (02/10/2026) | `regles-metier/RM-FACTURES.md` |
| 12 | 5 — Argent | Paiements et commission | Carte sur le site, espèces, pourcentage de rafals, remboursements | validé et formalisé (02/10/2026) | `regles-metier/RM-PAIEMENTS.md` |
| 13 | 6 — Services | Sites vitrines | Modèles (vitrine-express), sous-domaine, prix (abonnement ou à vie) | rédigé, **reporté par Raphael le 04/10/2026** (pas construit pour l'instant) | `regles-metier/RM-SITES-VITRINES.md` |
| 14 | 6 — Services | Aide à la création d'auto-entreprise | Parcours de Karim jusqu'au SIRET | validé et formalisé (04/10/2026) | `regles-metier/RM-CREATION-AUTO-ENTREPRISE.md` |
| 15 | 6 — Services | Démarches administratives | Déclarations URSSAF, rappels, automatisation | validé et formalisé (04/10/2026) | `regles-metier/RM-DEMARCHES.md` |
| 16 | 6 — Services | Administration de la plateforme | Validation des prestataires, litiges, signalements | validé et formalisé (04/10/2026) | `regles-metier/RM-ADMINISTRATION.md` |
| 17 | 8 — Comme AlloVoisins | Demandes publiées par les clients | Le client écrit son besoin (« Tondre ma pelouse samedi à Pessac, 40 € »), les prestataires du coin répondent | validé et formalisé (04/10/2026) | `regles-metier/RM-DEMANDES.md` |
| 18 | 8 — Comme AlloVoisins | Alertes des prestataires | Prévenir un prestataire dès qu'une demande de son métier est publiée près de chez lui | validé et formalisé (04/10/2026) | `regles-metier/RM-ALERTES.md` |
| 19 | 8 — Comme AlloVoisins | Messagerie | Messages privés entre un client et un prestataire | validé et formalisé (04/10/2026) | `regles-metier/RM-MESSAGERIE.md` |
| 20 | 8 — Comme AlloVoisins | Notation dans les deux sens | Le prestataire note aussi le client | validé et formalisé (04/10/2026) | `regles-metier/RM-AVIS.md` (section « Notation dans les deux sens ») |
| 21 | 8 — Comme AlloVoisins | Application à installer | rafals sur l'écran d'accueil du téléphone, avec les notifications | validé et formalisé (04/10/2026) | `regles-metier/RM-APPLICATION.md` |
| 22 | 10 — Faire ce que fait AlloVoisins | Mon activité | Les chiffres du haut de la page (demandes, rendez-vous, devis, argent encaissé), la barre de la TVA, et « Mes clients » (qui y figure, ce qu'on montre, coordonnées 3 mois) | rédigé le 07/10/2026, **à valider par Raphael** | `regles-metier/RM-MON-ACTIVITE.md` |
| 23 | Hors lot | Abonnements | S'abonner à un prestataire, nombre d'abonnés visible par tous, 3 notifications choisies par prestataire | demandé et choisi par Raphael le 21/10/2026 ; décisions de Claude **à confirmer** | `regles-metier/RM-ABONNEMENTS.md` |
| 24 | 10 — Faire ce que fait AlloVoisins | Ma carte de visite | Contenu de la carte, planche à découper et format imprimeur, téléphone au choix, réservée au SIRET vérifié, carré à scanner | questions posées à Raphael le 22/10/2026 (4 réponses) ; décisions de Claude à confirmer | `regles-metier/RM-CARTE-VISITE.md` |
| 26 | 14 — Le site comme la grande maquette | Prix de l'heure | Un prix de l'heure facultatif par métier (1 € à 1 000 €), montré sur les cartes et la page publique ; il suit son métier | demandé par Raphael le 10/11/2026 (« oui »), MLD validé le 11/11/2026 ; prix indicatif confirmé par Raphael le 11/11/2026 (« oui ») ; validé et formalisé | `regles-metier/RM-PRESTATAIRES.md` (section « Prix de l'heure ») |
| 25 | 13 — Tri et corrections de la nuit | Un problème ? Une idée ? | Les utilisateurs signalent un bug ou proposent une idée ; la routine du soir les lit | validé et formalisé (09/11/2026) | `regles-metier/RM-RETOURS.md` |

## Décisions en attente
- ⚠️ Seuil de TVA de 37 500 € montré dans « Mon activité » : à confirmer par un comptable avant la mise en ligne (sujet 22).
- ⚠️ Prestataires sans SIRET payés en espèces : à faire vérifier juridiquement (sujets 02, 05, 12).
- ⚠️ Limites d'un prestataire sans SIRET (7 règles validées par Raphael le 09/10/2026, construites le 12/10/2026) et classement des 129 métiers (`RM-METIERS-SANS-SIRET.md`) : à montrer à un avocat, surtout l'absence de limite de durée. Changé par Raphael le 25/11/2026 : plafond de 2 000 € sur 12 mois (au lieu de 1 000 €), plus de limite de 2 rendez-vous par mois. Ces deux points sont aussi à faire valider par l'avocat.
- Prix du site vitrine et pourcentage de la commission (sujets 12, 13).
