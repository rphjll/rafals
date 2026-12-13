# Paramètres — Interface

> **Changé le 13/12/2026** (Raphael : « tu me remete comme avant […] faut que ca soit les meme regles qu'avant ») 🔎 à vérifier par Raphael. « Mon compte » est revenu comme avant l'audit du 12/12/2026 : e-mail, mot de passe, adresse de secours, code sur un nouvel appareil. Nom, téléphone, adresse, données et fermeture sont dans « Mon profil › Mon compte » ; les appareils connectés, dans l'en-tête.
> - Gardé de l'audit, sur téléphone : les onglets glissent, une flèche à droite montre qu'il en reste ; « Ma formule » tient dans l'écran avec ses 3 colonnes, et sa fenêtre a [Annuler].

## Partie « Mes coordonnées » (prestataire seulement, lot 19.15, 08/12/2026 ; RM-PRESTATAIRES § « Coordonnées publiques du prestataire »)
- **Menu** : choix « Mes coordonnées » (icône téléphone), après « Ma formule », seulement pour un prestataire ; adresse `/parametres?onglet=coordonnees`. Fichier : `components/prestataire/ReglagesCoordonnees.vue`.
- Petit texte : « Ce que les clients voient sur votre page, en plus des messages. Rien n'est affiché sans votre accord. » Puis une carte à 2 lignes, chacune avec un interrupteur (coupé au départ) :
  - « Téléphone » + son numéro (« 06 12 34 56 78 ») ; sans numéro : « Aucun numéro : ajoutez-le dans Mon profil » (lien) et l'interrupteur grisé ;
  - « E-mail » + son adresse.
- Effet immédiat : « Votre téléphone est affiché sur votre page. » / « Votre e-mail n'est plus affiché sur votre page. »

## Partie « Ma formule » (prestataire seulement, 08/12/2026 ; RM-PAIEMENTS § N15)

Demande de Raphael : « oe voila peut on le mettree en place » (rafals gratuit / prémium, choix A : chaque prestataire choisit). 🔎 À vérifier à l'écran.
- **Menu** : 4ᵉ choix « Ma formule » (icône fusée), seulement pour un prestataire ; adresse `/parametres?onglet=formule`. Cette partie ouverte, la page passe à 1 100 px de large (Raphael : « fait le tableau plus large » ; `App.vue`).
- **Un seul tableau** (refait le 08/12/2026 d'après une capture montrée par Raphael : « fait plus dans ce style la ») : titre « Ma formule », « Comparez les deux formules », puis deux colonnes encadrées. En tête de colonne : « Gratuit » (« 0 € · sans commission », « Pour toujours ») et « Prémium » en vert (« 0 € / mois · 5 % de commission », « Sans engagement » ; vert choisi par Raphael le 08/12/2026, « B »), chacune avec son bouton : étiquette verte « Votre formule » sur la sienne ; sinon [Passer en prémium] (bouton vert), [Revenir au gratuit] (bouton blanc), « À partir du 01/01/2027 » si un retour est prévu, ou « Bientôt » si le prémium n'est pas ouvert.
- **Lignes du tableau** : par partie en gras (Le prix · Travailler · Argent · Gérer et se faire connaître · Démarches), puis « · fonction » avec ✓ vert, ✕ rouge ou un texte (« 0 € », « 5 % », « Bientôt ») ; la colonne de sa formule est en vert clair. Liste : `outils/formules.ts`.
- **Carte « Ma carte pour la commission »** (11/12/2026, `components/formule/CarteCommission.vue`), au-dessus du tableau, en prémium ou s'il reste une somme due, seulement si Stripe est branché : « **Visa •••• 4242** » ; « Quand un client vous paie en espèces, chèque ou virement, rafals prend ses 5 % sur cette carte. Ex. 50 € en espèces : 2,50 €. » ; « Reste à payer : **2,50 €** » si besoin ; [Enregistrer ma carte] ou [Changer de carte] → page de Stripe, puis retour ici avec « Carte Visa •••• 4242 enregistrée. » Refusée : « Votre carte Visa •••• 4242 a été refusée par votre banque. »
- **Fenêtres** : « Passer en rafals prémium ? » (tout s'ouvre tout de suite ; « rafals prend 5 % sur chaque paiement, automatiquement. Pour les paiements en espèces, chèque ou virement, elle est prise sur votre carte bancaire : vous l'enregistrez une seule fois, sur la page sécurisée de Stripe. Ex. 50 € en espèces : 2,50 €. Chaque mois, une facture vous en donne la liste. » ; après le choix, la page de Stripe s'ouvre s'il n'a pas encore de carte) ; « Revenir à rafals gratuit ? » (« Vous gardez le prémium jusqu'au 31/12/2026… »).
- **Retour prévu** : bandeau orange « Vous repassez en rafals gratuit le 01/01/2027. » avec [Rester en prémium].
- Fichiers : `components/formule/ReglagesFormule.vue`, `composables/useFormule.ts`, `pages/ParametresPage.vue`.

## Depuis le 08/12/2026 : menu à gauche, une partie à la fois (l'emporte sur les sections plus bas)

Demande de Raphael, mot pour mot : « change la page des paramètres car elle n'est pas propre pas compréhensible y'a trop de trucs dans tout les sens », puis « met plutot des onglets de coté genre a gauche », puis « oui » à la maquette `.doc/ihm/maquette-parametres-simple.html` (https://claude.ai/artifact/Gdnjc5oDbduA5cMw2VaJrY). Ce que font les réglages ne change pas ; seule la présentation change.
- **Titre « Paramètres »**, sans phrase dessous.
- **Menu à gauche** (220 px, reste en place quand on fait défiler) : « Mon compte », « Notifications », « Apparence », chacun avec une petite icône ; la partie choisie est en vert clair et elle seule s'affiche à droite. Sous 700 px de large (téléphone) : les 3 choix côte à côte en haut, sans icône. La partie est dans l'adresse : `/parametres` (Mon compte), `/parametres?onglet=notifications`, `/parametres?onglet=apparence` (`AppOnglets`, variante `cote`). Les anciennes adresses `#securite`, `#abonnements`, `#notifications` et `/alertes` ouvrent la bonne partie.
- **Sans être connecté** : pas de menu, seulement le thème.
- **Une ligne courte par réglage** (classe `ligne-reglage`) : petite icône (cachée sur téléphone), nom en gras, valeur actuelle en gris, bouton ou interrupteur à droite. Les explications longues sont dans les fenêtres.
- **Mon compte** : « Adresse e-mail · julie.zztest@example.com [Changer] » ; « Mot de passe · •••••••• [Changer] » (la fenêtre dit : « Vos autres appareils devront se reconnecter ; celui-ci reste connecté. ») ; « Adresse de secours · Aucune » avec l'étiquette orange « Conseillé » et [Ajouter] (ou l'adresse, [Changer] et [Retirer]) ; « Code sur un nouvel appareil · Un code par e-mail avant d'ouvrir votre compte » avec son interrupteur (le couper ouvre « Couper le code sur un nouvel appareil ? »).
- **Notifications** : d'abord « Nouvelles demandes près de chez vous » (prestataire seulement) : une ligne par métier (« Plombier · Dans 20 km autour de Pessac »), « Par e-mail » [Chaque demande | Le soir à 18 h | Jamais] avec une phrase dessous, « Sur ce téléphone » ; puis « Les prestataires que vous suivez » : « Un créneau se libère », « Un nouveau métier », « Retour après une absence », chacun avec un exemple court (« « Karim est libre jeudi à 14 h 00 » »), et dessous « Couper un seul prestataire : Mes abonnements ».
- **Apparence** : « Thème » [Automatique | Clair | Sombre] et une phrase courte.
- Fichiers : `pages/ParametresPage.vue`, `components/ui/AppOnglets.vue`, `components/compte/ReglagesSecurite.vue`, `components/abonnements/ReglagesAbonnements.vue`, `components/alertes/ReglagesAlertes.vue`, `components/alertes/CarteNotifications.vue` (option `simple`), `outils/abonnements.ts`, `style.css` (`cadre-cote`, `onglets-cote`, `ligne-reglage`) ; liens : `ConfirmerEmailPage.vue`, `MesAbonnementsPage.vue`, `router.ts`, `MoiPage.vue`.

## Depuis le 10/11/2026 : identique à la grande maquette (lots 14.5 et 14.6)

Demande de Raphael, mot pour mot : « je veux que ca soit exactement pareil que la maquette et tu fais l'agenda pareil que la maquette ». Maquette : `.doc/ihm/maquette-site-complet.html`. Les styles de la maquette sont recopiés dans `frontend/src/style.css` ; les sections plus bas décrivent le fonctionnement, qui ne change pas sauf mention ici.

- « Apparence » : une carte, « Thème » en 3 cases collées **[Automatique | Clair | Sombre]** et l'explication du choix dessous (les petits aperçus de couleurs sont retirés).
- « Mes abonnements : ce qui vous est envoyé » : 3 lignes avec un **interrupteur** (`components/ui/AppInterrupteur.vue`) et un exemple.
- « Nouvelles demandes » (prestataire) : une ligne par métier avec son interrupteur, « Par mail » en 3 cases collées [À chaque demande | Un mail le soir à 18 h | Aucun mail] et l'explication, puis « Sur ce téléphone » avec son interrupteur.
- « Mon agenda » passe en sombre comme le reste (plus d'ancien style à part).


> Fichiers : `frontend/src/pages/ParametresPage.vue`, `frontend/src/composables/useTheme.ts`, `frontend/index.html` (premier affichage), `frontend/src/style.css` (couleurs sombres, aperçus `apercu-clair` / `apercu-sombre`).
> Demande de Raphael du 17/10/2026 : « je veux un theme sombre a mon site ou je pourrais le changer dans un nouvel onglet qui vas s'appeler parmettre qui sera quand je clic sur le nom de mon compte en haut a droite ». Maquette validée le même jour (« ok vsy ») : https://claude.ai/artifact/Qki4gKVhQiBKKdLggDGkJd (`.doc/ihm/maquette-parametres.html`).

## Où la trouver
- Adresse : `/parametres`.
- Dans la liste qui s'ouvre sous le prénom, en haut à droite : « Mon profil », **« Paramètres »**, « Administration » (administrateurs), [Se déconnecter]. Sur téléphone, la même ligne est dans le menu ☰.
- La page s'ouvre aussi sans être connecté (le réglage ne dépend pas du compte), mais le lien n'est que dans la liste du compte.

## Contenu
1. Titre « Paramètres », phrase « Réglez rafals comme vous le préférez. »
2. Carte « Apparence », choix « Thème » en 3 cases côte à côte (l'une sous l'autre sur téléphone), chacune avec un petit aperçu de couleurs au-dessus du texte :
   | Case | Petit texte | Effet |
   |---|---|---|
   | Automatique (choix de départ) | Comme votre téléphone ou votre ordinateur | Clair le jour, sombre si l'appareil est réglé en sombre ; change tout seul si l'appareil change |
   | Clair | Fond blanc, toujours | Toujours clair sur cet appareil |
   | Sombre | Fond noir, plus doux le soir | Toujours sombre sur cet appareil |
3. Phrase sous les cases : « Le choix est gardé sur cet appareil. Sur un autre téléphone ou ordinateur, vous le refaites une fois. »
4. **Carte « Mes abonnements : ce qui vous est envoyé »** (21/10/2026, tout compte connecté ; ancre `#abonnements`) : phrase « Pour tous les prestataires que vous suivez, sur votre téléphone. », puis 3 cases cochées au départ, chacune avec un exemple : « Créneau libre » (Ex. « Karim est libre jeudi 23/10/2026 à 14 h 00 »), « Nouveau métier » (Ex. « Karim propose maintenant : Chauffagiste »), « Retour après une absence » (Ex. « Karim reprend son activité ce lundi 03/11/2026 »). Chaque clic est enregistré tout de suite (« Enregistré ») ; en cas d'échec, la case revient. En bas : « Pour ne plus rien recevoir d'un prestataire en particulier : [🔕 Rendre muet] dans **Mes abonnements** » (lien). Règles : `RM-ABONNEMENTS.md`.
5. **Partie « Notifications : être prévenu des nouvelles demandes »** (21/10/2026, venue de « Mon activité › Alertes ») : seulement pour un prestataire. Pour quels métiers, « Sur ce téléphone », comment par mail. Détail : `RM-ALERTES-IHM.md`. Ex. Karim (Électricien) la voit ; Julie, cliente, ne voit que « Apparence ».

## Comportement
- Un clic sur une case change les couleurs de tout le site tout de suite, sans bouton « Enregistrer ». Message court de 3 secondes : « Thème sombre activé. », « Thème clair activé. » ou « Thème automatique : comme votre appareil. ».
- Le choix est gardé dans le navigateur de l'appareil (clé `rafals-theme` : `clair` ou `sombre` ; rien = Automatique). **Aucune donnée dans la base** (décision de Raphael du 17/10/2026). Exemples : Karim choisit « Sombre » sur son PC → son PC reste sombre, même après déconnexion ; son téléphone reste en « Automatique » tant qu'il n'y change rien.
- Navigation privée ou stockage refusé : le thème change quand même, mais revient à « Automatique » à la prochaine ouverture.
- Le thème est posé avant l'affichage de la page (petit script dans `index.html`), pour éviter un éclair blanc au chargement en sombre.
- « Mon agenda » passe aussi en sombre.
- La page « Pas de connexion » (`public/hors-ligne.html`) suit toujours seulement le réglage de l'appareil.

## Partie « Sécurité » (lot 19.8, construit le 05/12/2026 ; ancre `#securite`)
Tout compte connecté, juste après « Apparence ». Composant `components/compte/ReglagesSecurite.vue`. Règles : `RM-COMPTES.md` (lot 19.8).
- **Code par e-mail sur un appareil nouveau** : interrupteur, allumé par défaut. Exemple dessous : « Ex. sur l'ordinateur d'un ami, rafals vous envoie un code à 6 chiffres avant d'ouvrir votre compte. Conseillé. » L'allumer : tout de suite (« Code par e-mail activé. »). L'éteindre : fenêtre « Couper le code par e-mail ? », phrase d'avertissement, champ « Votre mot de passe », [Couper le code] → « Code par e-mail coupé. » ; mauvais mot de passe → « Le mot de passe n'est pas le bon. » dans la fenêtre.
- **Mot de passe** · [Changer] : fenêtre « Changer mon mot de passe » (mot de passe actuel, nouveau mot de passe « Au moins 6 caractères. »), [Valider] → « Votre mot de passe est changé. Vos autres appareils devront se reconnecter. »
- **Adresse e-mail** (l'adresse actuelle écrite dessous) · [Changer] : fenêtre « Changer mon adresse e-mail » (votre mot de passe, nouvelle adresse), [Valider] → « Un lien vient d'être envoyé à la nouvelle adresse : cliquez-le pour finir (valable 24 heures). » Le lien ouvre la page « Adresse changée » (`RM-CONFIRMER-EMAIL-IHM.md`).
- **Adresse de secours** (lot 19.9, 08/12/2026) : l'adresse écrite dessous, ou « Aucune. Sans elle, si vous perdez l'accès à votre adresse, votre compte ne pourra pas être récupéré. » ; [Ajouter] (ou [Changer] s'il y en a une) et [Retirer]. Fenêtre « Adresse de secours » : explication (« Une autre adresse à vous (ex. julie.m@gmail.com)… »), votre mot de passe, adresse de secours, [Valider] → « Un lien vient d'être envoyé à l'adresse de secours : cliquez-le pour finir (valable 24 heures). » Fenêtre « Retirer l'adresse de secours ? » : avertissement, mot de passe, [Retirer] → « Adresse de secours retirée. »
- Les erreurs du serveur s'affichent dans la fenêtre, qui reste ouverte.

## Écrans : changements décidés le 03/12/2026 (pas construits)
> Rien n'a changé à l'écran. Ces changements sont décidés par Raphael mais pas développés ; règles dans les fichiers cités.
- Double authentification : **construite au lot 19.8** (partie « Sécurité » ci-dessus).
- Agent personnel : désactivé par défaut, [Activer] ; fréquence des conseils (immédiat, quotidien, hebdomadaire) ; voir et supprimer sa mémoire (`RM-IA.md`).

## Mes agences (lot 19.18, 08-09/12/2026)
- Nouvelle partie **« Mes agences »** (petit dessin bâtiment) dans « Paramètres », pour **tout compte connecté**.
- **Agences où je travaille** (si invité ou employé) : une ligne par agence : nom, « Vous invite depuis le 08/12/2026 à gérer son agenda. » [Accepter] [Refuser] ; une fois accepté : « Vous gérez son agenda. » [Voir l'agenda] [Quitter].
- **Mes agences** (prestataire) : titre et [Ajouter une agence…] ; phrase « Chaque agence a sa page, ses avis, son agenda et son SIRET… ». Une carte par agence : nom en gras ; « Talence · SIRET 91234567800022 (à vérifier) · Stripe commun » ; badge vert « Gérée en ce moment » ou bouton [Gérer cette agence] (message « Vous gérez maintenant « Coiffure Léa Talence ». », l'en-tête et « Mon agenda » suivent). Sous-partie « Employés » : une ligne par personne (« Sarah M. », e-mail, badge « employé·e » vert ou « invité·e » gris, [Retirer] / [Annuler]) ; sans employé : ce qu'un employé peut et ne peut pas faire ; champ « Inviter un employé » (aide « L'adresse de son compte rafals, ex. sarah.martin@gmail.com ») et [Inviter] → « Invitation envoyée à sarah.martin@gmail.com. ».
- **Fenêtre « Ajouter une agence »** : explication (ce qui est repris, horaires à remplir) ; « Nom de l'agence » (ex. « Coiffure Léa Talence »), « Ville », « SIRET de cette agence » (14 chiffres), case « Encaisser sur le même compte Stripe que l'agence que je gère » (cochée) ; [Ajouter] [Annuler] ; erreur dans la fenêtre (ex. « Ce SIRET est déjà celui d'une autre de vos agences : chaque agence a son propre SIRET. »). Réussite : « Agence « Coiffure Léa Talence » ajoutée : vous la gérez maintenant. »
- **Page « Agenda · Coiffure Léa Talence »** (`/agences/57/agenda`, `pages/AgendaAgencePage.vue`) : « ‹ Mes agences » ; « Rendez-vous à venir » (« 12/12/2026 à 10 h 00 – 10:45 · Marie D. », badge « confirmé » / « en attente ») ; « Fermer un créneau » (Jour, De, À, Motif facultatif, « Les rendez-vous déjà pris pendant ce créneau sont gardés. », [Fermer ce créneau] → « Créneau fermé : plus aucune réservation possible pendant ce temps. ») ; « Créneaux fermés » avec [Rouvrir] → « Créneau rouvert. ».
- Fichiers : `components/prestataire/ReglagesAgences.vue`, `pages/AgendaAgencePage.vue`, `pages/ParametresPage.vue`, `router.ts`.
