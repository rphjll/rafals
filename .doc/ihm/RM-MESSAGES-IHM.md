# Messages — Interface

> **Changé le 12/12/2026 (audit des 70 points, `.doc/AUDIT-2026-12-12.md`)** 🔎 à vérifier par Raphael :
> - Les messages tout prêts s'affichent en entier sur téléphone. Visiteur : la page mène à « Se connecter », puis revient ici.
> - Carte de réservation : icône agenda à la place de 📅.

> **Changé le 11/12/2026** (chargement, choix de Raphael, `CHARTE-VISUELLE.md` § Chargement) : pendant le chargement de la liste des conversations, 5 lignes grises qui brillent (avant : rien).

> **Changé le 08/12/2026 (lot 19.2)** — Raphael, mot pour mot : « non je ne veux plus de messagerie a text libre et le mini onglet notif que tu m'a mis je veux que ca soit un sous onglet de la messagerie ».
> - **/messages** : titre « Messages », puis deux sous-onglets **[Conversations]** et **[Notifications]**, chacun avec son compteur orange (`AppOnglets`, `?onglet=notifications`). « Conversations » : la liste d'avant. « Notifications » : `RM-NOTIFICATIONS-IHM.md`.
> - **/messages/12** : **plus de barre d'écriture ni de photo**. À la place, un bouton **[Envoyer un message]** ; un clic ouvre une carte de boutons : les messages tout faits que je peux envoyer ici (liste dans `RM-MESSAGERIE.md` § « Lot 19.2 »). Ex. côté cliente : [Pouvez-vous me donner votre contact pour que l'on puisse communiquer ?] [Êtes-vous disponible dans les prochains jours ?] [Vous déplacez-vous jusqu'à chez moi ?] [Pouvez-vous me faire un devis ?] [Ce créneau ne me convient pas…] [Merci !] [Bien reçu, merci.] ; après un rendez-vous, aussi [Je suis en route.] et [J'aurai un peu de retard…]. Un clic envoie ; la carte se ferme ; le bouton devient [Fermer la liste] quand elle est ouverte.
> - **Une question de l'autre** : sous sa bulle, les réponses en petits boutons (ex. [Voici mon téléphone.] [Voici mon e-mail.] [Je préfère ne pas donner mes coordonnées pour l'instant.]). Une fois répondu, les boutons disparaissent et la bulle de la question porte « Répondu ».
> - **Coordonnée donnée** : sous « Voici mon téléphone. », le numéro en lien qui appelle (« 06 12 34 56 78 », `tel:`) ou l'e-mail en lien qui écrit (`mailto:`), pendant 3 mois ; ensuite le lien disparaît.
> - Erreurs sous le bouton, ex. « Vous avez déjà posé cette question : attendez la réponse. », « Ajoutez d'abord votre numéro dans « Mon profil › Mes informations », ou donnez votre e-mail. »
> - Phrase en bas : « Pour discuter librement, demandez son contact : rafals ne transmet que des messages tout faits. »
> - Les **anciens messages libres** restent affichés (coordonnées masquées avant un rendez-vous, comme avant) ; supprimer un de ses messages (clic droit / appui long) marche toujours, aussi pour un message tout fait.
> - Page publique d'un prestataire : [Écrire à Léa] devient **[Poser une question à Léa]**.

> **Changé le 26/11/2026 (lot 16.3)** : la fenêtre « Faire une proposition » arrive avec **« Prix (€) » et « Durée » déjà remplis** par la dernière proposition du prestataire pour le même métier (celui de la demande choisie, ou le métier choisi s'il n'y a pas de demande). Ex. Emma, promenade de chien : « 15 » et « 1 h » ; elle choisit le jour et l'heure. Tout reste modifiable. Changer de demande ou de métier remplit de nouveau, sauf si le prestataire a déjà tapé son propre prix. Jamais fait de proposition pour ce métier : rien de rempli (« 1 h » par défaut, comme avant).

