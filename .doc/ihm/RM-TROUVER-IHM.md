# Trouver un prestataire — Interface

> **Changé le 12/12/2026 (audit des 70 points, `.doc/AUDIT-2026-12-12.md`)** 🔎 à vérifier par Raphael :
> - La ville déjà connue est reprise seule ; si elle manque, la recherche déjà tapée est rappelée.
> - Aucun résultat : phrase et bouton [Publier une demande].
> - Carte d'un prestataire : cœur en haut à droite, prix en bas à droite, nom et métier sur plusieurs lignes au lieu de « … » ; icônes au trait à la place des emojis.
> - Plan : les étiquettes trop proches se regroupent (« 4 prestataires », rayon de 115 px) ; bouton [Carte] / [Liste] avec icône sur téléphone.
> - Téléphone : [Carte] montre la carte sur tout l'écran (elle restait blanche) ; la légende est au-dessus du bouton [Liste].
> - Distance : la même partout (accueil, Trouver, page, Concurrents), calculée par `distance_visible` ; en dessous de 1 km : « moins de 1 km ».

> **Changé le 11/12/2026** (chargement, choix de Raphael, `CHARTE-VISUELLE.md` § Chargement) : les cartes grises qui brillent viennent de `AppSquelette` ; « Chargement… » sur la carte, « Recherche… » de [Me localiser] et « Chargement de la suite… » ont les 3 points qui sautent. Recherche par métier et par dossier (`ResultatsRecherche`, `RubriquesPrestataires`) : cartes grises au lieu de « Recherche… ».

> **Ajouté le 26/11/2026 (réservation directe)** : sur la carte d'un prestataire, à côté de « Disponible aujourd'hui », la pastille « ⚡ Immédiat » ou « Sur demande », seulement si le métier montré est réservable (`components/prestataire/PastilleReservation.vue`).

## Depuis le 08/12/2026 (3e version) : plus simple, façon Getaround — cette partie décrit l'écran d'aujourd'hui

Demande de Raphael, mot pour mot : « améliore moi la page trouver qui bug et qui n'est pas tres ouf fin c pas compréhensible et facile a manier les ronds on sais pas trop ce que c et on ne comprdnd pas trop la recherche […] fait un peu comme getarond pour les locations de voitures ». Ce qui suit remplace, quand ils se contredisent, les paragraphes de la 2e version plus bas.

**Ce qui « buggait » (corrigé).** Le plan « volait » (recul puis zoom) à chaque survol d'une carte de la liste : en faisant défiler la liste à la souris, il bougeait sans arrêt. Un 1er clic sur une carte déplaçait le plan, il fallait un 2e clic pour la fiche.

