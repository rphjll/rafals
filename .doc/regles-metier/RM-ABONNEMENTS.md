# rafals — S'abonner à un prestataire

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Demande de Raphael du 21/10/2026, mot pour mot : « on vas ajouter un système d'abonnement donc dans trouver un prestataire a chaques prestataires on peut s'abonner et que ca apparaise a un endroit comme sur les réseaux un peut ».
> Réponses de Raphael le 21/10/2026 : une liste « Mes abonnements » + des notifications choisies (« bah la liste et dans les notifs on peut choisir quoi activer comme notifs ») ; 3 notifications ; choix **pour chaque prestataire** ; nombre d'abonnés **visible par tous**.
> **Changé le 21/10/2026** (Raphael, mot pour mot : « on vas faire encore plus simple en gros dans parametre on coche par défaut et dans abonnement au lieux de choisir qui fais quoi ou quoi juste on met un bouton rendre muet ou un truc tres simple le plus compréhensible possible pour dire que je ne veux plus recevoir de notif de la par de cet personne ou de plusieurs si il en a mut plusieurs ») : les 3 cases se cochent **une fois pour tous les abonnements**, dans « Paramètres » ; dans « Mes abonnements », un seul bouton **[🔕 Rendre muet]** par prestataire. MLD `.doc/mld/MLD-abonnement-defaut.html` validé le 21/10/2026 (« oui ») ; `db/schema_v32.sql`.
> Données : table `ABONNEMENT` (MLD `.doc/mld/MLD-abonnement.html`, validé le 21/10/2026 ; `db/schema_v31.sql`), 3 cases dans `COMPTE` et `abonnement.muet` (`schema_v32.sql`). Code : `backend/app/services/abonnements.py`. Tests : `backend/tests/test_abonnements.py`.

## S'abonner
1. Il faut être connecté. Un compte suit **une seule fois** le même prestataire (la base refuse un doublon).
2. On ne suit qu'un prestataire visible (activité active). Un prestataire ne peut pas s'abonner à lui-même.
3. Au moment de l'abonnement, il n'est **pas muet** : les cases de « Paramètres » s'appliquent. Ces 3 cases sont **cochées** au départ pour tout compte.
3 bis. **Rendre muet** : plus aucune notification de ce prestataire, quelles que soient les cases de « Paramètres ». On reste abonné (il reste dans « Mes abonnements » et compte dans les abonnés). On peut rendre muets autant de prestataires qu'on veut, et les réactiver.
4. Se désabonner efface la ligne, même si le prestataire est en pause, bloqué ou arrêté.
5. Compte fermé : ses abonnements sont effacés (il ne compte plus dans les abonnés).

## Le nombre d'abonnés
« 12 abonnés » sur la carte de « Trouver un prestataire » et sur la fiche du prestataire, visible par tous, même sans compte. Il n'est rangé nulle part : il est compté à chaque affichage. **Personne ne voit qui sont les abonnés**, pas même le prestataire.

## Les 3 notifications (sur l'appareil, comme les messages ; jamais de mail)
Chacune part seulement aux abonnés qui **n'ont pas rendu ce prestataire muet** et qui ont **coché cette case dans « Paramètres »**, et seulement si son profil est visible. Ex. Julie a « Nouveau métier » décoché : elle n'est prévenue d'aucun nouveau métier, de personne ; elle a rendu Sophie muette : rien de Sophie, même un créneau libre. Un clic ouvre sa fiche.

| Notification | Quand | Exemple |
|---|---|---|
| **Créneau libre** | un client annule un rendez-vous à venir ; le prestataire retire une fermeture qui n'est pas finie ; il ouvre des heures en plus | « Karim Benali est libre jeudi 23/10/2026 à 14 h 00 » ; un jour entier : « Karim Benali est disponible samedi 25/10/2026 » |
| **Nouveau métier** | le prestataire ajoute un métier à son profil | « Karim Benali propose maintenant : Maçon » |
| **Retour après une absence** | fin d'une fermeture de **2 jours ou plus**, à **8 h** (heure de Paris) le jour de la reprise ; fin d'une pause du profil ([Reprendre]) | « Léa Dubois reprend son activité ce vendredi 31/10/2026 » |

## Voir ses abonnés (11/12/2026)
Demande de Raphael : « quand je clic sur abonné je doit voir mes abonnés ». Le prestataire voit la liste de ses abonnés, le plus récent d'abord. Décision de Claude : seulement le prénom et l'initiale du nom (« Marion D. »), comme sur les avis, jamais l'adresse mail ni le téléphone ; un abonné qui est aussi prestataire montre le lien vers sa page publique. Ex. Karim (12 abonnés) voit « Marion D. · abonnée depuis le 03/12/2026 » et « Sophie L. · prestataire ». Adresse : `GET /api/moi/prestataire/abonnes` ; test `test_mes_abonnes`.

## Décisions prises par Claude le 21/10/2026 (à confirmer par Raphael)
- **Une seule notification « Créneau libre » par prestataire en 6 heures.** Ex. Karim rouvre 4 samedis de suite : ses abonnés ne sont prévenus qu'une fois.
- Une annulation **par le prestataire** (« malade ») ne prévient pas : l'horaire n'est pas vraiment libre.
- Les horaires d'un seul jour (clic droit dans « Mon agenda ») ne préviennent pas.
- Ne comptent pas comme une absence : une fermeture de moins de 2 jours, les horaires d'un seul jour, les jours de travaux d'un devis. Deux métiers fermés pour les mêmes congés : une seule notification. Une autre fermeture qui commence à la reprise : l'absence continue, on attend sa fin.
- Serveur arrêté : les retours des 2 derniers jours sont rattrapés au redémarrage, jamais envoyés deux fois.
- Les textes n'utilisent ni « il » ni « elle » (« reprend son activité »).

## Précision du 03/12/2026
Ce fichier parle de **suivre un prestataire** (gratuit, DÉJÀ DÉVELOPPÉ). Il n'a rien à voir avec un **abonnement payant de prestataire**, qui n'existe pas au lancement (`RM-PROMOTIONS.md`, décision du 03/12/2026 ; idée « CESU à 5 €/mois » abandonnée). Les 3 notifications d'abonnement restent sur l'appareil ; leur place dans le futur onglet « Notifications » est À DÉCIDER (`RM-NOTIFICATIONS.md`).
