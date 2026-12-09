# Règle métier — Mon entreprise › Clients et prospects (lot 20.2)

> Écrite par Claude le 08/12/2026 (structure de la base choisie par Claude, décision de Raphael du 04/12/2026). Base : `db/schema_v50.sql`. Code : `backend/app/services/entreprise_prospects.py`, adresses `/api/moi/entreprise/prospects` et `/api/moi/entreprise/notes`. Écran : onglet « Clients » de « Mon entreprise » (`frontend/src/components/entreprise/OngletClientsProspects.vue`).

## Objectif
Un petit carnet de clients pour le prestataire : ses clients rafals et les personnes qu'il veut démarcher (les **prospects**), dans une seule liste, avec ce qu'il s'est dit avec chacun.

## Qui y a accès
Comme tout « Mon entreprise » (`RM-ENTREPRISE.md`) : un prestataire au **SIRET vérifié ET en rafals prémium** (contrôle commun `routes/entreprise_acces.py`). Sinon : refus (403) avec la phrase qui dit quoi faire.
- Ex. 1 : Karim, SIRET vérifié, prémium → il voit sa liste.
- Ex. 2 : Julie, prémium mais SIRET « à vérifier » → « « Mon entreprise » est réservé aux prestataires dont le SIRET est vérifié… ».

## Une seule liste, sans doublon
- **Client rafals** : une personne qui a un rendez-vous confirmé ou un devis avec lui. Ce sont exactement ceux de « Mes clients » (`services/activite.clients_de`, réutilisé) : même nom (« Julie M. » quand les coordonnées ne sont plus visibles), même téléphone visible seulement 3 mois après le dernier rendez-vous.
- **Prospect** : une personne ajoutée à la main, sans compte rafals : nom (obligatoire, 80 caractères au plus), téléphone, e-mail, ville, état, source (40 caractères au plus, ex. « voisin de Mme Petit »).
- **Prospect relié à un client rafals** (`prospect.client_compte_id`) : la liste ne montre qu'**une** ligne, qui réunit les deux (nom et téléphone tapés par le prestataire, chiffres rafals, notes des deux).
  - Le lien se fait **tout seul** quand le téléphone tapé est celui d'un de ses clients rafals dont le téléphone est visible. Ex. Karim ajoute « Julie Dupont, 06 00 00 00 00 » : c'est le numéro de sa cliente rafals → une seule ligne « Julie Dupont », pastille « En discussion ».
  - On ne compare jamais avec l'e-mail ou un téléphone caché d'un compte rafals : cela révélerait qu'une personne a un compte.
  - Un client rafals n'est relié qu'à un seul prospect (sinon : refus « Ce client est déjà relié à … »). Le lien ne se défait pas en modifiant la fiche.
- **Pas deux prospects avec le même téléphone ou le même e-mail** chez le même prestataire. Ex. Karim a « Marc Durand, 07 12 34 56 78 » : « Marc D., +33 7 12 34 56 78 » est refusé (« « Marc Durand » est déjà dans votre liste… »). Les numéros se comparent chiffres seuls, « +33 » = « 0 ».

## États
`à contacter` (orange pâle), `en discussion` (orange), `devenu client` (vert, « Client »), `perdu` (gris). Un client rafals sans fiche ajoutée est montré « Client ». Le filtre de l'écran : Tous · À contacter · En discussion · Clients · Perdus, avec le nombre de chacun.

## Ordre
La dernière nouvelle d'abord : dernière note, dernier rendez-vous ou devis, ou dernière modification de la fiche.
- Ex. : une note sur Marc ce matin le fait passer avant Julie, dont le dernier rendez-vous date d'hier.

## Historique des échanges (notes)
- Une note = un texte (1 000 caractères au plus) et sa date (celle du jour où on l'écrit). Elle porte sur un prospect **ou** sur un client rafals, jamais les deux (la base le vérifie).
- Sur une ligne réunie, une nouvelle note va sur le client rafals ; l'historique montre les notes des deux, mélangées par date.
- On peut corriger le texte (la date reste) ou effacer une note.
- Les notes sont privées : seul le prestataire qui les écrit les voit ; elles ne passent pas par l'IA de modération et ne vont pas dans le journal.
- On ne peut noter que ses propres prospects et ses propres clients rafals (sinon 404).
- Ex. 1 : sur Marc Durand, le 10/12/2026 : « Rappelé, veut un devis salle de bain ».
- Ex. 2 : sur la cliente rafals Julie, le 11/12/2026 : « Préfère être appelée après 18 h ».

## Supprimer un prospect (tranché par Claude le 08/12/2026)
- **Dans la base** : aucun effacement en cascade. Un prospect ne peut pas disparaître tant qu'une note (ou une autre fiche, ex. une tâche du lot 20.3) le désigne ; le prestataire non plus tant qu'il a un prospect (test de fiche `test_fiche_prospect.py`, règle « Tests de fiche » de CLAUDE.md).
- **Dans l'application** : après une fenêtre de confirmation qui dit combien de notes partent (« Sa fiche et ses 3 notes d'échange seront effacées pour de bon »), l'application efface d'abord les notes du prospect, puis le prospect. Pourquoi : les notes n'ont pas de sens sans la personne ; obliger à les effacer une par une serait pénible.
- Si une autre fiche le désigne encore (tâche, document…) : refus (409) « … est encore lié à un autre élément de « Mon entreprise »… : retirez d'abord ce lien ».
- Un prospect relié à un client rafals : seule la fiche ajoutée à la main part (et ses notes) ; le client rafals reste dans la liste avec ses propres notes.
- Le journal garde « ajouter / modifier / supprimer un prospect » avec l'état seulement, sans nom ni coordonnée (personne extérieure à rafals).

## Évolution des clients (petit graphique de l'onglet, demande de Raphael du 09/12/2026)
Raphael : « genre y'ai un graphique qui montre l'évolution de ses clients etc sans que l'onglet soit trop plein ». Règles choisies par Claude :
- Ne compte que les **clients rafals** (rendez-vous confirmé ou devis, même règle que « Mes clients ») : un prospect ajouté à la main n'a pas de date de venue.
- **Nouveau client** : compté le mois de sa 1re venue (1er rendez-vous confirmé ou 1er devis envoyé). Un 1er rendez-vous encore à venir compte le mois en cours.
- **Client qui revient** : compté chaque mois suivant où il a un rendez-vous déjà passé ou un devis (une fois par mois au plus).
- **Fidèle** : au moins 2 venues en tout (rendez-vous confirmés + devis).
- Exemple 1 : Julie, devis le 03/10/2026 puis rendez-vous le 12/11/2026 → nouvelle en octobre, revient en novembre, fidèle.
- Exemple 2 : Paul, un seul rendez-vous le 20/12/2026 (vu le 09/12) → nouveau en décembre, pas fidèle.
- Calcul : `services/entreprise_prospects.py` `evolution()` ; adresse `GET /api/moi/entreprise/clients/evolution` ; test `test_entreprise_prospects.py::test_evolution_des_clients`.

## Données de test
Prospect saisi à la main pour essayer : nom commençant par « ZZTEST » ; `nettoyer-donnees-test.bat` le retrouve (avec ses notes). Les prospects et notes d'un compte d'essai `@example.com` partent avec lui.

## Points ouverts (à décider par Raphael)
- « Télécharger mes données » du prestataire n'inclut pas encore ses prospects et ses notes (fichier `services/clients.py`, hors de ce lot).
- Un client rafals qui ferme son compte : les notes du prestataire sur lui restent (ce sont les notes de travail du prestataire) ; à confirmer.
