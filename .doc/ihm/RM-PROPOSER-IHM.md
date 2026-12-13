# Proposer mes services / Mon profil — Interface

## « Vous recevrez … » sous les prix (08/12/2026 ; RM-PAIEMENTS § N15.8)

🔎 À vérifier à l'écran. En rafals prémium seulement, sous un prix tapé : « Vous recevrez **99,75 €** (5 % pour rafals) » pour 105 €. Endroits : [Prix…] de « Mes métiers », l'ajout d'un métier, la fenêtre « Faire une proposition » (sous la grille prix / durée / jour / heure), le total d'un devis. Composant unique `components/formule/RecuApresCommission.vue` ; calcul `apresCommission` dans `outils/prix.ts` (même arrondi que le serveur).

> **Changé le 09/10/2026** (lot 9.3, retrait des annonces) : dans la carte « Mes métiers », les phrases ne parlent plus d'annonces (« Vous n'apparaissez plus dans les recherches de ce métier. », « Coiffeur repris : vous apparaissez de nouveau dans ses recherches. ») ; carte « Paiement par carte » : « Vous pouvez accepter la carte dans vos propositions. »

> **Renommé le 07/10/2026** (demande de Raphael : « l'onglet actuel mon activité il vas s'appeler mon profil ») : partout où ce document écrit « Mon activité » pour cette page, lire **« Mon profil »** (entrée du menu, titre de la page, fils d'Ariane, messages « page « Mon profil » »). « Mon activité » désigne maintenant la page d'ensemble `/mon-activite` (`RM-MON-ACTIVITE-IHM.md`). Le contenu de la page ne change pas.

> Fichiers : `frontend/src/pages/ProposerPage.vue`, `frontend/src/components/prestataire/FormulaireProfil.vue`, `FicheActivite.vue`, `CarteMesAnnonces.vue`, `CarteMetiers.vue`, `frontend/src/components/CarteAdresse.vue` (local), `frontend/src/components/AppChoixCommune.vue`, `frontend/src/outils/prestataires.ts`. Construit au lot 2.5 (29/09/2026), complété au lot 3.2 (29/09/2026). Règles : `RM-PRESTATAIRES.md`, `archives/RM-ANNONCES.md`. Maquettes : `maquette-lot-2.5-prestataire.html`, `maquette-lot-3.2-annonces.html`.

> ⚠️ **Depuis le 07/10/2026, « Mon profil » et « Mon compte » sont une seule page** (`/profil`, `frontend/src/pages/ProfilPage.vue`), ouverte par le rond des initiales : voir `RM-PROFIL-IHM.md`. `ProposerPage.vue` n'existe plus ; `/proposer` mène à `/profil` ; pour un client, « Proposer mes services » est une carte de cette page, dont le bouton déplie le formulaire. Les cartes décrites ci-dessous n'ont pas changé.

> **07/10/2026 : la carte « Mon local » n'existe plus** ; l'adresse du local est la carte « Mon adresse » (`RM-PROFIL-IHM.md` § « Une seule adresse »).

## Page `/proposer`
Entrée de menu « Proposer mes services », qui devient « Mon activité » quand le compte a un profil de prestataire. Contenu centré (720 px au maximum).

**(pas connecté)** carte « Proposer mes services » — « Connectez-vous pour proposer vos services. » — [Se connecter] puis [Créer mon compte] (secondaire).

## Sans profil : « Proposer mes services »
1. Titre « Proposer mes services ».
2. (adresse non vérifiée) bandeau orange « Vérifiez d'abord votre adresse e-mail (lien reçu par mail), puis revenez proposer vos services. » — pas de formulaire.
3. (16-17 ans sans accord accepté) bandeau orange « Il faut d'abord que l'accord de tes parents soit accepté. » + [Mon compte] — pas de formulaire.
4. Sinon : « Créez votre profil de prestataire : les clients vous trouveront dès que vous publierez votre première annonce. » puis le formulaire.

## Formulaire du profil (création et modification) — refait le 11/12/2026
Demande de Raphael du 11/12/2026, mot pour mot : « améliore modifier mon profil car c pas compréhensible et pas tres ouf fin jsp c des trucs qui se suivent ca donne pas envie et c complex ». Fichier : `prestataire/FormulaireProfil.vue`.

**À côté (en haut sur téléphone, collé à droite sur ordinateur) : « Ce que verront les clients »**, qui se remplit pendant qu'on tape : photo ou initiales, nom (« Votre nom » en gris tant qu'il est vide), métiers (« Plombier · aussi Jardinier »), « 📍 Part de Pessac, se déplace jusqu'à 15 km », début de la présentation (« Votre présentation apparaîtra ici. » en gris), et une barre « 3/4 » des étapes remplies. Deux colonnes seulement s'il y a la place (pas dans la boîte « Proposer mes services »).

