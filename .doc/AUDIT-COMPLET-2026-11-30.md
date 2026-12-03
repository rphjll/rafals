# rafals — Audit complet et documentation de référence (30/11/2026)

> **Pour qui** : une IA (ou une personne) qui doit comprendre rafals sans accès à l'ordinateur de Raphael, pour l'aider à décider de la suite.
> **Comment ce document a été fait** : audit **en lecture seule** par Claude le 30/11/2026. Lecture du code (`backend/`, `frontend/`, `moderation/`, `db/`), de la documentation (`.doc/`), et de la vraie base par des requêtes en lecture seule. **Rien n'a été modifié** (ce fichier mis à part). Les tests n'ont **pas** été relancés (ils écrivent dans la base de test) ; les écrans n'ont **pas** été regardés dans un navigateur (aucun outil installé).
> **Copie en ligne** : la page privée est fabriquée à partir de ce fichier ; les deux ont toujours le même contenu.
> **Mise à jour du 30/11/2026 (2e série de décisions)** : paiements (§ 12.1), réclamations (§ 8.3, 9, 13), décisions (§ 14), questions (§ 15), vérifications (§ 16). Documentation seulement : aucun code, aucune configuration, aucune base modifiés.
> **Mise à jour du 03/12/2026 (3e série de décisions, révision 3)** : nouvelles décisions de Raphael sur les demandes publiques, la messagerie, les paiements, les réclamations, l'IA, la sécurité, l'administration, les avis, les promotions, les établissements multiples (**§ 18**) ; contradictions (**§ 19**) ; questions ouvertes (**§ 15**, réécrit). **Les faits techniques vérifiés (§ 2 à § 11) restent ceux du 30/11/2026** : une décision nouvelle ne rend rien « opérationnel ». Documentation seulement : aucun code, aucune configuration, aucune base modifiés.

## Historique des révisions
| Révision | Date | Contenu |
|---|---|---|
| 1 | 30/11/2026 | Audit en lecture seule du code, de la base et de la documentation. |
| 2 | 30/11/2026 | 2e série de décisions (paiements avec 5 % payés par le client, réclamations). **En partie remplacée par la révision 3.** |
| 3 | 03/12/2026 | 3e série de décisions (§ 18) ; 5 % payés par le client **abandonnés** ; commission mensuelle facturée au prestataire ; plus de messagerie libre ; page publique « Demandes ». |
> **Nom du projet** : **rafals** (base `rafals_db`, domaine prévu `rafals.fr`). « Rafale » était une faute de frappe dans une consigne.

## Statuts utilisés

| Statut | Sens précis dans ce document |
|---|---|
| **OPÉRATIONNELLE** | Code complet, tests automatiques au vert, **validé à l'écran par Raphael** (lot marqué ✅ dans `.doc/SUIVI-DEV.md`). |
| **À VÉRIFIER** | Code complet et testé automatiquement, mais **pas encore validé à l'écran par Raphael** (lot 🔎). Fonctionne probablement ; non prouvé par un humain. |
| **PARTIELLEMENT DÉVELOPPÉE** | Une partie existe, une partie manque (détaillé à chaque fois). |
| **PRÉSENTE MAIS DÉFECTUEUSE** | Existe, mais un défaut est identifié. |
| **NON DÉVELOPPÉE** | Rien dans le code. |
| **PRÉVUE** | Décidée ou souhaitée par Raphael, pas construite. |

Règle de lecture : aucune fonctionnalité n'est dite « opérationnelle » sur la seule présence d'un fichier ou d'un bouton.

---

## 1. Présentation générale

**rafals** est une place de marché (*marketplace*) **généraliste** française de **mise en relation** entre :
- des **clients particuliers**, qui **publient des demandes** (« Tondre ma pelouse samedi à Pessac, 40 € ») ou cherchent un prestataire ;
- des **prestataires** : auto-entrepreneurs, sociétés, ou **particuliers sans SIRET** (avec des limites strictes).

Les prestataires **ne publient pas d'annonces** : ils ont un **profil** (métiers, prix de l'heure, zone, photos, avis). Les annonces ont existé puis ont été **retirées le 04/10/2026** (tables supprimées le 17/10/2026, `schema` lot 9.4).

En plus de la mise en relation, rafals veut offrir aux prestataires des **services de gestion** : agenda, devis, factures, paiement par carte, aide à la création d'auto-entreprise, déclaration URSSAF, carte de visite, et plus tard un site vitrine.

Concurrent de référence cité par Raphael : **AlloVoisins** (« concurrencer par la simplicité et la présentation avant le nombre de fonctions »).

Personnes :
- **Raphael** : propriétaire, débutant en programmation, seul administrateur. Garde la main sur la structure de la base et sur ses données.
- **Claude (Claude Code)** : écrit le code, en suivant `CLAUDE.md` et la méthode `methode-projet.md`.

