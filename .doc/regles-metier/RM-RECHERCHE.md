# Règle métier — Recherche (sujet 07)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Validé et formalisé le 30/09/2026 (lot 4.0).

## Une rubrique par dossier de métiers (demande de Raphael du 07/10/2026, construit le même jour)
Demande, mot pour mot : « quand je suis dans l'onglet y'a la recherche en haut et en dessous y'a plein de rubriques et bah je veux que tu m'enelve toute ces bulles et que a la place tu me mette tout les prestataires mais dans une rubrique […] fait comme sur allo voisin », avec une capture d'écran d'AlloVoisins. Maquette validée (« oui c'est parfait la ») : `.doc/ihm/maquette-trouver-par-service.html`.
- **La ville d'abord** (choix de Raphael : « Demander la ville d'abord ») : tant que le site ne connaît pas la ville du visiteur, aucun prestataire n'est montré. La ville est retenue sur son appareil, pas dans son compte.
  - Exemple 1 : Julie ouvre « Trouver un prestataire » pour la première fois → « Indiquez votre ville pour voir les prestataires près de chez vous. »
  - Exemple 2 : elle tape « Pessac » et [Rechercher] → les rubriques de Pessac ; le lendemain, elles s'affichent sans rien redemander.
- **Une rubrique par dossier** (« Bricolage », « Jardinage »…), dans l'ordre des dossiers. Y sont les prestataires **actifs**, qui exercent un métier du dossier, et dont le **rayon** couvre la ville. Un dossier sans prestataire n'apparaît pas.
  - Exemple 1 : à Pessac, « Bricolage · 14 prestataires près de Pessac », « Jardinage · 9 prestataires près de Pessac » ; pas de rubrique « Coiffure » si aucun coiffeur ne vient à Pessac.
  - Exemple 2 : Luc, plombier à Libourne, jusqu'à 10 km → absent des rubriques de Pessac (47 km).
- **Une seule carte par prestataire dans une rubrique** (choix de Claude) : avec son métier principal s'il est dans ce dossier, sinon son premier métier secondaire du dossier (« aussi plombier »). Il peut être dans deux rubriques.
  - Exemple 1 : Karim, électricien (principal) et plombier (secondaire), deux métiers du même dossier → une carte « Électricien ».
  - Exemple 2 : Karim, plombier (principal) et coiffeur (secondaire) → une carte « Plombier » dans un dossier, une carte « aussi coiffeur » dans l'autre.
