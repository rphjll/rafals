# Règle métier — Avis (sujet 09)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. **Construites au lot 19.10 (08/12/2026)**, sauf les pastilles de comportement (lot 19.11).

> Validé et formalisé le 30/09/2026 (lot 4.0).

## Objectif
Qui note un prestataire, quand, ce qui est montré, et ce qu'on fait d'un avis qui pose problème.

## Déjà décidé (glossaire, sujets 03 et 07)
- Un avis = une **note de 1 à 5 ★** et un **petit texte**, laissé par un client **après un vrai rendez-vous** (ce qui évite les faux avis).
- Un client qui ferme son compte : ses avis restent, signés « Client ayant quitté rafals » ; l'administrateur peut effacer un nom écrit dans le texte (`RM-CLIENTS.md`).
- Les avis servent au classement de la recherche (note pondérée, badge « Nouveau » sans avis : `RM-RECHERCHE.md`).

## 30 jours pour laisser un avis, avec un rappel (décidé le 30/09/2026)
Le lendemain du rendez-vous, le client reçoit « Comment s'est passé votre rendez-vous avec Karim ? » ; il peut noter pendant 30 jours après le rendez-vous.
- Exemple : rendez-vous mardi 14/10 → mail le 15/10 → avis possible jusqu'au 13/11.
**Pourquoi :** un avis doit parler d'un souvenir frais.

## Le prestataire répond publiquement (décidé le 30/09/2026)
Le prestataire peut écrire **une seule réponse** par avis, affichée dessous ; il ne peut pas changer la note.
- Exemple : « ★★ En retard d'une heure » → réponse de Karim : « Bouchon sur la rocade, j'avais prévenu par SMS. »

## Filtre de gros mots à l'envoi (décidé le 30/09/2026)
rafals refuse dès l'envoi un avis (ou une réponse du prestataire) qui contient un mot d'une liste de gros mots ; l'auteur doit le réécrire. La liste est modifiable par l'administrateur, sans toucher au code.
- Exemple : « Karim est un [gros mot] » → « Votre avis contient un mot interdit : reformulez-le, s'il vous plaît. »

## Signaler un avis : l'administrateur décide (décidé le 30/09/2026)
En plus du filtre, le prestataire peut cliquer [Signaler cet avis] avec une raison (fausse accusation, coordonnées personnelles…). L'avis reste affiché pendant l'examen ; l'administrateur le laisse, ou le **cache** (sa note ne compte plus) avec un motif envoyé au client. Rien n'est effacé.
- Exemple : « Karim m'a volé un bijou » → Karim signale → l'administrateur demande des preuves, puis cache l'avis : « Accusation grave sans élément : avis caché. »

## Nom affiché : prénom et initiale (décidé le 30/09/2026)
- Exemple : Marie Dupont → « ★★★★★ Marie D., octobre 2026 : ponctuel et soigneux ». (Compte fermé : « Client ayant quitté rafals ».)
**Pourquoi :** l'avis a l'air vrai, sans permettre de retrouver la personne (données personnelles).

