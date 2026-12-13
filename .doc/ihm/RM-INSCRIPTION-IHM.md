# Inscription — Interface

> **Changé le 12/12/2026 (audit des 70 points, `.doc/AUDIT-2026-12-12.md`)** 🔎 à vérifier par Raphael :
> - Champ oublié : le message est celui de rafals, sous le champ (plus celui du navigateur).

> Fichier : `frontend/src/pages/InscriptionPage.vue`. Construit au lot 1.2 (28/09/2026). Règles : `RM-COMPTES.md`. Maquette : `maquette-lot-1.2-comptes.html`.

## Page « Créer mon compte » (`/inscription`)
Carte centrée (460 px au maximum).

**Ordre des éléments :**
1. Titre « Créer mon compte », texte « Pour réserver un prestataire, ou proposer vos services. »
2. Rubriques, dans cet ordre (* = obligatoire) :
   1. Prénom * et Nom * (côte à côte sur ordinateur, l'un sous l'autre sur téléphone)
   2. Adresse e-mail *
   3. Téléphone * — aide « Visible seulement des prestataires chez qui vous réservez. »
   4. Date de naissance * (calendrier du navigateur) — aide « Elle ne pourra plus être changée. » (avant le 11/12/2026 : « Il faut avoir au moins 16 ans. »)
   5. Mot de passe * — aide « Au moins 10 caractères (ex. MaisonBleue44). »
3. (erreur) bandeau rouge avec le message du serveur, juste au-dessus du bouton. Ex. « Un compte existe déjà avec cette adresse e-mail. » (plus de refus pour l'âge depuis le 11/12/2026)
4. Bouton principal [Créer mon compte] (grisé et inactif pendant l'envoi).
5. Séparateur « déjà inscrit ? », puis bouton secondaire [Se connecter] → `/connexion`.

## État « Vérifiez votre boîte mail » (après une inscription réussie)
1. Titre « Vérifiez votre boîte mail ».
2. « Un lien vient d'être envoyé à **adresse**. Cliquez dessus pour finir votre inscription (il est valable 7 jours). »
3. Bandeau orange « Tant que votre adresse n'est pas vérifiée, vous pouvez vous connecter, mais pas réserver ni publier. »
4. Bouton principal [Se connecter] → `/connexion`.
5. Bouton secondaire [Je n'ai rien reçu : renvoyer le lien] → message vert « Si un compte non vérifié existe avec cette adresse, un nouveau lien vient d'être envoyé. »

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Mot de passe : 6 à 200 caractères, plus de refus des mots de passe « trop simples » (`RM-COMPTES.md`, 03/12/2026).
- Lien de vérification valable 24 h ; [Renvoyer le lien] attend 30 secondes entre deux envois.

- **Construit le 03/12/2026 (lot 19.7)** : aide « Au moins 6 caractères (ex. soleil). » ; carte de confirmation « valable 24 heures » ; [Renvoyer le lien] répond « Patientez encore N secondes… » avant 30 s.

## Parcours prestataire (11/12/2026) — CONSTRUIT, À VÉRIFIER
- `/inscription?pour=prestataire` (bouton de l'accueil) : titre « Proposer mes services », phrase « Étape 1 sur 2 : votre compte. Étape 2 : votre profil de prestataire. C'est gratuit, sans commission de rafals. », bouton [Créer mon compte et continuer], aide du téléphone « Donné à vos clients seulement après une réservation. ». Mêmes 6 champs (l'inscription en 2 champs reste abandonnée, lot 16.6).
- Déjà connecté et arrivé par ce lien : envoyé directement au formulaire (`/profil?proposer=1`), ou à « Mon profil » s'il est déjà prestataire.
- Carte « Vérifiez votre boîte mail » : le serveur connecte dès l'inscription, donc [Se connecter] est remplacé par **[J'ai cliqué sur le lien : continuer]** → formulaire du prestataire (parcours prestataire) ou accueil. Phrase en plus pour un prestataire : « Ensuite, il ne restera que votre profil de prestataire : votre métier, votre ville et une photo. » Alerte : « … vous ne pouvez pas réserver, publier ni proposer vos services. »
- Le navigateur retient « veut proposer ses services » jusqu'à la création du profil (`outils/inscription.ts`).
- Avant / après pour Léa, coiffeuse : avant, 11 actions (chercher où s'inscrire, formulaire, [Se connecter], mail, [Se connecter], retaper le mot de passe, Mon profil, [Proposer mes services]…) ; après, 5 (accueil [Proposer mes services], formulaire, lien du mail, [Créer mon profil de prestataire], formulaire du profil).
- Onglet : « Créer mon compte | rafals ».

## Plus d'âge minimum (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Une date de naissance de moins de 16 ans est acceptée (règle : `RM-COMPTES.md`, « Âge »).
- Aide sous « Date de naissance » : « Elle ne pourra plus être changée. » ; dans le parcours prestataire : « Il faut avoir au moins 16 ans pour proposer vos services. Elle ne pourra plus être changée. » (avant : « Il faut avoir au moins 16 ans. »)