- **Ordre dans une rubrique** : le même que la recherche (métier principal d'abord, puis les mieux notés, puis les nouveaux, puis le plus proche).
- **10 cartes par rubrique** (réglage `RECHERCHE_CARTES_PAR_RUBRIQUE`, choix de Claude), puis [Voir tout] : tout le dossier, 30 par page.
- **Carte** : photo de profil ou initiales, nom, métier, « Pessac · à 2 km », « SIRET vérifié » ou « Particulier » (sans SIRET vérifié), les **2 premières photos de son travail** (choix de Raphael : « Oui, tout de suite » ; réglage `RECHERCHE_PHOTOS_SUR_CARTE`), la note et le nombre d'avis ou « Nouveau sur rafals ». Pas de prix. Pas repris d'AlloVoisins : « Profil boosté », « En ligne à 15:36 ».
- ⚠️ À faire vérifier : le mot « Particulier » pour un prestataire dont le SIRET est absent, à vérifier ou refusé (choix de Claude, repris de la capture).

## Sans annonces (décision de Raphael du 04/10/2026 ; construit le 07/10/2026 et le 09/10/2026, lot 9.2)
> **Construit le 07/10/2026**, en avance sur le lot 9.1, pour que les rubriques ne soient pas vides : la condition « au moins une annonce en ligne » a disparu de la recherche. Tant que les annonces existent, celles d'un prestataire donnent encore son prix et servent aux filtres : avec « Vient chez moi », « Paiement par carte » ou « Libre dans les 7 jours », un prestataire sans annonce n'est pas montré (choix de Claude, jusqu'au lot 9.2).

Les annonces sont retirées (`RM-PRESTATAIRES.md` § « Sans annonces »). Après les lots 8.3 et 8.4, ce fichier se lira ainsi (choix de Claude, proposés avec le MLD `MLD-retrait-annonces.html`) :
- **Qui apparaît** : un prestataire dont l'activité est active, qui exerce le métier cherché (principal ou secondaire, pas arrêté) et dont le rayon couvre la ville du client. La condition « au moins une annonce en ligne » disparaît.
- **Carte d'un résultat** : nom, photo, ville, distance, « Nouveau » ou la note et le nombre d'avis, « vient chez vous » et « carte bancaire acceptée ». Plus de « à partir de 40 € » ni de nombre d'annonces.
  - Exemple 1 : « Karim Benali · Plombier · 4,5 ★ (8 avis) · à 5 km · vient chez vous ».
  - Exemple 2 : « Julie Martin · Ménage · Nouveau · à 2 km · carte bancaire acceptée ».
- **Page publique** : profil, photos de son travail, avis, et les boutons [Écrire à Karim] et [Demander un devis] (SIRET vérifié seulement). Plus de liste d'annonces.
- L'ordre des résultats ne change pas (métier principal d'abord, puis les mieux notés).

**Construit le 09/10/2026 (lot 9.2)** : la carte d'un résultat n'a plus de prix ni de nombre d'annonces ; la page publique n'a plus de liste d'annonces.
- **Filtres (choix de Claude)** : il reste « Vient chez moi » (lieu du profil : « chez le client » ou « les deux ») et « Paiement par carte » (SIRET vérifié et paiement par carte activé). « Prix maximum » et « Libre dans les 7 jours » sont retirés : il n'y a plus de prix affiché, et le client ne voit plus les horaires libres.
  - Exemple 1 : Léa reçoit au salon (lieu « chez moi ») → elle disparaît avec le filtre « Vient chez moi ».
  - Exemple 2 : Julie a un SIRET vérifié et a activé la carte → elle reste avec le filtre « Paiement par carte » ; Paul, sans SIRET, disparaît.

## Objectif
Comment un client trouve un prestataire : un métier + une ville, et l'ordre des résultats.

## Déjà décidé (sujets 02, 04, 05)
- Le client cherche un **métier** (par les premières lettres ou par dossier, `RM-METIERS.md`) et une **ville**.
- Un prestataire apparaît si la ville du client est dans son **rayon** (distance à vol d'oiseau, `RM-PRESTATAIRES.md`). ~~Et seulement s'il a au moins une annonce en ligne de ce métier~~ : condition enlevée le 07/10/2026 (voir « Sans annonces »).
- Ceux dont c'est le **métier principal** passent avant ceux qui l'exercent en **métier secondaire** ; ensuite, les **mieux notés** d'abord.
- Téléphone, mail et rue du local : jamais écrits dans les résultats (seulement après réservation). **Changé le 26/11/2026** : le plan de « Trouver » pose le repère du prestataire sur son adresse (à environ 10 m près), voir la fin de ce fichier.

## Prestataires sans avis : après les notés, avec un badge « Nouveau » (décidé le 30/09/2026)
- Exemple : « plombier + Talence » → 1) Sophie 4,8 ★ (12 avis) ; 2) Marc 4,2 ★ (30 avis) ; 3) Karim, badge « Nouveau sur rafals ».
**Pourquoi :** Karim reste visible sans passer devant ceux qui ont fait leurs preuves.

## La note ET le nombre d'avis comptent (décidé le 30/09/2026 ; **REMPLACÉ au lot 19.10** par la vraie moyenne, voir « Décisions de Raphael du 03/12/2026 » plus bas)
Réponse de Raphael, mot pour mot : « faudra faire plein de calcules pour savoir qui est premier mais ou c'est en fonction des 2 mais dans l'exemple c sophie qui est devant mais faudra faire des calcules ».
Calcul proposé par Claude et validé (« note pondérée ») : **note de classement = (somme des notes reçues + 5 avis fictifs à 4 ★) ÷ (nombre d'avis + 5)** ; le 5 et le 4 sont des réglages.
- Julie, 1 avis à 5 ★ : (5 + 20) ÷ 6 = 4,17.
- Sophie, 40 avis à 4,8 ★ : (192 + 20) ÷ 45 = 4,71 → Sophie passe devant Julie.
- Marc, 30 avis à 4,2 ★ : (126 + 20) ÷ 35 = 4,17.
Le client voit toujours la **vraie** note et le nombre d'avis (« 5 ★ · 1 avis »).
**Pourquoi :** un seul avis (peut-être d'un ami) ne suffit pas pour être premier.

## La distance est affichée, sans changer l'ordre (décidé le 30/09/2026)
Chaque résultat affiche sa distance (« à 25 km ») ; l'ordre reste celui de la note. Le client peut trier lui-même par distance (« Les plus proches »).
- Exemple : Mme Dupont (Talence) → 1) Sophie, 4,71, « à 25 km » (Bordeaux) ; 2) Marc, 4,17, « à 5 km » (Pessac). Avec « Les plus proches » : Marc puis Sophie.