## Précisions proposées par Claude (validées par Raphael le 30/09/2026)
- **Un avis par rendez-vous tenu** (pas pour un rendez-vous annulé, expiré, refusé ou marqué absent) ; un client qui revient 3 fois peut laisser 3 avis.
- **Modifier son avis** : possible pendant les 30 jours ; ensuite il est figé. Le client peut le **retirer** à tout moment (il est caché, pas effacé).
- **Texte** : de 10 à 1000 caractères ; la note seule ne suffit pas.
- **Où** : sur la page publique du prestataire (les plus récents d'abord) et, en résumé, dans les résultats de recherche (« 4,5 ★ · 8 avis ») ; la note moyenne compte tous les avis du prestataire, tous métiers confondus.
- La **liste des gros mots** de départ est écrite par Claude et relue par Raphael avant la mise en ligne.

## Précisions prises au lot 4.7 (proposées par Claude, validées par Raphael le 01/10/2026)
- **Filtre** : un mot interdit compte seulement s'il est entier, sans tenir compte des accents ni des majuscules (« Connard » refusé ; « conserve », « concours » acceptés). Il s'applique aussi à la réponse du prestataire. Liste de départ : 50 injures courantes (`backend/app/donnees/mots_interdits.json`, `charger-mots-interdits.bat`), **à relire par Raphael avant la mise en ligne**.
- **Pas d'avis** sur un rendez-vous où une absence a été signalée.
- **Signaler** : une fois par avis, avec une raison d'au moins 5 caractères ; l'administrateur le **laisse** (le signalement est traité) ou le **cache** avec un motif d'au moins 5 caractères envoyé au client.
- **Réponse du prestataire** : de 2 à 1000 caractères.
- **Note affichée** : moyenne des avis visibles (ni retirés, ni cachés) ; un avis modifié, retiré ou caché change aussitôt la note et le classement de la recherche.
- **Rappel** : le lendemain du rendez-vous, à partir de 10 h, une seule fois, s'il n'y a pas encore d'avis ni d'absence.
- Les avis d'un prestataire se voient seulement si sa page publique est visible (activité active).

## Une IA gratuite lit chaque avis (demandé par Raphael le 02/10/2026, lot 4.8)
Réponse de Raphael, mot pour mot : « je vais pas taper a la main chaques mots incorretct donc tu vas me faire un truc automatique pour ca », puis « un service d'ia gratuit pour moi », et le choix « Une IA installée dans rafals ».
- Chaque avis et chaque réponse est lu par une IA libre installée dans rafals (conteneur `moderation`, Detoxify) qui donne une note de 0 à 1 ; à 0,7 ou plus (réglage), le texte est refusé : « Votre avis semble injurieux : reformulez-le calmement, s'il vous plaît. »
- Exemple : « Karim est un gros nul qui arnaque les vieux » est refusé, sans aucun gros mot.
- La liste des mots interdits reste en plus, comme filet de secours ; si l'IA est en panne, seule la liste s'applique (le client n'est jamais bloqué par une panne).
- Les avis ne sortent jamais de rafals (données personnelles).
- **Limite constatée** (essai du 02/10/2026, `scripts/essayer_moderation.py`) : les insultes sont bien refusées (« gros nul qui arnaque les vieux » 0,98 ; « espèce d'incapable » 0,80), les avis négatifs mais polis passent (« travail bâclé » 0,004) ; une **menace** sans insulte (« je vais te retrouver et tu vas le regretter » 0,01) n'est **pas** repérée : elle passe par le signalement à l'administrateur.

## Notation dans les deux sens : le prestataire note aussi le client (sujet 20 ; rédigé par Claude le 04/10/2026 sur le modèle d'AlloVoisins, **validé par Raphael le 04/10/2026** sur la maquette `maquette-niveau-8-demandes.html`)
Demandé par Raphael le 04/10/2026 (« je veux faire le 1,2,3,5,6 »). Sur AlloVoisins, les membres s'évaluent mutuellement après une prestation. Tout ce qui suit est un choix de Claude.
- **Après un rendez-vous tenu**, le prestataire peut noter le client : **1 à 5 ★** et un petit texte (10 à 500 caractères), pendant **30 jours**, comme le client. Un avis par rendez-vous ; mêmes filtres (mots interdits + IA) ; modifiable pendant les 30 jours.
  - Exemple 1 : Karim note Mme Dupont « ★★★★★ Accueillante, la fuite était bien décrite, payé tout de suite. »
  - Exemple 2 : Tom note M. Petit « ★★ Pelouse deux fois plus grande qu'annoncé, a discuté le prix sur place. »
- **Les avis sont sur le compte, avec la moyenne, et un bouton [Voir les avis]** (Raphael, 04/10/2026, mot pour mot : « les avis ils se meterons sur le compte et y'aura la moyenne et si les autres veulent voir il faut qu'il puissent clicer sur voir les avis et la y'a tout les avis »). Partout où le nom d'une personne est affiché à quelqu'un d'autre : « Marie D. · 4,8 ★ · 6 avis [Voir les avis] » ; le bouton ouvre la liste de tous ses avis (note, auteur, mois, texte, réponse), les plus récents d'abord. Sans avis : « Aucun avis pour l'instant », sans bouton.
  - Exemple 1 (prestataire) : dans la conversation, Mme Dupont lit « Karim B. · 4,7 ★ · 3 avis [Voir les avis] » ; c'est aussi ce que montre déjà sa page publique.
  - Exemple 2 (client) : sur la demande « Tondre ma pelouse », Karim lit « Marie D. · 5,0 ★ · 1 avis [Voir les avis] ».
  - Chacun voit sa propre moyenne et tous ses avis sur son compte (« Mes avis reçus »).
- **Les avis sur un client sont visibles de tout le monde** (décidé par Raphael le 04/10/2026 : choix « B. Tout le monde », contre la proposition de Claude « seulement les prestataires concernés »). Chaque client a une **page publique** (`/clients/12`), visible même sans compte.
  - Ce que la page montre (choix de Claude, pour montrer le moins possible) : « Marie D. » (prénom et initiale, jamais le nom complet), « membre depuis septembre 2026 », la moyenne, et tous les avis reçus avec les réponses. **Jamais** : nom complet, ville, adresse, téléphone, mail, demandes, rendez-vous.
  - Exemple 1 : un visiteur sans compte ouvre la page de Marie D. : « 5,0 ★ · 1 avis — ★★★★★ Léa M., coiffeuse, septembre 2026 : À l'heure, très agréable. »
  - Exemple 2 : Karim clique [Voir les avis] sur une demande : il arrive sur la même liste.
  - On arrive sur cette page par [Voir les avis] à côté du nom du client ; elle n'est pas dans la recherche de rafals (qui cherche des prestataires).
  - **Moteurs de recherche** (choix de Claude) : la page demande à Google de ne pas l'enregistrer (*noindex*), pour qu'on ne tombe pas dessus en tapant un prénom.
  - **Loi sur les données personnelles** (à vérifier avant la mise en ligne, comme les autres points juridiques) : rendre publique la note d'un particulier doit être annoncé clairement à l'inscription et dans la page « Données personnelles » ; le client garde le droit de répondre, de signaler un avis, et de tout effacer en fermant son compte.
- **Le client voit ses propres avis reçus** dans « Mon compte › Mes avis reçus », peut **répondre une fois** à chacun et le **signaler** à l'administrateur (qui le laisse ou le cache), exactement comme un prestataire le fait pour les siens.
- **Les deux avis sont indépendants** : chacun paraît dès qu'il est écrit, sans attendre l'autre. (AlloVoisins ne dit pas s'il attend les deux ; choix le plus simple, comme les avis actuels.)
- **Absence** : pas d'avis sur un rendez-vous où une absence a été signalée (règle actuelle) ; l'absence du client reste comptée à part (`RM-RENDEZ-VOUS.md`).
- **Compte fermé** : la page publique du client et les avis qu'il a reçus disparaissent avec lui ; ceux qu'il a écrits restent, signés « Client ayant quitté rafals » (règle actuelle).
- **Pas d'onglet « Noter mes clients »** (Raphael, 04/10/2026, mot pour mot : « noter les clients ca ne doit pas etre un onglet comme ca ca doit juste aparaitre quand un rdv est passé enfin il faut que ca fasse comme sur allo voisin »). Dès que le rendez-vous est passé, une carte apparaît toute seule **dans la conversation** des deux personnes : « Rendez-vous passé · Remplacer un robinet · mardi 29/09 — Comment ça s'est passé avec Marie D. ? [Noter Marie D.] · encore 25 jours ». Le client voit la même carte avec [Noter Karim B.]. Une fois l'avis laissé : « avis laissé ». Le même bouton est aussi sur la ligne du rendez-vous passé (« Mon agenda › Rendez-vous » pour le prestataire, « Mes rendez-vous » pour le client, comme aujourd'hui).
  - Exemple 1 : rendez-vous mardi 29/09 à 9 h → mardi à 9 h 45 (fin du rendez-vous), la carte apparaît chez Karim et chez Mme Dupont ; « Messages (1) » s'allume.
  - Exemple 2 : après 30 jours sans avis, la carte reste mais sans bouton : « Le délai pour noter est passé. »
- **Rappel** : le lendemain du rendez-vous, le prestataire reçoit « Comment s'est passé votre rendez-vous avec Mme D. ? » (une seule fois), comme le client.

## Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Laisser, modifier un avis | Client | Rendez-vous tenu, dans les 30 jours |
| Supprimer son avis | Client (ou prestataire pour un avis sur un client) | À tout moment |
| Répondre en fil, sans limite (lot 19.10) | Tout compte connecté et vérifié | Avis visible ; sous un avis supprimé, seulement aux réponses déjà là |
| Modifier, supprimer ses réponses (lot 19.10) | L'auteur de la réponse | À tout moment |
| ~~Signaler un avis~~ | — | Retiré au lot 19.10 |
| Noter un client (sujet 20) | Prestataire | Rendez-vous tenu avec lui, dans les 30 jours |
| Voir la moyenne et les avis d'un client | Tout le monde, même sans compte | Compte du client pas fermé |
| Modifier la liste des gros mots, effacer un nom dans un texte | Administrateur | — |

## Questions ouvertes
- (aucune)

## Références
- `GLOSSAIRE-METIER.md`, `RM-CLIENTS.md`, `RM-RECHERCHE.md`, `RM-RENDEZ-VOUS.md`

## Notation dans les deux sens : précisions prises au lot 8.5 (choix de Claude le 12/10/2026, en mode « sans question » ; à relire par Raphael)
Construit : noter un client, modifier et retirer son avis (serveur), page publique d'un client, « Mes avis reçus » (répondre une fois, signaler), décision de l'administrateur (serveur), la note à côté du nom, la carte « Rendez-vous passé » dans la conversation. Table à part : `avis_client` (elle n'entre jamais dans le classement de la recherche).
- **Texte d'un avis sur un client** : 10 à 500 caractères ; la réponse du client : 2 à 500.
- **Le client est prévenu par mail** quand il reçoit un avis (« Karim Benali vous a laissé un avis »), sans recopier l'avis.
- **Un avis signalé reste affiché** jusqu'à la décision ; **caché**, il ne compte plus dans la moyenne, le client le voit encore dans « Mes avis reçus » avec le motif, et le prestataire qui l'a écrit reçoit le motif par mail.
- **Un avis retiré par le prestataire** disparaît partout, y compris de « Mes avis reçus ».
- **Moyenne** : arrondie au dixième (« 4,8 ★ · 6 avis ») ; sans avis : « Aucun avis pour l'instant ».
- **Adresse de la page publique** : `/clients/12/avis` (et non `/clients/12`, déjà prise par la fiche « Mes clients » du prestataire).
- **Compte fermé** : la page publique répond « Cette personne n'est pas (ou plus) sur rafals. » ; on ne peut plus la noter.
- **La carte « noter »** apparaît pour chaque rendez-vous tenu des 30 derniers jours entre les deux personnes ; elle reste, grisée (« avis laissé »), jusqu'à la fin des 30 jours.
- **Pas encore fait** : écran d'administration des avis sur un client signalés ; modifier ou retirer son avis à l'écran ; ces avis dans « Télécharger mes données ».

## Décisions de Raphael du 03/12/2026 (documentation seulement, rien de construit)

> Légende : **DÉJÀ DÉVELOPPÉ** · **PRÉVU** · **À DÉCIDER** · **REMPLACÉ**. Ce qui suit l'emporte sur les parties plus haut quand c'est différent.

### Gardé (DÉJÀ DÉVELOPPÉ)
Avis dans les deux sens ; note 1 à 5 ★ + commentaire ; 30 jours après le rendez-vous ; rappel le lendemain ; modifier dans les 30 jours ; réponse publique du prestataire ; nom affiché « Thomas B. ».

### Réponses façon réseaux sociaux — PRÉVU
- **Tout le monde peut répondre** ; réponses **imbriquées** en fils ; **pas de limite** de nombre.
- Une partie des réponses, puis **[Afficher plus]** pour charger la suite.
- Chacun **modifie ou supprime ses propres réponses**.
- **REMPLACÉ** : « une seule réponse par avis » (prestataire et client).
- **À DÉCIDER** : « tout le monde » = toute personne **connectée** (proposition de Claude : oui, il faut un compte pour écrire) ; profondeur des fils (réponse à une réponse : sans limite ?).
  - **TRANCHÉ par Raphael le 03/12/2026 : « Compte obligatoire »**. Tout le monde lit les réponses ; pour en écrire, il faut un compte connecté avec une adresse mail vérifiée ; nom affiché « Prénom N. ». Ex. un visiteur sans compte voit le fil sous l'avis de Thomas mais lit « Connectez-vous pour répondre ». Profondeur des fils : **TRANCHÉ par Raphael (lot 19.10) : « Sans limite »** (une réponse à une réponse à une réponse…, comme sur Reddit).

### Supprimer un avis — PRÉVU
- Le client peut **modifier ou supprimer** son avis **dans les 30 jours**, même s'il a des réponses.
- Avis supprimé : il disparaît, **les réponses restent visibles**, « **Avis supprimé** » s'affiche à sa place.
- **À DÉCIDER (contradiction signalée)** : la règle du 30/09/2026 permettait de **retirer** un avis **à tout moment** ; la décision du 03/12/2026 parle de « dans les 30 jours ». Après 30 jours, peut-on encore le supprimer ?
  - **TRANCHÉ par Raphael le 03/12/2026 : « Oui, à tout moment »**. **Modifier** : seulement dans les 30 jours. **Supprimer** : à tout moment, même des mois après ; « Avis supprimé » s'affiche et les réponses restent. Ex. Thomas laisse un avis sur Karim le 02/10 et le supprime le 15/12 : accepté.
- Ex. Thomas B. supprime le 10/10 son avis du 02/10 ; la réponse de Karim reste sous « Avis supprimé ».

### Plus de signalement des avis — PRÉVU (suppression d'une fonction)
- **REMPLACÉ** : « Signaler un avis : l'administrateur décide » (30/09/2026), et le signalement des avis reçus par un client (04/10/2026). Plus de bouton « Signaler » sur les avis ni sur les réponses ; plus de modération d'avis déclenchée par un signalement.
- **DÉJÀ DÉVELOPPÉ aujourd'hui** (à retirer par un futur lot) : boutons de signalement, onglet « Avis signalés » de l'administration.
- Les avis négatifs restent autorisés.

### Filtre des insultes — PRÉVU (nouveau message)
- ⚠️ « **Votre avis contient des mots injurieux. Veuillez modifier votre texte avant de le publier.** » ; publication bloquée jusqu'à correction ; même règle pour les réponses ; l'IA ne supprime rien et ne sanctionne pas le compte (`RM-IA.md` § 2.2). Le filtre (liste + Detoxify) est DÉJÀ DÉVELOPPÉ ; seul le texte affiché change.

### Note et classement — PRÉVU
- **REMPLACÉ** : la note pondérée avec **5 avis fictifs à 4 ★** (`RM-RECHERCHE.md`, réglages `RECHERCHE_AVIS_FICTIFS = 5`, `RECHERCHE_NOTE_FICTIVE = 4`, toujours dans le code). La moyenne se calcule **seulement sur de vrais avis**.
- À égalité : vraie note, puis **nombre d'avis**.
- Badge **« Nouveau »** gardé. Vérifié dans le code le 03/12/2026 (`services/recherche.py`, `nouveau`) : il signifie « **aucun avis visible** » (0 avis), pas « inscrit récemment ».

### Pastilles de comportement — CONSTRUIT au lot 19.11 (seuils choisis par Claude : voir « Pastilles de comportement — construit au lot 19.11 » en fin de fichier)
- Indicateurs **factuels, automatiques, positifs seulement** (comme sur Vinted) ; pas de pastille négative ni d'avertissement public. Ils évoluent selon le comportement **récent**.
- Prestataires, ex. : « Répond rapidement », « Respecte les délais ».
- Clients, premières idées : « Répond rapidement », « Annule rarement », « Respecte ses rendez-vous », « Confirme rapidement la fin des prestations ».
- Propositions de calcul de Claude (**pas des décisions**) : « Répond rapidement » = réponse médiane de moins de 2 h sur les 90 derniers jours, au moins 5 occasions ; « Annule rarement » = moins de 1 annulation tardive sur 10 rendez-vous sur 6 mois ; pastille retirée sans bruit quand la condition n'est plus remplie.
- Influence sur le classement des prestataires : **À ÉTUDIER** (piste de Claude : départager seulement à note égale, pour ne pas écraser les avis).
- **Contradiction signalée (À DÉCIDER)** : aujourd'hui le compteur « N absences sans prévenir » est **affiché publiquement** sur la page d'un prestataire et montré aux prestataires pour un client (`RM-RENDEZ-VOUS.md`, DÉJÀ DÉVELOPPÉ). C'est un avertissement public négatif, contraire à « positives uniquement ».
  - **TRANCHÉ par Raphael le 03/12/2026** : compteurs d'absences **retirés partout** ; seule la pastille positive « Respecte ses rendez-vous » en tient compte.

## Construit au lot 19.10 (08/12/2026) — structure et précisions choisies par Claude (décision de Raphael du 04/12/2026 : plus de MLD à valider)
- **Table `reponse_avis`** (`db/schema_v41.sql`) : une ligne par réponse ; `avis_id` (avis sur un prestataire) **ou** `avis_client_id` (avis sur un client), jamais les deux ; `parent_id` vide = réponse directe à l'avis, rempli = réponse à une autre réponse ; `auteur_id`, `texte`, `cree_le`, `modifie_le`, `supprime_le`. Rien n'est effacé : une réponse supprimée garde son texte dans la base (jamais montré).
  - Ex. 1 : Karim répond à l'avis de Thomas → `avis_id = 12, parent_id = vide, auteur = Karim`.
  - Ex. 2 : Thomas répond à Karim → `avis_id = 12, parent_id = (la réponse de Karim), auteur = Thomas`.
- Les anciennes réponses uniques (`avis.reponse`, `avis_client.reponse`) sont recopiées dans `reponse_avis` ; les anciennes colonnes restent (historique), plus lues par le code. (Il n'y en avait aucune dans la base au 08/12/2026.)
- **Mêmes fils sous les deux sortes d'avis** (sur un prestataire, sur un client).
- **Répondre** : compte connecté avec adresse vérifiée, sinon « Confirmez d'abord votre adresse e-mail (lien reçu à l'inscription) pour répondre. » ; texte de 2 à 1000 caractères, même filtre d'injures que les avis. Nom affiché « Prénom N. » ; une étiquette « Prestataire » ou « Client » quand c'est une des deux personnes de l'avis. Pas de mail envoyé à chaque réponse (fonction nouvelle : à demander à Raphael si besoin).
- **Modifier, supprimer ses réponses** : à tout moment ; « modifiée » s'affiche à côté de la date. Supprimée avec des réponses dessous : « Réponse supprimée », les réponses restent ; sans réponse dessous, elle disparaît. On ne répond plus à une réponse supprimée.
- **Supprimer son avis** (l'ancien « Retirer ») : à tout moment ; sa note ne compte plus. Avec des réponses : « Avis supprimé » (sans note, sans texte, sans nom) reste affiché avec le fil, mais on ne peut plus répondre directement à l'avis, seulement aux réponses déjà là. Sans réponse : il disparaît.
- **Plus de signalement des avis** : adresses `/signaler` et onglet « Avis signalés » retirés ; les anciens avis cachés par l'administrateur restent cachés (colonnes gardées).
- **Message d'injure** : « Votre avis (Votre réponse) contient des mots injurieux. Veuillez modifier votre texte avant de le publier. », que l'injure vienne de la liste ou de l'IA.
- **Vraie moyenne** dans la recherche ; à égalité, le plus d'avis (`RM-RECHERCHE.md`).
- « Télécharger mes données » : les réponses écrites par la personne (`mes_reponses_aux_avis`).

## Pastilles de comportement — construit au lot 19.11 (08/12/2026), seuils choisis par Claude (Raphael : « peut tu tout faire sans t'arreter sans me demander quoi que ce soit »)
Calculées à chaque affichage (aucune table), positives seulement, retirées sans bruit quand la condition n'est plus remplie. Réglages dans `reglages.py` (`PASTILLE_*`), calcul dans `services/pastilles.py`.
- **« Répond rapidement »** (prestataire et client) : sur les 90 derniers jours, au moins 5 messages reçus auxquels la personne a répondu, et la moitié des réponses en 2 h ou moins (médiane). Une suite de messages de l'autre compte pour une seule occasion, mesurée depuis le premier.
  - Ex. 1 : Karim répond en 10, 30, 45 min, 3 h 20, 5 h, 20 min → médiane 37 min → pastille.
  - Ex. 2 : Marie a répondu 4 fois en 5 min → seulement 4 occasions → pas encore de pastille.
- **« Respecte ses rendez-vous »** : au moins 3 rendez-vous tenus sur les 6 derniers mois et aucune absence comptée.
- **« Annule rarement »** : au moins 5 rendez-vous sur 6 mois (tenus ou annulés), et moins de 1 annulation de dernière minute (moins de 24 h avant) faite par la personne sur 10. Ex. 1 sur 6 → pas de pastille ; 0 sur 10 → pastille. Une annulation faite par l'autre ne compte pas contre elle.
- **Où** : page publique d'un prestataire, page publique d'un client, et pour le prestataire sur la ligne de chaque rendez-vous (pastilles du client). **Pas encore** sur les cartes de la page « Trouver » (en cours de refonte dans une autre conversation).
- **Classement de la recherche** : **aucun effet** pour l'instant (choix de Claude : les avis restent le seul critère de note ; calculer les pastilles de tous les prestataires à chaque recherche ralentirait la page). À revoir si Raphael le souhaite.
- **Pas construit** : « Respecte les délais » (prestataire) et « Confirme rapidement la fin des prestations » (client) : rafals n'enregistre pas encore de délai promis ni de confirmation de fin de prestation.
- Les compteurs publics « N absences sans prévenir » sont retirés (`RM-RENDEZ-VOUS.md`, décision du 03/12/2026).

## Calcul exact de la moyenne (décision de Claude du 09/12/2026, Raphael : « 7 ok »)
- **Un seul calcul partout** (`services/avis.py` `moyenne`) : somme des notes des avis visibles ÷ nombre d'avis, **arrondie au dixième le plus proche, 0,05 vers le haut**, calculée en nombres entiers (pas d'erreur d'arrondi de virgule). Avant, 7 endroits la calculaient chacun à sa façon (certains n'arrondissaient pas, d'autres arrondissaient « au pair »).
- Exemple 1 : 5 + 5 + 4 = 14 sur 3 avis → 4,666… → **4,7**. Exemple 2 : 97 sur 20 avis → 4,85 → **4,9** ; 85 sur 20 → 4,25 → **4,3**.
- **Le classement de la recherche suit la note affichée** : deux prestataires qui affichent « 4,9 ★ » sont à égalité, et celui qui a le plus d'avis passe devant (avant : 4,90 sur 2 avis passait devant 4,86 sur 80 avis alors que les deux montraient « 4,9 »). La vraie moyenne reste la règle (pas d'avis fictifs) : 5,0 sur 1 avis passe toujours devant 4,9 sur 80 avis.
- Concerne : recherche et plan, page du prestataire, abonnements, messagerie, page publique d'un client, carte de visite, « Mon entreprise » (tableau et concurrents), statistiques de l'administration.
