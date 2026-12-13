# rafals — Hébergement

> Phase 5 du démarrage (27/09/2026). Rien n'est acheté à ce stade : l'hébergeur sert à la mise en ligne, bien après les premiers lots.

## Type de projet
**Application** (comptes, données enregistrées, paiements, règles de calcul) : il faut des écrans, un serveur qui tourne en permanence et une base de données qui garde ses données. Un hébergement de simple site vitrine (Netlify, comme pour vitrine-express) ne suffit pas.

## Besoins propres à rafals
- Docker sans restriction, PostgreSQL qui garde ses données.
- Serveurs en France ou dans l'Union européenne (données personnelles).
- Stockage de fichiers compatible S3 (photos des annonces et des sites vitrines, factures PDF).
- Sous-domaines illimités pour les sites vitrines (`julie-menage.rafals.fr`) : il faut pouvoir régler le nom de domaine pour que **toutes** les adresses `*.rafals.fr` arrivent sur le serveur.

## Nom de domaine (vérifié le 27/09/2026)
- `rafals.fr` : **semble libre** (aucune fiche au registre français AFNIC). Environ 7 à 12 € par an. Raphael choisit de le réserver **plus tard**, avant la mise en ligne (27/09/2026). Risque accepté : s'il est pris entre-temps, il faudra un autre nom.
- `rafals.com` : **déjà pris**.

## Hébergeurs comparés (prix relevés le 27/09/2026, hors taxes, à revérifier au moment d'acheter)
| Hébergeur | Pays des serveurs | Plus petite offre | Remarque |
|---|---|---|---|
| OVHcloud (VPS-1) | France | environ 7,79 € / mois | Hausse de prix en avril 2026. Choix de Teorem. Support en français. |
| Hetzner (CX23) | Allemagne, Finlande | environ 5 à 6 € / mois | Hausses en avril et juin 2026 ; petites offres souvent en rupture de stock. |

