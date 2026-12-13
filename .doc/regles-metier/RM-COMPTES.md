# Règle métier — Comptes et connexion (sujet 01)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Validé et formalisé le 27/09/2026 (phase 6 du démarrage).

## Objectif
Comment on crée un compte sur rafals, comment on se connecte, et qui a quels droits (client, prestataire, administrateur).

## Principes
- Un seul compte par personne, qu'elle soit cliente, prestataire, ou les deux (voir `GLOSSAIRE-METIER.md`, décidé le 27/09/2026).

## Inscription par adresse mail et mot de passe (décidé le 27/09/2026)
On s'inscrit avec son adresse mail et un mot de passe. rafals envoie un mail avec un lien à cliquer, pour prouver que l'adresse appartient bien à la personne. Tant que le lien n'est pas cliqué, le compte ne peut rien réserver ni publier.
- Exemple 1 : Mme Dupont s'inscrit avec `dupont.marie@gmail.com` le 27/09 à 20 h, clique sur le lien reçu à 20 h 02 → compte utilisable.
- Exemple 2 : Karim s'inscrit avec `karim.plomb@gmial.com` (faute de frappe) → il ne reçoit jamais le mail, le compte reste inutilisable ; il peut se réinscrire avec la bonne adresse.
**Pourquoi :** sans adresse vérifiée, impossible d'envoyer les confirmations de rendez-vous, les factures ou le lien « mot de passe oublié ».
Pas de bouton « Continuer avec Google » pour commencer (pourra s'ajouter plus tard).

## Même inscription pour tous, puis « Proposer mes services » (décidé le 27/09/2026)
Tout le monde s'inscrit de la même façon. Un compte neuf est un compte **client**. Pour devenir prestataire, on clique dans son compte sur « Proposer mes services » et on remplit son profil de prestataire (métier, ville, SIRET s'il en a un). Le compte reste aussi client.
- Exemple 1 : Mme Dupont s'inscrit, réserve un ménage ; elle ne voit jamais les écrans prestataire.
- Exemple 2 : Julie s'inscrit, clique « Proposer mes services », choisit « Femme de ménage », « Nantes », SIRET 912 345 678 00014 → elle devient prestataire, et peut toujours réserver un plombier comme cliente.
**Pourquoi :** une seule porte d'entrée, plus simple ; et un client peut devenir prestataire plus tard sans rien recréer.