**Haut de la liste (collé pendant le défilement).** Une seule barre en deux parties : **« Quoi ? »** (« Plombier, ménage, un nom… » : filtre la liste, propose des métiers dès 2 lettres) et **« Où ? »** (le nom de la ville, ex. « Pessac » ; un clic ouvre « Autour de quelle ville ? »). Dessous : le bouton **[Filtres]** (« Filtres · 2 » quand 2 filtres sont choisis), puis les services en pastilles (« Tous les services », « Maison & travaux »…). [Filtres] ouvre un panneau de 4 questions, réponses en boutons, effet immédiat : « À quelle distance ? » (Peu importe, 2, 5, 10, 20, 50 km), « Qui ? » (Tout le monde, Professionnels, Particuliers), « Note minimale » (Peu importe, 3 ★ et +, 4 ★ et +, 4,5 ★ et +), « Disponible quand ? » (Peu importe, Aujourd'hui, Cette semaine) ; en bas [Tout effacer] et [Voir les 12 prestataires] (ferme le panneau). Les étiquettes de filtres avec × sont retirées.

**Titre.** « 32 prestataires autour de Pessac » (ou « … dans la zone de la carte » + [Revoir tout Pessac]), et à droite **Trier** (Plus proche, Mieux noté, Plus d'avis, Plus récent).

**Carte d'un prestataire.** Photo ronde (ou initiale) ; nom et cœur (= s'abonner) ; métier en vert ; « ★ 4,8 (23 avis) · Pessac · 1,2 km » (ou « Nouveau ») ; pastilles « ✓ Professionnel » ou « Particulier », « Libre aujourd'hui », « ⚡ Immédiat » / « Sur demande » ; **en bas à droite le prix, « 25 € /heure »** (ou « Prix sur demande »). **Clic = sa fiche.** Survol = son étiquette s'allume sur le plan ; le plan ne bouge pas.

**Plan.** Étiquettes [dessin du métier · 45 €/h], bordure verte = professionnel, grise = particulier, avec une **légende** en bas à gauche (« Professionnel », « Particulier (position approximative) »). Étiquettes qui se touchent → une étiquette foncée « 3 prestataires » (clic = zoom) : plus de ronds verts à chiffres. Plus de cercles (ni zone du particulier, ni rayon de distance). Le point bleu « Vous êtes ici » n'apparaît qu'après [Me localiser] (avant, « Vous » était posé au centre de la ville). [Tout voir] devient [Recentrer] ; le plan se recadre tout seul quand un filtre change. Case « Mettre à jour en déplaçant la carte » retirée ; [Rechercher dans cette zone] reste. Clic sur une étiquette : bulle d'aperçu (« Particulier · position approximative » pour un particulier), la liste défile jusqu'à sa carte.

**Téléphone.** Inchangé : liste en plein écran, [🗺 Carte] / [☰ Liste], panneau d'aperçu en bas. La carte met le prix sous les informations.

## Depuis le 26/11/2026 (2e version) : la page « Trouver » terminée — cette partie décrit l'écran d'aujourd'hui

Demande de Raphael : un cahier des charges complet écrit avec Claude (10 parties : disposition, haut de la liste, cartes, carte, lien liste ↔ carte, vie privée, cas particuliers, accessibilité, données de test, méthode), à suivre « à la lettre », sans question en cours de route. Fichiers : `pages/TrouverPage.vue`, `components/trouver/` (`CartePrestataire.vue`, `BarreRecherche.vue`, `FiltresTrouver.vue`, `PanneauApercu.vue`), `components/recherche/PlanPrestataires.vue`, `outils/trouver.ts`, `composables/useAbonnement.ts`, `style.css` (bloc « Trouver un prestataire »). Serveur : `GET /api/recherche/autour?commune_id=12575` (tous les prestataires autour de la ville en une fois).

**Disposition.** Ordinateur : liste à gauche (environ 50 %), plan à droite, fixé ; seule la liste défile ; la barre de recherche et les filtres restent collés en haut de la liste. Téléphone (760 px ou moins) : la liste en plein écran ; bouton flottant en bas au centre [🗺 Carte] → le plan en plein écran, le bouton devient [☰ Liste] ; un clic sur une épingle fait monter un panneau d'aperçu depuis le bas (on le fait glisser vers le bas pour le fermer, ou [Voir le profil]).

**Haut de la liste.** « Trouver un prestataire », « Autour de Pessac, triés du plus proche au plus loin. [Changer de ville] » (un champ avec propositions de villes ; la carte vole jusqu'à la nouvelle ville, les filtres sont gardés). Barre « Nom, métier ou ville… » : filtre après 250 ms, propose des métiers dès 2 lettres (« plomb » → Plombier), croix pour effacer. Pastilles de tous les services avec leur petit dessin, qui défilent de côté (la choisie en vert). Petits menus : Distance (2, 5, 10, 20, 50 km : cercle autour de « Vous » et la carte zoome pour le montrer), Type (Tous / Professionnels / Particuliers), Note (3 ★, 4 ★, 4,5 ★ et plus), Disponible (aujourd'hui / cette semaine), Tri (plus proche, mieux noté, plus d'avis, plus récent). Filtres actifs en étiquettes avec ×, et « Tout effacer ». « 12 prestataires ».

**Adresse de la page.** Tout y est : `/trouver?ville=12575&cat=menage-entretien&dist=10&type=part&note=4&dispo=jour&tri=note&q=vitres`. Recharger ou partager le lien redonne la même recherche ; le bouton Retour revient au filtre d'avant (le texte tapé, lui, ne crée pas une page d'historique par lettre). L'ancien `&dossier=3` devient `&cat=…`. La ville reste un numéro (et non « Pessac ») : deux villes peuvent avoir le même nom.

**Carte d'un prestataire (liste).** Photo ronde ou initiales ; nom ; « Électricien · Pessac, 1,2 km » (le métier du service choisi s'il y en a un) ; « ★ 4,8 (23 avis) » ou « Nouveau sur rafals » ; pastille « Disponible aujourd'hui » ; « ✓ Professionnel » (vert) ou « Particulier, non professionnel » (gris) ; « à partir de 25 €/h » ; « 12 abonnés » ; cœur (= s'abonner, voir plus bas), qui se remplit avec une petite animation et n'ouvre pas la fiche. Survol : la carte s'éclaire et se soulève. Les cartes apparaissent l'une après l'autre ; 20 d'abord, 20 de plus en arrivant en bas.