Sources : [Next, hausse des VPS OVHcloud 2026](https://next.ink/225720/ovhcloud-augmente-fortement-le-prix-de-ses-vps-2026-et-ipv4/), [Northflank, hausses Hetzner 2026](https://northflank.com/blog/hetzner-cloud-server-price-increases), [Hetzner, ajustement de prix du 15/06/2026](https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/).

## Décision
**OVHcloud** (Raphael, 27/09/2026 : « pour l'instant on vas partir sur ovh »), avec la possibilité d'en changer.

## Préparer OVH sans payer (guide du 08/12/2026)
Comparatif refait le 08/12/2026 (prix HT par mois, sources de comparateurs) : Contabo 8 Go ≈ 5,50 € ; OVH VPS-1 ≈ 4 à 8 € ; Hetzner CX33 8 Go ≈ 9 € (souvent en rupture) ; Netcup ≈ 4,50 € en promotion. Conseil de Claude : commencer directement chez OVH (écart de quelques euros, aucun déménagement plus tard).
Besoin de rafals : **8 Go de mémoire vive** conseillés (4 Go au strict minimum, l'IA des avis prend 1,5 Go), au moins 40 Go de disque.

À faire par Raphael (compte à son nom, Claude ne peut pas le créer à sa place) :
1. **Créer le compte** sur ovhcloud.com/fr → « Mon compte » → « Créer un compte ». Type : « Particulier » tant que rafals n'est pas une entreprise. Noter l'identifiant client donné par OVH (du genre `ab12345-ovh`).
2. **Activer la double authentification** (Mon compte → Sécurité) : code par application sur le téléphone. Indispensable : ce compte tiendra le site et les données des clients.
3. **Nom de domaine** : rechercher `rafals.fr` → l'ajouter au panier. Refuser les options proposées (hébergement web, e-mail pro, « DNS anycast ») : rafals a son propre serveur et Brevo pour les mails. **S'arrêter à la page de paiement.** Le panier ne réserve pas le nom : `rafals.fr` peut être pris tant qu'il n'est pas payé.
4. **Serveur** : « Bare Metal & VPS » → « VPS » → la plus petite offre qui a **8 Go** de mémoire. Choix : localisation **France** (Gravelines, Roubaix ou Strasbourg) ; système **Ubuntu** version LTS la plus récente, **sans** application préinstallée ; paiement **mensuel sans engagement** au début ; pas d'option de sauvegarde payante pour l'instant (rafals fera ses propres copies). **S'arrêter à la page de paiement.**
5. Le jour où Raphael paie : donner à Claude l'adresse IP du serveur (dans le mail d'OVH) et le message « on met en ligne ». Claude installe Docker, copie rafals, règle `rafals.fr` (dont `*.rafals.fr` pour les sites vitrines) et les 3 lignes Brevo (vérification, DKIM, DMARC) pour que Gmail accepte les mails.

### Où en est la préparation (08/12/2026)
- **Compte OVH créé** par Raphael. Double authentification : Raphael ne veut pas d'application sur son téléphone → **SMS** (à activer au plus tard avant de payer).
- **`rafals.fr` disponible** le 08/12/2026, panier fait jusqu'au récapitulatif sans payer : **3 ans = 18,70 € TTC** (1ʳᵉ année offerte), puis 7,79 € HT/an dès décembre 2029. Gardés car gratuits : DNSSEC et 1 boîte mail Zimbra Starter (pour `contact@rafals.fr`). Refusés : hébergement web, DNS Anycast, comptes mail payants. Le panier ne réserve pas le nom.
- `.fr` couvre aussi l'outre-mer ; les communes 971 à 978 sont déjà dans la base. Pour le monde entier plus tard : un nom par pays ou un nom général (`rafals.app`…), même serveur.
- **Serveur choisi : VPS-2** (4 vCores, 8 Go, 75 Go, sauvegarde quotidienne offerte) : ≈ 8,99 € HT/mois sans engagement, 7,21 € HT/mois avec 12 mois. Conseil : **sans engagement** au début ; **Ubuntu 26.04**, onglet « Distribution uniquement ». VPS-1 (4 Go, 40 Go) écartée : trop juste avec l'IA des avis.
- ⚠️ Le 08/12/2026, **aucune VPS-2 disponible en Europe** (seulement Singapour et Sydney, refusés : lenteur et données hors UE). Le jour de la mise en ligne : revérifier ; sinon VPS-3 en France, ou attendre, ou Contabo en attendant.

## Pouvoir changer d'hébergeur (règle de portabilité)
rafals n'utilise que des briques standards, acceptées par tous les hébergeurs : Docker, PostgreSQL, stockage de fichiers S3. Changer d'hébergeur = louer un autre serveur, y copier les données et les fichiers, faire pointer `rafals.fr` vers la nouvelle adresse. Aucun code à réécrire.
Interdit donc : tout service propre à OVH (base de données « maison », outils OVH dans le code).

## Remarque : antivirus du PC de développement (29/09/2026)
L'antivirus Avast du PC de Raphael intercepte les connexions HTTPS (« bouclier web ») : depuis Docker, rafals refuse ces connexions (certificat « Avast Web/Mail Shield Root » inconnu). Conséquence locale : la vérification du SIRET auprès de l'État reste « à vérifier ». Décision de Raphael : ne rien changer. Sur le serveur OVH, pas d'antivirus au milieu : rien à faire.

## IA de modération des avis (lot 4.8, 02/10/2026)
Conteneur `moderation` : IA libre Detoxify (licence Apache 2.0, gratuite pour toujours), sur le processeur, sans carte graphique. Les avis ne quittent jamais rafals.
- **Taille** : image de 3,9 Go (bibliothèque d'IA + modèle de 1 Go), téléchargée une fois à la construction ; au démarrage, l'IA met environ 1 minute à se charger (pendant ce temps, seule la liste des mots filtre).
- **Mémoire** : prévoir environ 1,5 Go de mémoire vive en plus sur le serveur OVH (un avis est lu en moins d'une seconde).
- **Sur le PC** : la construction a demandé de couper un moment l'analyse HTTPS d'Avast (même cause que pour le SIRET), choix de Raphael le 02/10/2026.
- Si l'IA est arrêtée ou trop lente (10 s), les avis passent avec la seule liste des mots interdits (rien n'est bloqué).

## Paiement par carte : Stripe (lot 5.1, 02/10/2026)
Service extérieur choisi par Raphael (Stripe Connect, « Stripe gère la tarification ») ; rien de propre à OVH, la portabilité est gardée.
- **Clés** : `STRIPE_CLE_SECRETE` et `STRIPE_SECRET_WEBHOOK` dans le fichier `.env` (jamais dans git). Sur le PC : les clés du **mode test** de Stripe (cartes d'essai, aucun argent réel).
- **Messages de Stripe** (« webhook ») : Stripe appelle `https://<site>/api/stripe/evenements`, qui vérifie la signature. Sur le PC, Stripe ne peut pas joindre `localhost` : on utilise l'outil « Stripe CLI » (`stripe listen --forward-to localhost:8001/api/stripe/evenements`), à installer au moment de l'essai à la main.
- **Pas de bibliothèque Stripe** dans le serveur : quelques appels web suffisent, donc aucune reconstruction du conteneur `backend`.

## Identité de rafals sur ses factures (lot 5.5, 03/10/2026)
`RAFALS_NOM`, `RAFALS_SIRET`, `RAFALS_ADRESSE` dans le fichier `.env` : à remplir quand rafals sera une entreprise. Vides : les factures de commission (R-…) ne sont pas créées. Les PDF sont fabriqués par le serveur lui-même (aucune bibliothèque ajoutée, aucune reconstruction du conteneur).

## Guichet unique de l'État (API de l'INPI, lot 7.1, 04/10/2026)
- **Sur le PC, rien à régler** : sans identifiants, rafals est en « démonstration » (rien n'est envoyé à l'État, faux SIRET jamais recopié dans un profil).
- **À la mise en ligne** (à la charge de Raphael) : créer le compte e-procedures de l'INPI au nom de l'entreprise rafals, accepter ses conditions d'utilisation, puis ajouter dans `.env` (jamais dans git) : `INPI_IDENTIFIANT`, `INPI_MOT_DE_PASSE`, et `INPI_ADRESSE=https://guichet-unique.inpi.fr`. Sans `INPI_ADRESSE`, c'est l'espace d'essai de l'INPI (`https://guichet-unique-demo.inpi.fr`) qui est utilisé.
- **Avant d'ouvrir au public** : faire un dossier complet dans l'espace d'essai de l'INPI (le contenu envoyé suit leur dictionnaire de données mais n'a encore jamais été envoyé pour de vrai) ; faire relire par un professionnel les listes de métiers réglementés et renvoyés (`backend/app/reglages.py`, `CREATION_*`), les frais, et la conservation des données sensibles (RGPD).
- Fichiers concernés : `backend/app/config.py` (3 réglages lus dans `.env`), `backend/app/services/guichet.py`. `docker-compose.yml` et `.env` ne changent pas aujourd'hui.

## URSSAF, « API Tierce Déclaration auto-entrepreneur » (lot 7.3, 04/10/2026)
- **Sur le PC, rien à régler** : sans identifiants, rafals est en « démonstration » (rien n'est envoyé à l'URSSAF, les cotisations sont estimées par rafals avec les taux de `reglages.py`).
- **À la mise en ligne** (à la charge de Raphael) : demander l'accès à l'URSSAF (portailapi.urssaf.fr, contact-api@urssaf.fr ; il faut très probablement que rafals soit une entreprise), obtenir la documentation technique, puis ajouter dans `.env` (jamais dans git) : `URSSAF_IDENTIFIANT`, `URSSAF_SECRET`, et si besoin `URSSAF_ADRESSE` et `URSSAF_ADRESSE_JETON`.
- ⚠️ **Un fichier à adapter ce jour-là : `backend/app/services/urssaf.py`.** Les adresses et les noms de champs y sont provisoires (la documentation n'est pas publique). Le reste de rafals n'appelle que ses 4 fonctions : `enregistrer_mandat`, `annuler_mandat`, `estimer`, `declarer`.
- `docker-compose.yml` et `.env` ne changent pas aujourd'hui.

## Envoi des mails en ligne : Brevo (préparé le 17/10/2026)
Sur le PC, les mails vont dans Mailpit (rien ne part). En ligne, rafals les enverra par **Brevo** (choix de Raphael du 17/10/2026, proposé par Claude) : entreprise française, serveurs en Europe, gratuit jusqu'à 300 mails par jour, même façon d'envoyer que Mailpit (SMTP).
- Le code est prêt : deux réglages, `SMTP_UTILISATEUR` et `SMTP_MOT_DE_PASSE` (`backend/app/config.py`). Vides : envoi sans connexion, comme vers Mailpit. Remplis : liaison chiffrée (STARTTLS), puis connexion.
- À la mise en ligne, dans le `.env` du serveur seulement : `SMTP_HOTE=smtp-relay.brevo.com`, `SMTP_PORT=587`, l'identifiant et la clé SMTP donnés par Brevo, `MAIL_EXPEDITEUR=rafals <ne-pas-repondre@rafals.fr>`.
- Avant : acheter le nom de domaine, puis le faire vérifier par Brevo (ajouter les lignes SPF et DKIM qu'il donne chez OVH), sinon les mails tombent dans les spams.
- Jamais sur un PC d'essai : de vrais mails partiraient, y compris vers les comptes de test.
- Portabilité : changer de service (Mailjet, OVH…) = changer ces 4 réglages, sans toucher au code.
- **Essai réussi le 17/10/2026** : un mail envoyé par Brevo (compte de Raphael, liaison chiffrée sur le port 587) de raphael.jallu@gmail.com vers la même adresse, bien reçu. L'identifiant et la clé SMTP sont rangés dans le `.env` du PC sous `BREVO_ESSAI_UTILISATEUR` et `BREVO_ESSAI_CLE` (lus par aucune partie du site) ; à la mise en ligne, les recopier dans `SMTP_UTILISATEUR` et `SMTP_MOT_DE_PASSE` du serveur. Tant que l'expéditeur est une adresse Gmail, les mails peuvent arriver en « Spam » : normal avant la vérification du domaine.
- **Brevo branché sur le PC le 08/12/2026** (demande de Raphael) : `SMTP_*` remplis dans le `.env` du PC, expéditeur `raphael.jallu@gmail.com` (seule adresse vérifiée chez Brevo). Sécurité dans `services/mails.py` : une adresse de test (`@example.com`, `.org`, `.net` et leurs sous-domaines) va toujours dans Mailpit, même avec Brevo branché. Pour revenir à Mailpit seul : effacer les 5 lignes `SMTP_*` / `MAIL_EXPEDITEUR` en bas du `.env`. **Résultat** : Brevo transmet, mais Gmail refuse chaque mail (journal Brevo : « Envoyé » puis « Erreur ») car l'expéditeur `@gmail.com` n'est pas envoyé par Google. **Débranché le même jour** (choix de Raphael) : retour à Mailpit seul ; Brevo ne marchera qu'avec un expéditeur sur `rafals.fr` vérifié chez Brevo. La sécurité des adresses de test reste dans le code.

