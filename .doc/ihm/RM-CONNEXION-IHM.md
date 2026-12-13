# Connexion — Interface

> **Changé le 12/12/2026 (audit des 70 points, `.doc/AUDIT-2026-12-12.md`)** 🔎 à vérifier par Raphael :
> - Après la connexion, on revient à la page demandée, avec une phrase qui le dit (ex. « Connectez-vous pour lire vos messages. »). Plus de « Bon retour ! ».

## Depuis le 10/11/2026 : identique à la grande maquette (lots 14.5 et 14.6)

Demande de Raphael, mot pour mot : « je veux que ca soit exactement pareil que la maquette et tu fais l'agenda pareil que la maquette ». Maquette : `.doc/ihm/maquette-site-complet.html`. Les styles de la maquette sont recopiés dans `frontend/src/style.css` ; les sections plus bas décrivent le fonctionnement, qui ne change pas sauf mention ici.

- « Bon retour ! », « Connectez-vous pour retrouver vos messages et rendez-vous. », le formulaire dans une carte de 420 px (comme toutes les pages courtes : inscription, mot de passe oublié…, `AppCarte`).


> Fichier : `frontend/src/pages/ConnexionPage.vue`. Construit au lot 1.2 (28/09/2026). Règles : `RM-COMPTES.md`.

## Page « Se connecter » (`/connexion`)
Carte centrée (460 px au maximum).

**Ordre des éléments :**
1. Titre « Se connecter ».
2. Rubriques : Adresse e-mail *, Mot de passe *.
3. (erreur) bandeau rouge avec le message du serveur, juste au-dessus du bouton :
   - « Adresse e-mail ou mot de passe incorrect. » (adresse inconnue ou mauvais mot de passe : même message)
   - « 5 erreurs de suite : connexion bloquée jusqu'à 14 h 15. » puis « Trop d'erreurs de mot de passe : réessayez après 14 h 15. »
4. Bouton principal [Se connecter] (inactif pendant l'envoi) → accueil + message vert « Bonjour Marie ! ».
5. Bouton secondaire [Mot de passe oublié ?] → `/mot-de-passe-oublie`.
6. Séparateur « pas encore de compte ? », puis bouton secondaire [Créer mon compte] → `/inscription`.

## Retour à la page d'avant (lot 4.4)
Une page peut envoyer à `/connexion?retour=/annonces/12` : après la connexion, on revient sur cette page (seulement une page de rafals, jamais un autre site) ; sinon l'accueil.

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Blocage seulement à partir de la 10e erreur (1 minute, puis plus long) + e-mail ; 2e vérification si la double authentification est activée (par défaut) (`RM-COMPTES.md`, 03/12/2026).
- ~~Lien « J'ai perdu l'accès à mon e-mail »~~ : **pas de lien** (décision du 08/12/2026, lot 19.9) ; la récupération passe par l'adresse de secours, tapée dans « Mot de passe oublié ».

- **Construit le 03/12/2026 (lot 19.7)** : blocage à la 10e erreur (1 min, puis 5 min, 15 min, 1 h) ; message « Trop d'erreurs de mot de passe : connexion bloquée jusqu'à 14 h 16. » ; e-mail envoyé. La double authentification est faite au lot 19.8 (ci-dessus) ; la récupération sans e-mail reste à faire (19.9).

## 2e étape : le code reçu par e-mail (lot 19.8, construit le 05/12/2026)
Sur un appareil nouveau, quand la double authentification est activée (par défaut), le bon mot de passe n'ouvre pas encore le compte : la même carte change.
1. Titre « Vérifions que c'est vous ».
2. Phrase : « Cet appareil est nouveau pour votre compte : un code à 6 chiffres vient d'être envoyé à j•••@gmail.com. Il est valable 10 minutes. »
3. Champ « Code reçu par e-mail » * (clavier chiffres sur téléphone, le téléphone peut proposer le code tout seul), aide « Ex. 482913. Pensez à regarder dans les courriers indésirables. » ; le curseur s'y place tout seul.
4. (erreur) bandeau rouge : « Ce code n'est pas le bon. Il vous reste 4 essais. », puis « Trop d'essais : reconnectez-vous pour recevoir un nouveau code. » ; code trop vieux : « Ce code n'est plus valable. Reconnectez-vous pour en recevoir un nouveau. »
5. [Valider] → comme une connexion normale (« Bonjour Julie ! », page d'avant).
6. [Recevoir un nouveau code] (secondaire) : renvoie l'adresse et le mot de passe déjà tapés ; message « Un nouveau code vient de partir. » ; l'ancien code ne sert plus.
7. [Se connecter avec un autre compte] (secondaire) : revient au formulaire, mot de passe effacé.
Ensuite, ce navigateur est reconnu pendant 1 an : plus de code. Exemples : Julie sur son téléphone habituel → directement « Bonjour Julie ! » ; sur l'ordinateur de la médiathèque → l'étape du code.

## Titre de l'onglet (11/12/2026)
- « Se connecter | rafals ». Rien d'autre ne change.