## Âge : aucun minimum pour le compte, 16 ans pour proposer ses services (décision de Raphael du 11/12/2026, remplace celle du 27/09/2026)
Raphael, mot pour mot : « il faut avoir 16 ans quand on créé un compte c faux il ne doit pas y avoir ca si il met 14 ans par exemple cb juste il ne pourras pas proposer ses services le bouton proposé mes services sera toujours la mais si il veut le faire il y aura un message comme quoi il est trop jeune le bloquant et l'obligant a recréé un compte si il veut le faire avec plus de 16 ans ».
- **Créer un compte : aucun âge minimum.** Avant 18 ans, l'accord des parents vérifié reste nécessaire pour réserver ou publier (inchangé).
- **Proposer ses services : 16 ans ou plus**, même avec l'accord des parents. Le bouton [Proposer mes services] reste visible ; un clic montre : « Il faut avoir au moins 16 ans pour proposer vos services sur rafals : vous pourrez le faire à partir du 12/05/2028. La date de naissance d'un compte ne peut pas être changée : si la vôtre est fausse, il faut créer un nouveau compte. » Le serveur refuse aussi (`droits.exiger_age_prestataire`).
- **La date de naissance ne se change jamais** (déjà le cas) : quelqu'un qui s'est trompé doit créer un nouveau compte.
- Décision de Claude : le même compte devient permis **le jour des 16 ans** (l'âge se calcule chaque jour), sans rien recréer. Ex. Emma, née le 12/05/2012, inscrite à 14 ans : refusée le 11/12/2026, permise dès le 12/05/2028 (avec l'accord de ses parents jusqu'à 18 ans).
- Exemple : Noé, 12 ans, crée un compte, réserve un cours de guitare une fois l'accord de ses parents accepté ; [Proposer mes services] → le message bloquant.
- ~~⚠️ Point de loi non tranché~~ → **tranché le 11/12/2026** (Raphael : « A »), voir « Accord des parents en ligne » ci-dessous.

### Ancienne règle (27/09/2026), remplacée le 11/12/2026
On peut créer un compte dès 16 ans. Entre 16 et 18 ans, il faut l'accord écrit des parents, vérifié avant que le compte puisse réserver ou publier. Moins de 16 ans : inscription refusée.
- Exemple 1 : Lucas, 16 ans, veut proposer du soutien scolaire → il s'inscrit, envoie l'accord signé de ses parents ; tant que l'accord n'est pas vérifié, il ne peut rien publier.
- Exemple 2 : Emma, 15 ans → inscription refusée.
- Exemple 3 : Mme Dupont, 54 ans → aucune démarche en plus.
**Pourquoi :** un mineur ne peut pas signer seul un contrat ni payer seul ; devenir auto-entrepreneur avant 18 ans demande une autorisation des parents.

## Administrateurs (décidé le 27/09/2026)
Au départ, Raphael est le seul administrateur. Il pourra donner ce rôle à d'autres personnes plus tard depuis son compte (Raphael : « je vais peut etre ajouter quelques potes mais ca je suis pas sur »), et le leur retirer.
- Exemple 1 : à la mise en ligne, seul le compte de Raphael voit l'écran « Administration ».
- Exemple 2 : en 2027, Raphael nomme son ami Tom administrateur → Tom voit l'écran « Administration » ; Raphael peut le lui retirer à tout moment.
**Cas limite tranché :** il reste toujours au moins un administrateur ; on ne peut pas retirer le rôle au dernier.

## Mot de passe (proposé par Claude, validé par Raphael le 27/09/2026)
- Au moins 10 caractères. Ex. `soleil` est refusé ; `MaisonBleue44` est accepté.
- Mot de passe oublié : on tape son adresse mail, rafals envoie un lien valable 1 heure pour en choisir un nouveau. Ex. lien envoyé à 14 h 00, cliqué à 15 h 10 → expiré, il faut en redemander un.
- Après 5 mauvais mots de passe de suite, la connexion est bloquée 15 minutes. **Pourquoi :** empêche un pirate d'essayer des milliers de mots de passe.
- Le mot de passe n'est jamais stocké en clair : même l'administrateur ne peut pas le lire.

## Rester connecté (proposé par Claude, validé par Raphael le 27/09/2026)
On reste connecté 30 jours sur son appareil, sauf si on clique « Se déconnecter ». Ex. Julie se connecte sur son téléphone le 01/10 ; le 20/10 elle ouvre rafals → toujours connectée.

## Précisions prises au lot 1.1 (proposé par Claude, validé par Raphael le 28/09/2026)
- **Lien de vérification valable 7 jours**, utilisable une fois ; un nouveau lien peut être redemandé. Ex. Mme Dupont s'inscrit le 01/10 et clique le 09/10 → lien expiré, elle en redemande un.
- **On peut se connecter avant d'avoir vérifié son adresse** (on ne peut simplement rien réserver ni publier, voir plus haut).
- **Même message pour une adresse inconnue et un mauvais mot de passe** : « Adresse mail ou mot de passe incorrect. » ; et « mot de passe oublié » répond toujours la même chose. **Pourquoi :** un inconnu ne doit pas pouvoir tester si Mme Dupont a un compte sur rafals. **Limite connue :** l'inscription, elle, répond « Un compte existe déjà avec cette adresse mail » (sinon la personne ne comprendrait pas pourquoi elle ne peut pas s'inscrire).
- **Après un changement de mot de passe oublié, tous les appareils connectés sont déconnectés.** Ex. Julie change son mot de passe depuis son ordinateur → elle doit se reconnecter sur son téléphone. **Pourquoi :** si quelqu'un avait volé son mot de passe, il est mis dehors.

## Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Créer un compte | Toute personne | Aucun âge minimum (11/12/2026) ; accord des parents vérifié avant 18 ans pour réserver ou publier ; 16 ans pour proposer ses services |
| Réserver | Titulaire d'un compte | Adresse mail vérifiée |
| Devenir prestataire (« Proposer mes services ») | Titulaire d'un compte | Adresse mail vérifiée |
| Nommer ou retirer un administrateur | Administrateur | Jamais retirer le dernier |

## Désactivation / clôture / suppression
- Désactiver un compte (réversible) : l'administrateur peut bloquer un compte (ex. faux prestataire). Détail dans le sujet 16.
- Fermer son compte et effacer ses données : traité dans le sujet 03 « Clients et données personnelles ».

