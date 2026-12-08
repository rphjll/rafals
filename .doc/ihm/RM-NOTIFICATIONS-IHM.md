# Notifications — Interface (lot 19.3, 08/12/2026 ; sous-onglet de « Messages » depuis le lot 19.2)

Règles : `.doc/regles-metier/RM-NOTIFICATIONS.md` § 2 et § 3. Fichiers : `components/messagerie/ListeNotifications.vue` (dans `pages/MessagesPage.vue`), `composables/useCloche.ts`.

> **Changé le 08/12/2026 (lot 19.2)** — Raphael, mot pour mot : « le mini onglet notif que tu m'a mis je veux que ca soit un sous onglet de la messagerie ». Avant : une cloche dans l'en-tête ouvrait une page `/notifications`. Maintenant : **plus de cloche** ; « Messages » a deux sous-onglets, **« Conversations »** et **« Notifications »**, chacun avec son compteur orange. Le compteur de l'entrée « Messages » du menu (en-tête et barre du bas) additionne les conversations non lues et les notifications non lues (ex. 2 + 3 → « 5 »). L'ancienne adresse `/notifications` (liens des téléphones) mène à `/messages?onglet=notifications`.

## Le sous-onglet « Notifications » (`/messages?onglet=notifications`)
- En haut : « 3 notifications non lues. » (ou « Tout est lu. ») ; à droite [Tout marquer comme lu] (s'il y a des non lues) et [Tout supprimer].
- Une carte avec une ligne par notification : point orange si non lue ; titre (en gras épais si non lue), texte, date « 08/12/2026 à 21 h 04 » ; bouton « × » à droite pour la supprimer.
- Non lues en premier, puis les lues ; la plus récente d'abord dans chaque groupe.
- Un clic sur une notification la marque lue et ouvre son lien s'il y en a un (ex. « Rendez-vous annulé » → « Mon agenda », calendrier du client ; « Demande cachée » → « Mes demandes »).
- [Tout supprimer] → fenêtre « Tout supprimer ? », « Supprimer vos 15 notifications ? Elles ne reviendront pas. » [Oui, tout supprimer] (danger) / [Annuler] → « 15 notifications supprimées. »
- Vide : « Aucune notification. rafals vous préviendra ici d'un changement sur votre compte ou vos rendez-vous. »
- On ne peut pas répondre à une notification.

## Exemples
- Marie : « Rendez-vous annulé » · « Votre rendez-vous « Coupe femme » du mardi 15/12/2026 à 10 h 00 est annulé : ce prestataire n'est plus disponible sur rafals pour le moment. »
- Marc : « Compte en attente de vérification » · « Votre compte est en attente de vérification : vous ne pouvez ni écrire, ni réserver, ni publier pour le moment. Un administrateur regarde votre situation. »