Périmètre décidé :
- France entière, **y compris l'outre-mer**, en **français** seulement.
- **Pas de location de matériel**, pas de vente d'objets, pas de comptabilité complète.
- **rafals ne garde jamais l'argent des clients** (le paiement va au compte Stripe du prestataire ; rafals prend une commission).
- Un seul site qui s'adapte à l'écran (ordinateur, tablette, téléphone), **installable** sur le téléphone (application web, pas d'application des magasins).

État d'avancement global (au 30/11/2026) : **pas encore en ligne**. Tout tourne sur le PC de Raphael (Windows 10, Docker). Hébergement prévu : **OVHcloud** (France).

Documents de référence du projet : `.doc/PRESENTATION.md`, `.doc/PLAN-DEV.md`, `.doc/SUIVI-DEV.md` (état de chaque lot, ~540 lignes), `.doc/SUIVI_REGLES_METIER.md`, `.doc/regles-metier/RM-*.md` (règles), `.doc/ihm/RM-*-IHM.md` (écrans), `.doc/mld/` (schémas de données validés), `.doc/AUDIT-2026-11-14.md` (audit précédent, avec 18 corrections).

---

## 2. Architecture technique

```
Navigateur (Vue 3)  ──/api──►  Serveur FastAPI (Python)  ──►  PostgreSQL 18
   │                               │   ├──► conteneur « moderation » (IA Detoxify, interne)
   │                               │   ├──► Garage (fichiers, compatible S3, interne)
   │                               │   ├──► Mailpit sur le PC / Brevo en ligne (mails)
   │                               │   ├──► Stripe Connect (carte) — clés vides sur le PC
   │                               │   ├──► INPI guichet unique (création d'entreprise) — démonstration
   │                               │   ├──► URSSAF tierce déclaration — démonstration
   │                               │   ├──► recherche-entreprises.api.gouv.fr (SIRET)
   │                               │   └──► Web Push (Google / Mozilla / Apple) pour les notifications
   ├──► data.geopf.fr (adresses de l'État, appelé depuis le navigateur)
   └──► tile.openstreetmap.org (images du plan, depuis le navigateur)
```

**Conteneurs Docker** (`docker-compose.yml`) :

| Conteneur | Rôle | Port sur le PC |
|---|---|---|
| `db` | PostgreSQL 18 | 5433 |
| `backend` | FastAPI (uvicorn), code monté depuis `backend/` | 8001 |
| `frontend` | Vite (serveur de développement) | 5174 |
| `moderation` | IA Detoxify (FastAPI), ~3,9 Go | aucun (interne) |
| `mailpit` | attrape tous les mails (rien ne part) | 8025 |
| `garage` | stockage de fichiers S3 (photos, PDF, pièces) | aucun (interne) |

**Bases** : `rafals_db` (vraie) et `rafals_test_db` (tests), même conteneur. Deux comptes : `rafals_user` (administrateur, crée les tables) et `rafals_app` (le serveur et les tests ; **ne peut pas créer de table**).

**Structure du code** :
- `backend/app/main.py` : démarrage, branchement des 25 fichiers de routes, **14 tâches de fond périodiques** (voir § 8.4).
- `backend/app/routes/` : 217 adresses du serveur (`/api/...`).
- `backend/app/services/` : toutes les règles et calculs (~55 fichiers).
- `backend/app/modeles/` : modèles SQLAlchemy, miroir pur des colonnes.
- `backend/app/reglages.py` : toutes les valeurs chiffrées des règles (délais, plafonds, taux).
- `backend/app/config.py` : réglages techniques lus dans `.env`.
- `backend/tests/` : ~55 fichiers de tests (pytest), dont `tests/fiches/` (un test par fiche).
- `db/schema_v1.sql` à `schema_v38.sql` : la structure de la base, un fichier par évolution, jamais modifié après exécution. **Aucune création automatique de table par le code.**
- `frontend/src/pages/` (31 pages), `frontend/src/components/` (~25 dossiers), `frontend/src/outils/` (appels au serveur, calculs d'affichage), `frontend/src/composables/`, `frontend/src/router.ts`.
- `moderation/app.py` : l'IA.
- `vitrine-express/` : ancien outil de Raphael (sites vitrines en HTML), conservé comme base d'idées.
- Fichiers `.bat` à la racine : `demarrer.bat`, `arreter.bat`, `lancer-tests.bat`, `nettoyer-donnees-test.bat`, `sauver.bat`, `restaurer_base.bat`, `installer.bat`, chargeurs de données (`charger-communes.bat`, `charger-metiers.bat`, `charger-mots-interdits.bat`).

**Méthode imposée** (`CLAUDE.md`) pour toute évolution de données : MLD validé par Raphael → `schema_v<N>.sql` → modèles → services → routes → tests → écrans. Chaque écran a sa fiche `.doc/ihm/RM-<ECRAN>-IHM.md`.

---

## 3. Technologies et dépendances

**Serveur** (`backend/requirements.txt`) : Python 3, FastAPI, uvicorn, SQLAlchemy 2, psycopg 3, argon2-cffi (mots de passe), boto3 (stockage S3), python-multipart, pywebpush (notifications), segno (QR code des cartes de visite), pillow (réduction des photos à 1 600 px), pytest. **Pas de bibliothèque Stripe** : appels HTTP écrits à la main (`services/stripe_api.py`). Les PDF (factures, cartes) sont fabriqués par le serveur lui-même, sans bibliothèque PDF.
- À vérifier : la ligne `httpx2` dans `requirements.txt` (nom inhabituel ; probablement voulu pour le client de test, à confirmer).

**Écrans** (`frontend/package.json`) : Vue 3.5, vue-router 4, TypeScript 5.9, Vite 7, Tailwind CSS 4, Leaflet 1.9.4 + leaflet.markercluster 1.5.3 (plan de « Trouver »), polices Bricolage Grotesque (titres) et Figtree (texte). Composants d'interface **faits main** (`components/ui/`, ex. `AppBouton`, `AppFenetre`, `AppOnglets`, `AppInitiales`).
- Particularité locale : l'antivirus Avast du PC intercepte le HTTPS ; Leaflet a été copié à la main dans le conteneur. Sans effet en ligne.

**IA** : Detoxify « multilingual » (licence Apache 2.0) + PyTorch CPU, dans `moderation/`.

**Services extérieurs** : voir § 11 et `.doc/technique/API-EXTERNES.md`, `.doc/technique/HEBERGEMENT.md`.

État des clés sur le PC (`.env`, valeurs non lues) : base, stockage Garage, clés VAPID (notifications) **remplies** ; **Stripe, INPI, URSSAF, Brevo (envoi réel), identité de rafals sur ses factures : vides**. Conséquences : carte fermée, création d'entreprise et URSSAF en démonstration, mails dans Mailpit, pas de facture de commission.

---

## 4. Structure de la base de données

**48 tables** dans `rafals_db` (relevé du 30/11/2026). Dernier fichier exécuté : `schema_v38.sql` (26/11/2026). Schémas visuels validés : `.doc/mld/*.html`.

### 4.1 Tables par domaine

| Domaine | Tables |
|---|---|
| Comptes et sécurité | `compte`, `session`, `jeton_mail`, `accord_parental`, `fichier`, `journal_action`, `appareil` (notifications) |
| Métiers | `categorie_metier` (14), `metier` (128 dont 127 actifs ; 77 actifs avec SIRET obligatoire), `proposition_metier`, `mot_interdit` (52) |
| Prestataires | `prestataire`, `metier_secondaire`, `photo_prestataire`, `local`, `adresse`, `encaisse_ailleurs`, `alerte_coupee` |
| Agenda | `plage_horaire` (semaine type par métier), `blocage` (fermetures), `ouverture` (ouvertures exceptionnelles) |
| Demandes et échanges | `demande`, `photo_demande_publiee`, `reponse_demande`, `conversation`, `message`, `photo_message`, `proposition`, `negociation` |
| Rendez-vous et avis | `rendez_vous`, `avis`, `avis_client` |
| Argent | `paiement`, `demande_devis`, `photo_demande`, `devis`, `ligne_devis`, `facture`, `ligne_facture` |
| Démarches | `dossier_creation`, `piece_dossier`, `mandat_urssaf`, `declaration_urssaf`, `rappel_declaration` |
| Modération et retours | `signalement`, `retour` |
| Abonnements | `abonnement` |
| Référentiel | `commune` (34 969 communes avec coordonnées, outre-mer compris) |

### 4.2 Relations principales (clés étrangères relevées dans la base)

- `compte` 1 — 0..1 `prestataire` (**index unique `prestataire_un_par_compte`** : un compte a au plus un profil de prestataire). Un même compte est donc client **et** prestataire.
- `prestataire` → `metier` (principal, et `metier_principal_suivant_id` pour la fin programmée d'un métier) ; `metier_secondaire` (prestataire, métier) : 5 au plus.
- `prestataire` → `commune` (ville de la zone) ; `adresse` (compte → commune, avec latitude/longitude depuis le 26/11) ; `local` (doublon gardé de l'adresse du prestataire).
- `demande` (client → `compte`, `metier`, `commune`) ; `reponse_demande` (demande, prestataire, conversation).
- `conversation` (un couple client / prestataire) → `message` → `photo_message` → `fichier`.
- `proposition` (conversation, demande facultative, métier, `remplace_id`) → `negociation`.
- `rendez_vous` (client, prestataire, métier, commune, `proposition_id` **facultatif depuis `schema_v37`** pour la réservation directe, `remplace_id`, `absence_decide_par_id`).
- `avis` (rendez-vous, client → prestataire) ; `avis_client` (rendez-vous, prestataire → client).
- `paiement` (rendez-vous **ou** devis) ; `facture` (prestataire, client, rendez-vous ou devis, paiement, `avoir_de_id`) → `ligne_facture`.
- `demande_devis` (client, prestataire, métier, commune, `demande_id` facultatif) → `devis` → `ligne_devis`.
- `signalement` (auteur → prestataire **ou** demande **ou** conversation, `traite_par_id`).
- `journal_action` (auteur → compte) : 1 101 lignes.

### 4.3 Colonnes notables

- `compte` : `email` (minuscules), `mot_de_passe_hache`, `prenom`, `nom`, `telephone`, `date_naissance`, `email_verifie_le`, `echecs_connexion`, `bloque_jusqu_au`, `est_administrateur`, `ferme_le`, 3 cases de notifications d'abonnements.
- `prestataire` : `nom_affiche`, `presentation`, `distance_km` (≤ 100), `siret` + `siret_statut` (`absent`, `a_verifier`, `verifie`, `refuse`), `statut` (`actif`, `en_pause`, `bloque`, `arrete`), réglages d'agenda, `confirmation_automatique` (réservation « ⚡ Immédiat » / « Sur demande »), `stripe_compte`, `stripe_pret`, `mandat_facturation_le`, `facture_tva`, `lieu` (`chez_client`, `chez_moi`, `les_deux`), `activite_occasionnelle_le`, réglages d'alertes, carte de visite, `metier_principal_prix_centimes` (1 € à 1 000 €).
- `metier` : `code`, `nom`, `mots_cles` (liste), `est_active`, `siret_obligatoire`.
- Nombreuses contraintes `CHECK` dans la base (valeurs permises, cohérence SIRET / statut, etc.).

### 4.4 Contenu actuel de la vraie base (30/11/2026)

45 comptes **dont 42 comptes de test** (`@example.com`, préfixe « ZZTEST », gardés exprès pour essayer l'écran) ; 1 administrateur ; 32 prestataires (15 avec SIRET « vérifié », tous de test) ; 5 demandes ; 148 rendez-vous ; 144 avis ; 2 devis ; **0 paiement par carte ; 0 facture** ; 0 signalement ; 0 retour ; 4 abonnements. **À nettoyer avant toute mise en ligne** (`nettoyer-donnees-test.bat`, avec l'accord de Raphael).

### 4.5 Ce que la base ne permet pas aujourd'hui

- **Plusieurs établissements** pour un même compte (index unique sur `prestataire.compte_id`, une seule adresse).
- **Promotions** (aucune table, aucune colonne).
- **Bloquer un client** (aucun statut sur `compte` hormis `ferme_le` et le blocage temporaire après erreurs de mot de passe).
- **SIRET unique** : contrôlé dans le code seulement, pas par la base (point A8 de l'audit du 14/11).
- **Fuseau horaire** par commune ou par compte.

---

## 5. Fonctionnalités existantes (vue d'ensemble)

Lots validés par Raphael (✅) : niveaux 0 à 7 et 14 → **OPÉRATIONNELLE**. Lots 🔎 : **À VÉRIFIER**.

| Fonctionnalité | Statut | Fichiers principaux |
|---|---|---|
| Inscription, mail de vérification, connexion 30 jours, mot de passe oublié, blocage après 5 erreurs | OPÉRATIONNELLE (lots 1.1-1.2) — **règles changées le 03/12/2026** (§ 18.7) | `services/comptes.py`, `routes/comptes.py`, `InscriptionPage.vue`, `ConnexionPage.vue` |
| 16-17 ans avec accord des parents (document déposé, vérifié par l'administrateur) | OPÉRATIONNELLE (1.3-1.4) | `services/accords.py`, `OngletAccords.vue` |
| Catalogue des métiers (14 catégories, recherche sans accents, propositions de métiers) | OPÉRATIONNELLE (2.1-2.2) | `services/metiers.py`, `backend/app/donnees/metiers.json` |
| Profil prestataire (« Proposer mes services »), métier principal + 5 secondaires, ville + distance, pause / arrêt | OPÉRATIONNELLE (2.3-2.5) | `services/prestataires.py`, `ProfilPage.vue`, `components/prestataire/` |
| Vérification automatique du SIRET (service de l'État), revérification toutes les 30 min si panne | OPÉRATIONNELLE (2.4) ; localement souvent « à vérifier » à cause d'Avast | `services/siret.py` |
| Adresse, télécharger ses données, fermer son compte, comptes inactifs fermés après 3 ans | OPÉRATIONNELLE (2.6-2.7) — **03/12/2026 : jamais de fermeture automatique d'un prestataire** (§ 18.11) | `services/clients.py` |
| Agenda : semaine type par métier, fermetures, ouvertures exceptionnelles, horaires d'un jour | OPÉRATIONNELLE (3.3-3.4, 14.5) ; simplification du 17/10 À VÉRIFIER | `services/agenda.py`, `AgendaPage.vue`, `components/agenda/` |
| Recherche « Trouver » (liste + plan, filtres, tri) | À VÉRIFIER (refaite le 26/11) | `services/recherche.py`, `TrouverPage.vue`, `components/trouver/`, `PlanPrestataires.vue` |
| Page publique d'un prestataire | OPÉRATIONNELLE (14.3) + retouches À VÉRIFIER | `PrestatairePage.vue` |
| Rendez-vous : annulation, déplacement, absences, contestation, suspension après 3 absences | OPÉRATIONNELLE (4.3-4.6), adaptée au retrait des annonces (À VÉRIFIER) — **03/12/2026 : suspension après 3 absences supprimée, l'administrateur ne tranche plus** (§ 18.3) | `services/rendez_vous.py`, `services/absences.py` |
| Avis client → prestataire (30 jours, réponse, signalement, modération) | OPÉRATIONNELLE (4.7-4.8) — **03/12/2026 : fils de réponses, plus de signalement, plus d'avis fictifs** (§ 18.9) | `services/avis.py` |
| Paiement par carte Stripe Connect | PARTIELLEMENT DÉVELOPPÉE (code complet, jamais essayé avec Stripe ; **à revoir** selon Raphael) | `services/paiements.py`, `services/stripe_api.py` |
| Devis (SIRET obligatoire) : lignes, TVA, arrhes, solde, dates de travaux, problème | OPÉRATIONNELLE (5.3-5.4) | `services/devis.py`, `DevisPage.vue` |
| Factures PDF automatiques, avoirs, [Payé] pour les espèces, facture mensuelle de commission | OPÉRATIONNELLE (5.5-5.6) ; commission non facturée tant que l'identité de rafals est vide | `services/factures.py`, `services/pdf_facture.py` |
| Administration (12 onglets) | OPÉRATIONNELLE (6.1-6.4), incomplète (§ 8.3) | `AdministrationPage.vue`, `components/admin/` |
| « Mes démarches » : chiffre d'affaires à déclarer, rappels URSSAF | OPÉRATIONNELLE (6.1-6.4) | `services/demarches.py` |
| Créer son auto-entreprise (dossier envoyé au guichet de l'État) | OPÉRATIONNELLE en **démonstration** (7.1-7.2) ; jamais envoyé pour de vrai | `services/creation_entreprise.py`, `services/guichet.py` |
| Déclarer à l'URSSAF d'un clic | OPÉRATIONNELLE en **démonstration** (7.3) ; API réelle non obtenue | `services/urssaf.py`, `services/declarations_urssaf.py` |
| Messagerie | À VÉRIFIER (8.1-8.2) — **messages libres abandonnés le 03/12/2026** (§ 18.2) | `services/messagerie.py`, `MessagesPage.vue` |
| Demandes publiées par les clients, réponses, propositions, négociation | À VÉRIFIER (8.3-8.4) — **page publique classée par pertinence décidée le 03/12/2026** (§ 18.1) | `services/demandes.py`, `services/propositions.py` |
| Alertes des prestataires (mail à chaque demande / résumé 18 h / rien) | À VÉRIFIER (8.5-8.6) | `services/alertes.py` |
| Notation du client par le prestataire, page publique d'un client | À VÉRIFIER (8.5-8.6) | `services/avis_clients.py` |
| Site installable + notifications sur l'appareil (Web Push) | À VÉRIFIER (8.7) | `services/notifications.py`, `frontend/public/sw.js` |
| Profil sans annonces, photos de travaux (10), lieu du service | À VÉRIFIER (9.1-9.4) | `services/prestataires.py` |
| « Mon activité » (chiffres, tuiles) et « Mes clients » | À VÉRIFIER (10.1-10.2) | `services/activite.py`, `MonActivitePage.vue`, `MesClientsPage.vue` |
| Relance d'un devis sans réponse (3 jours) | À VÉRIFIER (10.3) | `services/devis.py` |
| Carte de visite PDF (SIRET vérifié) | À VÉRIFIER (10.4) | `services/carte_visite.py`, `MaCarteVisitePage.vue` |
| Limites des prestataires sans SIRET | À VÉRIFIER (11.1-11.2, modifiées le 25/11) | `services/particuliers.py` |
| « Un problème ? Une idée ? » (envoi seulement) | PARTIELLEMENT DÉVELOPPÉE (13.1 🔎 ; aucun écran pour les lire) | `services/retours.py`, `components/retours/` |
| Style de la grande maquette sur tout le site | OPÉRATIONNELLE (14.1-14.6) | `style.css`, `CHARTE-VISUELLE.md` |
| Abonnements aux prestataires | À VÉRIFIER (hors lot, 21/10) | `services/abonnements.py`, `MesAbonnementsPage.vue` |
| Thème sombre, page « Paramètres » | À VÉRIFIER (17/10) | `useTheme.ts`, `ParametresPage.vue` |
| Barre de TVA (activation automatique au seuil) + « Encaissé ailleurs » | À VÉRIFIER (17-18/10) ; seuil 37 500 € à confirmer par un comptable | `services/demarches.py`, `CarteBarreTva.vue` |
| Réservation directe « ⚡ Immédiat » / « Sur demande » | À VÉRIFIER (26/11) | `services/reservations.py`, `FenetreReserver.vue` |
| Supprimer un message envoyé | À VÉRIFIER (26/11) | `services/messagerie.py` |
| Refaire la même demande, prix habituel, proposition pré-remplie, adresse proposée pendant la frappe | À VÉRIFIER (16.1-16.4, 26/11) | `services/propositions.py`, `ChampsAdresse.vue` |

---

## 6. Fonctionnalités partiellement développées

1. **Paiement par carte (Stripe Connect)** — code complet : relier son compte Stripe (avec mandat de facturation), paiement à l'acceptation ou à la réservation (30 min pour payer, sinon annulation), commission 5 %, versement 48 h après la fin du rendez-vous, remboursements automatiques (refus, expiration, annulation, absences), frais de remboursement retenus, réessai toutes les 5 min en cas de panne, message de Stripe (*webhook*) vérifié par signature HMAC (`stripe_api.lire_evenement`). **Jamais essayé avec un vrai compte Stripe, même en mode test** (clés vides, 0 paiement en base). Raphael le classe **« à revoir »** : une autre organisation des paiements reste possible.
2. **Retours « Un problème ? Une idée ? »** (lot 13.1) — envoi possible (5 par jour, capture facultative, marqué « injurieux » par l'IA si besoin), mais **aucun écran d'administration pour les lire** ; la routine du soir qui devait les traiter (13.2) et la page « Corrections et idées » (13.3) ne sont pas construites.
3. **Signalement d'une conversation** — l'utilisateur peut signaler ; le serveur sait montrer la conversation à l'administrateur (`GET /api/admin/conversations/{id}`), mais **aucun écran** ne l'affiche.
4. **Création d'auto-entreprise et URSSAF** — parcours complets en **mode démonstration** (rien n'est envoyé à l'État). Pour l'URSSAF, les adresses et noms de champs sont **provisoires** (documentation non publique) : seul `services/urssaf.py` devra être adapté.
5. **Factures de commission de rafals** — calculées, mais pas créées tant que `RAFALS_NOM`, `RAFALS_SIRET`, `RAFALS_ADRESSE` sont vides (rafals n'est pas encore une entreprise).
6. **Notifications sur l'appareil** — construites ; sur le PC, Avast empêche le serveur de joindre Google : non vérifiables localement.
7. **« Métier trouvé »** dans « Publier une demande » — fonctionne par **mots-clés** dans le navigateur (65 métiers sur 127) ; l'IA prévue (lot 12) n'existe pas.
8. **Administration** — 12 onglets existent, mais il manque : blocage d'un client, lecture des retours, lecture d'une conversation signalée, lecture du journal des actions, remboursement manuel.
9. **Prestataire « Sans SIRET »** — reçu de paiement prévu (lot 15.1), pas construit : aujourd'hui un prestataire sans SIRET n'émet **aucun document** de paiement.

---

## 7. Bugs et problèmes identifiés

### 7.1 Trouvés par cet audit (30/11/2026)

| # | Problème | Gravité | Détail |
|---|---|---|---|
| P1 | **115 fichiers non sauvegardés dans git** — **RÉSOLU** : sauvegardés le 30/11/2026 après l'audit (sauvegarde `4f919e8`, vérifié le 03/12/2026) | ~~Haute (risque de perte)~~ | Dernière sauvegarde : 26/11/2026. Non sauvegardés : `db/schema_v36.sql`, `v37`, `v38` (**déjà exécutés sur la vraie base**), la réservation directe, le nouveau « Trouver », la suppression de messages, lots 16.1-16.4, etc. Raison : `CLAUDE.md` impose une sauvegarde fichier par fichier, et Raphael a demandé de ne pas sauvegarder certaines tâches. |
| P2 | **Heures fausses en outre-mer** | Haute pour l'objectif « toute la France » | Tout est affiché à l'heure de Paris (`reglages.FUSEAU_AFFICHAGE = Europe/Paris`). Les rappels « la veille à 18 h », « à 8 h », le résumé de 18 h et l'affichage des rendez-vous sont faux pour la Réunion (+3 h en hiver), la Guadeloupe et la Martinique (−5 h), la Guyane (−4 h), Mayotte (+2 h), etc. Les communes d'outre-mer sont bien dans la base. |
| P3 | **Métier « Location de matériel de fête »** présent | Moyenne | Contraire au principe « pas de location de matériel ». Décision de Raphael (30/11/2026) : erreur du catalogue, à retirer plus tard. |
| P4 | **2 tests en échec** au dernier passage complet (26/11 : 538 réussis, 2 échecs) | Faible | `test_paiements.py::test_la_carte_n_est_proposee_qu_une_fois_stripe_verifie` et `test_propositions.py::test_controles_d_une_proposition` attendent l'ancien message « carte sans SIRET ». C'est le test qui est en retard sur la règle. À reconfirmer. |
| P5 | **Données de test dans la vraie base** | Faible maintenant, bloquant avant mise en ligne | 42 comptes sur 45 sont des comptes de test, 148 rendez-vous et 144 avis de test. |
| P6 | **Pages anciennes inutilisées** | Faible | `pages/MesDemandesPage.vue`, `pages/DemandesPresPage.vue` : à effacer avec l'accord de Raphael. |
| P7 | **Pas d'écran pour lire une conversation signalée ni les retours** | Moyenne | Voir § 6. |

### 7.2 Restés ouverts depuis l'audit du 14/11/2026 (`.doc/AUDIT-2026-11-14.md`)

18 points ont été corrigés le 14-15/11. Restent :
- **SIRET unique non garanti par la base** (seulement par le code).
- **Deux villes de départ** pour un prestataire : il est trouvé d'après la ville de son profil, mais le rayon des demandes se mesure depuis l'adresse de son compte (décision du 15/10/2026, gardée).
- **Métiers proches séparés** : « Aide aux devoirs » / « Soutien scolaire », « Jardinier » / « Taille de haies », « Homme toutes mains » / « Montage de meubles », « Magicien » / « Animateur ». Une demande ne va qu'aux prestataires du métier exact.
- **Classement « SIRET obligatoire » et forme de l'entreprise (artisanale, commerciale…)** : à faire valider par un juriste (incohérences listées en B4 et B6).
- **Filtre des coordonnées dans les messages** : « zéro six douze… » ou « 6 12 34 56 78 » passent (limite connue).
- Après « Arrêter mon activité », le compte ne peut plus redevenir prestataire (règle voulue, à confirmer).

### 7.3 Limites locales (n'existent pas en ligne)

L'antivirus Avast du PC bloque les connexions HTTPS du serveur : vérification du SIRET souvent « à vérifier », notifications non envoyées, téléchargements npm bloqués dans le conteneur.

---

## 8. Fonctionnement détaillé de chaque espace

Un seul type de compte. Tout compte est **client**. Il devient aussi **prestataire** par « Proposer mes services » (même compte, deux casquettes). **Administrateur** est une case sur le compte (`est_administrateur`) ; on ne peut jamais retirer le dernier administrateur.

**Menu** (`composables/useMenu.ts`) : Accueil · Trouver · Demandes · Messages · Mon activité · Moi. Sur téléphone, ces entrées forment une **barre en bas** (`AppBarreBas.vue`). Sous le rond des initiales : Mon profil, Paramètres, Installer rafals, Un problème ? Une idée ?, Administration (si administrateur), Déconnexion.

### 8.1 Espace client

| Rubrique | Statut | Ce qui existe réellement |
|---|---|---|
| Tableau de bord | À VÉRIFIER | « Mon activité » (`MonActivitePage.vue`) : chiffres client (demandes en ligne, réponses à lire, rendez-vous à venir) et tuiles : Mon agenda, Porte-monnaie (paiements, devis, factures), Mes avis, Mes avis reçus. |
| Profil | OPÉRATIONNELLE / À VÉRIFIER | « Mon profil » (`ProfilPage.vue`, fusion de « Mon compte » et « Mon profil » le 07/10) : identité, téléphone, adresse (avec propositions d'adresses de l'État et position GPS), mot de passe, télécharger mes données, fermer mon compte, accord des parents (16-17 ans). **Pas de photo ni de présentation pour un client.** |
| Recherche de prestataires | À VÉRIFIER | `/trouver` : ville d'abord, puis liste à gauche + plan à droite (téléphone : bouton [Carte] / [Liste]). Champ « Nom, métier ou ville… », pastilles des 14 services, filtres Distance (2 à 50 km), Type (professionnels / particuliers), Note (3, 4, 4,5 ★), Disponible (aujourd'hui / cette semaine), tri (plus proche, mieux noté, plus d'avis, plus récent). Carte : photo, métier, ville et distance, note, « Professionnel » ou « Particulier, non professionnel », prix de l'heure, nombre d'abonnés, cœur = s'abonner. 20 cartes puis 20 de plus en descendant. Recherche sans connexion possible. Classement par défaut : note pondérée (5 avis fictifs à 4 ★ ajoutés au calcul), badge « Nouveau » sans avis. |
| Carte (plan) | À VÉRIFIER | Leaflet + images OpenStreetMap. Épingle = étiquette « dessin du métier · prix ». Professionnels placés à leur adresse exacte ; **particuliers décalés de 300 à 500 m** (toujours le même décalage, protégé par une clé). Regroupement des épingles proches, [Rechercher dans cette zone], [Me localiser]. Le serveur d'images d'OpenStreetMap n'est pas fait pour un fort trafic. |
| Filtres | À VÉRIFIER | Voir « Recherche ». Dans l'ancienne recherche par métier (`/trouver?metier=…`) : « Vient chez moi », « Paiement par carte ». |
| Demandes de prestations | À VÉRIFIER | « Demandes › Mes demandes » + « Publier une demande » : texte (« De quoi avez-vous besoin ? »), métier deviné par mots-clés avec [Changer], adresse (rue montrée seulement au prestataire choisi), quand, où (chez moi / chez le prestataire), budget facultatif (≤ 50 000 €), 5 photos, **prix habituel** affiché si assez de données. 5 demandes ouvertes au plus, 30 jours, mail 3 jours avant la fin, prolonger, modifier tant que personne n'a répondu, fermer, rouvrir, **refaire la même demande**. Titre et description filtrés (téléphone, mail, mots interdits, IA). Les demandes sont lisibles par tous sur l'accueil (sans la rue). |
| Réservations | À VÉRIFIER | Deux chemins : accepter une **proposition** dans la messagerie, ou **[📅 Réserver]** sur la fiche d'un prestataire réservable (métier avec prix de l'heure et semaine type) : métier, durée (1 h à 4 h), jour (14 jours), heure libre, lieu, paiement. « ⚡ Immédiat » = confirmé aussitôt ; « Sur demande » = le prestataire a 24 h. Un client ne peut pas avoir deux rendez-vous à la même heure. Par devis : [Demander un devis] sur la fiche. |
| Messagerie | À VÉRIFIER | Voir § 8.4. |
| Calendrier | À VÉRIFIER | « Mon agenda » côté client (`components/rendez-vous/CalendrierClient.vue`) : calendrier du mois, rendez-vous du jour, passés et annulés en gris ; boutons annuler, déplacer (dans le délai), [N'est pas venu], [Je suis venu], laisser un avis. |
| Abonnements aux prestataires | À VÉRIFIER | [S'abonner] (cœur) sur les cartes et la fiche ; « Mes abonnements » ; nombre d'abonnés public (jamais qui) ; 3 notifications sur l'appareil, jamais par mail : « Créneau libéré », « Nouveau métier ou service », « Retour après une absence » ; réglage par défaut dans Paramètres, [Rendre muet] par prestataire. Mail vérifié requis. |
| Notifications | À VÉRIFIER | Mails (Mailpit sur le PC) + notifications sur l'appareil (Web Push) si autorisées : nouveau message, étapes d'une proposition, abonnements, rappels. **Pas de centre de notifications dans le site** (pas de liste « cloche ») : non trouvé dans le code. |
| Avis | OPÉRATIONNELLE / À VÉRIFIER | Après un rendez-vous passé : note 1 à 5 + texte (10 à 1 000 caractères), 30 jours, rappel le lendemain, modifier / retirer, nom affiché « Prénom N. ». « Mes avis reçus » : avis laissés par les prestataires sur le client. |
| Historique | PARTIELLEMENT DÉVELOPPÉE | Pas de page « Historique » dédiée : rendez-vous passés dans le calendrier client, anciennes demandes dans « Mes demandes », paiements / devis / factures dans « Porte-monnaie », conversations dans Messages. |
| Paramètres | À VÉRIFIER | `ParametresPage.vue` : thème clair / sombre / automatique (gardé dans le navigateur), notifications (alertes, abonnements, appareil). |
| Autres | À VÉRIFIER | Signaler un prestataire ou une demande ; « Un problème ? Une idée ? » ; installer rafals sur l'écran d'accueil ; page « Pas de connexion ». |

### 8.2 Espace prestataire

| Rubrique | Statut | Ce qui existe réellement |
|---|---|---|
| Tableau de bord | À VÉRIFIER | « Mon activité » : carte **« Aujourd'hui »** (rendez-vous du jour, demandes à accepter, facture en un appui), chiffres (rendez-vous de la semaine, devis en attente, encaissé du mois, encaissé de l'année + **barre de la TVA**), tuiles en 4 groupes : Trouver des clients (dont « Être mis en avant », **bientôt**), Gérer mon activité (agenda, porte-monnaie, mes clients), Me faire connaître (avis, carte de visite, « Mon site » **bientôt**), Mes démarches (URSSAF, mon auto-entreprise). |
| Profil professionnel | OPÉRATIONNELLE / À VÉRIFIER | Nom affiché, présentation (≤ 1 000 caractères ; ni téléphone, ni mail, ni mot interdit — **pas d'IA ici**, seulement la liste de mots), photo, SIRET (vérifié auprès de l'État), lieu (chez le client / chez moi / les deux), pause, arrêt définitif. Visible dès que le profil est rempli, **sans validation préalable par l'administrateur**. |
| Photos et réalisations | À VÉRIFIER | 10 photos de travaux (réduites à 1 600 px), montrées sur la fiche et 2 sur la carte de recherche. |
| Catégories | OPÉRATIONNELLE | Métier principal + 5 secondaires, choisis dans le catalogue (14 dossiers). Fin programmée d'un métier (le secondaire suivant devient principal). Proposer un métier absent (l'administrateur décide). |
| Description et compétences | OPÉRATIONNELLE | Présentation libre uniquement ; pas de liste de compétences, diplômes ou certifications. |
| Tarifs | À VÉRIFIER | **Prix de l'heure par métier**, facultatif, indicatif (1 € à 1 000 € ; ≤ 100 € sans SIRET). Le prix réel est fixé dans chaque proposition (1 € à 50 000 €) ou devis (≤ 1 000 000 €). |
| Zone d'intervention | OPÉRATIONNELLE | Une ville + une distance (≤ 100 km). Les demandes « près de chez moi » se mesurent depuis l'adresse du compte (voir § 7.2). |
| Disponibilités | OPÉRATIONNELLE / À VÉRIFIER | « Mon agenda » : 4 onglets ; **un calendrier par métier** ; semaine type (plusieurs plages par jour), jours fermés, ouvertures exceptionnelles, horaires d'un jour (clic droit), vue 1 ou 2 mois sur ordinateur ; [Réglages] : délai d'annulation gratuite (2, 12, 24 ou 48 h) et « ⚡ Immédiat / Sur demande ». Proposition refusée pendant une fermeture. Un rendez-vous peut bloquer les autres calendriers (réglage). **L'agenda ne se modifie que sur demande de Raphael.** |
| Demandes reçues | À VÉRIFIER | « Demandes › Près de chez moi » : demandes de ses métiers dans son rayon ; [Faire une proposition] ou « ou un devis » ; 10 prestataires au plus par demande ; [Répondre] verrouillé avec la raison (métier, distance, lieu, SIRET, pause). Alertes : mail à chaque demande, résumé de 18 h ou rien (20 mails par jour au plus), notification sur l'appareil. |
| Propositions et devis | À VÉRIFIER / OPÉRATIONNELLE | Proposition dans la conversation : prix, date et heure, durée (15 min à 12 h), lieu, carte et / ou espèces ; pré-remplie avec la dernière du même métier ; négociation du prix par le client ; retirer. Devis (SIRET obligatoire) : jusqu'à 20 lignes, TVA 5,5 / 10 / 20 % ou franchise, arrhes, dates des travaux, validité 30 jours, relance au bout de 3 jours, [Travail terminé], solde, [Signaler un problème]. |
| Réservations | À VÉRIFIER | Rendez-vous dans l'agenda ; [Accepter] / [Refuser] pour « Sur demande » ; annuler à tout moment avec motif ; [Client absent] ; [Payé…] (espèces, chèque, virement) crée la facture. |
| Messagerie | À VÉRIFIER | Voir § 8.4. |
| Calendrier | Voir « Disponibilités ». Le prestataire peut aussi afficher ses rendez-vous de client (case « Mes rendez-vous de client »). |
| Statistiques | PARTIELLEMENT DÉVELOPPÉE | Seulement les chiffres de « Mon activité » et « Mes clients » (nombre de rendez-vous, total payé, dernier jour). Pas de statistiques de visites, de conversion ou de graphiques. |
| Promotions | NON DÉVELOPPÉE | Tuile « Être mis en avant » marquée « bientôt » (lot 10.5 ⬜). Aucune réduction possible. |
| Abonnés | PARTIELLEMENT DÉVELOPPÉE | Le prestataire voit son **nombre** d'abonnés (public) ; jamais qui ; il ne peut pas leur écrire directement. Ses abonnés sont prévenus automatiquement de 3 événements. |
| Paramètres | À VÉRIFIER | Paramètres communs + alertes par métier + paiement par carte (« Activer », page Stripe) + case TVA gérée par la barre. |
| Mes clients | À VÉRIFIER | Liste des clients (rendez-vous confirmé ou devis envoyé) : nombre de rendez-vous, total, dernier jour ; détail dépliable ; profil du client (non public) ; nom complet, téléphone et adresse seulement **3 mois** après le dernier rendez-vous. Pas de client saisi à la main. |
| Porte-monnaie (Devis et factures) | OPÉRATIONNELLE / À VÉRIFIER | Onglets devis, factures émises, reçues, commission de rafals, paiements. PDF téléchargeables. Sans SIRET : pas de facture de vente (même payé par carte). |
| Ma carte de visite | À VÉRIFIER | PDF : carte seule (imprimeur) ou planche A4 de 10 ; couleur, petite phrase, QR code vers la page publique. Réservée au SIRET vérifié. |
| Mes démarches | OPÉRATIONNELLE (démonstration) | Chiffre d'affaires à déclarer par mois ou trimestre (d'après les factures), rappels 7 jours avant et la veille, [Déclarer à l'URSSAF] (mandat, estimation des cotisations, déclaration). |
| Créer mon auto-entreprise | OPÉRATIONNELLE (démonstration) | Guide en 5 étapes + dossier complet (identité, adresse, activité, options fiscales, pièces en PDF, pouvoir et attestation écrits par rafals) envoyé au guichet unique de l'État, suivi toutes les heures, correction, SIRET recopié à la fin. Métiers de santé et certains métiers réglementés renvoyés vers le site de l'État. « J'ai déjà une entreprise ». Données sensibles (n° de sécurité sociale, pièce d'identité) : conservation à cadrer (RGPD). |
| Prestataire sans SIRET | À VÉRIFIER | Étiquette « Particulier, non professionnel » ; 77 métiers interdits (avec un métier équivalent proposé, ex. Plombier → Homme toutes mains) ; 100 € par rendez-vous ; **2 000 € sur 12 mois** ; pas de devis, pas de facture, pas de carte de visite ; carte bancaire possible avec Stripe ; case « activité occasionnelle » + vraie adresse avant la première réponse. **À faire valider par un juriste.** |

### 8.3 Espace administrateur

Page `/administration` (`AdministrationPage.vue`), réservée (`est_administrateur`, contrôlé côté serveur par `routes/dependances.py::administrateur_requis`, 403 sinon). 12 onglets, avec compteurs de choses à traiter :

| Onglet / besoin | Statut | Détail |
|---|---|---|
| Tableau de bord | OPÉRATIONNELLE | À traiter (accords, absences, avis, signalements…), activité du mois (comptes, prestataires actifs, demandes ouvertes, rendez-vous, paiements par carte, commission). |
| Accords à vérifier | OPÉRATIONNELLE | Document des parents (PDF / JPG / PNG, 5 Mo), accepter / refuser. |
| Comptes (gestion des utilisateurs) | PARTIELLEMENT DÉVELOPPÉE | Liste des comptes ; seule action : donner / retirer le rôle d'administrateur. **Pas de blocage d'un client** (PRÉVU, décision du 30/11/2026), pas de modification, pas de fiche détaillée. |
| Prestataires | OPÉRATIONNELLE | Liste ; valider un SIRET à la main ; bloquer / débloquer (bloquer annule ses rendez-vous à venir, mail au prestataire). |
| Absences contestées | OPÉRATIONNELLE | L'administrateur tranche (« compte » / « ne compte pas ») ; effet sur le remboursement par carte. Liste des annulations tardives. |
| Avis signalés | OPÉRATIONNELLE | Avis sur un prestataire ou sur un client : garder / cacher. |
| Signalements (prestataires, demandes, conversations) | OPÉRATIONNELLE / PARTIELLE | Rien à faire, bloquer le prestataire, cacher la demande ; motif envoyé par mail ; nom de l'auteur jamais transmis. **Lecture d'une conversation signalée : serveur seulement, pas d'écran.** |
| Mots interdits | OPÉRATIONNELLE | 52 mots, ajouter / retirer. |
| Problèmes de devis | OPÉRATIONNELLE | « Signaler un problème » sur des travaux : l'administrateur marque traité. Il **ne décide d'aucun remboursement**. |
| Propositions de métiers | OPÉRATIONNELLE | Accepter (nouveau métier ou métier existant) / refuser. |
| Métiers | OPÉRATIONNELLE | Ajouter, renommer, mots-clés, activer / désactiver, SIRET obligatoire. |
| Paiements | OPÉRATIONNELLE (vide) | Tous les paiements par carte, lecture seule. |
| Gestion des demandes / réservations | PARTIELLEMENT DÉVELOPPÉE | Pas d'onglet dédié : seulement « cacher une demande » par signalement, et les contestations d'absence. |
| Litiges, remboursements | NON DÉVELOPPÉE | Pas de bouton de remboursement manuel. **Décidé le 30/11/2026** (pas construit) : réclamations simples traitées par des règles automatiques, litiges complexes transmis à un professionnel externe, remboursement manuel par l'administrateur (`RM-RECLAMATIONS.md`, lots 17.6 et 17.9). |
| Gestion des catégories | PARTIELLEMENT DÉVELOPPÉE | Lecture des dossiers ; les 14 catégories viennent de `metiers.json`. |
| Promotions | NON DÉVELOPPÉE | — |
| Statistiques | PARTIELLEMENT DÉVELOPPÉE | Seulement le tableau de bord. |
| Alertes de l'IA | NON DÉVELOPPÉE | L'IA refuse les textes à l'envoi ; elle ne produit aucune alerte pour l'administrateur. Les retours marqués « injurieux » n'ont pas d'écran. |
| Journal des actions | PARTIELLEMENT DÉVELOPPÉE | Tout est inscrit (`journal_action` : qui, quoi, quand, avant / après), **aucun écran pour le lire**. |
| Retours « Un problème ? Une idée ? » | NON DÉVELOPPÉE (écran) | Stockés en base, aucun écran. |

### 8.4 Mécanismes communs

**Messagerie** (`services/messagerie.py`, `routes/messagerie.py`, `pages/MessagesPage.vue`, règle `RM-MESSAGERIE.md`) — À VÉRIFIER :
- **Une conversation par couple client / prestataire** (tous leurs échanges au même endroit). Ouverte par le client ([Écrire à …] sur la fiche, mail vérifié requis, accord parental requis à 16-17 ans), ou par le prestataire en répondant à une demande.
- Messages de 2 000 caractères au plus, 5 photos par message.
- **Coordonnées masquées** (téléphone, mail) tant qu'il n'y a pas eu de rendez-vous confirmé ensemble : remplacées par « (coordonnées masquées jusqu'à la réservation) ».
- Chaque message passe par la liste des mots interdits **et** l'IA (refusé si injurieux).
- Lu / non lu, compteur rouge sur « Messages » ; le fil est **relu toutes les 15 secondes** (pas de temps réel). Mail si un message n'est pas lu au bout de 15 minutes (un par heure et par conversation au plus), notification sur l'appareil.
- Cartes spéciales dans le fil : proposition (accepter, refuser, négocier), négociation, « rendez-vous passé : noter ».
- Bloquer / débloquer une conversation (bloque aussi négociation et acceptation), signaler, **supprimer un message envoyé** (« Message supprimé » chez les deux ; texte gardé caché pour l'administrateur).
- Conversations sans message depuis 3 ans effacées (gardées vidées si elles portent une proposition).
- Limites : pas de pièces jointes autres que des photos, pas d'appel, pas de message vocal, pas de temps réel.

**Tâches automatiques** (`main.py`, dans le serveur lui-même, toutes les 5 min à 24 h) : revérification des SIRET ; comptes inactifs (3 ans) ; fins de métier ; rendez-vous (expirations 24 h, rappels veille 18 h et 2 h avant) ; paiements (remboursements, versements) ; messagerie (mails, effacement) ; demandes et propositions (expirations, rappels) ; résumé d'alertes de 18 h ; devis (expirations, relances) ; factures de commission ; rappels URSSAF ; dossiers de création ; rappels d'avis ; retours d'absence pour les abonnés. Une erreur est notée sans arrêter le serveur. À savoir : si plusieurs copies du serveur tournaient en ligne, chaque tâche tournerait plusieurs fois (aucun verrou trouvé) — à vérifier avant la mise en ligne.

---

## 9. Parcours utilisateurs

| # | Parcours | Étapes présentes | Étapes manquantes / limites | Statut |
|---|---|---|---|---|
| 1 | Création d'un compte client | Inscription (mail, mot de passe ≥ 10 caractères et pas trop simple, prénom, nom, téléphone, date de naissance) → mail de vérification (7 jours) → connexion. 16-17 ans : dépôt de l'accord des parents. < 16 ans refusé. | Connexion par lien dans un mail (16.5) et inscription en 2 champs (16.6) : à décider. Pas de connexion Google / Apple. | OPÉRATIONNELLE |
| 2 | Création d'un compte prestataire | « Proposer mes services » sur le même compte → métier, ville, distance, nom affiché, lieu, SIRET facultatif → visible tout de suite. | Pas de validation par l'administrateur avant publication (choix). Sans SIRET : limites. | OPÉRATIONNELLE / À VÉRIFIER |
| 3 | Deux espaces avec un même compte | Un compte = client + au plus un profil prestataire ; menus et « Mon activité » s'adaptent ; agenda client et agenda prestataire réunis. | **Un seul profil (établissement) par compte.** | À VÉRIFIER |
| 4 | Recherche d'un prestataire | Voir § 8.1. | Recommandations personnalisées : NON DÉVELOPPÉE. Mise en avant payante : PRÉVUE. | À VÉRIFIER |
| 5 | Publication d'une demande | Voir § 8.1. | IA pour trouver le métier : PRÉVUE (lot 12). | À VÉRIFIER |
| 6 | Réception par les prestataires concernés | Prestataires du **métier exact** dont le rayon couvre l'adresse : alerte mail / résumé / notification, liste « Près de chez moi ». | Métiers voisins non prévenus (ex. « Taille de haies » pour une demande « Jardinier »). | À VÉRIFIER |
| 7 | Discussion client / prestataire | Messagerie (§ 8.4). | Temps réel, pièces jointes non-images. | À VÉRIFIER |
| 8 | Création d'une proposition | Dans la conversation : prix, date, durée, lieu, modes de paiement ; contrôles (métier exercé, agenda ouvert, limites sans SIRET, pas deux rendez-vous du client à la même heure). Ou devis (SIRET). | — | À VÉRIFIER |
| 9 | Acceptation / refus | Client : [Accepter] (choix carte / espèces) → rendez-vous confirmé ; [Refuser] ; [Négocier le prix]. La demande devient pourvue, les autres prestataires sont prévenus. Proposition revérifiée au moment d'accepter. | — | À VÉRIFIER |
| 10 | Organisation de la prestation | Rendez-vous dans les deux agendas, rappels la veille et 2 h avant, coordonnées visibles après confirmation (3 mois). Déplacer dans le délai d'annulation (pas pour un rendez-vous venu d'une proposition). | — | À VÉRIFIER |
| 11 | Réservation | Directe ([📅 Réserver]) ou via proposition ; « ⚡ Immédiat » / « Sur demande » (24 h). | Créneaux montrés seulement sur 14 jours. | À VÉRIFIER |
| 12 | Paiement | Espèces / chèque / virement : [Payé…] par le prestataire → facture (si SIRET). Carte : Stripe Connect, 5 %, versement 48 h après. Devis : arrhes et solde. | **Carte jamais essayée avec Stripe.** Décidé le 30/11/2026, pas construit : 5 % de frais au total payés par le client (frais Stripe compris), versement 48 h après la fin, [Prestation terminée] facultatif, arrhes et solde gardés jusqu'à la fin des travaux (`RM-PAIEMENTS.md` § N13). Avance immédiate de l'URSSAF (services à la personne) : PRÉVUE (15.2). | PARTIELLEMENT DÉVELOPPÉE |
| 13 | Annulation | Client : gratuit jusqu'au délai du prestataire (2 à 48 h) ; prestataire : à tout moment avec motif ; remboursement automatique par carte selon qui annule ; annulations tardives suivies. Rendez-vous déjà marqué payé : plus annulable. | — | OPÉRATIONNELLE / À VÉRIFIER |
| 14 | Réclamation et remboursement | Absences (« N'est pas venu » / « Client absent », contestation 7 jours, l'administrateur tranche, remboursement automatique par carte ; 3 absences en 6 mois = 1 mois sans réserver). Devis : [Signaler un problème], l'administrateur marque traité. | **Pas de réclamation sur la qualité, pas de remboursement décidé par l'administrateur.** Décidé le 30/11/2026, pas construit : bouton [Faire une réclamation], version du prestataire, cas simples automatiques, litiges complexes chez un professionnel externe, l'IA ne décide jamais seule (`RM-RECLAMATIONS.md`). | PARTIELLEMENT DÉVELOPPÉE |
| 15 | Publication d'un avis | Client → prestataire après un rendez-vous passé (30 jours, rappel) ; prestataire → client ; réponse publique ; signalement ; filtre mots + IA. | — | OPÉRATIONNELLE / À VÉRIFIER |

---

## 10. Intelligence artificielle

### 10.1 Ce qui existe : une seule IA, Detoxify

| Question | Réponse vérifiée dans le code |
|---|---|
| Modèle | **Detoxify « multilingual »** (bibliothèque libre, licence Apache 2.0, français compris), sur PyTorch, **processeur seulement**. Modèle d'environ 1 Go téléchargé à la construction du conteneur. |
| API | **Aucune API extérieure.** Petit serveur interne `POST http://moderation:8000/analyser` (`{"texte": …}` → `{"toxicite": 0.0 à 1.0}`), plus `/health`. Pas de port ouvert sur le PC. |
| Code | `moderation/app.py`, `moderation/Dockerfile`, `moderation/requirements.txt` ; appel : `backend/app/services/moderation.py` ; seuil : `reglages.AVIS_SEUIL_TOXICITE = 0.7` ; adresse et délai : `config.MODERATION_ADRESSE`, `MODERATION_DELAI_SECONDES = 10`. Essai : `backend/scripts/essayer_moderation.py`. |
| Données vues | Seulement le texte envoyé (coupé à 2 000 caractères). Aucun nom, aucun compte, aucune base. **Rien n'est gardé.** |
| Textes contrôlés | Avis et réponses (`services/avis.py::verifier_texte`), avis sur les clients et réponses (`avis_clients.py`), messages (`messagerie.py`), titre et description des demandes (`demandes.py`), petite phrase de la carte de visite (`carte_visite.py`), retours « Un problème ? Une idée ? » (`retours.py`, **marqués** « injurieux » sans être refusés). **Pas** le profil du prestataire (liste de mots seulement). |
| Actions possibles | Donner une note. Le serveur **refuse le texte** si la note ≥ 0,7 (« … semble injurieux : reformulez-le calmement »). Elle ne modifie, n'efface et ne publie rien ; aucune décision sur un compte. |
| Automatique ou à la demande | Automatique, à chaque envoi d'un de ces textes. |
| Profils, demandes, promotions, recommandations, alertes | Demandes : oui (filtre). Profils, promotions, recommandations, alertes : **non**. |
| Erreurs | Conteneur arrêté, lent (> 10 s) ou réponse invalide → le texte **passe** avec la seule liste des mots interdits ; avertissement écrit dans le journal technique du serveur (`logging`), **pas** dans `journal_action`. Au démarrage, l'IA met environ 1 minute à se charger. |
| Traçabilité | Aucune trace des notes données ni des textes refusés (ni en base, ni dans le journal des actions). Seuls les retours gardent le statut « injurieux ». |
| Coût | Gratuit ; prévoir ~1,5 Go de mémoire vive en plus sur le serveur en ligne. |

**Ce qui n'est pas de l'IA** : le « Métier trouvé » de « Publier une demande » (`frontend/src/outils/devineMetier.ts`) est une liste de mots-clés dans le navigateur (mots entiers, 65 métiers, rien proposé en cas d'égalité). Il existe en plus les mots-clés des métiers en base (`metier.mots_cles`), utilisés par la recherche : **deux listes différentes** pour des besoins proches.

### 10.2 Risques liés à l'IA actuelle

- **Droits** : très faibles (lecture d'un texte, aucune écriture) → risque faible.
- **Faux positifs** : un message honnête peut être refusé (ex. vocabulaire de dératisation, de boucherie, d'abattage d'arbre) sans recours ni trace. À mesurer sur des phrases réelles de métiers.
- **Faux négatifs** : pendant une panne ou le chargement, seule la liste des mots filtre.
- **Aucune statistique** pour l'administrateur (combien de refus, lesquels).

### 10.3 IA prévues (décision de Raphael du 30/11/2026 : les trois usages, **plusieurs IA si nécessaire**)
> **03/12/2026** : décisions sur l'IA revues et regroupées dans `regles-metier/RM-IA.md` (agent personnel facultatif, modération qui peut suspendre, chatbot reporté) ; elles remplacent ce tableau là où il diffère (§ 18.10).

| IA prévue | Statut | Détail connu |
|---|---|---|
| Trouver le métier d'après la phrase du client | PRÉVUE (lot 12.1-12.2, ⬜) | Piste notée : modèle libre `paraphrase-multilingual-MiniLM-L12-v2` (~500 Mo, processeur), 2ᵉ fonction du conteneur `moderation` ; « pas reconnu » sous un seuil ; la publication n'est jamais bloquée par une panne. |
| Recommandations, meilleure recherche, analyses | PRÉVUE (à définir) | Aucune règle écrite, aucun choix de modèle. |
| Détection des textes injurieux | OPÉRATIONNELLE (Detoxify) | Voir § 10.1. |
| Routine du soir avec Claude (tri des retours, correction des bugs) | PRÉVUE (lots 13.2-13.3, ⬜) | Décisions de Raphael du 09/11/2026 : les corrections de bugs seraient **mises en ligne toutes seules** si les tests passent, sauf zones interdites (connexion, droits, Stripe, structure de la base, présentation) ; [Annuler cette correction] ; idées préparées dans une branche git. Ne tournerait qu'après la mise en ligne (13.4). |

**Risque principal à venir** : la routine du soir. Une IA qui modifie le code et le met en ligne sans relecture humaine peut introduire une faille, effacer des données par erreur, ou être manipulée par un faux « bug » écrit exprès par un utilisateur malveillant (injection d'instructions dans un retour). Les garde-fous prévus (zones interdites vérifiées par programme, tests obligatoires, annulation) réduisent le risque sans l'annuler.

---

## 11. Sécurité et permissions

**Connexion** (`services/securite.py`, `services/comptes.py`, `routes/comptes.py`, `routes/dependances.py`) :
- Mots de passe hachés avec **argon2** ; ≥ 10 caractères, ≤ 200, mots de passe trop simples refusés.
- Session : jeton aléatoire (32 octets) dans un cookie `rafals_session` **HttpOnly, SameSite=Lax**, 30 jours ; seul le jeton **haché** est en base (`session`). `Secure` activé par `COOKIE_SECURISE=oui` (**à activer en ligne**).
- Liens par mail : vérification 7 jours, mot de passe oublié 1 h, jetons hachés et à usage unique.
- 5 erreurs de mot de passe de suite → connexion bloquée 15 minutes.
- Pas de double authentification. Pas de jeton anti-falsification (CSRF) : la protection repose sur SameSite=Lax et des envois en JSON — raisonnable, à faire relire.
- Limite de fréquence : seulement les 5 erreurs par compte et 5 retours par jour ; **pas de limite par adresse IP** trouvée (inscriptions, mot de passe oublié) — à vérifier.

**Droits** :
- `compte_requis` (401 si non connecté), `administrateur_requis` (403), et contrôle de propriété dans chaque service (« n'existe pas » pour les données d'un autre ; vérifié par 20 essais lors de l'audit du 14/11).
- Sans compte : métiers, demandes de l'accueil (sans la rue), recherche, pages publiques.
- Base : le serveur utilise `rafals_app`, sans droit de créer ou supprimer une table.
- Fichiers privés dans le stockage S3, servis seulement par le serveur après contrôle (accords des parents, photos de messages, PDF).
- Données personnelles : coordonnées du client visibles par un prestataire seulement 3 mois après un rendez-vous ; coordonnées masquées dans les messages ; particuliers décalés sur le plan ; téléchargement de ses données ; fermeture du compte ; comptes inactifs fermés après 3 ans.
- **Journal des actions** (`journal_action`) : chaque action importante (qui, quoi, quand, avant / après).

**Secrets** : `.env` hors de git (`.gitignore`) ; `.env.exemple` sans secret.

**Points de sécurité à traiter avant la mise en ligne** : HTTPS et `COOKIE_SECURISE=oui` ; limites par adresse IP ; blocage d'un client ; écran du journal ; sauvegardes de la base et du stockage ; page « Données personnelles » (mentionner OpenStreetMap, le service d'adresses de l'État, Web Push, Stripe) ; durée de conservation des pièces d'identité de la création d'entreprise.

---

## 12. Paiements et modèle économique envisagé

> **Mise à jour du 30/11/2026** : l'analyse détaillée du paiement, les règles voulues par Raphael (paiement direct gardé, versement 48 h après la fin avec bouton [Prestation terminée] facultatif, réclamation qui suspend, arrhes et solde gardés jusqu'à la fin des travaux), la comparaison Express / tableau de bord complet / contrôles de plateforme, et les questions ouvertes Q1 à Q7 sont dans `regles-metier/RM-PAIEMENTS.md`, partie « Paiement par carte sûr (niveau 17) ». Lots 17.1 à 17.8 dans `SUIVI-DEV.md`. Ce qui suit décrit le code tel qu'il est.

### 12.1 Décisions de Raphael du 30/11/2026 (2e série) — rien n'est construit
> **03/12/2026** : la ligne « 5 % payés par le client » est remplacée ; le reste est confirmé ou précisé au § 18.4.
Détail complet : `regles-metier/RM-PAIEMENTS.md` § N13 ; réclamations : `regles-metier/RM-RECLAMATIONS.md` ; lots 17.1 à 17.10 dans `SUIVI-DEV.md`.

| Sujet | Statut | Règle |
|---|---|---|
| Principe | DÉCIDÉ ET VALIDÉ | Stripe Connect ; paiement lié au compte Stripe du prestataire ; jamais de fonds sur le compte bancaire de rafals ; prestataire payé **après** la prestation ; part de rafals prélevée automatiquement ; maximum d'automatisation |
| **5 % de frais au total**, payés par le client, frais Stripe compris — **REMPLACÉ le 03/12/2026** (aucun supplément pour le client ; commission facturée au prestataire chaque mois, § 18.4) | ~~DÉCIDÉ ET VALIDÉ~~ ABANDONNÉ | Ex. 100 € → le client paie 105 € ; Stripe prend ses frais ; rafals garde le reste (part variable). **Remplace** la commission de 5 % prise chez le prestataire (contradiction signalée). Enveloppe **dépassée** dans certains cas (cartes hors Europe, cartes premium sur petits montants, 2 € par mois de Connect, litiges) : signalé, solutions à choisir. **Risque juridique** : surcoût carte interdit (article L112-12 du Code monétaire et financier) si les 5 % ne visent que la carte |
| Contestation bancaire perdue | DÉCIDÉ SUR LE PRINCIPE | Le prestataire supporte le montant ; rafals rend sa commission ; frais de contestation (20 € selon les tarifs français de Stripe) à décider ; suspension possible après examen si répétées ; responsabilités réelles à vérifier selon la configuration |
| Fin d'un rendez-vous | DÉCIDÉ ET VALIDÉ | [Prestation terminée] facultatif = trace, **pas de versement anticipé** ; versement 48 h après la fin prévue ; réclamation = suspension |
| Fin des travaux d'un devis | DÉCIDÉ ET VALIDÉ ; 2 points À PRÉCISER | [Travaux terminés] → client prévenu → [Prestation terminée] ou réclamation → versement 48 h après la **date de fin prévue** dans le devis |
| Arrhes et solde | DÉCIDÉ SUR LE PRINCIPE ; À VÉRIFIER TECHNIQUEMENT | Gardés sur le compte du prestataire, versés ensemble après la fin des travaux ; **remplace** « arrhes versées sans attendre » |
| Solde jamais payé | DÉCIDÉ ET VALIDÉ ; À VÉRIFIER JURIDIQUEMENT | Rappels automatiques ; solde dû ; arrhes non versées tant que non résolu ; professionnel externe si complexe |
| Garde de l'argent | À VÉRIFIER / DÉCISION TECHNIQUE À PRENDRE | Documentation officielle (consultée le 30/11/2026) : versement manuel **au plus 90 jours** (tous pays hors États-Unis et Thaïlande) ; ce qui se passe au-delà : non trouvé. 5 solutions possibles, aucune choisie (`RM-PAIEMENTS.md` § N13.8) |
| Configuration Stripe Connect | À DÉCIDER PLUS TARD | Comparaison dans `RM-PAIEMENTS.md` § N13.9. Seules Express ou « aucun tableau de bord » empêchent le prestataire de se verser lui-même (avec les contrôles de plateforme, il le peut encore, d'après Stripe). Recommandation de Claude : Express, à confirmer en mode test ; **pas prouvé obligatoire** |

**Ce qui est écrit dans le code** (historique ; statut global : **à revoir**, décision de Raphael du 30/11/2026) :
- **Stripe Connect**, formule « Stripe gère la tarification » : chaque prestataire a son compte Stripe, rafals ne touche jamais l'argent du client.
- **Commission de rafals : 5 %** de chaque paiement par carte (`reglages.COMMISSION_POURCENT`). **0 % sur les espèces.** Ex. 50 € → rafals 2,50 €, Stripe ~1,00 €, prestataire 46,50 €.
- Paiement **au moment de la réservation / acceptation**, argent gardé chez Stripe, versé **48 h après la fin** du rendez-vous s'il n'y a pas d'absence signalée.
- Remboursements automatiques ; les frais de Stripe sont payés par celui qui annule.
- Devis : arrhes et solde, versés sans attendre.
- Factures faites par rafals au nom du prestataire (mandat de facturation) ; facture mensuelle de la commission (quand rafals sera une entreprise).
- Carte ouverte aussi aux prestataires **sans SIRET** (si Stripe accepte leur compte), même commission.

**Autres revenus envisagés** :
- **Mise en avant payante** (« Être mis en avant », étiquette « Sponsorisé » obligatoire) : PRÉVUE (lot 10.5).
- **Sites vitrines** (abonnement ou prix unique, non décidé) : PRÉVUS plus tard.
- Abonnement prestataire : idée « CESU à 5 €/mois » abandonnée le 27/11/2026 au profit de l'avance immédiate de l'URSSAF (lot 15.2, à étudier).
- Pas d'abonnement payant aujourd'hui ; aucun frais fixe pour rafals chez Stripe.

**À faire valider** : statut juridique de rafals (entreprise nécessaire pour Stripe, INPI, URSSAF, factures de commission) ; plateforme et obligations (information des clients, DAC7 / déclaration des revenus des prestataires) ; facture électronique et e-reporting (2026-2027) ; prestataires sans SIRET (plafond de 2 000 €/an, absence de limite par mois) ; seuil de TVA de 37 500 €.

---

## 13. Fonctionnalités souhaitées

| Souhait | Statut | Ce que l'on sait |
|---|---|---|
| Marketplace généraliste clients ↔ prestataires, sans location de matériel | Décidé, en place | Retirer le métier « Location de matériel de fête » (P3). |
| Les clients publient des demandes ; les prestataires n'ont pas d'annonces | Décidé, en place | Annonces retirées le 04/10/2026. |
| Toute la France, outre-mer compris | PARTIELLEMENT DÉVELOPPÉE | Communes présentes ; **heures locales à gérer** (P2) ; recherche et adresses de l'État couvrent l'outre-mer (à vérifier commune par commune). |
| Site moderne, professionnel, haut de gamme, simple | PARTIELLEMENT DÉVELOPPÉE | Style de la grande maquette appliqué (niveau 14 ✅) ; lots de simplification 16.7 (une phrase par titre) et 16.8 (un seul bouton principal) ⬜. |
| IA : métier deviné, recommandations / recherche / analyses, modération ; plusieurs IA si besoin | PRÉVUE (sauf modération : en place) | § 10.3. |
| Promotions : **mise en avant payante ET réductions offertes aux clients** | PRÉVUE | Rien dans le code ni dans la base. **03/12/2026** : réductions (pourcentage ou montant, financées par le prestataire, une par métier, date de fin obligatoire) décidées ; mise en avant **pas au lancement** (`RM-PROMOTIONS.md`). |
| Entreprises avec plusieurs établissements : **une fiche par établissement, gérées par un même compte** (chacune ses avis, son agenda) | PRÉVUE | Demande un changement de la base (aujourd'hui 1 profil par compte) : MLD à valider par Raphael. **03/12/2026** : un SIRET et une facture par agence, employés qui gèrent leur agence, Stripe commun ou séparé au choix ; droits des employés À ÉTUDIER (`RM-PRESTATAIRES.md`). |
| Ordinateur, tablette, téléphone | PARTIELLEMENT DÉVELOPPÉE | Site adaptable + barre du bas + installable. **Pas vérifié sur 4 formats d'écran** (invariant non coché). |
| Paiements avec Stripe Connect | À REVOIR ; décisions du 30/11 et du 03/12/2026 PRÉVUES, NON DÉVELOPPÉES | Code complet existant (§ 12), jamais essayé avec Stripe. **03/12/2026** : aucun supplément pour le client, commission facturée au prestataire chaque mois (taux, règlement À DÉCIDER), versement 48 h après la fin, arrhes gardées, contestations ; formule Stripe non choisie (§ 18.4). |
| Bloquer ou suspendre un client (après plusieurs signalements notamment) | PRÉVUE (décision du 30/11/2026, précisée le 03/12/2026) | Pas de suspension automatique à 5 signalements : **notification à l'administrateur à partir de 5 comptes différents**, il décide ; l'IA peut suspendre si c'est grave (« En attente de vérification »). Demande un champ ou un statut sur le compte (MLD) et un onglet. |
| Réclamations sur la qualité, remboursements, contestations, litiges confiés à un service humain extérieur | DÉCIDÉ LE 30/11/2026 ; PRÉVU, NON DÉVELOPPÉ | Bouton [Faire une réclamation], cas simples automatiques, version du prestataire, litiges complexes chez un professionnel externe (aucun partenaire choisi), Raphael n'intervient pas, l'IA ne décide jamais seule (`RM-RECLAMATIONS.md`). Délais, règles précises et service externe À PRÉCISER. |
| Sites vitrines (`julie-menage.rafals.fr`) | PRÉVUE, plus tard | Règles rédigées (`RM-SITES-VITRINES.md`), lots 6.5-6.6 reportés ; base d'idées : `vitrine-express/`. |
| Reçu pour un prestataire sans SIRET | PRÉVUE (15.1) | Preuve de paiement sans numéro de facture. |
| Services à la personne avec avance immédiate de l'URSSAF | PRÉVUE (15.2) | À vérifier : conditions de l'API « tiers de prestation ». |
| Connexion par lien dans un mail ; inscription en 2 champs | **ABANDONNÉES le 03/12/2026** (16.5, 16.6) | Ne pas les construire. |
| Routine du soir et page « Corrections et idées » | PRÉVUE (13.2-13.3) | § 10.3. |
| Mise en ligne chez OVH, nom de domaine `rafals.fr` | PRÉVUE (13.4) | VPS-1 ~7,79 €/mois ; domaine non acheté (semblait libre le 27/09/2026). |

---

## 14. Décisions déjà prises (principales)

| Date | Décision |
|---|---|
| 27/09/2026 | Mise en relation + services aux prestataires ; France et outre-mer, en français ; pas de vente d'objets ; rafals ne garde jamais l'argent. |
| 27/09/2026 | Inscription par mail et mot de passe ; un seul compte client + prestataire ; 16 ans avec accord des parents. |
| 27/09/2026 | Hébergement OVHcloud (portabilité : seulement Docker, PostgreSQL, S3). |
| 01-02/10/2026 | IA de modération libre (Detoxify) dans rafals ; avis filtrés. |
| 02/10/2026 | Stripe Connect, commission 5 %, rien sur les espèces, paiement à la réservation, versement après le rendez-vous. (**Classé « à revoir » le 30/11/2026.**) |
| 04/10/2026 | Retrait des annonces ; demandes publiées par les clients, alertes, messagerie, notation dans les deux sens, application installable (« pas la location de matériel »). Sites vitrines reportés. |
| 07/10/2026 | Faire ce que fait AlloVoisins, en demandant chaque fonction à Raphael une par une. |
| 09/10/2026 puis 25/11/2026 | Prestataires sans SIRET autorisés avec limites (métiers interdits, 100 € par rendez-vous, **2 000 € sur 12 mois**, plus de limite par mois). |
| 09/11/2026 | Routine du soir : corrections mises en ligne seules si les tests passent, hors zones interdites. |
| 10/11/2026 | Prix de l'heure par métier, indicatif. |
| 25/11/2026 | Carte bancaire pour tous (même sans SIRET) si compte Stripe relié. |
| 26/11/2026 | Plan de « Trouver » (professionnels exacts, particuliers décalés) ; réservation directe « ⚡ Immédiat / Sur demande » ; suppression d'un message chez les deux. |
| 30/11/2026 | Nom : **rafals**. Promotions : mise en avant **et** réductions. Établissements : une fiche par établissement sous un même compte. Stripe : à revoir. « Location de matériel de fête » : erreur du catalogue. Bloquer un client : à ajouter. Sites vitrines : toujours prévus. IA : les trois usages, plusieurs IA si besoin. |
| 03/12/2026 (3e série) | Page publique « Demandes » classée par pertinence pour chaque prestataire ; plus de messagerie libre (messages préprogrammés + onglet « Notifications ») ; client sans supplément, commission mensuelle facturée au prestataire (taux et règlement à décider), commission aussi hors Stripe avec justificatif ; réclamations et absences : cas simples automatiques, cas complexes au service externe, plus de sanction après 3 absences ; document créé à l'accord des deux ; entreprises à agences ; pas d'abonnement payant au lancement ; réductions ; IA revue (agent personnel facultatif, modération qui peut suspendre « en attente de vérification », chatbot reporté) ; routine du soir ; heures d'outre-mer ; sécurité (6 caractères, 10 erreurs, double authentification par défaut, session 6 mois) ; avis en fils, plus de signalement d'avis, plus d'avis fictifs ; fermeture d'un prestataire jamais automatique. Détail : § 18. |
| 30/11/2026 (2e série) | Paiements : principe gardé (Stripe Connect, compte du prestataire, jamais sur le compte de rafals, versement après la prestation) ; **5 % de frais au total payés par le client, frais Stripe compris** ; [Prestation terminée] = trace, versement 48 h après la fin ; devis : [Travaux terminés], versement 48 h après la date de fin prévue, arrhes et solde gardés ; solde impayé : rappels, arrhes non versées ; contestation perdue : à la charge du prestataire, commission rendue. Réclamations : cas simples automatiques, litiges complexes chez un professionnel externe, l'IA ne décide jamais seule. **Aucune configuration Stripe choisie.** (`RM-PAIEMENTS.md` § N13, `RM-RECLAMATIONS.md`) |

Règle de travail : **toute fonction nouvelle est d'abord demandée à Raphael, une par une, avec un exemple** ; la structure de la base passe toujours par un MLD validé.

---

## 15. Questions encore ouvertes

> Réécrit le 03/12/2026. Pour chaque point : ce qui est **souhaité**, ce qui est **vérifié**, ce qui **reste à décider**. Aucun n'est une décision définitive.

| # | Sujet | Souhaité par Raphael | Vérifié (par qui, quand) | Reste à décider | Où |
|---|---|---|---|---|---|
| 1 | Formule Stripe Connect | Contrôler les versements, suspendre en cas de réclamation, rembourser, gérer les contestations | Pages officielles Stripe lues le 30/11 et le 03/12/2026 (Express et « Custom » : la plateforme gère les versements et répond des litiges ; tableau de bord complet : le prestataire peut se verser lui-même) | Choix de la formule, après essais en mode test | `RM-PAIEMENTS.md` § N14.6 |
| 2 | Règlement de la commission mensuelle | Facture chaque mois au prestataire | — | Prélèvement automatique ou facture à payer | § N14.2 |
| 3 | Taux de commission | — | — | Taux | § N14.2 |
| 4 | Commission au moment du paiement par carte ou seulement en fin de mois | Facture mensuelle | Le code prélève aujourd'hui 5 % à chaque paiement par carte | Garder le prélèvement au paiement ou non (contradiction § 19) | § N14.2 |
| 5 | Garde des fonds pour les travaux longs | Arrhes et solde versés après la fin | Page Stripe lue le 03/12/2026 : 90 jours au plus (« tous les autres pays ») ; ce qui se passe après : non écrit | Solution pour les travaux de plus de ~85 jours (5 pistes, `RM-PAIEMENTS.md` § N13.8) | § N14.6 |
| 6 | Documents des prestataires non professionnels | Reçu ou document adapté, jamais « payé » avant paiement | — | Type exact ; moment légal d'émission (juriste, comptable) | `RM-FACTURES.md` |
| 7 | Paiements hors Stripe | Justificatif pour calculer la commission | Le code n'en demande aucun | Forme du justificatif ; prestataire qui ne déclare pas ; règles juridiques | § N14.3 |
| 8 | Droits des employés (entreprises à agences) | Employé = gestion quotidienne de son agence ; responsable = tout | Base : 1 profil par compte | Droits précis ; effet sur agendas, avis, paiements, factures ; MLD | `RM-PRESTATAIRES.md` |
| 9 | Méthodes de double authentification | Activée par défaut, désactivable | Rien dans le code | E-mail, application d'authentification, autre | `RM-COMPTES.md` |
| 10 | Récupération de compte « à la Google » | Plusieurs moyens, sans SMS ni codes de secours | Pages d'aide Google lues le 03/12/2026 (méthodes listées) | Méthodes retenues pour rafals | `RM-COMPTES.md` |
| 11 | Progression des blocages après erreurs | 1 min à la 10e erreur puis croissant | Aujourd'hui 5 erreurs → 15 min | Suite exacte et plafond | `RM-COMPTES.md` |
| 12 | Protection CSRF | Analyse d'abord | Code relu : SameSite=Lax + JSON, pas de jeton | Contrôle de l'en-tête `Origin`, jeton, ou rien | `RM-COMPTES.md` |
| 13 | Classement des demandes publiques | Métier > zone > date > récence, personnalisé | — | Algorithme (recommandation de Claude : paliers) | `RM-DEMANDES.md` § 4 |
| 14 | Métiers proches | Pertinence sans « n'importe quoi » | La recherche propose déjà 5 métiers du même dossier si rien n'est trouvé | Liste des équivalences ; droit de répondre ou non | `RM-DEMANDES.md` § 5 |
| 15 | Pastilles de comportement | Positives, automatiques, récentes | — | Seuils, périodes, calculs | `RM-AVIS.md` |
| 16 | Influence des pastilles sur le classement | Possible | — | Comment | `RM-AVIS.md`, `RM-RECHERCHE.md` |
| 17 | Messages préprogrammés | Étapes de la demande et de la réservation | — | Contenu et automatisation (à étudier avec Claude, sans reposer la question à Raphael maintenant) | `RM-MESSAGERIE.md` |
| 18 | Durées légales de conservation | Archivage légal après fermeture | Factures : 10 ans (déjà dans les règles) | Pièces d'identité, justificatifs hors Stripe, dossiers de réclamation | `RM-CLIENTS.md` |
| 19 | Contestations et remboursements | Prestataire supporte la contestation perdue ; rafals rend sa part | Page Stripe lue le 03/12/2026 : Stripe débite d'abord le prestataire ; la commission n'est pas rendue automatiquement | Faisabilité juridique ; frais de contestation ; seuil de suspension | `RM-PAIEMENTS.md` § N14.5 |
| 20 | Réclamations | Cas simples automatiques, cas complexes au service externe | Rien dans le code | Délais, cas simples, critères, choix du service externe | `RM-RECLAMATIONS.md` |
| 21 | Heures en outre-mer | Heure du lieu en gras + heure locale | Tout est à l'heure de Paris dans le code | Où ranger le fuseau (MLD) | `RM-RENDEZ-VOUS.md` |
| 22 | Agent personnel et IA | Gratuit, facultatif, peu coûteux | Une seule IA aujourd'hui (Detoxify) | Modèles, limites, cas « graves » de suspension | `RM-IA.md` |
| 23 | Prix des sites vitrines ; date | Plus tard | — | Prix, date | `RM-SITES-VITRINES.md` |
| 24 | Règles « à confirmer » écrites par Claude en mode « tout seul » ; lots 🔎 à valider à l'écran | — | — | Validation par Raphael | `SUIVI-DEV.md` |

---

## 16. Éléments à vérifier

**Par un humain, à l'écran** : tous les lots 🔎 (niveaux 8 à 11, 13.1, 16.1-16.4, tâches hors lot du 17/10 au 26/11) ; rendu sur 4 formats d'écran ; thème sombre.

**Par des essais techniques** :
- Paiement par carte de bout en bout avec les **clés de test** de Stripe (relier un compte, payer, rembourser, verser, webhook via Stripe CLI).
- Relancer toute la suite de tests sur une base de test neuve (dernier résultat connu : 538 réussis, 2 échecs, le 26/11).
- Dossier complet dans l'espace d'essai de l'INPI ; documentation de l'API URSSAF (non obtenue).
- Notifications sur un vrai téléphone (Android, iPhone avec rafals installé).
- Comportement de l'IA de modération sur des phrases de métiers (faux positifs).
- `httpx2` dans `requirements.txt`.
- Tâches automatiques si le serveur tourne en plusieurs copies.
- Couverture réelle de l'outre-mer (adresses de l'État, plan, communes).
- Les IA idéales pour les usages prévus (taille, coût, langue française).
- (30/11/2026) Stripe : remboursements, versements, messages de Stripe (point de réception « Connect »), paiements et versements échoués, contestations, en mode test ; frais Stripe Connect réels pour la configuration envisagée ; combinaisons de réglages acceptées (Express avec frais payés par le prestataire ?) ; ce qui se passe au-delà de 90 jours de garde ; règle de garde pour l'outre-mer ; responsabilités réelles lors des contestations selon la configuration ; calcul exact de l'enveloppe de 5 %.
- (30/11/2026) Sécurité avant la mise en ligne (HTTPS, cookie sécurisé, limites par adresse IP, sauvegardes).
- (03/12/2026) Ce qui se passe chez Stripe au-delà de 90 jours de garde (non écrit dans la documentation lue) ; formule Connect avec une commission facturée chaque mois ; contrôle de l'en-tête `Origin` contre le CSRF ; sauvegardes automatiques de la base **et** des fichiers Garage ; mémoire disponible sur le serveur OVH pour les IA prévues.

**Par des professionnels** :
- Juriste : prestataires sans SIRET (plafond, métiers), classement « SIRET obligatoire », forme d'entreprise par métier, obligations de plateforme (information, DAC7), RGPD (pièces d'identité, n° de sécurité sociale), mandat de facturation, étiquette « Sponsorisé ».
- Juriste (30/11/2026) : **5 % demandés au client seulement pour la carte = surcoût carte interdit ?** (articles L112-12 et L112-13 du Code monétaire et financier) ; sort des arrhes (travaux longs, solde impayé, annulation par le professionnel) ; conséquences du non-paiement du solde ; reprise d'une contestation perdue sur les paiements suivants du prestataire ; médiation de la consommation ; valeur de la décision du professionnel externe ; garde des fonds sur le compte du prestataire.
- Juriste et comptable (03/12/2026) : document créé à l'accord des deux (facture avant paiement ? reçu d'un particulier) ; commission sur des paiements hors Stripe ; plafond des espèces ; contestation perdue mise à la charge du prestataire ; retards de travaux laissés aux deux parties ; communications de l'administrateur à tous (service ou prospection) ; obligation d'informer sur le classement des demandes ; conservation des pièces d'identité et des justificatifs.
- Comptable : seuil de TVA de 37 500 €, factures et e-reporting 2026-2027, taux de cotisations de démonstration.

---

## 17. Recommandations techniques

Ce sont des recommandations ; aucune n'a été appliquée, et chacune reste à décider par Raphael.

1. (**Fait le 30/11/2026**, sauvegarde `4f919e8`.) **Sauvegarder dans git** les 115 fichiers en attente, en commençant par `db/schema_v36.sql` à `v38.sql` (déjà exécutés), fichier par fichier comme l'exige le projet. C'est le risque le plus immédiat.
2. **Faire valider à l'écran** les lots 🔎 avant d'ajouter de nouvelles fonctions : beaucoup de code n'a jamais été regardé par un humain.
3. **Essayer Stripe en mode test** avant de « revoir » les paiements : on décide mieux sur un système qui a tourné.
4. **Gérer les fuseaux horaires** avant d'ouvrir l'outre-mer : garder les dates en UTC (déjà le cas) et afficher à l'heure de la commune du rendez-vous ; adapter les rappels « à heure fixe ».
5. **Compléter l'administration** : bloquer un client, lire une conversation signalée, lire les retours, lire le journal des actions, statistiques de l'IA de modération.
6. **Une seule source pour deviner le métier** (aujourd'hui deux listes de mots-clés), en attendant l'IA du lot 12.
7. **Établissements multiples** : étudier le modèle de données tôt (MLD), car il touche le prestataire, l'agenda, les avis, les factures, Stripe et la recherche.
8. **Routine du soir** (Raphael a confirmé le 03/12/2026 la mise en ligne automatique hors 5 zones interdites) : garder les zones interdites vérifiées par programme ; traiter le texte des retours comme une donnée non fiable (jamais comme des instructions).
9. **Avant la mise en ligne** : nettoyer les données de test ; HTTPS + `COOKIE_SECURISE=oui` ; limites par adresse IP (**écartées pour l'instant par Raphael le 03/12/2026**, risque signalé) ; sauvegardes automatiques de la base et du stockage ; serveur d'images de plan adapté au trafic ; page « Données personnelles » ; écriture du statut d'entreprise de rafals.
10. **Tests d'écrans automatiques** (ex. Playwright, avec l'accord de Raphael) : aujourd'hui aucun test ne couvre les écrans.

---

## 18. Décisions de Raphael du 03/12/2026 (révision 3) — rien n'est construit

> Une décision n'est **pas** une fonctionnalité. Colonne « Dans le code aujourd'hui » : état vérifié le 30/11/2026 (et quelques points relus le 03/12/2026). Statuts : **DÉJÀ DÉVELOPPÉ** · **PARTIELLEMENT DÉVELOPPÉ** · **À VÉRIFIER** · **PRÉVU** (décidé, non construit) · **À DÉCIDER / À ÉTUDIER** · **REMPLACÉ** · **ABANDONNÉ**.

### 18.0 Identité et principes (confirmés)
Marketplace généraliste française clients ↔ prestataires ; les clients publient des demandes ; les prestataires ont une fiche (pas d'annonces) ; ni location de matériel, ni vente d'objets ; toute la France, outre-mer compris ; en français ; site moderne, haut de gamme, simple, adaptable et installable ; **rafals ne garde jamais l'argent des clients** ; concurrent de référence AlloVoisins.

### 18.1 Demandes publiques et directes (`RM-DEMANDES.md`)
| Décision | Dans le code aujourd'hui | Statut |
|---|---|---|
| Page publique « Demandes » lisible sans compte ; répondre = prestataire connecté | Liste de l'accueil lisible sans compte (100 demandes, la plus récente en haut) | PARTIELLEMENT DÉVELOPPÉ |
| Public : métier, titre, description, ville, date, budget ; jamais nom complet, adresse, téléphone, e-mail | Oui (+ « Marie D. » et sa note, à décider) | DÉJÀ DÉVELOPPÉ |
| Classement personnalisé : métier > zone > date compatible > récence | Non | PRÉVU ; algorithme À ÉTUDIER |
| Métiers proches pris en compte | Non (métier exact seulement) | À ÉTUDIER |
| 5 demandes ouvertes, 30 jours, rappel 3 jours avant, prolongation | Oui | DÉJÀ DÉVELOPPÉ |
| Plus de maximum de 10 prestataires comme limite définitive | `DEMANDE_REPONSES_MAX = 10` | REMPLACÉ ; aucune limite décidée |
| Demande directe à un prestataire depuis sa fiche | [Écrire à …], [Réserver], [Demander un devis] | À ÉTUDIER (sans texte libre) |

### 18.2 Messagerie et notifications (`RM-MESSAGERIE.md`, `RM-NOTIFICATIONS.md`)
| Décision | Dans le code | Statut |
|---|---|---|
| Plus de conversation libre (ni texte, ni photos, ni négociation écrite) | Messagerie libre complète | REMPLACÉ (code existant à retirer par un futur lot) |
| Deux onglets : Messagerie (étapes, messages préprogrammés) et Notifications | Pas d'onglet Notifications | PRÉVU ; messages préprogrammés À ÉTUDIER |
| Discuter librement par téléphone ou e-mail si disponibles | — | DÉCIDÉ (voir § 19, point 1) |
| Onglet Notifications : non lues en gras d'abord, pastille, [Tout marquer comme lu], supprimer, tout supprimer avec confirmation | Non | PRÉVU |
| Communications de l'administrateur (un, plusieurs, tous les clients, tous les prestataires ; notification et / ou e-mail ; historique avec statut ; pas de réponse) | Non | PRÉVU |

### 18.3 Réclamations, absences (`RM-RECLAMATIONS.md`, `RM-RENDEZ-VOUS.md`)
| Décision | Dans le code | Statut |
|---|---|---|
| [Faire une réclamation] depuis une réservation ou une prestation | Non (seulement « Signaler un problème » d'un devis, sans effet) | PRÉVU |
| Cas simples automatiques ; cas complexes au service humain externe ; version du prestataire ; parties informées ; tout tracé | Non | PRÉVU ; règles et service À DÉCIDER |
| L'IA ne décide jamais seule (mensonge, remboursement) ; l'administrateur ne décide pas des remboursements complexes | — | DÉCIDÉ |
| Absences : signalement, contestation, cas simples automatiques, cas complexes externes ; Raphael ne tranche pas | L'administrateur tranche | REMPLACÉ, PRÉVU |
| Plus de sanction après 3 absences en 6 mois | 1 mois sans réserver (réglages) | REMPLACÉ |
| Annulations : règles actuelles gardées | Oui | DÉJÀ DÉVELOPPÉ |

### 18.4 Paiements et commission (`RM-PAIEMENTS.md` § N14)
| Décision | Dans le code | Statut |
|---|---|---|
| Le client choisit son moyen de paiement ; aucun supplément de 5 % | Pas de supplément (la décision du 30/11 n'a jamais été codée) | DÉJÀ CONFORME ; décision du 30/11 ABANDONNÉE |
| Compte Stripe obligatoire pour recevoir la carte | Oui | DÉJÀ DÉVELOPPÉ (jamais essayé avec Stripe) |
| Commission facturée au prestataire une fois par mois ; taux et règlement à décider | 5 % prélevés à chaque paiement par carte + facture mensuelle (inactive) | REMPLACÉ, PRÉVU |
| Commission aussi hors Stripe, avec justificatif | 0 % hors carte, pas de justificatif | REMPLACÉ, PRÉVU |
| Rendez-vous : [Prestation terminée] sans versement anticipé ; versement 48 h après la fin sauf réclamation | Versement 48 h : oui ; bouton et réclamation : non | PARTIELLEMENT DÉVELOPPÉ |
| Devis : arrhes et solde gardés, versés ensemble 48 h après la fin ; [Travaux terminés] ; client confirme ou signale | Arrhes versées tout de suite | PRÉVU |
| Solde impayé : rappels, rien versé, arrhes bloquées, service externe | Rappels : oui | PARTIELLEMENT DÉVELOPPÉ |
| Retards de travaux : entre client et prestataire | — | DÉCIDÉ, À VÉRIFIER JURIDIQUEMENT |
| Contestation perdue : à la charge du prestataire, commission rendue, frais à vérifier, suspension possible après examen | Rien sur les contestations | PRÉVU, À VÉRIFIER |
| Formule Stripe Connect | Tableau de bord complet | À DÉCIDER (§ 15, point 1) |

### 18.5 Factures et documents (`RM-FACTURES.md`)
| Décision | Dans le code | Statut |
|---|---|---|
| Document créé quand les deux ont accepté : facture (pro) ou reçu adapté (non pro) ; jamais « payé » avant paiement | Facture créée au paiement ; rien sans SIRET | REMPLACÉ, PRÉVU, À VÉRIFIER JURIDIQUEMENT |

### 18.6 Entreprises à plusieurs établissements (`RM-PRESTATAIRES.md`)
Compte principal + une fiche par agence (avis, horaires, disponibilités, statistiques propres) ; un SIRET et une facture par agence ; employés qui gèrent leur agence ; Stripe commun ou séparé au choix. Dans le code : 1 profil par compte. **PRÉVU** ; droits et effets À ÉTUDIER ; MLD à valider.

### 18.7 Sécurité des comptes (`RM-COMPTES.md`)
| Décision | Dans le code | Statut |
|---|---|---|
| Mot de passe 6 à 200 caractères, sans autre règle | 10 à 200 + refus des mots trop simples | REMPLACÉ, PRÉVU |
| Blocage à partir de la 10e erreur (1 min puis croissant) + e-mail | 5 erreurs → 15 min, pas d'e-mail | REMPLACÉ, PRÉVU |
| E-mail vérifié obligatoire | Oui | DÉJÀ DÉVELOPPÉ |
| Double authentification par défaut, désactivable | Non | PRÉVU |
| Session 6 mois ; pastille « Appareils connectés », déconnexion par appareil | 30 jours ; rien à l'écran | REMPLACÉ, PRÉVU |
| Changement de mot de passe connecté : autres sessions coupées + e-mail | Le changement connecté n'existe pas | PRÉVU |
| Nouvel appareil : e-mail seulement | Non | PRÉVU |
| Changement d'e-mail : mot de passe, ancienne adresse prévenue, confirmation | N'existe pas | PRÉVU |
| Lien de vérification 24 h ; lien mot de passe 1 h ; une fois ; 30 s entre deux demandes ; ancien lien invalide | 7 jours / 1 h ; une fois ; pas d'attente ; ancien lien encore valable | PARTIELLEMENT DÉVELOPPÉ |
| Récupération sans e-mail, à la manière de Google, sans SMS ni codes | Non | À ÉTUDIER |
| Pas de limite par adresse IP pour l'instant | Aucune | DÉCIDÉ (risque signalé) |
| CSRF : analyser d'abord | SameSite=Lax + JSON | Analyse faite (`RM-COMPTES.md`), rien modifié |
| HTTPS + `COOKIE_SECURISE=oui` | « non » sur le PC | À FAIRE en ligne seulement (le mettre sur le PC casserait la connexion) |

Autres vérifications demandées (état au 03/12/2026) : **sauvegardes** — seul `sauver.bat` copie la base à la main dans `db-sync/` et l'envoie sur GitHub ; **rien pour les fichiers (Garage)**, rien d'automatique : à mettre en place à la mise en ligne. **Page « Données personnelles »** : n'existe pas ; devra citer OpenStreetMap (images du plan), le service d'adresses de l'État (Géoplateforme), Web Push (Google, Mozilla, Apple), Stripe, Brevo. **Pièces d'identité** : durée légale À VÉRIFIER. **Écrans d'administration** (journal, conversations signalées, retours, alertes IA) : absents (§ 18.8).

### 18.8 Administration (`RM-ADMINISTRATION.md`)
Espaces à étudier, en partant de l'existant : comptes (fiches, suspension, blocage), demandes et réservations, statistiques détaillées, promotions, litiges (suivi avec le service externe), conversations signalées, retours, alertes IA et textes injurieux, journal des actions, communications. Signalements de clients : **notification à 5 comptes différents**, l'administrateur décide. L'administrateur ne décide pas des remboursements complexes. Tableau détaillé « existe / manque » dans `RM-ADMINISTRATION.md`.

### 18.9 Avis (`RM-AVIS.md`, `RM-RECHERCHE.md`)
| Décision | Dans le code | Statut |
|---|---|---|
| Avis dans les deux sens, 1-5 ★, 30 jours, rappel, modification | Oui | DÉJÀ DÉVELOPPÉ |
| Réponses imbriquées, sans limite, [Afficher plus], chacun modifie / supprime les siennes | Une seule réponse par avis | REMPLACÉ, PRÉVU |
| Avis supprimé dans les 30 jours → « Avis supprimé », réponses gardées | Retrait possible, sans réponses en fil | PRÉVU |
| Plus de signalement d'avis ni de réponse | Signalement + onglet administrateur | REMPLACÉ |
| Message d'injure : « Votre avis contient des mots injurieux… », publication bloquée, pas de sanction | Refus avec un autre texte | PARTIELLEMENT DÉVELOPPÉ |
| Moyenne sur les vrais avis seulement ; égalité : note puis nombre d'avis | 5 avis fictifs à 4 ★ | REMPLACÉ, PRÉVU |
| Badge « Nouveau » gardé | = 0 avis (vérifié) | DÉJÀ DÉVELOPPÉ |
| Pastilles de comportement positives | Non | PRÉVU ; seuils À DÉCIDER |

### 18.10 Promotions, abonnements, IA, routine du soir
- **Abonnement payant prestataire** : aucun au lancement ; CESU 5 €/mois abandonné ; avance immédiate URSSAF à étudier (`RM-PROMOTIONS.md`).
- **Mise en avant** : plus tard, toujours « Sponsorisé ».
- **Réductions** : décidées (`RM-PROMOTIONS.md`) ; codes promo et offres spéciales à étudier plus tard.
- **IA** (`RM-IA.md`) : le moins possible, gratuite si possible ; agent personnel facultatif, désactivé par défaut, qui n'agit jamais à la place de l'utilisateur, mémoire consultable et effaçable ; modération qui peut bloquer un contenu et suspendre un compte (« En attente de vérification », e-mail + notification, vérification humaine) ; détection du métier sans choix au hasard ; chatbot général reporté.
- **Routine du soir** (`RM-RETOURS.md`) : publication automatique si les tests passent, hors 5 zones interdites ; arrêt et e-mail après plusieurs échecs (nombre à décider) ; idées dans une branche séparée ; retours = données non fiables ; [Annuler cette correction] ; rapport quotidien.

### 18.11 Comptes, coordonnées, outre-mer, divers
- **Fermeture** : jamais automatique pour un prestataire ; bloquée tant que quelque chose reste à régler (liste dans `RM-CLIENTS.md`) ; documents légaux archivés ; « Télécharger mes données » gardé.
- **Coordonnées** : le prestataire choisit d'afficher téléphone et / ou e-mail (aujourd'hui : ni l'un ni l'autre sur la fiche ; téléphone au choix sur la carte de visite) ; les clients n'affichent jamais les leurs, données au prestataire seulement si nécessaire.
- **Outre-mer** : heure du lieu de la prestation en gras + heure locale de la personne (`RM-RENDEZ-VOUS.md`).
- **Abandonnés** : connexion par lien e-mail, inscription en 2 champs (lots 16.5, 16.6) ; supplément de 5 % pour le client.
- **Gardés pour plus tard** : sites vitrines ; statistiques simples ; retrait de « Location de matériel de fête » (rien supprimé maintenant).

---

## 19. Contradictions relevées le 03/12/2026

**Résolues par les décisions du 03/12/2026** (l'ancienne règle est marquée REMPLACÉ dans son fichier, gardée comme historique) :
1. « 5 % payés par le client » (30/11) ↔ « aucun supplément » (03/12) → aucun supplément ; le risque juridique du surcoût carte disparaît.
2. « Pas d'onglet notification » (04/10) ↔ onglet « Notifications » (03/12) → onglet décidé.
3. « L'administrateur tranche les absences » (30/09) et « remboursement manuel par l'administrateur » (30/11) ↔ « l'administrateur ne décide pas des remboursements complexes » (03/12) → règles automatiques et service externe ; l'outil de remboursement ne servirait qu'à **appliquer** une décision (lecture proposée, à confirmer).
4. Note pondérée avec 5 avis fictifs (30/09) ↔ vrais avis seulement (03/12).
5. Une seule réponse par avis (30/09) ↔ réponses en fils (03/12).
6. Signalement des avis (30/09) ↔ suppression du signalement (03/12).
7. 3 absences en 6 mois = 1 mois sans réserver (30/09) ↔ supprimé (03/12).
8. Mot de passe ≥ 10, blocage à 5 erreurs, session 30 jours, lien 7 jours (27-28/09) ↔ 6 caractères, 10 erreurs, 6 mois, 24 h (03/12).
9. Fermeture des comptes inactifs après 3 ans (28/09) ↔ jamais pour un prestataire (03/12).
10. Arrhes « versées sans attendre » (02/10) ↔ gardées jusqu'à la fin (30/11, confirmé le 03/12).
11. 10 réponses au plus par demande (04/10) ↔ pas de limite décidée (03/12).
12. Messagerie libre (04/10) ↔ messages préprogrammés (03/12).

**Tranchées par Raphael le 03/12/2026, une par une** (relevées comme non résolues dans la révision 3) :
1. ~~**Discuter librement sans messagerie**~~ — **TRANCHÉ par Raphael le 03/12/2026** : questions toutes faites seulement, dont « Pouvez-vous me donner votre contact pour que l'on puisse communiquer ? » ; la personne interrogée accepte ou refuse de donner ses coordonnées (`RM-MESSAGERIE.md`).
2. ~~**Commission « facturée une fois par mois »** ↔ prélèvement à chaque paiement par carte~~ — **TRANCHÉ par Raphael le 03/12/2026 : tout en fin de mois**, rien pris au paiement ; facture impayée : À DÉCIDER (`RM-PAIEMENTS.md` § N14.2).
3. ~~**Pastilles positives uniquement** ↔ compteurs d'absences~~ — **TRANCHÉ par Raphael le 03/12/2026 : compteurs d'absences retirés partout** (page publique du prestataire, compteur du client montré aux prestataires, « Mon compte ») ; remplacés par la pastille positive « Respecte ses rendez-vous » (`RM-RENDEZ-VOUS.md`, `RM-AVIS.md`). Code existant à retirer par un futur lot (19.11).
4. ~~**« Les deux cliquent Accepter »** ↔ réservation « ⚡ Immédiat »~~ — **TRANCHÉ par Raphael le 03/12/2026** : le document est créé quand le rendez-vous devient confirmé, quel que soit le chemin ; « ⚡ Immédiat » = dès la réservation.
5. ~~**Suppression d'un avis**~~ — **TRANCHÉ par Raphael le 03/12/2026** : modifier dans les 30 jours ; supprimer à tout moment (`RM-AVIS.md`).
6. ~~**Fermeture automatique après 3 ans**~~ — **TRANCHÉ par Raphael le 03/12/2026** : gardée pour les comptes seulement clients ; jamais pour un compte qui a un profil prestataire (`RM-CLIENTS.md`).
7. ~~**Suspension d'un prestataire « en attente de vérification »**~~ — **TRANCHÉ par Raphael le 03/12/2026** : rendez-vous à venir annulés tout de suite, clients prévenus et remboursés (`RM-NOTIFICATIONS.md` § 3).
8. (**Réglé**, rien à décider : ce réglage ne s'active qu'en ligne, avec HTTPS, au lot 13.4.) **« Activer `COOKIE_SECURISE=oui` si possible »** (§ 14 de la demande) ↔ « ne modifier aucun fichier de configuration » (§ 1 de la demande) : rien n'a été modifié ; ce réglage ne peut de toute façon être activé qu'en ligne, avec HTTPS.
9. ~~**« Tout le monde peut répondre » aux avis**~~ — **TRANCHÉ par Raphael le 03/12/2026** : lecture pour tous, écriture avec un compte vérifié (`RM-AVIS.md`).
10. ~~**Informations publiques d'une demande**~~ — **TRANCHÉ par Raphael le 03/12/2026** : « Marie D. » et sa note restent visibles de tous (`RM-DEMANDES.md`).

**Bilan au 03/12/2026** : les 10 contradictions sont tranchées (le point 8 ne demandait pas de choix).