## Valeurs figées
Aucune pour ce sujet.

## Accord des parents : dépôt et vérification (décidé au lot 1.3, validé par Raphael le 28/09/2026)
- Le compte de 16 ou 17 ans dépose lui-même l'accord signé de ses parents : **PDF, JPG ou PNG, 5 Mo au maximum** (rafals vérifie le contenu du fichier, pas seulement son nom).
- **Un seul accord en attente à la fois.** Un administrateur le regarde, puis l'accepte ou le **refuse avec un motif** ; après un refus, on peut en déposer un nouveau.
  - Ex. Inès dépose une photo floue → refusée, motif « Signature illisible » → elle renvoie un PDF → accepté.
- **Peut réserver ou publier** = adresse vérifiée ET (18 ans ou plus, OU accord accepté). Ex. Lucas, 16 ans, adresse vérifiée, accord en attente → non ; accepté → oui.
- Chaque dépôt et chaque décision sont écrits au journal des actions.
- Le 1er administrateur est nommé une seule fois avec `nommer-premier-administrateur.bat` ; les suivants depuis l'écran Administration.

## Questions ouvertes
- (aucune)

## Références
- `GLOSSAIRE-METIER.md`, `PRESENTATION.md`

## Après l'audit du 14/11/2026 (corrections de Claude, à confirmer par Raphael)
- Inscription et « Mes informations » : adresse mail bien formée, téléphone avec au moins 9 chiffres, prénom et nom de 60 caractères au plus sans « < » ni « > », 120 ans au plus, mot de passe de 200 caractères au plus.
- Mot de passe trop facile refusé : un ou deux caractères répétés (« aaaaaaaaaa »), une suite de chiffres (« 1234567890 »), ou un mot de passe très courant (« Motdepasse1 », « azertyuiop »).

## Sécurité des comptes — décisions de Raphael du 03/12/2026 (documentation seulement, rien de construit)

> Légende : **DÉJÀ DÉVELOPPÉ** · **PRÉVU** · **À ÉTUDIER / À DÉCIDER** · **REMPLACÉ**. Valeurs actuelles lues dans `backend/app/reglages.py` et `services/comptes.py` le 03/12/2026.

