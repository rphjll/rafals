# Page publique d'un prestataire — Interface

> **Changé le 12/12/2026 (audit des 70 points, `.doc/AUDIT-2026-12-12.md`)** 🔎 à vérifier par Raphael :
> - Pas de réservation possible : une phrase dit pourquoi, au lieu d'un bouton absent sans explication.
> - Page introuvable : titre, phrase et boutons pour repartir.
> - Pied de page : « Le téléphone et l'adresse exacte sont donnés après une réservation. » seulement si le téléphone n'est pas déjà montré.
> - Les chiffres à zéro (avis, abonnés) ne sont plus mis en avant. Visiteur : un seul lien « Connectez-vous pour répondre à un avis », sous la liste.
> - Fenêtre « Réserver » : onglets Matin / Après-midi / Soir, heures rondes et demies d'abord, [Plus d'heures] pour les autres ; prix et heure choisie toujours visibles au-dessus des boutons ; jours « libre » / « pas libre » (avant : « complet »).

> **Changé le 11/12/2026** (chargement, choix de Raphael, `CHARTE-VISUELLE.md` § Chargement) : pendant le chargement de la page, les 3 points qui sautent au milieu (avant : page vide).

> **Changé le 26/11/2026 (réservation directe, maquette `maquette-reservation-directe.html` validée par Raphael)** : sous les chiffres, la pastille « ⚡ Immédiat » (jaune) ou « Sur demande » (bleue) et une phrase (« Votre rendez-vous est confirmé dès que vous réservez. » / « Karim accepte chaque réservation, en 24 h au plus. »), puis **[📅 Réserver]** en bouton principal ; [Écrire à Karim] devient blanc bordé, [Demander un devis] ne change pas. Seulement si un de ses métiers est réservable (prix de l'heure + semaine type). [Réserver] ouvre la fenêtre « Réserver Karim » (`components/rendez-vous/FenetreReserver.vue`) : pastille, métier (si plusieurs), durée (1 h à 4 h), 14 jours (les jours complets grisés, « 6 libres »), heures libres rangées Matin / Après-midi / Soir, « Chez moi / Chez Karim », adresse du client (`CarteAdresse`, ajout possible sur place), « Sur place / Par carte maintenant », total « 2 h × 55 €/h — 110 € », [Annuler] [⚡ Réserver] ou [Envoyer la demande] (verrouillé tant qu'aucune heure n'est choisie). Après : « ✓ C'est réservé… » ou « Demande envoyée à Karim. Il a jusqu'au … » et [Voir mes rendez-vous]. Par carte : la page de paiement de Stripe. Pas connecté : connexion, puis retour sur la fiche.

## Depuis le 10/11/2026 : identique à la grande maquette (lots 14.5 et 14.6)

Demande de Raphael, mot pour mot : « je veux que ca soit exactement pareil que la maquette et tu fais l'agenda pareil que la maquette ». Maquette : `.doc/ihm/maquette-site-complet.html`. Les styles de la maquette sont recopiés dans `frontend/src/style.css` ; les sections plus bas décrivent le fonctionnement, qui ne change pas sauf mention ici.

- Classes exactes de la maquette : bande de couleur, photo de 116 px posée dessus (ou la 1re lettre sur une couleur), nom + « SIRET vérifié » ou « Particulier, non professionnel », métiers, lieu, 3 chiffres (note → descend aux avis, photos, abonnés), **[Écrire à Karim] [♡ S'abonner]** puis [Demander un devis] ; « À propos » ; « Son travail en photos » ; « Avis » (la note en grand à gauche, les avis à droite : rond, nom, étoiles, texte, mois) ; en bas « Le téléphone et l'adresse sont donnés après une réservation. » et « Signaler ce prestataire… » en lien discret.
- Prix de l'heure (11/11/2026) : le chiffre du milieu devient « 45 € / de l'heure » quand le métier principal a un prix (sinon le nombre de photos) ; après « aussi », « Plombier (50 €/h) ».
- Sa propre page : bandeau orange pâle « Voici votre page, telle que les clients la voient. [Modifier] ».


> **Changé le 22/10/2026** (demande de Raphael : « fait en sort que le site resemble a ce que t'a fais dans la maquette », maquette https://claude.ai/artifact/Qix7D7jo4vJ9kpWotB59Q2, `.doc/ihm/maquette-site-complet.html`) : nom un peu plus grand (30 à 46 px), note « ★ 4,8 · 23 avis » en 17 px, le lieu (« Part de Pessac, se déplace jusqu'à 20 km ») précédé d'un repère et en gras, présentation en 17 px ; dans « Avis », la note en très grand (56 px) et les étoiles en 22 px. Le rond des initiales (quand il n'y a pas de photo) prend une teinte propre au nom, la même partout (composant `AppInitiales`, ex. « Marie D. » toujours dans la même couleur) ; avant : toujours vert clair.

> **Changé le 21/10/2026** (abonnements, `RM-ABONNEMENTS-IHM.md`) : sous les badges, [S'abonner] / [Abonné ✓] et « 12 abonnés » (« Aucun abonné pour l'instant » s'il n'y en a pas). Sur sa propre page, seulement le nombre.

> **Changé le 09/10/2026** (lot 9.3) : dans la carte « Besoin de Karim ? », sous [Écrire à Karim], un bouton secondaire **[Demander un devis]**, actif seulement si le prestataire a un SIRET vérifié ; sinon (15/10/2026) il reste visible, **verrouillé 🔒** : « Ce prestataire n'a pas de SIRET vérifié : il ne fait pas de devis. Écrivez-lui pour vous mettre d'accord. » Pas connecté → page de connexion puis retour. Il ouvre la fenêtre « Demander un devis à Karim » (`RM-DEVIS-IHM.md`) ; après l'envoi : « Demande envoyée : Karim vous répond par un devis. » et la page « Mes devis ». La phrase du bas devient « Son téléphone et son adresse vous sont donnés après un rendez-vous. »

> Fichiers : `frontend/src/pages/PrestatairePage.vue`, `frontend/src/components/prestataire/AvatarPrestataire.vue`. Construit au lot 4.2 (30/09/2026). Règles : `RM-RECHERCHE.md` (précisions du lot 4.1). Maquette : `maquette-lot-4.2-recherche.html` (écran 3).

## Présentation depuis le 10/11/2026 (grande maquette, lot 14.3) — remplace le paragraphe suivant
- Une colonne centrée de 720 px. En haut, **une grande carte** : bande de couleur verte (120 px), la grande photo ronde (ou les initiales) posée à cheval dessus avec un anneau blanc, puis centrés : le nom avec « SIRET vérifié » (ou « Particulier, non professionnel ») et « Nouveau sur rafals » sans avis ; « **Plombier** · aussi Électricien » ; le lieu (📍) ; **3 chiffres** dans un cadre : « ★ 4,8 / 27 avis » (un clic descend aux avis), « 8 photos », « 12 abonnés ».
- Pour un client (pas sur sa propre page), sous les chiffres : **[Écrire à Karim]** (principal, toute la largeur), puis côte à côte [Demander un devis] (ou 🔒) et [S'abonner] / [Abonné ✓]. La carte foncée « Besoin de Karim ? » à droite est retirée.
- Dessous : « À propos » (la présentation), « Son travail en photos » (grille carrée de 3 colonnes), « Avis » (la note en très grand dans un cadre vert clair, puis les avis), la phrase « Son téléphone et son adresse vous sont donnés après un rendez-vous. », [Signaler ce prestataire…].
- Pas recopié de la maquette : les « Prochains créneaux libres » (la réservation directe a été retirée le 04/10/2026 ; on prend rendez-vous par une proposition).

## Présentation depuis le 07/10/2026 (style « chaleureux »)
Ce que fait la page ne change pas ; pour la présentation, ce paragraphe remplace le début de « Page `/prestataires/12` » ci-dessous.
- La page prend toute la largeur (1080 px) au lieu de 880 px.
- **En haut, deux colonnes sur ordinateur** : à gauche la photo de profil ronde (ou les initiales), le nom en très grand, « ★ 4,8 · 23 avis », les badges « Nouveau sur rafals » / « SIRET vérifié », puis le métier, la ville et la distance, l'alerte des absences, la présentation. À droite, une **carte vert foncé « Besoin de Karim ? »** (340 px) avec le bouton orange [Écrire à Karim] sur toute la largeur et la phrase « Son téléphone et son adresse vous sont donnés après une réservation. » ; elle reste visible quand on fait défiler. Sur téléphone, elle vient juste sous la présentation. Sur sa propre page, pas de carte.
- Dessous, sur toute la largeur : « Avis » (note en très grand), puis [Signaler ce prestataire…].
- Pas encore fait : les photos du prestataire en grand (elles n'existent pas encore dans la base : prévues au niveau 9).

## « Son travail en photos » (ajouté le 07/10/2026)
Entre la présentation et « Avis », seulement s'il a au moins une photo : une grille de vignettes 4/3 (160 px au moins), dans l'ordre choisi par le prestataire ; un clic ouvre la photo en grand dans un nouvel onglet. Les photos s'ajoutent depuis « Mon profil » (`RM-PROPOSER-IHM.md`).

## Page `/prestataires/12`
Ouverte à tous, même sans compte. Visible seulement si l'activité du prestataire est active (sinon « Ce prestataire n'existe pas. ») ; son auteur la voit toujours. On y arrive depuis les résultats de recherche ou le nom du prestataire sur la page d'une annonce.

1. [‹ Retour] : la page d'avant (les résultats) ; ouverte directement par un lien : la recherche.
2. (auteur) bandeau orange « Votre page, telle que les clients la voient. » + lien « Mon activité ».
3. Carte du profil : grande photo ronde (ou initiales) ; nom + badge vert « SIRET vérifié » ; « ★ 4,5 (8 avis) » ou badge « Nouveau sur rafals » ; « Plombier · aussi Électricien » (métiers exercés) ; le lieu des services, selon le profil (lot 9.1, 08/10/2026 ; texte dans `outils/prestataires.ts`) : « Part de Pessac, se déplace jusqu'à 20 km » (chez le client), « Vous reçoit à Pessac (adresse donnée après un rendez-vous) » (chez lui), ou « Part de Pessac, se déplace jusqu'à 20 km, ou vous reçoit à Pessac » (les deux) ; (lot 19.11, à la place de l'ancien bandeau orange des absences) sous la carte du profil, les pastilles vertes positives s'il y en a : « ✓ Répond rapidement », « ✓ Respecte ses rendez-vous », « ✓ Annule rarement » ; présentation.
4. ~~Carte « Ses annonces »~~ **retirée le 08/10/2026** (Raphael : « sur le profil je ne comprend pas ce que c'est ses annoces du coup » ; les annonces sont retirées, `RM-PRESTATAIRES.md` § « Sans annonces »). La page d'une annonce existe encore par son adresse `/annonces/12` jusqu'au lot 9.3.
5. Carte « Avis » (lot 4.8) : voir `RM-AVIS-IHM.md`.
6. « Le téléphone et l'adresse sont donnés après une réservation. » — jamais de téléphone, de mail ni de rue sur cette page.

## « Contact » (lot 19.15, 08/12/2026)
Sous les pastilles, seulement si le prestataire l'a choisi (« Paramètres › Mes coordonnées ») : section « Contact », une carte avec « 📞 06 12 34 56 78 » (lien qui ouvre l'appel sur un téléphone) et / ou « ✉ karim@… » (lien qui ouvre la messagerie). Rien choisi : pas de section.

## [Signaler ce prestataire…] (lot 6.4, 04/10/2026)
En bas de la page, à droite (absent sur son propre profil) : voir `RM-SIGNALEMENTS-IHM.md`.

## [Écrire à Karim] (ajouté le 07/10/2026, lot 8.2)
Sous la présentation, un bouton principal **[Écrire à Karim]** (le prénom du nom affiché), absent sur sa propre page. Il ouvre la conversation avec ce prestataire dans « Messages » (`RM-MESSAGES-IHM.md`), ou la retrouve si elle existe déjà. Pas connecté → page de connexion. Refus de la règle (ex. « Ce prestataire n'est pas joignable en ce moment. ») : bandeau rouge sous le bouton.

## Étiquette « Particulier, non professionnel » (ajoutée le 12/10/2026, lot 11.2)
À côté du nom : badge vert « SIRET vérifié », ou sinon badge orange « Particulier, non professionnel » (règle 6 de `RM-PRESTATAIRES.md` § « Limites d'un prestataire sans SIRET »).

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Téléphone et e-mail affichés seulement si le prestataire l'a choisi (`RM-PRESTATAIRES.md`, 03/12/2026).
- Avis en fils de réponses, sans « Signaler » ; pastilles positives ; réduction avec prix barré.
- Une fiche par établissement pour une entreprise à plusieurs agences.
- [Écrire à …] (conversation libre) remplacé par une demande directe : forme À ÉTUDIER.

## Métiers d'un non-pro et faux diplôme (10/12/2026)
- Sans SIRET vérifié, chaque métier s'affiche avec sa parenthèse : « Plombier (petits dépannages) », « Coiffeur / Coiffeuse (diplômé) » ; un métier libre garde son nom seul (« Jardinier »). Même chose sur les cartes de « Trouver ».
- Pour un client connecté, sous le pied de page : [Signaler un faux diplôme : Coiffeur / Coiffeuse (diplômé)] pour chaque métier à diplôme. Fenêtre « Signaler un faux diplôme » : « Vous pensez que Sarah Martin n'a pas le diplôme de « … » ? Après 3 clients qui le signalent, son diplôme est retiré. » [Annuler] [Signaler] → « Merci : votre signalement est enregistré. » Sans rendez-vous avec lui : « Seul un client qui a eu un rendez-vous avec ce prestataire peut signaler son diplôme. » (`prestataire/SignalerDiplome.vue`).

## Client invité et Google (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Ouverte par le lien d'invitation (`?invitation=1`), à la place de [Retour] : bandeau orangé « Léa vous a envoyé sa page : réservez ou posez une question ici. » (+ « Créer un compte est gratuit. » sans compte).
- Onglet : « Karim Benali, Électricien à Pessac | rafals » ; résumé et données pour Google : `RM-RECHERCHE.md`, « Référencement ».

## Après [Réserver] (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Fenêtre « Réserver Karim », une fois la réservation faite (sans carte bancaire) : bouton principal **[Voir dans Messages]** (ouvre la conversation avec Karim, où la réservation est écrite), puis [Voir mes rendez-vous] en secondaire. Par carte : comme avant (page de paiement de Stripe).

## Réductions (lot 18.4, 11/12/2026)
- Sous la ville : une pastille verte par réduction en cours, « 🏷️ −20 % · jusqu'au 31/12 » (précédée du métier s'il en a plusieurs). Le prix de l'heure du 1er métier est barré, suivi du prix réduit.
- Fenêtre « Réserver » : sous « 2 h × 55,00 €/h », la pastille de la réduction ; à droite, ~~110,00 €~~ **88,00 €**.
