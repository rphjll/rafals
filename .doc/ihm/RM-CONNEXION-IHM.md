# Connexion — Interface

## Depuis le 10/11/2026 : identique à la grande maquette (lots 14.5 et 14.6)

Demande de Raphael, mot pour mot : « je veux que ca soit exactement pareil que la maquette et tu fais l'agenda pareil que la maquette ». Maquette : `.doc/ihm/maquette-site-complet.html`. Les styles de la maquette sont recopiés dans `frontend/src/style.css` ; les sections plus bas décrivent le fonctionnement, qui ne change pas sauf mention ici.

- « Bon retour ! », « Connectez-vous pour retrouver vos messages et rendez-vous. », le formulaire dans une carte de 420 px (comme toutes les pages courtes : inscription, mot de passe oublié…, `AppCarte`).


> Fichier : `frontend/src/pages/ConnexionPage.vue`. Construit au lot 1.2 (28/09/2026). Règles : `RM-COMPTES.md`.

## Page « Se connecter » (`/connexion`)
Carte centrée (460 px au maximum).

**Ordre des éléments :**
1. Titre « Se connecter ».
2. Rubriques : Adresse mail *, Mot de passe *.
3. (erreur) bandeau rouge avec le message du serveur, juste au-dessus du bouton :
   - « Adresse mail ou mot de passe incorrect. » (adresse inconnue ou mauvais mot de passe : même message)
   - « 5 erreurs de suite : connexion bloquée jusqu'à 14 h 15. » puis « Trop d'erreurs de mot de passe : réessayez après 14 h 15. »
4. Bouton principal [Se connecter] (inactif pendant l'envoi) → accueil + message vert « Bonjour Marie ! ».
5. Bouton secondaire [Mot de passe oublié ?] → `/mot-de-passe-oublie`.
6. Séparateur « pas encore de compte ? », puis bouton secondaire [Créer mon compte] → `/inscription`.

## Retour à la page d'avant (lot 4.4)
Une page peut envoyer à `/connexion?retour=/annonces/12` : après la connexion, on revient sur cette page (seulement une page de rafals, jamais un autre site) ; sinon l'accueil.

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Blocage seulement à partir de la 10e erreur (1 minute, puis plus long) + e-mail ; 2e vérification si la double authentification est activée (par défaut) (`RM-COMPTES.md`, 03/12/2026).
- Lien « J'ai perdu l'accès à mon e-mail » (récupération à la manière de Google, À ÉTUDIER).

- **Construit le 03/12/2026 (lot 19.7)** : blocage à la 10e erreur (1 min, puis 5 min, 15 min, 1 h) ; message « Trop d'erreurs de mot de passe : connexion bloquée jusqu'à 14 h 16. » ; e-mail envoyé. La double authentification et la récupération sans e-mail restent à faire (19.8, 19.9).