## Une carte par prestataire (décidé le 30/09/2026)
Chaque résultat est un prestataire, avec ses annonces du métier cherché résumées ; un clic ouvre sa **page publique** (profil + annonces en ligne).
- Exemple : « Karim Benali · Plombier · 4,5 ★ (8 avis) · à 5 km · à partir de 40 € · 3 annonces ».
- « À partir de » : le plus petit prix des annonces du métier (prix fixe, ou prix de l'heure) ; « Sur devis » s'il n'a que des annonces sur devis.
**Pourquoi :** un prestataire avec 20 annonces ne remplit jamais la page.

## Quatre filtres (décidé le 30/09/2026)
Cases à cocher au-dessus des résultats ; chacune cache ceux qui ne conviennent pas (décocher les fait revenir) :
- **« Vient chez moi »** : cache ceux qui ne travaillent que chez eux (salon, atelier) pour ce métier.
- **« Paiement par carte »** : cache ceux qu'on ne peut payer qu'en espèces.
- **« Libre dans les 7 jours »** : cache ceux qui n'ont aucun horaire libre dans les 7 prochains jours.
- **« Prix maximum »** (ex. 60 €) : cache ceux dont le prix « à partir de » est plus cher ; ceux « sur devis » restent.
- Exemple : 12 plombiers pour Talence ; Mme Dupont coche « Paiement par carte » → il en reste 7.

## Précisions proposées par Claude (validées par Raphael le 30/09/2026)
- La recherche marche **sans compte** (comme la page d'une annonce).
- **Aucun résultat** : « Aucun plombier ne vient à Talence pour l'instant. » + les métiers du même dossier à essayer (ex. « Chauffagiste », « Dépannage »).
- Au-delà de 30 résultats : pages de 30 (CONVENTIONS-IHM).
- À note de classement égale : le plus proche d'abord, puis le plus ancien sur rafals.

## Précisions prises au lot 4.1 (proposées par Claude, validées par Raphael le 30/09/2026)
- **Page publique d'un prestataire** (`/prestataires/12`) : nom, photo, présentation, ville et rayon, métiers exercés, badge « SIRET vérifié », annonces en ligne (comme la page d'une annonce : jamais la rue ni le téléphone). Visible seulement si l'activité est active ; son auteur la voit toujours (aperçu).
- **Carte d'un résultat** : nom, photo, ville de départ, distance arrondie au km, « Nouveau » ou la note et le nombre d'avis, « à partir de 40 €/h » ou « à partir de 50 € » (ou « Sur devis »), nombre d'annonces, « vient chez vous » et « carte bancaire acceptée » si c'est le cas.
- **« Libre dans les 7 jours »** : aujourd'hui et les 6 jours suivants, en tenant compte des délais « au plus tôt / au plus tard » du prestataire.
- **Prix maximum** : saisi en euros (« 60 »).
- **Métiers voisins** : 5 au plus, ceux du même dossier, par ordre alphabétique.

## Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Chercher un prestataire | Tout le monde, même sans compte | — |
| Apparaître dans les résultats | Un prestataire | Activité active ; au moins une annonce en ligne du métier cherché ; ville du client dans son rayon |

## Questions ouvertes
- (aucune)

## Références
- `RM-PRESTATAIRES.md`, `RM-METIERS.md`, `archives/RM-ANNONCES.md`, `RM-AVIS.md` (à écrire)

## Après l'audit du 14/11/2026 (corrections de Claude, à confirmer par Raphael)
- Un prestataire sans SIRET vérifié n'est montré ni dans la recherche ni sur sa page publique sous un métier « SIRET obligatoire ». Ex. Karim sans SIRET, Plombier et Montage de meubles : montré seulement en Montage de meubles.

## Plan de « Trouver » : le repère sur l'adresse (décidé par Raphael le 26/11/2026)
Raphael, mot pour mot : « non un repère exacte enfin a 10m pres » ; MLD validé (« oui », `.doc/mld/MLD-position-adresse.html`), `schema_v36.sql`.
- Le repère d'un prestataire est posé sur la **position de l'adresse de son compte** (« Mon compte › Mon adresse », qui est aussi son local). Ex. Raphael, « 60 avenue de Beutre, Pessac » → repère devant le n° 60, et non plus au centre de Pessac.
- Sans position (pas d'adresse, adresse non trouvée par le service de l'État, position à plus de 20 km du centre de la ville choisie) : repère au **centre de sa ville de départ**, comme avant. Ex. une adresse tapée « 8 allée des Pinsss » non trouvée → centre de Pessac.
- La **rue n'est toujours jamais écrite** sur les cartes ni sur la page publique ; la position n'est jamais montrée en chiffres. Mais un visiteur, même sans compte, voit sur le plan l'emplacement de la maison ou du local.
- La distance (« Pessac, 5 km ») et qui apparaît dans la recherche se calculent toujours depuis la ville de départ.

## Plan de « Trouver » : professionnels exacts, particuliers décalés (cahier des charges de Raphael du 26/11/2026)
Remplace en partie le paragraphe précédent (« repère sur l'adresse ») :
- **Professionnel** (SIRET vérifié) : épingle sur l'adresse de son compte (sinon au centre de sa ville de départ).
- **Particulier** : la même position **décalée de 300 à 500 m**, dans une direction tirée de son numéro et d'une clé secrète (`CLE_PLAN`, sinon la clé du stockage) : toujours la même pour la même personne, pour qu'on ne devine pas sa maison en revenant plusieurs fois. Zoomé fort, un cercle de zone au lieu d'une épingle. Ex. Emma, 8 allée des Pins → épingle à 420 m, à chaque visite.
- Le décalage est fait par le serveur : la vraie position d'un particulier n'est jamais envoyée au navigateur (y compris dans les autres listes : accueil, recherche par métier).
- Distance montrée : du centre de la ville cherchée à l'épingle, au dixième (« 1,2 km »). Qui apparaît (rayon, métiers montrés) ne change pas.
- « Disponible aujourd'hui / cette semaine » : au moins un créneau d'une heure libre dans le calendrier de son métier principal (lecture seule de l'agenda).

## Décisions de Raphael du 03/12/2026 (documentation seulement, rien de construit)
- **REMPLACÉ** : la note de classement pondérée « (somme + 5 avis fictifs à 4 ★) ÷ (nombre d'avis + 5) ». Désormais la moyenne utilise **seulement les vrais avis** ; à égalité : vraie note, puis nombre d'avis (`RM-AVIS.md`, 03/12/2026). **Construit au lot 19.10 (08/12/2026)** : réglages `RECHERCHE_AVIS_FICTIFS` et `RECHERCHE_NOTE_FICTIVE` retirés ; `services/recherche.py`, `_cle_avis`.
  - Ex. 1 : Julie (1 avis à 5 ★) passe devant Sophie (40 avis à 4,8 ★).
  - Ex. 2 : Paul (3 avis à 5 ★) passe devant Julie (1 avis à 5 ★) : même note, plus d'avis.
- **À VÉRIFIER par Raphael à l'écran** : avec la vraie moyenne, un prestataire à 5,0 ★ sur 1 avis passe devant un autre à 4,9 ★ sur 80 avis (conséquence directe de la décision, construite telle quelle).
- Badge « Nouveau » gardé : il veut dire « aucun avis » (vérifié dans le code).
- Pastilles de comportement positives : influence sur le classement À ÉTUDIER (`RM-AVIS.md`).
- Agent côté client (recherche en langage naturel, comparaison, explications) : PRÉVU (`RM-IA.md` § 3.3).
- Mise en avant payante : pas au lancement, toujours « Sponsorisé » (`RM-PROMOTIONS.md`).
- Réductions : prix barré, économie, nouveau prix sur les cartes et la fiche (`RM-PROMOTIONS.md`).

## Référencement : être trouvé sur Google (demande de Raphael du 11/12/2026) — CONSTRUIT, À VÉRIFIER
- **Plan du site** (*sitemap*, la liste des pages que Google doit lire) : `GET /api/sitemap.xml`, fabriqué à chaque appel par `services/referencement.py`. Il contient l'accueil, « Trouver » et la page de chaque prestataire **actif**. Jamais : un prestataire en pause, bloqué ou arrêté (sa page n'est pas lisible), un nom commençant par « ZZTEST » (données de test), une page privée, le catalogue des composants.
- Ex. : `https://rafals.fr/prestataires/12` (Karim, actif) est dans le plan ; Léa, en pause, n'y est pas.
- **`robots.txt`** (`frontend/public/robots.txt`) : donne l'adresse du plan (`https://rafals.fr/api/sitemap.xml`, adresse prévue du site) et interdit les pages privées (profil, messages, agenda, devis, administration…). `/api/` reste permis : la page d'un prestataire charge ses données par là.
- **Titre et résumé de chaque page publique** (`composables/useReferencement.ts`) : ce que Google affiche dans ses résultats, 160 caractères au plus pour le résumé. Ex. page de Karim : « Karim Benali, Électricien à Pessac | rafals » et « Électricien à Pessac. ★ 4,8 (12 avis). SIRET vérifié. Réservez ou posez une question à Karim sur rafals. » Les pages privées gardent le titre général « rafals : prestataires de confiance près de chez vous ».
- **Données structurées** (format schema.org « LocalBusiness ») sur la page d'un prestataire : nom, ville, photo, prix de l'heure, note et nombre d'avis. Google peut alors afficher les étoiles sous le résultat.
- Limite connue : WhatsApp et les SMS ne lisent pas le titre propre à une page (ils ne font pas tourner le code des écrans) ; un lien partagé montre l'aperçu général de rafals. Pour un aperçu « Karim, électricien », il faudrait que le serveur fabrique lui-même la page : à revoir à la mise en ligne.

## Sans horaires, absent de « Trouver » (décision de Raphael du 11/12/2026) — CONSTRUIT, À VÉRIFIER
- Raphael : « Si il n'a pas d'horaire dans son agenda, il n'apparaît pas dans la liste dans l'onglet Trouver. »
- Un métier n'est montré dans « Trouver » (liste, carte, dossiers) que s'il a **au moins une plage d'horaires** dans la semaine type de l'agenda. Ex. Karim, Électricien (lundi-vendredi 8 h-18 h) et Plombier (aucune plage) : il apparaît pour Électricien, pas pour Plombier. Sans aucune plage : il n'apparaît nulle part.
- Sa page publique reste ouverte (lien direct, conversation, proposition du client).
- **Sans prix de l'heure**, il apparaît quand même : le client lui propose son prix (`RM-RENDEZ-VOUS.md`, fin).
- Rappel dans « Mon profil » (`RM-PROFIL-IHM.md`). Code : `services/recherche.py` (`metiers_avec_horaires`, `_dans_le_rayon`).

## Souvent demandé près de chez vous — CONSTRUIT (lot 18.6, 11/12/2026)
- Simple calcul, aucune IA, gratuit (`services/tendances.py`, `GET /api/tendances?commune_id=`) : demandes publiées + rendez-vous pris (en attente, confirmés ou déplacés) dans les **20 km** de la ville, ces **60 derniers jours**, comptés par métier. Un rendez-vous compte au lieu du rendez-vous, sinon dans la ville du prestataire.
- Un métier n'est montré qu'à partir de **3** (personne n'est reconnaissable) ; **6** métiers au plus ; jamais « Autre ».
- **Un prestataire connecté ne compte pas les rendez-vous pris chez lui** (12/12/2026, toutes ses agences comprises) : il voit ce que les clients demandent ailleurs, pas sa propre activité. Exemple : autour de Pessac, Électricien vaut 40 pour tout le monde et 23 pour Karim, parce que 17 rendez-vous ont été pris chez lui.
- Client : boutons avec le nom du métier, qui ouvrent « Trouver » sur ce métier et cette ville. Prestataire : classement des 3 premiers métiers, plus les siens s'ils sont 4e à 6e, sans lien vers « Trouver » (détail : `RM-ACCUEIL-IHM.md`).
- Exemple 1 (base du 11/12/2026, autour de Pessac) : Électricien 40, Promeneur de chiens 15… Exemple 2 : une ville sans 3 demandes dans aucun métier → rien n'est montré.
