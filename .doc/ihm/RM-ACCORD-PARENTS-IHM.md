# Écran « Accord de tes parents » (page du mineur) et bandeau

Adresse : `/accord-parents` (bouton du bandeau). La même carte est aussi dans Mon profil › Mon compte › « Accord de tes parents ». Règles : `RM-COMPTES.md`, « Accord des parents en ligne ». Fichiers : `pages/AccordParentsPage.vue`, `components/compte/CarteAccordParental.vue`, bandeau dans `App.vue`.

## Construit le 11/12/2026 — À VÉRIFIER
- **Bandeau** orangé en haut de chaque page, tant que l'accord manque : moins de 15 ans « 🔒 Ton compte attend l'accord de tes parents : en attendant, tu peux seulement regarder. » ; 15-17 ans « Pour écrire aux prestataires ou réserver, il faut l'accord de tes parents. » ; bouton [Demander l'accord]. Caché sur cette page et sur la page du parent.
- **Rien envoyé (ou refusé)** : (si refusé) « Ton parent a refusé. Tu peux lui en reparler et renvoyer une demande. » ; phrase selon l'âge ; champ « Adresse e-mail de ton père, de ta mère ou de ton tuteur » (aide « Il recevra un lien pour lire l'autorisation et la signer en ligne, en 1 minute. ») ; [Envoyer la demande à mon parent].
- **En attente** : badge « En attente de ton parent », « Un mail est parti le 11/12/2026 à 14 h 05 à **sophie.martin@gmail.com**. Ton parent clique sur le lien, lit l'autorisation et signe : c'est fini. », « Il ne le trouve pas ? Qu'il regarde dans ses courriers indésirables. », boutons [J'ai l'accord : actualiser] [Renvoyer le mail] [Changer d'adresse].
- **Donné** : badge « Accord donné », « Signé par Sophie Martin (mère) le 11/12/2026. », « Tu peux utiliser rafals. »
- Ancien accord en fichier en attente : « En attente de vérification » (inchangé). Le dépôt d'un fichier n'est plus proposé à l'écran.
- Résumé de la ligne dans Mon compte : « Ton parent signe en ligne, depuis un lien reçu par mail ».
