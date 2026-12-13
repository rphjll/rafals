# RM-ENTREPRISE — Espace « Mon entreprise » (niveau 20)

Demande de Raphael du 08/12/2026. Chaque onglet a sa règle : `RM-ENTREPRISE-TABLEAU.md`, `RM-ENTREPRISE-PROSPECTS.md`, `RM-ENTREPRISE-TACHES.md`, `RM-ENTREPRISE-DOCUMENTS.md`, `RM-ENTREPRISE-CONCURRENTS.md`.

## E1. Qui entre

Décision de Raphael du 08/12/2026, mot pour mot : « c que quand on a le siret verifié que on a acces a cette page et que quand c l'abonnement prénium ».

Il faut **les deux** : un SIRET vérifié (`prestataire.siret_statut = 'verifie'`) **et** rafals prémium du jour (`services/formules.py`, `a_le_premium`).

| Compte | SIRET | Formule | Résultat |
|---|---|---|---|
| Karim, plombier | vérifié | prémium | entre |
| Julie, coiffeuse | à vérifier | prémium | « Ajouter mon SIRET » |
| Samir, jardinier | vérifié | gratuit | « Voir rafals prémium » |
| Léa, cliente | — | — | « réservé aux prestataires » |

- Serveur : toutes les adresses `/api/moi/entreprise/…` passent par `routes/entreprise_acces.py` (`prestataire_entreprise`) ; refus en 403 avec un message qui dit quoi faire.
- Écran : `pages/MonEntreprisePage.vue` montre la carte qui convient ; la tuile de « Mon activité » n'apparaît qu'avec un SIRET vérifié ET le prémium (Raphael, 13/12/2026 ; avant : une tuile avec un cadenas). Sinon, « Porte-monnaie » et « Mes clients » sont là à sa place.
- Un prestataire qui revient au gratuit (le 1er du mois suivant) ou dont le SIRET est refusé perd l'accès, **sans** que ses données soient effacées ; il les retrouve s'il remplit à nouveau les deux conditions (choix de Claude).

## E3. Fermeture du compte

Choix de Claude du 09/12/2026 : à la fermeture du compte d'un prestataire, ses prospects, notes d'échanges, tâches et documents déposés (et leurs fichiers dans Garage) sont effacés avec ses autres données personnelles (`services/entreprise.py`, appelé par `services/clients.py`). Ex. Karim ferme son compte : ses 3 prospects, 12 notes, 5 tâches et 2 PDF disparaissent.

Quand c'est un **client** qui ferme son compte, les notes qu'un prestataire a prises sur lui restent chez ce prestataire (ce sont ses notes de travail) ; le client y apparaît comme « Compte fermé ». « Télécharger mes données » (fait le 09/12/2026) : le prestataire y retrouve, dans « profil_prestataire › mon_entreprise », ses prospects, notes d'échanges, tâches et la liste de ses documents déposés (nom, taille, date ; les fichiers eux-mêmes se téléchargent dans l'onglet « Documents »).

## E2. Pas de doublon

Devis, factures et paiements sont dans « Documents » pour qui entre ici (le Porte-monnaie disparaît, 10/12/2026), et dans le « Porte-monnaie » (`/devis`) pour les autres ; les rendez-vous dans « Mon agenda ». Le tableau de bord y renvoie. L'assistant IA reste le lot 19.14 (repoussé par Raphael le 08/12/2026).
