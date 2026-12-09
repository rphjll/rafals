# RM-ENTREPRISE-TACHES — « Mon entreprise » › « À faire » (lot 20.3)

Demande de Raphael du 08/12/2026 : le prestataire organise son travail. Accès : voir `RM-ENTREPRISE.md` § E1 (SIRET vérifié **et** prémium, décision de Raphael du 08/12/2026 ; toutes les adresses passent par `routes/entreprise_acces.py`).

Code : `db/schema_v51.sql`, `modeles/entreprise_taches.py`, `services/entreprise_taches.py`, `routes/entreprise_taches.py` ; écrans `components/entreprise/OngletTaches.vue`, `TacheLigne.vue`, `TacheFenetre.vue`, `outils/entreprise_taches.ts`. Tests : `tests/test_entreprise_taches.py`, `tests/fiches/test_fiche_tache.py`.

## T1. Une tâche

Table `tache` (structure choisie par Claude) :

| Rubrique | Obligatoire | Règle |
|---|---|---|
| `titre` | oui | 1 à 120 caractères ; les espaces en trop sont retirés (« ␣␣Acheter␣␣les parpaings » → « Acheter les parpaings ») |
| `detail` | non | 2 000 caractères au plus |
| `echeance` | oui | un jour, au plus dans 5 ans (une faute de frappe « 2206 » est refusée) ; un jour passé est permis |
| `heure` | non | sans heure, la tâche se range en fin de journée |
| `priorite` | oui | « normale » (au départ) ou « urgente » |
| `faite_le` | non | vide tant qu'elle n'est pas faite |
| lien | non | **un seul** au plus : un client (`client_compte_id`), un prospect (`prospect_id`, lot 20.2) ou un devis (`devis_id`) |

Exemples :
- « Rappeler Mme Dupont pour le muret », jeudi 10/12/2026 à 9 h 00, urgente, liée à la cliente Julie M.
- « Acheter 40 parpaings », samedi 12/12/2026, normale, liée au devis D-2026-0004, faite le 11/12/2026 à 17 h 05.

## T2. Le rangement (heure de Paris)

| Rubrique | Quelles tâches (pas encore faites) | Ex. le mercredi 09/12/2026 à 15 h |
|---|---|---|
| En retard | jour passé, ou aujourd'hui avec une heure déjà passée | « Rappeler » du 09/12 à 9 h 00 |
| Aujourd'hui | aujourd'hui, sans heure ou heure pas encore passée | « Passer chez Point P » du 09/12 à 17 h 00 |
| Cette semaine | de demain jusqu'au dimanche | « Acheter les parpaings » du 11/12 |
| Plus tard | après le dimanche | « Relancer le devis » du 16/12 |
| Faites | cochées, la plus récente d'abord | |

- Dans une rubrique : les urgentes d'abord, puis par jour et par heure (sans heure : après celles qui ont une heure).
- « Faites » montre les 30 derniers jours ; les plus anciennes restent en base et se montrent par [Voir les N tâches faites il y a plus de 30 jours] (choix de Claude : la liste ne grandit pas sans fin, rien n'est effacé).

## T3. Cocher, modifier, retirer

- Cocher : `faite_le` = maintenant ; décocher : la tâche redevient à faire et retrouve sa rubrique. Recocher une tâche déjà faite garde sa date.
- Tout se modifie dans la fenêtre de détail. Un lien déjà posé reste valable même si la personne n'est plus dans « Mes clients ».
- [Retirer] efface la tâche pour de bon, après une confirmation dans la fenêtre (c'est sa propre note, il le demande lui-même).
- Garde-fou : 1 000 tâches à faire au plus.
- Chacun ne voit et ne touche que ses tâches : celle d'un autre répond « Cette tâche n'existe pas » (404).

## T4. Les liens

- **Client** : seulement un de « Mes clients » (un rendez-vous confirmé ou un devis avec lui), avec le nom qu'il a le droit de voir (« Julie Martin » ou « Julie M. », `RM-MON-ACTIVITE.md`).
- **Prospect** : seulement un de ses prospects (table `prospect`, lot 20.2).
- **Devis** : seulement un de ses devis, montré « Devis D-2026-0004 · Julie M. ».
- Si le client, le prospect ou le devis disparaît de la base, la tâche reste et perd son lien (`ON DELETE SET NULL`).
- Le lot 20.4 (documents) peut lier un document à une tâche : il lit la tâche par `GET /api/moi/entreprise/taches/{id}`.

## T5. Adresses

| Adresse | Rôle |
|---|---|
| `GET /api/moi/entreprise/taches` (`?toutes_faites=true`) | les tâches rangées, le nombre de faites cachées, les compteurs |
| `GET /api/moi/entreprise/taches/choix` | les listes de la fenêtre : clients, prospects, devis |
| `GET /api/moi/entreprise/taches/{id}` | une tâche |
| `POST /api/moi/entreprise/taches` | ajouter (201) |
| `PUT /api/moi/entreprise/taches/{id}` | modifier |
| `POST /api/moi/entreprise/taches/{id}/faite` | `{"faite": true}` coche, `false` décoche |
| `POST /api/moi/entreprise/taches/{id}/retirer` | effacer |

Pour le tableau de bord (lot 20.1) : `services.entreprise_taches.compter_taches(db, prestataire_id)` → ex. `{"en_retard": 1, "aujourd_hui": 2, "a_venir": 5}` (« à venir » = cette semaine et plus tard).

## T6. Fermeture du compte

Les tâches sont des notes personnelles : à la fermeture du compte, elles sont effacées (`effacer_taches_du_prestataire`, à appeler depuis `services/clients.py`, voir le bilan du lot 20.3).