**Plan.** Fond OpenStreetMap, assombri quand le site est en thème sombre (il change tout seul avec le thème). CARTO, essayé d'abord, demande maintenant une clé (« API KEY REQUIRED » sur le plan). Point bleu « Vous » avec une onde. **Épingle = une étiquette** [dessin du métier · « 45 €/h »] avec une petite pointe en bas (demande de Raphael du 26/11/2026 : « une étiquette avec le prix dans la carte et un logo correspondant au travail ») ; sans prix donné, le dessin seul. Le métier de l'étiquette (et de la carte de la liste) : celui que vise la recherche tapée, même secondaire (« plomb » → Plombier chez un électricien aussi plombier), sinon celui du service choisi, sinon le principal. Le dessin est celui de la famille du métier (les 14 services : Plombier et Électricien ont tous deux celui de « Maison & travaux ») : rafals n'a pas un dessin par métier. Avant (même jour) : une photo ronde, puis le rond à initiale de la liste ; la bulle d'aperçu garde la photo ou le rond à initiale ; bordure verte = professionnel, grise = particulier. Épingles qui se touchent → bulle verte avec le nombre ; clic → zoom ; au même endroit → éventail. Boutons : + / −, [Tout voir], [Me localiser] (position refusée : la carte reste sur la ville, sans message d'erreur). Déplacée à la main → [Rechercher dans cette zone] en haut au centre : la liste ne garde que ce qui est visible, le titre devient « Dans la zone de la carte » ([Revenir à toute la ville]). Case « Mettre à jour en déplaçant la carte ».

**Lien liste ↔ carte.** Survol (ou Tab) d'une carte : son épingle grossit, passe devant, devient vert clair et sautille une fois (ou sa bulle de regroupement s'allume) ; s'il n'est pas déjà au milieu de la carte, après 300 ms la carte « vole » jusqu'à lui en 1,2 seconde : elle recule de 2 crans vers le point à mi-chemin, puis rezoome sur lui (au moins au zoom 14), et ne revient pas en arrière (retouche demandée par Raphael le 26/11/2026 : « ça recule, ça va vers l'autre et ça rezoome » ; avant : simple glissement sans zoom). Clic sur une carte : la carte vole jusqu'au prestataire et ouvre sa bulle d'aperçu (photo, nom, métier, note, badge, [Voir le profil], cœur) ; **2e clic sur la même carte : sa fiche**. Survol d'une épingle : sa carte s'éclaire. Clic sur une épingle : bulle d'aperçu, la liste défile jusqu'à sa carte, mise en valeur. Clic ailleurs ou Échap : tout se referme. Un seul prestataire choisi à la fois.

