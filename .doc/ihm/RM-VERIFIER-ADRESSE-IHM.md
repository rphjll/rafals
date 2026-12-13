# Vérifier l'adresse — Interface

> Fichier : `frontend/src/pages/VerifierAdressePage.vue`. Construit au lot 1.2 (28/09/2026). Règles : `RM-COMPTES.md`.

## Page ouverte par le lien du mail de vérification (`/verifier-adresse?jeton=…`)
La page vérifie toute seule à l'ouverture, sans rien demander. Carte centrée.

**États :**
1. (chargement) titre « Vérification de votre adresse… »
2. (réussi) titre « Adresse vérifiée », bandeau vert « Votre adresse e-mail est vérifiée. », bouton principal [Se connecter] → `/connexion`. Si la personne était déjà connectée, le bandeau orange de l'accueil disparaît.
3. (échec) titre « Ce lien ne marche pas », bandeau rouge avec le message du serveur (« Ce lien a expiré. Demandez-en un nouveau. », « Ce lien a déjà été utilisé. Demandez-en un nouveau. », « Ce lien n'est pas valide… »), puis rubrique Adresse e-mail * et bouton principal [Recevoir un nouveau lien] → message vert « Si un compte non vérifié existe avec cette adresse, un nouveau lien vient d'être envoyé. »

**Limite connue :** recharger la page après une vérification réussie affiche « Ce lien a déjà été utilisé » (le lien ne sert qu'une fois).

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Lien valable 24 h (au lieu de 7 jours), une seule fois ; un nouveau lien rend l'ancien invalide (`RM-COMPTES.md`, 03/12/2026).

## Bouton après la vérification (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Connecté (même navigateur que l'inscription) et venu pour proposer ses services : **[Créer mon profil de prestataire]** → `/profil?proposer=1`.
- Connecté sinon : **[Continuer]** → accueil.
- Pas connecté (lien ouvert sur un autre appareil) : [Se connecter], qui ramène ensuite au formulaire du prestataire s'il était venu pour ça.
