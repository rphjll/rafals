# Mot de passe oublié — Interface

> Fichier : `frontend/src/pages/MotDePasseOubliePage.vue`. Construit au lot 1.2 (28/09/2026). Règles : `RM-COMPTES.md`.

## Page « Mot de passe oublié » (`/mot-de-passe-oublie`)
Carte centrée (460 px au maximum).

**Ordre des éléments :**
1. Titre « Mot de passe oublié », texte « Indiquez votre adresse : nous vous envoyons un lien pour en choisir un nouveau. »
2. Rubrique : Adresse e-mail *.
3. (erreur) bandeau rouge (ex. serveur injoignable).
4. (envoyé) bandeau vert « Si un compte existe avec cette adresse, un lien vient d'être envoyé (valable 1 heure). » — toujours le même texte, que l'adresse existe ou non.
5. Bouton principal [Recevoir un lien].
6. Bouton secondaire [Retour à la connexion] → `/connexion`.

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- 30 secondes entre deux demandes ; un nouveau lien rend l'ancien invalide (`RM-COMPTES.md`, 03/12/2026).

- **Construit le 03/12/2026 (lot 19.7)** : un 2e clic sur [Recevoir un lien] avant 30 s affiche « Patientez encore N secondes avant de demander un nouveau lien. ».

- **Construit le 08/12/2026 (lot 19.9)** : phrase du haut « Indiquez votre adresse : nous vous envoyons un lien pour en choisir un nouveau. Plus d'accès à votre adresse ? Tapez votre adresse de secours, si vous en avez ajouté une. » On peut taper son adresse principale **ou** son adresse de secours ; le lien part aux deux. Ex. Julie tape julie.m@gmail.com → le lien arrive sur Gmail et sur Orange.
