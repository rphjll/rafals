# Notifications — Interface (lot 19.3, 08/12/2026)

Règles : `.doc/regles-metier/RM-NOTIFICATIONS.md` § 2 et § 3. Fichiers : `pages/NotificationsPage.vue`, `components/compte/ClocheNotifications.vue`, `composables/useCloche.ts`.

## La cloche (en-tête)
- Dans l'en-tête, juste après la pastille « Appareils connectés », pour une personne connectée (ordinateur et téléphone) : une cloche dans une pastille ronde ; pastille orange avec le nombre de non lues (« 3 ») ; rien s'il n'y en a pas. Un clic ouvre `/notifications`. Nombre relu chaque minute et après chaque action sur la page.
- Le menu principal ne change pas (5 entrées de la grande maquette).

## La page « Notifications » (`/notifications`)
- Titre « Notifications » ; à droite [Tout marquer comme lu] (s'il y a des non lues) et [Tout supprimer].
- Une carte avec une ligne par notification : point orange si non lue ; titre (en gras épais si non lue), texte, date « 08/12/2026 à 21 h 04 » ; bouton « × » à droite pour la supprimer.
- Non lues en premier, puis les lues ; la plus récente d'abord dans chaque groupe.
- Un clic sur une notification la marque lue et ouvre son lien s'il y en a un (ex. « Rendez-vous annulé » → « Mon agenda », calendrier du client ; « Demande cachée » → « Mes demandes »).
- [Tout supprimer] → fenêtre « Tout supprimer ? », « Supprimer vos 15 notifications ? Elles ne reviendront pas. » [Oui, tout supprimer] (danger) / [Annuler] → « 15 notifications supprimées. »
- Vide : « Aucune notification. rafals vous préviendra ici d'un changement sur votre compte ou vos rendez-vous. »
- On ne peut pas répondre à une notification.

## Exemples
- Marie : « Rendez-vous annulé » · « Votre rendez-vous « Coupe femme » du mardi 15/12/2026 à 10 h 00 est annulé : ce prestataire n'est plus disponible sur rafals pour le moment. »
- Marc : « Compte en attente de vérification » · « Votre compte est en attente de vérification : vous ne pouvez ni écrire, ni réserver, ni publier pour le moment. Un administrateur regarde votre situation. »