**4 étapes, chacune dans sa carte, titre en question ; le rond du numéro devient un ✓ vert une fois l'étape remplie :**
1. **Comment vous appeler ?** — « Votre nom ou celui de votre entreprise » * ; aide « Ex. « Julie Martin » ou « Net & Clair ». »
2. **Que faites-vous ?** — « Votre métier » * (recherche sans les dossiers). Une fois choisi : « Vous faites autre chose ? (facultatif, 5 au plus) », pastilles « Électricien × », recherche « Ajouter un métier » (« Tapez les premières lettres, ex. « jard » »). Sans SIRET vérifié : sous le métier principal et sous chaque métier secondaire (10/12/2026, remplace le bandeau du 25/11) : un métier « petits travaux » affiche le bandeau gris « Sans SIRET, vos clients verront « Plombier (petits dépannages) », avec la pastille « Non pro ». » ; un métier à diplôme affiche le bandeau orange « 🔒 « Coiffeur / Coiffeuse » demande un diplôme. Ajoutez-le dans « Mon profil › Mes diplômes » (sur l'honneur, avec une photo) pour répondre à ses demandes, ou créez votre auto-entreprise. » avec [Créer mon auto-entreprise] ; un métier libre n'affiche rien (règle : `RM-METIERS-SANS-SIRET.md`). (`prestataire/AlerteMetierSansSiret.vue`).
3. **Où travaillez-vous ?** — « Votre ville » * ; « Jusqu'à quelle distance ? » en boutons collés 5 · 10 · 15 · 25 · 50 · 100 km (15 au départ ; une distance déjà enregistrée hors liste, ex. 30 km, est ajoutée) ; « Où se passe le travail ? » : Chez le client / Chez moi / Les deux. Hors « Chez le client » : « Pensez à remplir « Mon adresse ». Votre rue n'est montrée à un client qu'après un rendez-vous. »
4. **Présentez-vous (facultatif)** — « Quelques mots pour vos clients », compteur « 57 / 1000 » ; aide « Ex. « Plombière depuis 8 ans, je viens avec mon matériel. Devis gratuit. » »

**SIRET** (dernière carte) : SIRET vérifié → une ligne « ✓ SIRET vérifié · 443 061 841 00047 » ; sinon [Vous avez un SIRET ? Ajoutez-le ›] qui ouvre le champ « Votre SIRET » (aide « Avec un SIRET vérifié : factures, devis et plus de limites. ») ; déjà rempli → le champ est ouvert.

**Erreur** : bandeau rouge au-dessus des boutons : message du serveur (ex. « Ce SIRET appartient à « GOOGLE FRANCE »… »), ou « Étape 1 : écrivez le nom que verront les clients. » / « Étape 2 : choisissez votre métier. » / « Étape 3 : choisissez votre ville. »
**Boutons** : création [Proposer mes services] → « Votre profil de prestataire est créé. » ; modification [Enregistrer] + [Annuler] (secondaire).

## Avec un profil : « Mon activité »
1. Titre « Mon activité ».
2. Bandeau selon le statut : bloqué (rouge) « Votre profil est bloqué par l'administrateur de rafals : contactez-le. » ; en pause (orange) « Votre profil est en pause : vous n'apparaissez plus dans les recherches. Vos rendez-vous déjà pris restent. » ; arrêté (orange) « Votre activité est arrêtée : ce profil n'est plus visible ni modifiable. »
3. Carte du profil : photo ronde (ou initiales « KB »), nom affiché + badge d'état (actif vert, en pause gris, bloqué rouge, arrêté gris) ; puis :
   - Métier : « Plombier · aussi Électricien, Chauffagiste »
   - Zone : « Pessac (33600), jusqu'à 15 km »
   - SIRET : badge (« SIRET vérifié » vert, « À vérifier » orange, « SIRET refusé » rouge, « Sans SIRET » orange), le numéro lisible « 443 061 841 00047 », et si non vérifié « pas de facture ni de devis » (« espèces seulement » jusqu'au 25/11/2026) (+ « (nouvel essai automatique auprès de l'État) » si à vérifier)
   - Présentation (si remplie)
   - Boutons [Modifier mon profil] → le formulaire prérempli ; [Changer ma photo] → choix d'un fichier JPG ou PNG → « Photo enregistrée. » (absents si arrêté)
   - **Carte « Photos de mon travail »** (ajoutée le 07/10/2026, `frontend/src/components/prestataire/CartePhotosTravail.vue`, juste sous la carte du profil ; absente si arrêté) : phrase « Montrez ce que vous savez faire : une cuisine posée, une haie taillée… 10 photos au plus (JPG ou PNG, 5 Mo chacune). Les 2 premières sont sur votre carte dans « Trouver un prestataire ». » ; les photos en vignettes (4/3), chacune avec [Retirer] (rouge clair) → « Photo retirée. » ; « Aucune photo pour l'instant. » s'il n'y en a pas ; [Ajouter une photo] → choix d'un fichier → « Photo ajoutée. » ; à 10 photos, le bouton laisse la place à « 10 photos : retirez-en une pour en ajouter une autre. »
   - Carte « Visibilité » : la phrase est maintenant « Vous apparaissez dans les recherches tant que votre activité est active. » (plus besoin d'annonce, 07/10/2026).
4. **Carte « Mes annonces » : cachée depuis le 05/10/2026** (annonces retirées, `RM-PRESTATAIRES.md` § « Sans annonces » ; le fichier `CarteMesAnnonces.vue` existe encore, il sera supprimé au lot 9.3). Elle affichait : « 3 en ligne sur 20 » à droite du titre ; « Vous apparaissez dans les recherches grâce à vos annonces en ligne. » (ou, sans annonce en ligne, « Aucune annonce en ligne : écrivez-en une pour que les clients vous trouvent. ») ; [Voir mes annonces] (s'il en a) → `/mes-annonces`, [Écrire une annonce] → `/mes-annonces/nouvelle`.
5. Carte « Mes métiers » (RM-ANNONCES : pas de bouton « supprimer ») : une ligne par métier, séparées par un trait. **Depuis le 03/10/2026, la date d'arrêt se règle dans « Mon agenda › Calendrier », bouton [Date d'arrêt]** (`RM-AGENDA-IHM.md`) : ici elle est seulement affichée.
   - Principal : « Plombier » + badge vert « principal » ; si date d'arrêt : « Arrêt prévu après le 15/11/2026 : ensuite, Électricien deviendra votre métier principal. » (ou « c'est votre seul métier ; votre profil restera affiché, sans annonce. »).
   - Secondaires : « Électricien » (+ « Arrêt prévu après le 31/12/2026. »).
   - Arrêtés : « Chauffagiste » + badge gris « arrêté depuis le 31/08/2026 », « Ses annonces sont en pause : reprenez le métier, puis republiez-les. » ; [Reprendre ce métier] (principal) → « Chauffagiste repris : republiez ses annonces dans « Mes annonces ». »
   - Note : « Ajouter un métier : [Modifier mon profil]. Arrêter un métier : dans Mon agenda › Calendrier (lien), bouton « Date d'arrêt ». Après cette date, les annonces du métier sont mises en pause (gardées), et les rendez-vous de ce métier pris après cette date sont annulés (clients prévenus). »
