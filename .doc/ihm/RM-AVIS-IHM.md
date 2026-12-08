# Avis — Interface

> Fichiers : `frontend/src/components/avis/` (`FenetreAvis`, `AvisAffiche`, et depuis le lot 19.10 `FilReponses`, `ReponseAvisAffichee`, `FormulaireReponse`, `fil.ts`), `frontend/src/components/admin/OngletMotsInterdits.vue`, `frontend/src/outils/avis.ts` ; branchés dans `RendezVousPage.vue`, `agenda/OngletRendezVous.vue`, `PrestatairePage.vue`. Construit au lot 4.8 (02/10/2026). Règles : `RM-AVIS.md`. Maquette : `maquette-lot-4.8-avis.html`.

## Client, « Mes rendez-vous › Passés et annulés »
- Rendez-vous tenu, dans les 30 jours, sans avis : [Donner mon avis] (principal).
- Fenêtre « Votre avis sur Léa Martin » : rappel du rendez-vous ; « Note * » : 5 étoiles cliquables (grises, orange jusqu'à celle choisie) ; « Votre avis * » (compteur « 0 / 1000 », aide « De 10 à 1000 caractères. Signé de votre prénom et de l'initiale de votre nom. ») ; sans note : « Choisissez une note de 1 à 5 étoiles. » ; refus du serveur dans la fenêtre (depuis le lot 19.10, un seul message pour la liste de mots et pour l'IA : « Votre avis contient des mots injurieux. Veuillez modifier votre texte avant de le publier. ») ; [Publier mon avis] → « Merci : votre avis est publié. » / [Annuler].
- Avis déjà donné : encadré « ★★☆☆☆ **Votre avis :** … », puis le fil des réponses (voir « Fil des réponses ») ; [Modifier] (même fenêtre, bouton [Enregistrer] → « Votre avis est modifié. ») pendant 30 jours + « Modifiable jusqu'au jeudi 12/11 à 10 h 45. » ; [Supprimer] (danger, à tout moment, lot 19.10) → « Avis supprimé : sa note ne compte plus. S'il avait des réponses, elles restent sous « Avis supprimé ». » ; supprimé : « Avis supprimé » en italique gris à la place des étoiles et du texte ; ancien avis caché par l'administrateur (avant le lot 19.10) : bandeau rouge « Avis caché par rafals : « motif ». »

## Prestataire, « Mon agenda › Rendez-vous › Passés et annulés »
Le bloc s'ouvre tout seul s'il y a un avis sans aucune réponse. Encadré « ★★☆☆☆ **Avis de Paul P. :** … », puis le fil des réponses, où le prestataire répond comme tout le monde (lot 19.10 : plus de réponse unique, plus de [Signaler…]).

## Page publique d'un prestataire › carte « Avis »
Sans avis : « Pas encore d'avis. » Sinon : la note en grand (« 4,2 », vraie moyenne des avis) + « ★★★★☆ » + « 30 avis de clients ayant eu un rendez-vous » ; les 10 plus récents (« ★★★★★ **Marie D.** · octobre 2026 », le texte, le fil des réponses) ; un avis supprimé qui a des réponses : « Avis supprimé » + le mois + son fil ; [Voir plus d'avis] (10 de plus).

## Fil des réponses (lot 19.10, sous chaque avis, partout où un avis est affiché)
- Chaque réponse dans un encadré gris clair arrondi : rond des initiales, « **Karim B.** », petite étiquette grise « Prestataire » ou « Client » quand c'est une des deux personnes de l'avis, la date (« 8 décembre 2026 », « · modifiée » si elle a été modifiée), puis le texte.
- Dessous, des petits liens verts : [Répondre] (compte connecté et vérifié) ; sur ses propres réponses en plus [Modifier] (la zone de texte remplace le texte : [Enregistrer] [Annuler]) et [Supprimer] → « Supprimer cette réponse ? Les réponses en dessous resteront. » [Oui, supprimer] (rouge) [Non].
- Les réponses à une réponse sont en retrait, avec un trait gris à gauche ; le retrait s'arrête au 4e niveau (lisible sur téléphone), la profondeur, elle, n'a pas de limite.
- À chaque niveau : 2 réponses, puis [Afficher plus (5)] qui en montre 10 de plus.
- Sous le fil : [Répondre] (réponse directe à l'avis) ; visiteur sans compte : [Connectez-vous pour répondre] (retour sur la même page après la connexion) ; compte non vérifié : « Confirmez votre adresse e-mail pour répondre. » ; avis supprimé : pas de réponse directe, seulement aux réponses déjà là.
- Zone de texte « Votre réponse » (compteur « 0 / 1000 », aide « Visible par tous, avec votre prénom et l'initiale de votre nom. ») + [Publier] [Annuler] ; refus en bandeau rouge sous la zone (ex. « Votre réponse contient des mots injurieux. Veuillez modifier votre texte avant de le publier. »).
- Réponse supprimée qui a des réponses : « Réponse supprimée » en italique gris, ses réponses restent ; sans réponse, elle disparaît.

## Administration
- ~~« Avis signalés »~~ : onglet **retiré au lot 19.10** (plus de signalement des avis, décision de Raphael du 03/12/2026).
- **« Mots interdits (50) »** : « Une IA lit déjà chaque avis et chaque réponse. Cette liste est un filet de secours… » ; champ « Ajouter un mot » + [Ajouter] → « « abruti » ajouté à la liste. » (erreurs : « Un seul mot, d'au moins 2 lettres (sans espace). », « déjà dans la liste ») ; les mots en pastilles avec × → « « abruti » retiré de la liste. »

## Écrans : changements décidés le 03/12/2026
- **Construit au lot 19.10 (08/12/2026)** : fils de réponses sans limite avec [Afficher plus] ; modifier ou supprimer ses réponses ; « Avis supprimé » ; plus aucun bouton « Signaler » sur les avis ; nouveau message d'injure (voir plus haut).
- **Construit au lot 19.11 (08/12/2026)** : pastilles vertes positives « ✓ Répond rapidement », « ✓ Respecte ses rendez-vous », « ✓ Annule rarement » (composant `avis/PastillesComportement.vue`) sur la page d'un prestataire, la page publique d'un client et la ligne d'un rendez-vous côté prestataire ; pas encore sur les cartes de « Trouver ».