> **Changé le 26/11/2026** : supprimer un de mes messages (demande de Raphael : « ajoute une option pour supr le message envoyé sur ordi clic droit puis supr et sur tel clic long puis supr »). Sur **ordinateur**, clic droit sur une de mes bulles ; sur **téléphone**, appui long (une demi-seconde, le doigt immobile ; un doigt qui glisse fait défiler le fil). Un petit menu blanc s'ouvre là où l'on a appuyé, avec une seule ligne rouge « Supprimer » ; il se ferme au clic ailleurs, avec Échap ou quand le fil défile. « Supprimer » ouvre la fenêtre « Supprimer ce message pour vous deux ? » : « Marie D. verra « Message supprimé » à sa place. On ne peut pas le faire revenir. » [Supprimer] (rouge) [Annuler] → message « Message supprimé. ». La bulle devient alors, chez les deux, transparente à bord gris en pointillés, texte gris en italique « Message supprimé », sans photo ; l'aperçu de la liste dit aussi « Message supprimé ». Pas de menu sur les bulles de l'autre, les lignes de rafals, les cartes de proposition, ni sur un message déjà supprimé. Avant : aucun moyen de retirer un message. Règle : `RM-MESSAGERIE.md` § « Supprimer un message ».

> **Changé le 26/11/2026** : Page vide (26/11/2026, demande de Raphael : « 6 fait le mtn ») : un titre, une phrase au plus, et le bouton de ce qu'il y a à faire (composant `components/ui/AppVide.vue`). Aucune conversation : client [Publier une demande], prestataire [Voir les demandes] (la phrase « Publiez une demande, ou répondez… » est retirée).

> **Changé le 25/11/2026** : venu de [Faire une proposition] sur une demande (`?proposition=1`), le prestataire arrive dans la conversation avec la fenêtre « Faire une proposition » déjà ouverte ; l'adresse se nettoie aussitôt (un rechargement ne la rouvre pas).

## Depuis le 10/11/2026 : identique à la grande maquette (lots 14.5 et 14.6)

Demande de Raphael, mot pour mot : « je veux que ca soit exactement pareil que la maquette et tu fais l'agenda pareil que la maquette ». Maquette : `.doc/ihm/maquette-site-complet.html`. Les styles de la maquette sont recopiés dans `frontend/src/style.css` ; les sections plus bas décrivent le fonctionnement, qui ne change pas sauf mention ici.

- **/messages** : « Messages », « 2 conversations non lues. » (ou « Tout est lu. »), puis une ligne par personne : rond, nom, dernier message, point orange si non lu, jour du dernier message.
- **/messages/12** : une page à part (plus de liste à gauche) : « ‹ Messages », rond et nom (+ note et [Voir les avis]), [Plus…] (Signaler, Bloquer) ; la demande rappelée en pointillés ; les **bulles** (les miennes en vert à droite) ; en bas, la **barre d'écriture collée** : [photo] « Écrire à Julie… » [envoyer] ; dessous [Faire une proposition…] pour un prestataire.