6. Carte « Mon local » (carte commune des adresses) : vide « Pas de local : ajoutez son adresse si des clients viennent chez vous (salon, atelier…). » + [Ajouter l'adresse de mon local] ; enregistrée : l'adresse sur 2 ou 3 lignes, « Pour vos annonces « chez moi ». Les clients voient seulement la ville ; la rue, après avoir réservé. », [Modifier], [Effacer l'adresse] (danger) — refus affiché dans la carte : « Des annonces en ligne ont lieu chez vous : mettez-les en pause ou changez leur lieu d'abord. » ; formulaire comme « Mon adresse » (RM-COMPTE-IHM).
7. Carte « Visibilité » (absente si arrêté) : « Vous apparaissez dans les recherches tant que votre activité est active et qu'une annonce est en ligne. » ; boutons [Mettre en pause] (secondaire) ou [Reprendre mon activité] (principal), et [Arrêter mon activité…] (danger) → fenêtre « Arrêter votre activité ? » (« C'est définitif… Pour une absence, choisissez plutôt « Mettre en pause ». ») : [Arrêter définitivement] / [Annuler]. Bloqué : les deux boutons sont verrouillés 🔒 avec la raison dans la bulle.

## Carte « Paiement par carte » (lot 5.2, 02/10/2026 ; maquette `maquette-lot-5.2-paiements.html`)
Fichier : `frontend/src/components/prestataire/CartePaiementCarte.vue`, placée après « Mes annonces » (absente si arrêté). Règles : `RM-PAIEMENTS.md`. Badge à droite du titre selon l'état :
> **Changé le 13/12/2026** (🔎 à vérifier par Raphael, `RM-PAIEMENTS.md` § N17) : un **déroulé en 3 étapes** numérotées (ronds orange) : « Vous appuyez sur [Activer le paiement par carte] » ; « Pas de compte Stripe ? Vous le créez… Déjà un compte ? Connectez-vous avec ce compte… » ; « C'est relié tout seul. ». Il remplace la phrase sous le bouton. Badges : « bientôt », « pas activé », « à finir », « document demandé », « vérification par Stripe », « refusé par Stripe » (rouge, sans [Continuer chez Stripe]), « activé ». Au retour de Stripe, la ligne s'ouvre toute seule dans l'onglet « Mon activité ».
- **Carte pas encore ouverte sur rafals** (pas de clés Stripe) : badge « bientôt », « Bientôt sur rafals. Vous n'avez rien à faire pour l'instant : voici comment ça se passera. », puis les mêmes explications et les 3 étapes, sans case ni bouton.
- ~~Sans SIRET vérifié : [Activer le paiement par carte] verrouillé~~ (retiré le 25/11/2026, demande de Raphael : la carte s'ouvre aussi sans SIRET). Sans SIRET, la carte « À activer » ajoute la phrase « Sans SIRET aussi : Stripe vous demande seulement votre pièce d'identité et votre RIB. Sans SIRET, pas de facture. »
- **À activer** (badge gris « pas activé ») : explication (paiement en réservant sur la page de Stripe, argent bloqué jusqu'au rendez-vous, versé 48 h après) ; « Exemple : Coupe à 50 € : rafals garde 2,50 € (5 %), Stripe 1,00 € de frais, vous recevez **46,50 €**. » ; « Remboursements : si vous refusez, annulez ou êtes absent… les frais de Stripe restent à votre charge. » ; case « J'accepte que rafals fasse mes factures à ma place, à mon nom (mandat de facturation). * » (seulement la première fois) ; erreur du serveur au-dessus du bouton (ex. « Cochez la case : vous acceptez que rafals fasse vos factures à votre place. ») ; [Activer le paiement par carte] → la page de Stripe (identité, RIB).
- **En vérification** (badge orange « vérification par Stripe ») : bandeau orange « Stripe vérifie vos informations : cela prend de quelques minutes à 2 jours. Vos annonces proposent les espèces en attendant. » ; [Continuer chez Stripe] [Actualiser] → « Paiement par carte activé. » ou « Toujours en cours de vérification par Stripe. »
- **Activé** (badge vert « activé ») : « Vos annonces qui acceptent la carte la proposent aux clients. » + « Mandat de facturation accepté le 02/10/2026. Vos paiements : « Mon agenda › Paiements ». »
- Retour de la page de Stripe (`?stripe=retour`) : « Merci : Stripe vérifie vos informations. » (si pas encore activé), puis l'adresse redevient `/profil?onglet=activite`. `?stripe=recommencer` (page de Stripe expirée) : une nouvelle page s'ouvre toute seule.

## ~~Carte « TVA »~~ (lot 5.4, 03/10/2026 ; **retirée le 17/10/2026** : la TVA s'active toute seule par la barre de « Mon activité », voir `RM-MON-ACTIVITE-IHM.md`)
Fichier : `frontend/src/components/prestataire/CarteTva.vue`, après « Paiement par carte ». Case « Je facture la TVA » (enregistrée au clic) → « Vos prochains devis indiqueront la TVA. » / « Vos prochains devis seront sans TVA (mention 293 B). » ; « Non coché : … « TVA non applicable, art. 293 B du CGI » (auto-entrepreneur en franchise). Coché : un taux par ligne (5,5 %, 10 % ou 20 %) et les totaux HT, TVA, TTC. Vaut pour vos prochains devis. »

## Liens vers le guide « Créer mon auto-entreprise » (lot 6.2, 03/10/2026)
Sans profil, sous le formulaire : « Pas encore d'entreprise ? [Créer mon auto-entreprise] ». Dans « Mon activité », carte « Paiement par carte » sans SIRET vérifié : [Pas de SIRET ? Créer mon auto-entreprise : le guide]. Voir `RM-CREATION-AUTO-ENTREPRISE-IHM.md`.

## SIRET déjà rempli (lot 7.2, 04/10/2026)
Quand on arrive de « Créer mon auto-entreprise » (carte « Vous avez déjà une entreprise ? » sans profil, ou dossier accepté sans profil), le champ « SIRET (facultatif) » est déjà rempli (adresse `/proposer?siret=91234567800017`). Les boutons vers la création d'entreprise s'appellent maintenant [Créer mon auto-entreprise] (plus « : le guide »), car rafals fait la démarche.