| Sujet | Aujourd'hui dans le code | Décision du 03/12/2026 | État |
|---|---|---|---|
| Longueur du mot de passe | 10 à 200 caractères | **6 à 200 caractères** | REMPLACÉ, PRÉVU |
| Mots de passe « trop simples » refusés (`trop_simple`) | Oui | **Aucune autre règle de complexité** | REMPLACÉ, PRÉVU |
| Erreurs de connexion | 5 erreurs → 15 min de blocage | 10 premières erreurs sans blocage ; à la 10e, **1 minute** ; puis durée **croissante**, comme sur un téléphone ; **e-mail** à chaque blocage | REMPLACÉ, PRÉVU ; progression À ÉTUDIER |
| E-mail de vérification à l'inscription | Obligatoire pour réserver ou publier | Obligatoire (gardé) | DÉJÀ DÉVELOPPÉ |
| Double authentification | Non | **Activée par défaut pour tous**, désactivable / réactivable dans Paramètres ; 2e vérification à chaque connexion si activée | PRÉVU ; méthodes À ÉTUDIER |
| Durée de session | 30 jours | **6 mois** | REMPLACÉ, PRÉVU |
| Appareils connectés | Le navigateur est noté à la connexion (`session`), rien à l'écran | Petite pastille **« Appareils connectés »** en haut ; liste ; déconnecter un appareil ; pas de grande page | PRÉVU |
| Changement de mot de passe (connecté) | **N'existe pas** (seulement « mot de passe oublié ») | Toutes les autres sessions déconnectées + **e-mail de confirmation** | PRÉVU |
| Nouvelle connexion depuis un nouvel appareil | Rien | **E-mail seulement**, pas de notification rafals | PRÉVU |
| Changement d'adresse e-mail | **N'existe pas** (« plus tard », 29/09/2026) | Mot de passe actuel demandé ; ancienne adresse prévenue ; e-mail de confirmation à la nouvelle | PRÉVU |
| Lien de vérification | 7 jours, une seule fois | **24 h**, une seule fois, **30 s** entre deux demandes, **l'ancien lien devient invalide** dès qu'un nouveau part | REMPLACÉ, PRÉVU (aujourd'hui un nouveau lien n'invalide pas l'ancien, aucune attente) |
| Lien « mot de passe oublié » | 1 h, une seule fois ; tous les appareils déconnectés après le changement | 1 h, une seule fois, **30 s** entre deux demandes, l'ancien lien invalide | PARTIELLEMENT DÉVELOPPÉ |
| Perte d'accès à l'e-mail | Rien | Récupération « à la manière de Google », **sans SMS**, **sans codes de récupération** | À ÉTUDIER |
| Limite par adresse IP | Aucune | **Pas pour l'instant** (risques à signaler seulement) | DÉCIDÉ |
| Jeton anti-falsification (CSRF) | Aucun ; cookie `SameSite=Lax` + envois en JSON | Analyse d'abord, aucune modification décidée | À ÉTUDIER (ci-dessous) |

Exemples :
- `soleil` (6 caractères) devient accepté ; `azertyuiop` aussi (plus de refus des mots de passe courants).
- Julie se trompe 10 fois : bloquée 1 minute + e-mail ; 11e erreur : bloquée plus longtemps (ex. 5 minutes : valeur à décider).

### Progression du blocage — À ÉTUDIER (propositions de Claude, pas des décisions)
- Façon des téléphones : après la 10e erreur 1 min, puis 5 min, 15 min, 1 h, plafond 1 h ou 24 h.
- Exemple de suite : erreurs 10 → 1 min ; 11 → 5 min ; 12 → 15 min ; 13 et plus → 1 h. Le compteur revient à zéro après une connexion réussie.
- Risque signalé : sans limite par adresse IP, un pirate peut essayer 10 mots de passe **sur chaque compte** ; avec des mots de passe de 6 caractères sans règle, c'est un vrai risque. La double authentification par défaut le réduit fortement.
- Risque inverse : un pirate peut faire bloquer exprès le compte de quelqu'un (blocage croissant). Le plafond limite la gêne.

### Méthodes de double authentification — À ÉTUDIER
- Code à 6 chiffres par **e-mail** : simple, gratuit ; mais si la boîte mail est piratée, les deux étapes tombent.
- **Application d'authentification** (Google Authenticator, Microsoft Authenticator…) : gratuit, plus sûr ; demande une installation et une solution en cas de téléphone perdu.
- Clés d'accès (*passkeys*) : très sûres, plus complexes à construire.
- Pas de SMS (cohérent avec la récupération sans SMS, et coûteux).
- Proposition de Claude : e-mail par défaut, application d'authentification au choix.

### Récupération sans accès à l'e-mail — TRANCHÉ le 08/12/2026, construit au lot 19.9 (voir plus bas) ; les pistes ci-dessous sont gardées pour mémoire
Ce que Google décrit (pages lues le 03/12/2026 : https://support.google.com/accounts/answer/7299973 et https://support.google.com/accounts/answer/183723) : répondre au plus de questions possible ; utiliser un **appareil et un lieu habituels** ; donner le **dernier mot de passe** dont on se souvient (ou un ancien) ; une **adresse e-mail de secours** liée au compte ; un **contact de récupération** (utilisable 7 jours après son acceptation) ; pendant 7 jours après un changement, des codes peuvent partir vers les anciennes informations. Google utilise aussi un téléphone de récupération, **écarté** par Raphael (pas de SMS).
Non trouvé sur ces pages : date de création du compte, questions secrètes, délai d'attente général. **Rien n'est inventé ici.**
Pistes pour rafals (Claude, **pas des décisions**) : adresse e-mail de secours ; reconnaissance d'un appareil déjà connecté (session de 6 mois encore valide) ; ancien mot de passe ; informations que seul le titulaire connaît (dernier rendez-vous, dernier prestataire réservé) ; délai d'attente avec e-mail à l'ancienne adresse avant de changer quoi que ce soit ; en dernier recours, vérification par l'administrateur.

### Protection CSRF — analyse (aucune modification faite)
- Constat (code relu) : cookie de session `HttpOnly`, `SameSite=Lax` ; le serveur reçoit du JSON. Avec `SameSite=Lax`, un autre site ne peut pas envoyer le cookie sur une requête `POST` faite en arrière-plan ; un formulaire HTML d'un autre site ne sait pas envoyer du JSON avec le bon type sans être bloqué par le navigateur.
- Risques qui restent : (1) une adresse qui accepterait un envoi « formulaire » au lieu de JSON ; (2) une action déclenchée par un `GET` ; (3) un sous-domaine de rafals compromis (les sites vitrines `*.rafals.fr` prévus sont « même site » au sens de SameSite) ; (4) un vieux navigateur.
- Ce qu'il faudrait vérifier : toutes les adresses qui modifient quelque chose sont en `POST`/`PUT`/`DELETE` et exigent du JSON ; aucune ne change rien en `GET`.
- Options : contrôle de l'en-tête `Origin` (simple, sans changer les écrans) ; jeton CSRF (« double envoi ») ; passer à `SameSite=Strict` (gêne : un lien venu d'un e-mail arrive déconnecté).
- **Faisable par Claude sans intervention de Raphael ?** Le contrôle d'`Origin` touche le serveur seulement, mais c'est une zone « connexion et sécurité » : il demande l'accord de Raphael (et la routine du soir n'a pas le droit d'y toucher). **Recommandation de Claude** : contrôle d'`Origin` avant les sites vitrines ; aucune modification décidée.

### HTTPS et `COOKIE_SECURISE=oui`
- Aujourd'hui `COOKIE_SECURISE` vaut « non » par défaut (`config.py`) : normal sur le PC, qui n'a pas de HTTPS. **Le mettre à « oui » sur le PC empêcherait de se connecter** (le navigateur refuserait d'envoyer le cookie en HTTP).
- Il doit être mis à « oui » **sur le serveur en ligne**, avec HTTPS, à la mise en ligne (lot 13.4). **Non modifié** le 03/12/2026 : tâche limitée à la documentation, et pas de serveur en ligne.

### Construit au lot 19.7 (03/12/2026) — tests passés (suite complète du 05/12/2026), pas regardé à l'écran
- **Mot de passe** : 6 à 200 caractères, plus aucune autre règle (`trop_simple` retiré). Ex. « soleil » et « aaaaaa » acceptés, « abc12 » refusé.
- **Blocage** (durées proposées par Claude, acceptées par Raphael le 03/12/2026 : « vas y prohaine étape ») : rien avant la 10e erreur de suite ; 10e → **1 min**, 11e → **5 min**, 12e → **15 min**, 13e et suivantes → **1 h** ; le compteur revient à 0 après une connexion réussie ou un mot de passe changé. **Un e-mail à chaque blocage** (« connexion à votre compte bloquée », durée, heure de fin, lien « mot de passe oublié »). **Chaque blocage est noté au journal des actions** (action `bloque_connexion`, nombre d'erreurs et durée ; ajouté le 04/12/2026). Réglages `ECHECS_AVANT_BLOCAGE`, `BLOCAGE_DUREES`.
- **Session** : 6 mois (183 jours), cookie compris.
- **Liens** : vérification 24 h, mot de passe 1 h, une seule fois ; **30 secondes** au moins entre deux liens du même genre (la demande en trop est ignorée sans rien dire par le serveur ; l'écran affiche « Patientez encore 20 secondes… ») ; un nouveau lien rend aussitôt l'ancien inutilisable (« Ce lien a expiré. Demandez-en un nouveau. »). Réglage `LIEN_ATTENTE`.
- **Appareils connectés** : `GET /api/appareils-connectes` (sessions ouvertes, la plus récente en haut, « Chrome sur Android », « cet appareil ») et `POST /api/appareils-connectes/{id}/deconnecter` (seulement ses propres appareils, sinon « n'existe pas » ; écrit au journal des actions). Pastille dans l'en-tête (`RM-ENTETE-IHM.md`).
- Choix de Claude : la reconnaissance du navigateur est regroupée dans `services/navigateur.py` (servait déjà aux retours) ; pas de changement de la base (la table `session` gardait déjà l'appareil).
- Les éléments suivants sont faits au lot 19.8 (ci-dessous).

### Construit au lot 19.8 (05/12/2026) — tests passés, pas regardé à l'écran
- **Double authentification = code par e-mail, seulement sur un appareil nouveau** (choix de Raphael du 05/12/2026 parmi 3 : « Code par e-mail (Recommandé) » ; écartés : une application d'authentification au choix, un code à chaque connexion). Activée par défaut pour tous, **comptes déjà créés compris** (`compte.double_authentification`, `schema_v39.sql`).
  - Bon mot de passe sur un appareil nouveau → pas de session ; code à **6 chiffres** par e-mail, **10 minutes**, **5 essais**, une seule fois ; un nouveau code rend l'ancien inutilisable. L'écran montre l'adresse à moitié cachée (ex. `j•••@gmail.com`). Le code mail dit d'où vient la connexion (« Chrome sur Android, le 05/12/2026 à 13 h 10 »).
  - Bon code → session ouverte et **appareil reconnu pendant 1 an** (cookie `rafals_appareil`, prolongé à chaque connexion ; table `appareil_reconnu`) : plus de code sur ce navigateur.
  - Ex. Julie sur son téléphone habituel → connectée tout de suite ; sur l'ordinateur d'un ami → code 482913 ; 5 codes faux → « Trop d'essais : reconnectez-vous pour recevoir un nouveau code. »
  - Le navigateur où l'on **s'inscrit** est reconnu tout de suite (choix de Claude : pas de code juste après l'inscription).
  - **Couper le code** (« Paramètres › Mon compte ») demande le mot de passe et envoie un e-mail ; le remettre, non. Noté au journal (`double_authentification`).
- **E-mail à chaque appareil nouveau** : quand il n'y a pas eu de code (double authentification coupée), e-mail « nouvelle connexion à votre compte ». Avec le code, le mail du code sert d'avertissement (choix de Claude : pas 2 e-mails pour la même connexion).
- **Changer son mot de passe une fois connecté** : mot de passe actuel demandé ; nouveau de 6 caractères au moins ; **les autres appareils sont déconnectés, celui-ci reste connecté** ; e-mail de confirmation ; noté au journal (`changer_mot_de_passe`).
- **Changer son adresse e-mail** : mot de passe demandé ; adresse valide et libre ; lien de confirmation à la **nouvelle adresse** (**24 h**, une seule fois, 30 s entre deux demandes) ; l'**ancienne adresse est prévenue** ; rien ne change avant le clic ; au clic, l'adresse est vérifiée d'office ; noté au journal (`changer_email`, avant / après). Ex. julie@gmail.com → julie@orange.fr.
- Réglages : `DOUBLE_AUTHENTIFICATION_PAR_DEFAUT`, `CODE_CONNEXION_DUREE`, `CODE_CONNEXION_ESSAIS_MAX`, `APPAREIL_RECONNU_DUREE`, `LIEN_CHANGER_EMAIL_DUREE`.
- Adresses du serveur : `POST /api/connexion` (réponse **202** + `attente` quand un code est demandé), `POST /api/connexion/code`, `POST /api/moi/double-authentification`, `POST /api/moi/mot-de-passe`, `POST /api/moi/email`, `POST /api/comptes/changer-email`.
- Base (`schema_v39.sql`, structure choisie par Claude, copie de sécurité `db-sync/avant-schema_v39.sql`) : `compte.double_authentification`, tables `appareil_reconnu` et `code_connexion`, `jeton_mail.nouvel_email` et usage `changer_email`.

### Construit au lot 19.9 (08/12/2026) — tests passés, pas regardé à l'écran
- **Décision de Raphael du 08/12/2026** (3 choix proposés) : « **Seulement e-mail de secours** ». Écartés : une demande vérifiée par l'administrateur avec 7 jours d'attente (seule ou en plus). **Sans adresse de secours, un compte dont on a perdu l'adresse ne peut pas être récupéré** : il faut en créer un autre.
- **Ajouter une adresse de secours** (« Paramètres › Mon compte ») : mot de passe demandé ; adresse valide, différente de la principale, qui ne sert à aucun autre compte (ni comme principale, ni comme secours) ; lien de confirmation **à l'adresse de secours** (24 h, une seule fois, 30 s entre deux demandes) ; l'adresse principale est prévenue ; **elle ne sert qu'après le clic** ; noté au journal (`email_secours`). Ex. julie@orange.fr ajoute julie.m@gmail.com.
- **Ce qu'elle reçoit** : le lien « mot de passe oublié » et le code de connexion partent aux **deux** adresses. Dans « Mot de passe oublié », on peut taper l'une ou l'autre.
- Ex. Julie n'a plus accès à julie@orange.fr : elle tape julie.m@gmail.com dans « Mot de passe oublié », choisit un nouveau mot de passe, se connecte (le code arrive aussi sur Gmail), puis change son adresse principale dans « Paramètres › Sécurité » (le lien part à la nouvelle adresse ; l'ancienne est seulement prévenue).
- **Retirer** : mot de passe demandé ; l'adresse principale est prévenue ; noté au journal. **Changer** = en ajouter une autre (même parcours).
- Si l'adresse de secours devient l'adresse principale, il n'y a plus d'adresse de secours.
- Fermeture du compte : l'adresse de secours est effacée. « Télécharger mes données » la contient.
- Base : `compte.email_secours` (unique), usage `email_secours` de `jeton_mail` (`schema_v40.sql`, structure choisie par Claude ; copie `db-sync/avant-schema_v40.sql`). Réglage `LIEN_EMAIL_SECOURS_DUREE`.
- Adresses du serveur : `POST /api/moi/email-secours`, `POST /api/moi/email-secours/retirer`, `POST /api/comptes/email-secours`.

## Accord des parents en ligne et pause avant 15 ans (décision de Raphael du 11/12/2026) — CONSTRUIT, À VÉRIFIER
Raphael, mot pour mot : « A mais comment le parent signe […] une petite barre pour montrer qu'il ne peut rien faire, et un bouton signé […] pour le parent […] une petite autorisation […] et si tout est valide, c'est bon, et il peut faire tout et tout. »
- **Moins de 15 ans sans accord : le compte peut seulement regarder.** Il ne peut ni ouvrir une conversation, ni envoyer un message, ni s'abonner, ni réserver, ni faire de proposition ou de demande. Raison : loi Informatique et libertés, art. 45 (avant 15 ans, l'accord des parents dès l'inscription). Ex. Noé, 14 ans, crée son compte, cherche un professeur de guitare, mais [Écrire] lui répond : « Tu as moins de 15 ans : il faut d'abord l'accord de tes parents (Mon profil › Accord de tes parents). En attendant, tu peux seulement regarder. »
- **15 à 17 ans sans accord** : inchangé : il ne peut ni ouvrir de conversation, ni réserver, ni publier ; il peut s'abonner. Proposer ses services : 16 ans et l'accord.
- **Bandeau sur chaque page** tant que l'accord manque (tout mineur) : « 🔒 Ton compte attend l'accord de tes parents : en attendant, tu peux seulement regarder. » (moins de 15 ans) ou « Pour écrire aux prestataires ou réserver, il faut l'accord de tes parents. » (15-17 ans), avec [Demander l'accord].
- **Comment le parent signe** (décision de Claude : en ligne, sans fichier ni administrateur, le plus simple pour tout le monde) :
  1. Le mineur (adresse mail déjà vérifiée) écrit l'adresse de son père, de sa mère ou de son tuteur, ex. sophie.martin@gmail.com, et clique [Envoyer la demande à mon parent]. Refusé : sa propre adresse, une adresse mal écrite.
  2. Le parent reçoit « rafals : Noé vous demande votre accord », avec un lien valable **7 jours**.
  3. Le lien ouvre la page « Autorisation parentale », sans compte : qui demande (nom, date de naissance, âge), ce que rafals permet, puis « Votre prénom et votre nom » (ex. Sophie Martin), « Vous êtes : Mère / Père / Tuteur légal », la case « Je suis le parent ou le tuteur légal de Noé et je l'autorise à utiliser rafals. » et [Je donne mon accord] ; ou « Je refuse ».
  4. Accepté : **aussitôt valable**, Noé peut tout faire (sauf proposer ses services avant 16 ans) ; il reçoit un mail. Refusé : « Ton parent a refusé. » ; il peut renvoyer une demande.
- Renvoyer le mail ou changer d'adresse : le lien d'avant ne marche plus. Un lien ne sert qu'une fois.
- Gardé comme preuve : adresse du parent, nom écrit, lien (père, mère, tuteur), date et heure de signature, dans `accord_parental` (`db/schema_v57.sql`) et le journal des actions.
- Limite connue : rafals ne peut pas être sûr que l'adresse est vraiment celle d'un parent (un enfant pourrait donner une autre de ses adresses). C'est la méthode habituelle des sites ; le dépôt d'un accord en fichier, vérifié par un administrateur, existe toujours côté serveur.
- Code : `services/accords.py` (`demander_au_parent`, `accord_du_lien`, `signer`), `services/droits.py` (`en_attente_des_parents`, `exiger_accord_avant_15_ans`), `routes/accords.py`, `reglages.AGE_ACCORD_POUR_TOUT` (15) et `ACCORD_LIEN_DUREE` (7 jours). Tests : `tests/test_accord_parents_en_ligne.py`.