> **Changé le 22/10/2026** (demande de Raphael : « fait en sort que le site resemble a ce que t'a fais dans la maquette », maquette https://claude.ai/artifact/Qix7D7jo4vJ9kpWotB59Q2, `.doc/ihm/maquette-site-complet.html`) : la ligne « Demande : Fuite sous l'évier · Pessac… » en haut du fil a un bord en pointillés (avant : fond gris) ; la conversation ouverte est surlignée en vert clair dans la liste (avant : gris) ; le rond des initiales (quand il n'y a pas de photo) prend une teinte propre au nom, la même partout (composant `AppInitiales`, ex. « Marie D. » toujours dans la même couleur) ; avant : toujours vert clair.

> Fichiers : `frontend/src/pages/MessagesPage.vue`, `frontend/src/components/messagerie/CarteProposition.vue`, `frontend/src/components/messagerie/FenetreProposition.vue`, `frontend/src/composables/useNonLus.ts`, `frontend/src/outils/messagerie.ts`. Construit le 07/10/2026 (lots 8.2 et 8.4), d'après la maquette validée `maquette-niveau-8-demandes.html`. Règles : `RM-MESSAGERIE.md`, `RM-DEMANDES.md`.

## Où
Entrée « Messages » de l'en-tête (seulement connecté), avec un **compteur rouge** : le nombre de conversations qui ont du nouveau. Il est relu toutes les minutes et à chaque ouverture d'une conversation. Contenu centré, 760 px au plus.

Pas connecté : titre « Messages », bandeau gris « Connectez-vous pour lire vos messages. », bouton [Se connecter].

## Présentation depuis le 07/10/2026 (style « chaleureux »)
Ce que fait la page ne change pas ; ce paragraphe remplace, pour la présentation, ce qui est écrit dans « Liste » et « Conversation » ci-dessous.
- **Ordinateur** : une seule grande carte blanche. À gauche (300 px) la liste des conversations, toujours visible ; à droite le fil de la conversation ouverte. Sur `/messages` (aucun fil ouvert), la partie droite dit « Choisissez une conversation dans la liste. Une seule conversation par personne : tous vos échanges au même endroit. »
- **Téléphone** : la liste seule sur `/messages` ; le fil seul sur `/messages/12`, avec un rond [‹] en haut à gauche pour revenir à la liste.
- **Une ligne de la liste** : rond vert clair avec les initiales (« KB »), le nom, l'aperçu du dernier message, la date en petit, la pastille rouge des non lus à droite ; la conversation ouverte a un fond gris clair.
- **Haut du fil** : initiales, nom, et le bouton [Plus…] qui montre ou cache [Signaler…] et [Bloquer…] (ou [Débloquer]) ; ils ne sont plus affichés en permanence.
- **Bulles** : les miennes à droite, vertes à texte blanc ; celles de l'autre à gauche, gris clair ; coins très ronds.
- **Pour écrire, une seule ligne** : un rond avec un appareil photo (« Joindre une photo (0 / 5) », caché à 5 photos), la zone de texte (une ligne, qui s'agrandit à la main), un rond vert avec une flèche pour envoyer. Ces deux ronds sont les seuls boutons du site sans texte ; leur nom est lu à voix haute. Pour un prestataire, dessous : bouton orange [Faire une proposition…].
- **Carte d'une proposition en attente** : fond vert clair, le jour et l'heure en gras à gauche, le prix dans une pastille verte à droite. Répondue ou retirée : fond gris clair, estompée.
- La liste est relue après chaque lecture du fil (toutes les 15 secondes).

## Liste (`/messages`)
1. Titre « Messages », puis « Une seule conversation par personne : tous vos échanges au même endroit. »
2. Un cadre, une ligne par conversation, la plus récente en haut. Chaque ligne est cliquable en entier → `/messages/12`.
   - À gauche : le nom en gras (« Karim Benali » pour le client, « Marie D. » pour le prestataire), une pastille rouge avec le nombre de messages non lus, un badge gris « bloquée » si elle l'est ; dessous, le dernier message sur une ligne (coupé par « … »).
   - À droite : « 07/10/2026 à 11 h 40 › ».
3. Liste vide : « Aucune conversation. Publiez une demande sur l'accueil, ou répondez à une demande si vous proposez vos services. »

## Conversation (`/messages/12`)
**Ordre des éléments :**
1. Ligne de boutons : à gauche [‹ Messages] ; à droite [Signaler…] et [Bloquer…] (rouge). Conversation bloquée par moi : [Débloquer] à la place de [Bloquer…] ; bloquée par l'autre : aucun des deux.
2. Un cadre blanc :
   1. Le nom de l'autre personne, en titre.
   2. Une ligne en pointillés par demande dont on parle : « Demande : **Fuite sous l'évier** · Pessac · Dès que possible · budget 40 € ».
   3. **Le fil**, du plus ancien au plus récent ; il se relit tout seul toutes les 15 secondes et descend au dernier message.
      - Mes messages : bulle verte à droite ; ceux de l'autre : bulle grise à gauche. Sous le texte : les photos en vignettes de 96 px (clic → la photo en grand), puis « 07/10/2026 à 11 h 40 · lu » (ou « envoyé ») sur les miens.
      - Lignes de rafals : petit texte gris centré (ex. « Karim Benali a répondu à la demande « Fuite sous l'évier ». », « Essai D. a choisi un autre prestataire… »). Celles qu'une carte de proposition montre déjà ne sont pas répétées.
      - **Cartes de proposition** (voir plus bas), à leur place dans le temps.
      - Fil vide : « Aucun message pour l'instant : écrivez le premier. »
   4. Zone pour écrire : « Votre message » (2000 caractères au plus), les photos choisies en pastilles avec ×, puis les boutons [Envoyer], [Joindre une photo (0 / 5)] et, **pour le prestataire seulement**, [Faire une proposition…]. Message refusé (injure, trop long…) : bandeau rouge au-dessus des boutons, le texte reste.
      - Conversation bloquée : à la place, bandeau gris « Conversation bloquée : plus aucun message ne passe. »
   5. Tant qu'il n'y a pas de rendez-vous entre les deux : « Téléphone et mail sont masqués dans les messages tant qu'il n'y a pas de rendez-vous entre vous. »

**Fenêtres :**
- [Bloquer…] → « Bloquer cette personne ? Plus aucun message ne passera, dans les deux sens. Les rendez-vous déjà pris restent. » [Bloquer] [Annuler] → message « Personne bloquée : plus aucun message ne passe. »
- [Signaler…] → fenêtre à un texte (« Que se passe-t-il ? », 10 à 1000 caractères) → « Conversation signalée : l'administrateur va regarder. »

## Carte d'une proposition
Bord vert tant qu'elle attend une réponse, grisée ensuite. De haut en bas :
1. « Proposition de Karim Benali · « Fuite sous l'évier » » (le prestataire lit « Votre proposition ») et, à droite, un badge : en attente (orange), prix en négociation (orange), acceptée (vert), refusée (rouge), retirée / remplacée / non retenue / expirée (gris).
2. Le prix en grand : « 60,00 € ».
3. « 12/10/2026 à 8 h 30 · 1 h · chez vous » (le prestataire lit « chez le client »).
4. « Paiement : carte ou espèces ».
5. **Le client, proposition en attente** : [Accepter 60,00 € · 12/10/2026 à 8 h 30] · [Négocier le prix] · [Refuser] (rouge), dans cet ordre.
   - [Accepter…] ouvre « Confirmer le rendez-vous » : le rappel, « Comment payez-vous ? » (Espèces, le jour même / Carte, maintenant ; un mode impossible est verrouillé 🔒 avec la raison), puis le même bouton [Accepter 60,00 € · …]. Espèces → message « Rendez-vous confirmé · 12/10/2026 à 8 h 30 ». Carte → la page de paiement de Stripe.
   - [Négocier le prix] ouvre « Votre prix (€) » → [Proposer ce prix]. Tant que le prestataire n'a pas répondu, le bouton est verrouillé 🔒 : « Vous avez déjà proposé 50,00 € : attendez la réponse de Karim Benali. »
   - [Refuser] agit tout de suite, sans raison à donner.
6. **Prix proposé par le client** (encadré orange dans la carte) : « Prix proposé par Marie D. : **50,00 €** au lieu de 60,00 €. Le jour, l'heure et le reste ne changent pas. » Le prestataire a [Accepter 50,00 €] et [Refuser ce prix] ; le client lit « En attente de la réponse de Karim Benali. »
7. **Le prestataire, proposition en attente** : [Retirer ma proposition] (rouge).
8. Proposition acceptée : [Voir le rendez-vous] → « Mes réservations » (client) ou « Mon agenda » (prestataire).
9. Une action refusée (ex. « Vous avez déjà un rendez-vous à cette heure-là… ») : bandeau rouge dans la carte, ou dans la fenêtre si elle est ouverte.

## Fenêtre « Faire une proposition » (prestataire)
1. « Pour quelle demande ? * » : les demandes encore ouvertes auxquelles il a répondu dans cette conversation. **S'il n'y en a pas** (le client a écrit en premier) : « Pour quel métier ? * » (ses métiers) et deux cases collées « Chez le client | Chez moi ».
2. Sur deux colonnes : « Prix (€) * », « Durée * » (30 min, 45 min, 1 h, 1 h 30, 2 h, 3 h, 4 h), « Jour * », « Heure de début * ».
3. « Paiement accepté * » : deux cases à cocher, « Espèces, le jour même » (cochée au départ) et « Carte sur rafals ». Depuis le 15/10/2026, cette case est **verrouillée 🔒** avec la raison dessous : sans SIRET vérifié « Le paiement par carte demande un SIRET vérifié : créez votre auto-entreprise depuis « Mes démarches ». », ou, avec SIRET mais paiement par carte pas encore activé, « Activez d'abord le paiement par carte dans « Mon profil ». »
4. « Si Marie D. accepte, un rendez-vous confirmé est créé dans votre agenda, même hors de votre semaine type. Par carte : 5 % pour rafals, versement 48 h après. »
5. [Fermer] · [Envoyer la proposition] → message « Proposition envoyée à Marie D. » ; refus de la règle en bandeau rouge dans la fenêtre.

## Pas encore fait
- Un devis à la place d'une proposition simple (niveau 9).

## Proposition d'un prestataire sans SIRET (ajouté le 12/10/2026, lot 11.2)
- Sous la première ligne de la carte : badge orange « Particulier, non professionnel », chez le client comme chez le prestataire.
- Dans la fenêtre « Confirmer le rendez-vous », au-dessus de « Comment payez-vous ? » : bandeau orange « Emma Leroy est un particulier, pas un professionnel. Pas de facture, pas de garantie, pas d'assurance professionnelle. »
- Refus à l'acceptation, en bandeau rouge dans la fenêtre : « Emma Leroy a atteint la limite des particuliers : cette proposition ne peut plus être acceptée. » (Le message « limite du mois (2 rendez-vous sans SIRET) » n'existe plus depuis le 25/11/2026.)
- Refus à l'envoi d'une proposition, dans la fenêtre « Faire une proposition » : « Sans SIRET, une proposition ne peut pas dépasser 100,00 €… ».

## Notes et carte « Rendez-vous passé » (ajoutées le 12/10/2026, lot 8.6)
Sous le nom, en haut du fil : « 4,8 ★ · 6 avis » et le lien « Voir les avis ». Dans le fil : la carte « Rendez-vous passé · … — Comment ça s'est passé avec Marie D. ? [Noter Marie D.] · encore 25 jours ». Détail : `RM-AVIS-CLIENTS-IHM.md`.

## Écrans : changements décidés le 03/12/2026 (CONSTRUITS au lot 19.2 le 08/12/2026, voir plus haut)
- Plus de texte libre ni de photos envoyés par les utilisateurs : la Messagerie ne contient que les étapes de la demande et de la réservation, avec des messages préprogrammés (contenu À ÉTUDIER avec Claude) (`RM-MESSAGERIE.md`, 03/12/2026).
- Deux onglets : « Messagerie » et « Notifications » (`RM-NOTIFICATIONS.md`).
- Le champ de saisie, l'envoi de photos et « Supprimer un message » (DÉJÀ DÉVELOPPÉS) deviennent sans objet : à retirer par un futur lot.

## Case du client avant d'accepter un non-pro (10/12/2026)
Dans « Confirmer le rendez-vous », si le prestataire n'a pas de SIRET vérifié : la case « J'ai compris que Emma Leroy n'est pas un professionnel : pas de facture, pas de garantie, pas d'assurance professionnelle. Je le choisis en connaissance de cause, et rafals n'est pas responsable de la prestation. », au-dessus du choix du paiement. Tant qu'elle n'est pas cochée, le bouton [Accepter 15,00 € · …] est grisé avec 🔒 « Cochez d'abord la case. ». Le métier de la proposition s'affiche avec sa parenthèse : « Plombier (petits dépannages) » (`messagerie/CarteProposition.vue`, règle `RM-METIERS-SANS-SIRET.md`).

## Profil de l'autre personne en haut d'une conversation (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Demande de Raphael : « quand on clique sur le profil en haut, eh bien, ça nous emmène sur sa page de profil ».
- La photo (initiales), le nom et la ligne dessous forment un seul lien, avec une petite flèche › après le nom et « Voir le profil » (précédé de la note s'il y a des avis : « ★ 4,8 · 12 avis · Voir le profil »). Au survol, le lien pâlit un peu.
- Un client ouvre la page publique du prestataire (`/prestataires/12`) ; un prestataire ouvre la page publique du client (`/clients/34/avis` : « Marie D. », membre depuis, note et avis). L'ancien lien « Voir les avis » est remplacé par ce lien.

## Réservations dans la conversation (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Carte « 📅 Réservation de Marion · Ménage » (prestataire) ou « 📅 Votre réservation · Ménage » (client), même mise en page qu'une proposition : badge (en attente, confirmé, refusé, sans réponse, annulé…), « mardi 01/12/2026 à 14 h 00 · 2 h · chez le client », prix en pastille, « Paiement : espèces, le jour même » ou « carte, déjà payé », motif d'un refus.
- En attente, prestataire : [Accepter] et [Refuser…] (fenêtre « Refuser cette réservation ? », motif facultatif, ex. « Je suis déjà pris ce jour-là. ») et « Répondez avant le lundi 30/11 à 18 h 00. » ; client : « En attente de la réponse de Karim, au plus tard le … ».
- Les lignes « Réservation demandée / confirmée / acceptée / refusée / expirée » ne sont pas répétées dans le fil (la carte les montre) ; elles servent d'aperçu dans la liste.
- Client, sous [Envoyer un message] : **[📅 Réserver Karim…]** (couleur accent) si Karim est réservable ; ouvre la fenêtre « Réserver Karim ». Après l'envoi : fenêtre fermée, message « Réservation confirmée. » ou « Demande envoyée : Karim doit l'accepter. », la carte apparaît.

## Proposition du client et contre-proposition (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Client, sous [Envoyer un message] : toujours un bouton. Prestataire non réservable → **[📅 Proposer un rendez-vous…]** ; réservable → [📅 Réserver Karim…] puis le lien secondaire « Proposer un autre jour ou un autre prix… ».
- Fenêtre « Proposer un rendez-vous à Karim » : phrase « Choisissez le jour, l'heure et votre prix. Karim accepte, refuse ou vous propose un autre prix. », puis « Pour quel métier ? » (s'il en a plusieurs), Jour, Heure de début, Durée, « Votre prix (€) » (pré-rempli si Karim a un prix de l'heure, sinon vide, ex. 60), Où ?, Paiement, [Annuler] [Envoyer la proposition]. Après l'envoi : « Demande envoyée : Karim doit l'accepter. » et la carte apparaît dans le fil.
- Carte en attente, côté prestataire : [Accepter], [Refuser…] et le lien **[Proposer un autre prix…]** (ouvre « Faire une proposition » ; à l'envoi, la demande du client passe à « refusée » avec « Je vous propose un autre prix : voir ma proposition. »).

## Mon heure en gras, celle de l'autre dessous (lot 18.5, 11/12/2026)
- Sur les cartes de proposition et de réservation, le jour et l'heure restent en gras, à **mon** heure. Juste dessous, pas en gras, seulement si elle est différente : l'heure de la personne en face, ex. « 18 h 00 pour Karim B. (heure de La Réunion) », ou « vendredi 18/12 à 1 h 00 pour … » si ce n'est pas le même jour.
- La conversation reçoit `fuseau_autre` du serveur ; composant `components/ui/AppHeureAutre.vue`.
