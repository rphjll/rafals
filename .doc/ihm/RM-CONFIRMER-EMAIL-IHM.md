# Page « Confirmer ma nouvelle adresse » — Écran (lot 19.8)

> Fichier : `frontend/src/pages/ConfirmerEmailPage.vue`. Construit le 05/12/2026. Règles : `RM-COMPTES.md` (lot 19.8).

## Quand on y arrive
Par le lien du mail « rafals : confirmez votre nouvelle adresse », envoyé à la nouvelle adresse après « Paramètres › Mon compte › Adresse e-mail › [Changer] » (`/confirmer-email?jeton=…`). Comme « Vérifier mon adresse », la page confirme toute seule à l'ouverture, sans rien demander.

## États
1. Pendant l'envoi : carte « Confirmation de votre nouvelle adresse… ».
2. Réussi : carte « Adresse changée », bandeau vert « C'est fait : votre adresse est maintenant julie@orange.fr. », bouton [Retour aux paramètres] (connecté) ou [Se connecter] (pas connecté, ex. lien ouvert sur un autre appareil).
3. Échec : carte « Ce lien ne marche pas », bandeau rouge avec le message du serveur (ex. « Ce lien a déjà été utilisé. Demandez-en un nouveau. », « Ce lien a expiré. Demandez-en un nouveau. », « Un compte existe déjà avec cette adresse e-mail. »), phrase « Refaites la demande dans « Paramètres › Mon compte ». » et [Aller aux paramètres].

Exemples : Julie clique le lien reçu sur julie@orange.fr dans les 24 h → « Adresse changée » ; elle reclique le même lien le lendemain → « Ce lien a déjà été utilisé. »

## Adresse de secours (lot 19.9, 08/12/2026)
Le lien du mail « rafals : confirmez votre adresse de secours » ouvre la même page avec `?secours=1` : carte « Adresse de secours ajoutée », bandeau vert « C'est fait : julie.m@gmail.com est votre adresse de secours. » ; mêmes boutons et mêmes messages d'échec. Le texte d'attente devient « Confirmation de l'adresse… » pour les deux cas.