**Vie privée.** Professionnel (SIRET vérifié) : épingle sur l'adresse de son compte. Particulier : épingle décalée de 300 à 500 m, toujours de la même façon pour la même personne (calculé par le serveur avec une clé secrète : sa vraie position ne quitte jamais le serveur) ; zoomé fort (15 et plus), son épingle devient un cercle de zone d'environ 450 m. Distance arrondie au dixième (« 1,2 km », « moins de 1 km »), mesurée du centre de la ville cherchée à l'épingle. La rue n'est jamais écrite.

**Cas particuliers.** Chargement : cartes grises qui brillent, et « Chargement… » sur la carte. Aucun résultat : « Personne pour l'instant dans cette zone 🙁 », [Élargir à 20 km], [Effacer les filtres]. Carte impossible (pas d'internet) : un message à sa place, la liste marche. « Réduire les animations » demandé par l'ordinateur : plus d'animation, la carte se déplace sans vol.

**Choix faits seul par Claude (à confirmer par Raphael)** : le cœur = [S'abonner] (des « favoris » séparés demanderaient une nouvelle table, donc un MLD) ; clic sur une carte = la carte vole, 2e clic = la fiche (le cahier des charges demandait les deux pour le même clic) ; « Disponible » = au moins un créneau d'une heure libre dans le calendrier du métier principal ; pastilles = les 14 services de rafals, dans l'ordre de l'administration, avec leurs vrais noms (ex. « Enfants & famille », « Auto & transport », « Autre »), et non la liste du cahier des charges ; fond OpenStreetMap assombri en thème sombre.


## Depuis le 26/11/2026 : la liste à gauche, le plan à droite

Demande de Raphael, mot pour mot : « ce que je veux c'est que ça fasse une liste de personnes sur le côté gauche avec une carte côté droit, sur la carte doit y avoir les emplacements de prestataires ».

- **Toute la largeur de l'écran** (retouche du même jour, Raphael : « non la carte est coupée […] une vraie carte qui prend vraiment la moitié de la page et le menu coulissant à gauche », avec une capture d'un autre site) : **à gauche**, le titre, le champ, les pastilles, « 3 prestataires » puis les cartes l'une sous l'autre (`CarteResultat.vue`), dans une colonne qui **défile seule** ; **à droite**, le plan (`components/recherche/PlanPrestataires.vue`) remplit **toute la moitié droite, du dessous de l'en-tête jusqu'en bas de l'écran**, sans cadre ni coins arrondis. La page ne défile plus : seule la liste défile.
- Sur le plan : un **point bleu « Vous »** sur la ville cherchée, et **un repère vert par emplacement** avec le nombre de prestataires (ex. « 2 » au 60 avenue de Beutre). Depuis le 26/11/2026 (`schema_v36`), le repère est posé sur **l'adresse du compte** du prestataire, à environ 10 m près ; sans position connue, au centre de sa ville de départ (RM-RECHERCHE). La rue n'est jamais écrite.
- Survoler une carte de la liste grossit son repère (orange). **Cliquer un repère** ne garde dans la liste que la ville de ce repère : « 1 prestataire à Talence [Voir toutes les villes] » ; recliquer le même repère, ou le lien, remet tout.
- Plan : bibliothèque **Leaflet** (même principe que les grands sites : glisser, molette, [+] [−] en haut à gauche), « Leaflet | © OpenStreetMap » en bas à droite ; [Tout voir] pour recadrer sur la ville cherchée et tous les repères. Le plan suit le champ « Nom, métier ou ville… » et les pastilles des services. Mention « © OpenStreetMap » en bas à droite (obligatoire).
- Sur téléphone (760 px ou moins) : le plan en haut (45 % de la hauteur de l'écran), la liste dessous, la page défile normalement. Sans ville, [Changer de ville] et la recherche d'un métier précis : la page centrée d'avant (880 px).
- Fond du plan : images OpenStreetMap, avec Leaflet (voir `.doc/technique/API-EXTERNES.md` § 3). Serveur : `latitude` et `longitude` du centre de la ville ajoutées à chaque carte (`routes/recherche.py`) et à la ville (`CommuneVisible`, `routes/prestataires.py`). Aucune table touchée.
- Les résultats d'un métier précis (anciens liens `/trouver?metier=3&ville=…`) ne changent pas : pas de plan.


## Depuis le 10/11/2026 : identique à la grande maquette (lots 14.5 et 14.6)

Demande de Raphael, mot pour mot : « je veux que ca soit exactement pareil que la maquette et tu fais l'agenda pareil que la maquette ». Maquette : `.doc/ihm/maquette-site-complet.html`. Les styles de la maquette sont recopiés dans `frontend/src/style.css` ; les sections plus bas décrivent le fonctionnement, qui ne change pas sauf mention ici.

- Titre « Trouver un prestataire », phrase « Autour de Pessac, triés du plus proche au plus loin. [Changer de ville] ». Sans ville connue : une carte « Votre ville » d'abord.
- Le champ **« Nom, métier ou ville… »** filtre les cartes affichées (ex. « plom » ne garde que les plombiers) ; les **pastilles** « Tous » + un service par rubrique de la ville (ex. « Maison & travaux ») ; un service montre tous ses prestataires, [Voir plus] charge la suite.
- « 6 prestataires », puis une **grille de cartes** (`CarteResultat.vue`) : rond ou photo, nom, « Métier · Ville, 5 km », « ★ 4,9 (23 avis) » (ou « Nouveau sur rafals ») et le nombre d'abonnés, puis « Professionnel » (vert, avec le bouclier : SIRET vérifié) ou « Particulier, non professionnel » (gris : sans SIRET vérifié) — avant le 25/11/2026 : « SIRET vérifié » / « Sans SIRET » (demande de Raphael : « siret verifié et sans siret tu les remplace par particulier non profesionnel et profecionnel »). Toute la carte ouvre la page du prestataire. [S'abonner] n'est plus sur la carte : il est sur sa page (comme la maquette). Les 2 photos de la carte ne sont plus montrées sur la carte.
- En bas à droite de la carte : le **prix de l'heure** du métier de la carte, « 45 €/h » (depuis le 11/11/2026, `schema_v35`) ; sans prix, le nombre d'abonnés.
- Les anciens liens /trouver?metier=3&ville=12768 montrent toujours les résultats d'un métier avec tri et filtres.


