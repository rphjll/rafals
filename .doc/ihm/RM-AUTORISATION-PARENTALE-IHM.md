# Écran « Autorisation parentale » (page du parent)

Adresse : `/autorisation-parentale?jeton=…`, ouverte par le lien du mail « rafals : Noé vous demande votre accord ». Sans compte. Règles : `RM-COMPTES.md`, « Accord des parents en ligne ». Fichier : `frontend/src/pages/AutorisationParentalePage.vue`.

## Construit le 11/12/2026 — À VÉRIFIER
- Carte « Autorisation parentale », phrase : « Noé ZZTEST vous demande votre accord pour utiliser rafals. »
- Encadré orangé : « **Noé Martin**, né(e) le 01/01/2012 (14 ans). » ; ce qu'est rafals ; ce que l'enfant pourra faire (écrire avec des messages tout prêts, réserver et payer, dès 16 ans proposer ses services) ; « Ses données sont gardées par rafals, en France. Vous pouvez demander la fermeture de son compte à tout moment. »
- Champs : « Votre prénom et votre nom » (aide « Ex. Sophie Martin »), « Vous êtes » (Mère / Père / Tuteur légal), case « Je suis le parent ou le tuteur légal de Noé et je l'autorise à utiliser rafals. »
- [Je donne mon accord] (pleine largeur) → « Merci ! Votre accord est enregistré : Noé peut maintenant utiliser rafals. »
- Lien gris « Je refuse » → « Refuser ? Noé pourra seulement regarder les prestataires. » [Annuler] [Oui, je refuse] → « C'est noté ».
- Erreurs : nom sans prénom, lien non choisi, case non cochée (message sous les champs) ; lien faux, expiré ou déjà utilisé (carte avec le message seul).