> **Changé le 22/10/2026** (demande de Raphael : « fait en sort que le site resemble a ce que t'a fais dans la maquette », maquette https://claude.ai/artifact/Qix7D7jo4vJ9kpWotB59Q2, `.doc/ihm/maquette-site-complet.html`). Ce paragraphe passe avant le reste du document pour la présentation :
> - **Rubrique** : à gauche du titre, un rond de couleur avec le pictogramme du dossier (`AppPicto`) ; dessous, « 14 prestataires près de Pessac » ; **[Voir tout]** est à droite du titre (avant : centré sous la rangée).
> - **Carte d'un prestataire** (`CarteResultat.vue`) : « SIRET vérifié » / « Particulier » en pastille ronde dans le coin en haut à droite (avant : languette collée au coin) ; le métier en vert ; « Pessac · à 2 km · 12 abonnés » sur une seule ligne ; les 2 photos sont arrondies, à l'intérieur de la carte (avant : collées aux bords) ; « Pas encore de photos » dans un cadre de la même hauteur ; la carte monte un peu au survol. Ce que fait la carte ne change pas.
> - Le rond des initiales (quand il n'y a pas de photo) prend une teinte propre au nom, la même partout (composant `AppInitiales`, ex. « Marie D. » toujours dans la même couleur) ; avant : toujours vert clair.

> **Changé le 21/10/2026** (abonnements, `RM-ABONNEMENTS-IHM.md`) : chaque petite carte montre « 12 abonnés » sous la ville et un bouton [S'abonner] / [Abonné ✓] en bas à droite (absent sur sa propre carte). Le lien du nom couvre toute la carte : un clic ailleurs que sur le bouton ouvre toujours la fiche.

> **Changé le 09/10/2026** (lot 9.3, retrait des annonces) : dans les résultats d'une recherche par métier, les filtres sont réduits à deux pastilles, « Vient chez moi » et « Paiement par carte ». La pastille « Libre dans les 7 jours » et le champ « Prix maximum » sont retirés.

> Fichiers : `frontend/src/pages/TrouverPage.vue`, `frontend/src/components/recherche/CarteResultat.vue`, `frontend/src/components/prestataire/AvatarPrestataire.vue`, `frontend/src/outils/recherche.ts`. Construit au lot 2.2 (choix du métier), complété au lot 4.2 (30/09/2026). Règles : `RM-RECHERCHE.md`. Maquette : `maquette-lot-4.2-recherche.html`.

> Fichiers ajoutés le 07/10/2026 : `frontend/src/components/recherche/RubriquesPrestataires.vue`.

## Depuis le 07/10/2026 : une rubrique par service (cette partie décrit l'écran d'aujourd'hui)
Demande de Raphael, mot pour mot : « je veux que tu m'enelve toute ces bulles et que a la place tu me mette tout les prestataires mais dans une rubrique […] fait comme sur allo voisin » (avec une capture d'AlloVoisins). Maquette validée (« oui c'est parfait la ») : `maquette-trouver-par-service.html` (https://claude.ai/artifact/44ZCypQ8rS99w7zaCDBmNM). Règles : `RM-RECHERCHE.md` § « Une rubrique par dossier ».

**Les tuiles des dossiers (« De quoi avez-vous besoin ? ») n'existent plus.** La page a trois états, tous dans l'adresse :

1. **`/trouver` — ville inconnue.** Titre « Le bon prestataire, près de chez vous. », phrase grise, dessin de la rue, carte de recherche, puis une carte « Indiquez votre ville pour voir les prestataires près de chez vous. » avec l'aide « Tapez son nom ou son code postal dans « Où ? », puis [Rechercher]. Le service est facultatif… ». Si une ville a déjà été donnée sur cet appareil, la page passe toute seule à l'état 2.
2. **`/trouver?ville=12768` — par service.** Il ne reste en haut que la carte de recherche. Dessous, une rubrique par dossier : titre « Bricolage », ligne grise « 14 prestataires près de Pessac », **rangée de cartes qui défile de côté** (10 au plus, cartes de 318 px, 82 % de l'écran sur téléphone), puis [Voir tout] centré. Aucun prestataire dans la ville : carte « Aucun prestataire ne vient à Pessac pour l'instant. » + [Publier une demande] (→ accueil).
   - **`/trouver?ville=12768&dossier=3&page=2` — [Voir tout].** [← Tous les services], le titre et le compte de la rubrique, tous ses prestataires en grille (270 px au moins par carte), pages [‹ Précédente] [1] [2] [Suivante ›] au-delà de 30.
3. **`/trouver?metier=3&ville=12768` — un métier précis.** [← Tous les services] (→ état 2), puis le titre, le tri, les filtres et les résultats (points 3 à 7 plus bas), avec la même carte, en grille.

**Carte de recherche** : « Quel service ? » est devenu **facultatif** ; « Où ? » est obligatoire (bandeau rouge « Indiquez votre ville. »). [Rechercher] retient la ville sur l'appareil.

**Carte d'un prestataire** (`CarteResultat.vue`, la même dans la rangée, dans [Voir tout] et dans les résultats d'une recherche), de haut en bas :
- dans le coin en haut à droite : « SIRET vérifié » (vert) ou « Particulier » (gris) ;
- photo de profil ronde (ou initiales « KB ») à gauche ; à droite le nom, le métier en gras (« Plombier », ou « aussi plombier » pour un métier secondaire), « Pessac · à 2 km » ;
- les **2 premières photos de son travail** côte à côte (112 px de haut ; une seule : toute la largeur), ou un bandeau gris « Pas encore de photos » ;
- en bas « ★ 4,8/5 (23 avis) » ou l'étiquette « Nouveau sur rafals ».
- Enlevés de la carte : « à partir de 40 €/h », « vient chez vous », « carte acceptée » (les filtres existent toujours dans l'état 3).
- Clic → `/prestataires/12`. Survol : anneau vert.

Les paragraphes ci-dessous décrivent les états précédents ; ils ne restent vrais que pour le tri, les filtres, « aucun résultat » et les pages de l'état 3.

> **Redessiné le 07/10/2026 en style « chaleureux »** (choix « A » de Raphael, maquette https://claude.ai/artifact/3GejTyBQFa9dZXbrmmChQc). Ce que fait la page ne change pas. Ce qui change à l'écran :
> - **Haut de page** : plus de bandeau vert foncé. À gauche le titre « Le bon prestataire, » puis en vert « près de chez vous. », la phrase grise, et la carte blanche de recherche (« Quel service ? », « Où ? », [Rechercher] orange) ; à droite le dessin de la rue (caché sur téléphone). Pendant une recherche, il ne reste que la carte de recherche.
> - **Tuiles des dossiers** : cartes blanches avec, à gauche, un rond de couleur et le pictogramme du dossier (`AppPicto`), à droite le nom et ses 3 premiers métiers. Survol : anneau vert.
> - **Résultats en petites cartes** (demande de Raphael du 07/10/2026, mot pour mot : « au lieux que 1prestataire prenne toute la largeur il prenne que la taille d'une etiquette un peu et la possibilité de mettre des photots de profils ») : une grille, 2 cartes par ligne sur téléphone, 4 ou 5 sur ordinateur (190 px au moins chacune). Carte, de haut en bas, tout centré : **photo de profil ronde de 92 px** (ou initiales, ex. « KB ») ; nom ; « ★ 4,8 · 23 avis » ou badge « Nouveau sur rafals » ; « Plombier » (ou « aussi plombier ») puis « Pessac · à 2 km » ; badges « vient chez vous » / « carte acceptée » ; en bas, en vert, « à partir de 40 €/h » / « Sur devis ». La ligne « 3 annonces · voir la fiche › » est enlevée. Clic → `/prestataires/12`. Survol : anneau vert. **La photo de profil se met depuis « Mon activité »** (elle existait déjà). Ce paragraphe remplace le point 5 ci-dessous.

> **Depuis le 05/10/2026 (demande de Raphael : « crée un nouvel onglet acceuille et de laisser trouver un prestataire »), la recherche a de nouveau sa page `/trouver`**, avec sa propre entrée de menu ; l'accueil `/` sert à publier une demande (`RM-ACCUEIL-IHM.md`). La page (`frontend/src/pages/TrouverPage.vue`, réécrit) montre, de haut en bas : le bandeau vert foncé (titre « Le bon prestataire, près de chez vous. », texte, carte de recherche « Quel service ? » / « Où ? » / [Rechercher] orange), puis les tuiles « De quoi avez-vous besoin ? » (un dossier de métiers par tuile ; clic → ses métiers ; clic sur un métier → recherche si la ville est connue, sinon message « « Jardinage » choisi : indiquez votre ville. »). Après une recherche, **on reste sur cette page** : l'adresse devient `/trouver?metier=3&ville=12768…`, le bandeau se réduit à la carte de recherche, et les tuiles sont remplacées par [← Tous les métiers] puis les résultats (points 3 à 7 ci-dessous, `ResultatsRecherche.vue`). Le paragraphe suivant décrit l'état du 04/10/2026, qui n'est plus vrai.
>
> **Du 04/10 au 05/10/2026 (demande de Raphael), la recherche se faisait sur l'accueil** : il n'y a plus de page « Trouver un prestataire ». Le titre et la carte de recherche (points 1 et 2 ci-dessous) sont ceux de l'accueil (`RM-ACCUEIL-IHM.md`) ; les points 3 à 7 décrivent les résultats, affichés sur l'accueil par `frontend/src/components/recherche/ResultatsRecherche.vue`. L'adresse est `/?metier=3&ville=12768…` ; un ancien lien `/trouver?…` y est renvoyé avec les mêmes réglages. L'entrée « Trouver un prestataire » du menu mène à l'accueil. `frontend/src/pages/TrouverPage.vue` n'est plus utilisé (à supprimer par Raphael).

## Résultats de recherche (anciennement page `/trouver`)
Ouverte à tous, même sans compte. Contenu sur toute la largeur de la page (1080 px au plus). **Présentation refaite le 04/10/2026** (nouvelle présentation du site ; ce que fait la page n'a pas changé). **Toute la recherche est dans l'adresse** : `/trouver?metier=3&ville=12768&tri=distance&chez_moi=1&carte=1&libre=1&prix_max=60&page=2` ; un lien partagé montre les mêmes résultats, et le bouton « retour » revient à la recherche précédente.

**Ordre des éléments :**
1. Bandeau vert foncé (`fonce`) avec le titre « Trouver un prestataire » en blanc, et dedans la carte blanche de recherche.
2. Carte de recherche (bouton [Chercher] orange, variante `accent`) : « Quel métier ? * » (choix par lettres ou par dossier, `RM-CHOIX-METIER-IHM.md`) et « Votre ville * » (nom ou code postal) côte à côte sur ordinateur, [Chercher] ; aide « Métier : par les premières lettres ou par dossier ; ville : par le nom ou le code postal. » ; sans métier ou sans ville : bandeau rouge « Choisissez un métier. » / « Choisissez votre ville. »
3. (après une recherche) Titre « 12 prestataires « Plombier » pour Talence » + choix de l'ordre [Les mieux notés | Les plus proches].
4. Filtres (pastilles rondes : blanche à contour vert, verte et pleine quand le filtre est actif) : « Vient chez moi », « Paiement par carte », « Libre dans les 7 jours », et une pastille « Prix maximum [ex. 60] € » ; un clic sur une pastille relance aussitôt, le prix après une courte pause de frappe ; chaque changement revient à la page 1.
5. Résultats : une carte par prestataire, cliquable → `/prestataires/12`. Carte : photo ronde ou initiales ; nom ; badge orange « Nouveau sur rafals » ou « ★ 4,5 (8 avis) » ; « Plombier » (ou « aussi plombier » quand c'est un métier secondaire) · ville de départ · « à 5 km » ; badges « vient chez vous » (vert) et « carte acceptée » (gris) ; à droite (dessous sur téléphone) « à partir de 40 €/h » / « à partir de 45 € » / « Sur devis » en grand (police des titres, vert) et « 3 annonces · voir la fiche › ». Survol : contour vert et fond `primaire-doux`.
6. Aucun résultat : avec des filtres, « Aucun résultat avec ces filtres. » + [Enlever les filtres] ; sinon « Aucun prestataire « Plombier » ne vient à Libourne pour l'instant. », « Essayez un métier voisin : » et un bouton par métier voisin (relance la recherche avec ce métier).
7. Pages (au-delà de 30) : [‹ Précédente] [1] [2] … [Suivante ›], la page en cours en bouton principal.

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Note = moyenne des vrais avis seulement (plus d'avis fictifs) ; prix barré + économie pour une réduction ; pastilles positives ; « Sponsorisé » plus tard (`RM-RECHERCHE.md`, `RM-PROMOTIONS.md`, 03/12/2026).

## Titre pour Google (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Onglet : « Trouver un prestataire près de chez vous | rafals » ; résumé : `RM-RECHERCHE.md`, « Référencement ». Rien d'autre ne change à l'écran.

## Sans horaires, absent (11/12/2026) — CONSTRUIT, À VÉRIFIER
- Un prestataire n'apparaît dans la liste et sur le plan que pour ses métiers qui ont des horaires dans son agenda (`RM-RECHERCHE.md`, fin). Rien ne change à l'écran.

## Réduction sur la carte (lot 18.4, 11/12/2026)
- Si le métier de la carte a une réduction en cours : pastille verte « 🏷️ −20 % » avec les autres pastilles (texte complet au survol), et en bas à droite le prix de l'heure barré suivi du prix réduit (~~55 €~~ **44 €**/heure). Même prix barré sur les cartes de la recherche par métier (`CarteResultat.vue`).
