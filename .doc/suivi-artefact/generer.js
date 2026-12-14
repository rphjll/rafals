// Fabrique la page « Suivi rafals » (https://claude.ai/artifact/ArjXcQ9XcV87srh54GYXj6) à partir de .doc/SUIVI-DEV.md :
// un tableau par niveau, un lot par ligne. Lancer : node .doc/suivi-artefact/generer.js, puis republier suivi-rafals.html
// sur ce lien (règle : CLAUDE.md § Suivi). À tenir à la main ici : TITRES (un titre court par lot) et HORS_LOT.
const fs = require('fs')
const path = require('path')
const md = fs.readFileSync(path.join(__dirname, '..', 'SUIVI-DEV.md'), 'utf8').split(/\r?\n/)

// Titres courts écrits à la main (le suivi n'a qu'une longue description par lot)
const TITRES = {
  '0.1': 'Docker et scripts de démarrage', '0.2': 'Connexion à la base', '0.3': 'Tests et base de test', '0.4': 'Squelette des écrans et charte',
  '1.1': 'Comptes : inscription et connexion', '1.2': 'Pages Inscription, Connexion, Mot de passe oublié', '1.3': 'Fichiers, âge, administrateurs, journal', '1.4': 'Mon compte et administration des comptes',
  '2.1': 'Métiers et catégories', '2.2': "Choix d'un métier, administration des métiers", '2.3': 'Profil prestataire', '2.4': 'Vérification du SIRET', '2.5': 'Proposer mes services, profil, SIRET', '2.6': 'Clients : adresse, données, fermeture du compte', '2.7': 'Mon compte : adresse, données, fermeture',
  '3.0': "Règles des annonces et de l'agenda", '3.1': 'Annonces', '3.2': 'Mes annonces', '3.3': 'Agenda : semaine type, blocages, horaires libres', '3.4': 'Mon agenda',
  '4.0': 'Règles : recherche, rendez-vous, avis', '4.1': 'Recherche de prestataires', '4.2': 'Trouver un prestataire, page publique', '4.3': 'Rendez-vous', '4.4': 'Réserver, mes rendez-vous', '4.5': 'Absences et annulations', '4.6': "Boutons d'absence, contestations", '4.7': 'Avis', '4.8': 'Laisser un avis, avis signalés',
  '5.0': "Règles de l'argent (Stripe, 5 %)", '5.1': 'Paiement par carte', '5.2': 'Activer la carte, payer, mes paiements', '5.3': 'Devis', '5.4': 'Écrans des devis', '5.5': 'Factures', '5.6': 'Mes factures',
  '6.0': 'Règles des services', '6.1': "Chiffres de l'administration, chiffre d'affaires à déclarer", '6.2': 'Tableau de bord, Mes démarches, guide auto-entreprise', '6.3': 'Signalements, rappels URSSAF', '6.4': 'Signaler, administration des signalements', '6.5': 'Sites vitrines', '6.6': 'Mon site',
  '7.0': 'Règles des démarches par API', '7.1': "Dossier de création d'auto-entreprise", '7.2': 'Créer mon auto-entreprise', '7.3': "Déclarer à l'URSSAF",
  '8.0': 'Règles « comme AlloVoisins »', '8.1': 'Messagerie', '8.2': 'Écran Messages', '8.3a': 'Demandes des clients', '8.3b': 'Répondre à une demande, propositions', '8.4': 'Mes demandes, demandes près de chez moi', '8.5': 'Alertes, notation du client', '8.6': 'Onglet Alertes, avis reçus', '8.7': 'Site installable et notifications',
  '9.1': 'Retrait des annonces : ajouts dans la base', '9.2': 'Rendez-vous par proposition, retrait du code des annonces', '9.3': 'Écrans sans annonces', '9.4': 'Retrait des annonces : suppressions dans la base',
  '10.1': 'Chiffres de Mon activité', '10.2': 'Mes clients', '10.3': "Relance d'un devis", '10.4': 'Ma carte de visite', '10.5': 'Être mis en avant',
  '11.1': 'Limites sans SIRET : serveur', '11.2': 'Limites sans SIRET : écrans',
  '12.1': 'Métier trouvé par l’IA : serveur', '12.2': 'Métier trouvé par l’IA : écrans',
  '13.1': 'Un problème ? Une idée ?', '13.2': 'Routine du soir', '13.3': 'Corrections et idées à valider', '13.4': 'Mise en ligne chez OVH',
  '14.1': 'Style commun de la maquette', '14.2': 'Onglet Demandes', '14.3': 'Page publique refaite', '14.4': 'TVA après une erreur de saisie', '14.5': 'Agenda de la maquette', '14.6': 'Toutes les pages comme la maquette',
  '15.1': 'Reçu sans SIRET', '15.2': 'Services à la personne, avance immédiate',
  '17.1': 'Étude des comptes Express', '17.2': 'Passage à Express', '17.3': 'Essai Stripe en mode test', '17.4': 'Contestations bancaires', '17.5': 'Versements échoués', '17.6': 'Remboursement manuel', '17.7': 'Prestation terminée et réclamation', '17.8': 'Arrhes gardées jusqu’à la fin', '17.9': 'Réclamations et litiges', '17.10': '5 % payés par le client (abandonné)',
  '18.1': 'Plusieurs établissements', '18.2': 'Bloquer ou suspendre un client', '18.3': 'Retirer « Location de matériel de fête »', '18.4': 'Réductions des prestataires', '18.5': 'Heures en outre-mer', '18.6': 'IA : recommandations et analyses',
  '19.1': 'Page publique « Demandes » classée', '19.2': 'Messagerie sans texte libre', '19.3': 'Onglet Notifications', '19.4': 'Communications de l’administrateur', '19.5': 'Commission à chaque paiement, espèces comprises', '19.6': 'Document créé à l’accord', '19.7': 'Sécurité des comptes', '19.8': 'Double authentification, mot de passe et e-mail', '19.9': 'Récupérer son compte sans e-mail', '19.10': 'Avis : fils de réponses, vraie moyenne', '19.11': 'Pastilles de comportement', '19.12': 'Absences sans sanction automatique', '19.13': 'Modération IA et suspension', '19.14': 'Agent personnel IA', '19.15': 'Téléphone et e-mail publics au choix', '19.16': 'Fermeture des comptes', '19.17': 'Écrans d’administration manquants', '19.18': 'Entreprises à plusieurs agences', '19.19': 'Routine du soir',
  '20.1': 'Tableau de bord de l’entreprise', '20.2': 'Clients et prospects', '20.3': 'Tâches « À faire »', '20.4': 'Documents', '20.5': 'Concurrents',
  '16.1': 'Refaire la même demande', '16.2': 'Prix habituel d’une demande', '16.3': 'Proposition qui se souvient', '16.4': 'Adresse proposée pendant la frappe', '16.5': 'Connexion par lien (abandonné)', '16.6': 'Inscription en 2 champs (abandonné)', '16.7': 'Une phrase au plus sous chaque titre', '16.8': 'Un seul bouton principal par écran',
}
// Tâches hors lot de la rubrique « Travail en cours » (résumées à la main)
const HORS_LOT = [
  { lot: '—', titre: 'Nouveau logo « La tuile »', type: 'Écrans', desc: 'Demande du 13/12/2026 : « 38 la tuille ». Fait le 13/12/2026 : le r dans un carré vert, puis « afals » et le point orange, en haut du site, sur les icônes et sur la page « Pas de connexion ». Validé par Raphael le 13/12/2026.', etat: 'fait' },
  { lot: '—', titre: 'Accueil : les métiers les plus demandés, en plus simple', type: 'Serveur + Écrans', desc: 'Demande du 12/12/2026 : « en plus simple car on ne comprend pas bien la ». Fait le 12/12/2026 : classement de 3 métiers pour le prestataire, sans ses propres rendez-vous ; simples boutons pour le client. Validé par Raphael le 13/12/2026.', etat: 'fait' },
  { lot: '—', titre: 'Prémium fermé : cadenas prémium cachés', type: 'Écrans', desc: 'Demande du 13/12/2026 : avec PREMIUM_OUVERT=false, plus aucune tuile avec un cadenas prémium ; « Ma formule » garde « Bientôt » ; les pages prémium disent « Cet espace ouvre bientôt ».', etat: 'verifier' },
  { lot: '—', titre: 'Les 5 % écrits seulement en prémium', type: 'Écrans', desc: 'Demande du 13/12/2026 : un compte gratuit ne doit pas lire que rafals prend 5 %. Prémium fermé (lancement) : 5 % écrit nulle part, tout le monde en gratuit.', etat: 'verifier' },
  { lot: '—', titre: 'Relier son compte Stripe : déroulé en 3 étapes', type: 'Écrans + Serveur', desc: 'Demande du 13/12/2026 : préparer la liaison des comptes Stripe des prestataires. Compte relié à rafals dès sa création, avec ou sans compte Stripe existant. S’ouvre dès que rafals a son propre compte Stripe. Essayé avec un faux Stripe.', etat: 'verifier' },
  { lot: '—', titre: 'Paiements par carte : simulation, 8 problèmes corrigés', type: 'Serveur', desc: 'Demande du 13/12/2026 : « simuler un payement par carte enfin meme plusieurs pour voir si il peut y avoir un probleme ». Fait le 13/12/2026, avec un faux Stripe : le client reçoit sa facture par mail (aussi en espèces, chèque et virement, au clic [Payé…]), un paiement n’est plus perdu si un message, un mail ou une facture plante, un double paiement est rendu.', etat: 'verifier' },
  { lot: '—', titre: 'Agenda : pastille des rendez-vous sur téléphone', type: 'Écrans', desc: 'Demande du 13/12/2026 : « juste un petit 1 ou 2 ou 3 […] si on clic dessus ca nous montre ce ou ces rdv ». Fait le 13/12/2026 : rond avec le nombre ; le toucher montre les rendez-vous de ce jour dans l’onglet « Rendez-vous ». Validé par Raphael le 13/12/2026.', etat: 'fait' },
  { lot: '—', titre: 'Mon activité, Mon entreprise et comptes : comme avant', type: 'Écrans', desc: 'Demande du 13/12/2026 : « tu me remete comme avant […] les meme regles qu’avant ». Fait le 13/12/2026 : avec un SIRET vérifié et le prémium, « Mon entreprise » et pas de Porte-monnaie ; sinon le Porte-monnaie et pas de « Mon entreprise ». Mon profil, Paramètres et l’en-tête comme avant l’audit. Validé par Raphael le 13/12/2026.', etat: 'fait' },
  { lot: '—', titre: 'Audit du site : 70 points corrigés', type: 'Serveur + Écrans', desc: 'Demande du 12/12/2026 : « oui corrige tout, du point 1 au 70 ». Fait le 12/12/2026 : affichage sur téléphone, Réserver plus simple, carte de Trouver réparée, rendez-vous plus rapides, Administration en 5 parties, mêmes mots, heures et icônes partout.', etat: 'verifier' },
  { lot: '—', titre: 'Animations de chargement', type: 'Écrans', desc: 'Demande du 11/12/2026 : « tu met B avec les points mais qui sautent un peut l’un apres l’autre […] et du coup toujours d ». Fait le 11/12/2026 : 3 points vert-orange-vert qui sautent (boutons, petites zones, page) et forme grise qui brille (listes et cartes), partout où l’application attend le serveur.', etat: 'verifier' },
  { lot: '—', titre: 'Mon activité : plus de cadenas qui clignotent', type: 'Écrans', desc: 'Remarque du 11/12/2026 : « on voit bloquer les trucs alors que on a le premium et ensuite ca se débloque ». Corrigé le 11/12/2026 : les tuiles attendent de connaître la formule ; les demandes au serveur partent en même temps. Validé par Raphael le 11/12/2026 (« cb »).', etat: 'fait' },
  { lot: '—', titre: 'Accord des parents signé en ligne', type: 'Serveur + Écrans', desc: 'Demande du 11/12/2026 : « A mais comment le parent signe […] une petite barre pour montrer qu’il ne peut rien faire, et un bouton signé […] pour le parent ». Fait le 11/12/2026 : avant 15 ans sans accord, seulement regarder ; bandeau sur chaque page ; le parent reçoit un lien par mail, écrit son nom, choisit Mère/Père/Tuteur, coche et signe : valable tout de suite.', etat: 'verifier' },
  { lot: '—', titre: 'Le client propose son prix ; sans horaires, absent de Trouver', type: 'Serveur + Écrans', desc: 'Demande du 11/12/2026 : « s’il n’a pas rempli le prix, c’est le client qui met un prix et ensuite il négocie […] si il n’a pas d’horaire dans son agenda, il n’apparaît pas dans Trouver […] le client peut de toute façon faire une proposition ». Fait le 11/12/2026 : [📅 Proposer un rendez-vous…] toujours présent dans une conversation (jour, heure, prix du client, toujours à accepter) ; [Proposer un autre prix…] pour le prestataire ; métier sans horaires absent de Trouver ; rappels dans Mon profil.', etat: 'verifier' },
  { lot: '—', titre: 'Réservations dans Messages', type: 'Serveur + Écrans', desc: 'Demande du 11/12/2026 : « quand je réserve quelqu’un […] que ça apparaisse dans une page message […] proposer dans le message aussi […] si c’est en immédiat, ça doit être immédiat ». Fait le 11/12/2026 : la réservation crée la conversation et s’y affiche en carte ([Accepter] / [Refuser…] pour le prestataire) ; bouton [📅 Réserver] du client dans la conversation ; [Voir dans Messages] après une réservation. 110 tests passent.', etat: 'verifier' },
  { lot: '—', titre: 'Messages : le haut de la conversation ouvre le profil', type: 'Écrans', desc: 'Demande du 11/12/2026 : « quand on clique sur le profil en haut […] ça nous emmène sur sa page de profil ». Fait le 11/12/2026 : photo et nom cliquables ; un client arrive sur la page du prestataire, un prestataire sur la page publique du client.', etat: 'verifier' },
  { lot: '—', titre: 'Plus d’âge minimum, 16 ans pour proposer ses services', type: 'Serveur + Écrans', desc: 'Demande du 11/12/2026 : « il faut avoir 16 ans quand on créé un compte c faux […] il ne pourras pas proposer ses services ». Fait le 11/12/2026 : compte permis à tout âge ; [Proposer mes services] reste visible mais affiche « Il faut avoir au moins 16 ans… à partir du 12/05/2028 » ; la date de naissance ne se change pas. 60 tests passent.', etat: 'verifier' },
  { lot: '—', titre: 'Améliorer le gratuit avant la sortie', type: 'Serveur + Écrans', desc: 'Demande du 11/12/2026 : « ok fait 1,3,4 mais pas l’avis de départ ». Fait le 11/12/2026 : (1) Google : plan du site /api/sitemap.xml (accueil, Trouver, prestataires actifs, jamais les données de test), robots.txt, titre et résumé de chaque page publique, étoiles lisibles par Google ; (3) prestataire : [Proposer mes services] sur l’accueil, inscription en « Étape 1 sur 2 », plus besoin de se reconnecter, le lien du mail ouvre le formulaire du profil (11 actions → 5) ; (4) « Invitez vos clients » dans Mon profil : WhatsApp, SMS, e-mail, copier le lien ; le client invité est accueilli par un bandeau. 4 tests passent.', etat: 'verifier' },
  { lot: '—', titre: 'Plus d’arrhes dans les devis', type: 'Serveur + Écrans', desc: 'Question du 11/12/2026 : « les arrhes est ce que c vrm utile pour mon iste ? », réponse B. Fait le 11/12/2026 : plus de champ « Arrhes » dans un devis ; le client paie tout à la fin. Les anciens devis gardent leurs arrhes.', etat: 'verifier' },
  { lot: '—', titre: 'Mes abonnés', type: 'Serveur + Écrans', desc: 'Demande du 11/12/2026 : « quand je clic sur abonné je doit voir mes abonnés ». Fait le 11/12/2026 : le chiffre « abonnés » de Mon profil ouvre la liste, le plus récent d’abord (« Marion D. · Abonné depuis le 03/12/2026 »).', etat: 'verifier' },
  { lot: '—', titre: '« Modifier mon profil » plus simple', type: 'Écrans', desc: 'Demande du 11/12/2026 : « c pas compréhensible […] ca donne pas envie et c complex ». Fait le 11/12/2026 : 4 étapes en questions avec ✓, aperçu « Ce que verront les clients » qui se remplit en direct, distance en boutons, SIRET replié.', etat: 'verifier' },
  { lot: '—', titre: 'Tous les métiers ouverts sans SIRET', type: 'Base + Serveur + Écrans', desc: 'Idée du 09-10/12/2026 : « un prestataire sans siret met plombier bah il a le droit », puis « B » pour les diplômes. Fait le 10/12/2026 : « Plombier (petits dépannages) · Non pro » ; métiers à diplôme sous cadenas tant que le diplôme n’est pas ajouté sur l’honneur (photo + case, sans vérification) ; retiré tout seul au 3e client qui le signale ; le client coche une case avant d’accepter ou de réserver un non-pro.', etat: 'verifier' },
  { lot: '—', titre: 'Société ou auto-entreprise', type: 'Base + Serveur + Écrans', desc: 'Demande du 10/12/2026 : « si elle n’est pas en place c pas normal », puis « A fait exactement ca oui ». Fait le 10/12/2026 : rafals reconnaît une société grâce au répertoire de l’État (schema_v53). Pour une société : pas de déclaration URSSAF ni de rappels, « Mes démarches » devient « Mes encaissements », question « Votre société facture-t-elle la TVA ? » posée une fois. Rien ne change pour une auto-entreprise.', etat: 'verifier' },
  { lot: '—', titre: 'Plus de doubles onglets + reçu de paiement', type: 'Serveur + Écrans', desc: 'Demande du 10/12/2026 : « enlève moi les doubles onglet […] le porte monai ne doit plus exister pour les siret UNIQUEMENT […] met le nom recu de payement ». Fait le 10/12/2026 : avec SIRET vérifié + prémium, plus de Porte-monnaie ni de « Mes clients » ; dans Mon entreprise › Documents, dossiers Devis, Paiements et Factures (même reçues), sans onglet en plus. Sans SIRET : « Reçu de paiement » sans TVA, seulement une fois payé, [Payé…] permis. Validé par Raphael le 10/12/2026 (« cb passe le lot en fait »). 91 tests passent.', etat: 'fait' },
  { lot: '—', titre: 'Graphique d’évolution dans Mon entreprise › Clients', type: 'Serveur + Écrans', desc: 'Demande du 09/12/2026 : « un graphique qui montre l’évolution de ses clients etc sans que l’onglet soit trop plein ». Fait le 09/12/2026 : encadré repliable en haut de l’onglet (12 clients · +3 en décembre · 5 fidèles), barres sur 12 mois : nouveaux clients et clients qui reviennent. Aucune table touchée. 17 tests passent.', etat: 'verifier' },
  { lot: '—', titre: 'Réglages de l’agenda : les 5 réglages reviennent', type: 'Écrans', desc: 'Demande du 08/12/2026 : « remet les 5 mais faut que ça soit facilement accessible bien présenté très compréhensible […] un peu comme les paramètres ». Fait le 08/12/2026 : fenêtre « Réglages de mon agenda » en lignes courtes avec exemples (⚡ / Sur demande, au plus tôt, au plus tard, annulation gratuite, heures de début, pause, autres métiers). Serveur inchangé.', etat: 'verifier' },
  { lot: '—', titre: 'rafals gratuit et rafals prémium', type: 'Base + Serveur + Écrans', desc: 'Demande du 08/12/2026 : « oe voila peut on le mettree en place » (chaque prestataire choisit sa formule, retour au gratuit permis), puis « le payement doit etre dans le gratuit facturation automatique enfin tout ce qu’il y a dans argent ». Fait le 08/12/2026 : schema_v42 (formule du prestataire, 32 prestataires passés en prémium), « Paramètres › Ma formule », cadenas prémium sur Mes clients, encaissé et TVA, carte de visite, URSSAF, ⚡ immédiat ; carte, devis et factures dans le gratuit ; interrupteur PREMIUM_OUVERT. 67 tests passent. Puis : aucune commission en gratuit, 5 % en prémium ; création d’auto-entreprise en prémium ; « Vous recevrez … » sous les prix ; tableau comparatif des formules.', etat: 'verifier' },
  { lot: '—', titre: 'Trouver plus simple, façon Getaround', type: 'Écrans', desc: 'Demande du 08/12/2026 : « améliore moi la page trouver qui bug […] les ronds on sais pas trop ce que c […] fait un peu comme getarond ». Fait le 08/12/2026 : « Quoi ? » + « Où ? » en haut, un seul bouton [Filtres], cartes avec le prix en bas à droite, clic = la fiche, le plan ne bouge plus au survol, plus de ronds à chiffres ni de cercles, légende Professionnel / Particulier. Aucune table ni serveur touchés.', etat: 'verifier' },
  { lot: '—', titre: 'Documentation mise à jour (décisions du 03/12)', type: 'Documentation', desc: 'Demande du 03/12/2026 : mettre toute la documentation à jour avec les nouvelles décisions (demandes publiques, messagerie sans texte libre, commission mensuelle, réclamations, IA, sécurité, avis, promotions, agences). Fait : audit (révision 3, § 18 et 19) et sa copie en ligne, présentation, suivis, 17 règles, 3 nouvelles règles (IA, promotions, notifications), 22 fiches d’écran, niveau 19. Aucun code, aucune configuration, aucune base modifiés. À relire par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Supprimer un message envoyé', type: 'Base + Serveur + Écrans', desc: 'Demande du 26/11/2026 : clic droit (ordinateur) ou appui long (téléphone) sur son message → Supprimer. Choix de Raphael : disparaît chez les deux (« Message supprimé »), à tout moment ; texte gardé caché pour l’administrateur si la conversation est signalée. MLD validé, schema_v38 lancé (rubrique message.supprime_le). Construit le 26/11/2026 : menu « Supprimer », fenêtre de confirmation, bulle grise « Message supprimé », pas de mail ni de compteur rouge. 24 tests de la messagerie passent (6 nouveaux). À vérifier à l’écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Réservation directe (⚡ Immédiat / Sur demande)', type: 'Base + Serveur + Écrans', desc: 'Demande du 26/11/2026 : une pastille « ⚡ Immédiat » ou « Sur demande » selon que le rendez-vous est accepté tout de suite ou que le prestataire doit l’accepter ; Raphael a choisi de créer une vraie réservation directe. Règles et MLD validés, schema_v37 lancé (rendez-vous sans proposition permis, tous les prestataires sur « Sur demande »). Maquette validée, construit le 26/11/2026 : [📅 Réserver] sur la fiche, fenêtre (durée, créneaux libres, prix), Accepter / Refuser dans « Mon activité », choix dans « Mon agenda › Réglages ». 538 tests passent (2 échecs venus d’une autre tâche). À vérifier à l’écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Page « Trouver » terminée', type: 'Écrans + Serveur', desc: 'Demande du 26/11/2026 : cahier des charges complet suivi « à la lettre », sans question. Liste à gauche (recherche et filtres collés), carte fixe à droite : épingles avec photo, bulles de regroupement, bulle d’aperçu, cercle de distance, Me localiser, Rechercher dans cette zone ; filtres dans l’adresse de la page ; version téléphone avec bouton Carte / Liste et panneau qui glisse ; particuliers décalés de 300 à 500 m. 30 prestataires ZZTEST créés dans la vraie base pour essayer. À vérifier à l’écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Trouver : liste à gauche, plan à droite', type: 'Écrans + Serveur', desc: 'Demande du 26/11/2026 : « une liste de personnes sur le côté gauche avec une carte côté droit […] les emplacements de prestataires ». Fait le 26/11/2026 : plan Leaflet + OpenStreetMap, un repère par ville de départ (jamais l’adresse), point bleu « Vous », clic sur un repère = seulement cette ville. Retouche du même jour : le plan remplit toute la moitié droite de l’écran, la liste défile seule à gauche, zoom à la molette ; plan passé à Leaflet. Repère à l’adresse exacte du compte (schema_v36, position calculée à l’enregistrement de l’adresse), 77 tests. 54 tests passent, types sans erreur. Pas sauvegardé dans git (demande de Raphael). À vérifier à l’écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Faciliter la vie des prestataires', type: 'Écrans + Serveur', desc: 'Demande du 25/11/2026 : « quesque je pourrais faire pour faciliter les prestataires ». Maquette https://claude.ai/artifact/3xjX22CmW2Xi4rGhNQnspV validée, construite le 25/11/2026 : carte « Aujourd’hui » de 3 lignes en haut de Mon activité ([Payé…] → facture), tuile Demandes retirée, « Devis et factures » réunis, une seule tuile d’avis, [Répondre] devenu [Faire une proposition] avec le petit lien « ou un devis », sous-onglets de Demandes cachés tant qu’on n’en a pas publié. Types sans erreur, 3 nouveaux tests. À vérifier à l’écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Limites sans SIRET : 2 000 € par an', type: 'Serveur + Écrans', desc: 'Demande du 25/11/2026 : « enleve les 2 rdv pr mois et met le seuille a 2000/ans ». Plafond passé de 1 000 € à 2 000 € sur 12 mois, plus de limite de 2 rendez-vous par mois (100 € par proposition et métiers interdits gardés). Puis le métier à prendre à la place, sans SIRET (ex. Plombier → Homme toutes mains / Multiservices, 22 métiers ; liste à relire). 51 tests passent. Puis la carte pour tous, même sans SIRET, avec un compte Stripe relié (5 % pour rafals, pas de facture sans SIRET). Suite complète du 05/12/2026 : tout passe (2 tests remis à jour sur le nouveau message « compte Stripe relié »). À vérifier à l’écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Audit du site', type: 'Contrôle', desc: 'Demande du 14/11/2026 : analyser tout le site et le tester comme client, prestataire et administrateur. 31 scénarios joués sur la base de test, 27 points trouvés (9 graves, 7 sur les métiers), écrits dans .doc/AUDIT-2026-11-14.md. 18 points corrigés le 14/11/2026 (510 tests passent) ; 15 décisions restent à Raphael (§ G du fichier). À vérifier à l’écran.', etat: 'verifier' },
  { lot: '—', titre: 'Le site comme la maquette complète', type: 'Écrans', desc: 'Demande du 22/10/2026 : « fait en sort que le site resemble a ce que t\'a fais dans la maquette ». Détails de présentation repris de la maquette https://claude.ai/artifact/Qix7D7jo4vJ9kpWotB59Q2 (initiales en couleur, cartes de « Trouver », Mon activité…). 8 retouches faites le 22/10/2026, à vérifier à l’écran par Raphael ; 4 questions restent (pied de page…).', etat: 'verifier' },
  { lot: '—', titre: 'Mon profil façon Instagram', type: 'Écrans', desc: 'Demande du 21/10/2026 : « Mon profil » façon Instagram (photo et 4 chiffres en haut, métiers en bulles, onglets Photos · Mon activité · Mon compte, grille de photos). Validé par Raphael le 21/10/2026.', etat: 'fait' },
  { lot: '—', titre: "S'abonner à un prestataire", type: 'Base + Serveur + Écrans', desc: 'Demande du 21/10/2026 : [S\'abonner] sur chaque prestataire, page « Mes abonnements », notifications choisies par prestataire (créneau libéré, nouveau métier ou service, retour d\'absence), nombre d\'abonnés visible par tous. Construit le 21/10/2026 (schema_v31.sql, 456 tests). À vérifier à l’écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'TVA activée par la barre', type: 'Base + Serveur + Écrans', desc: "Demande du 17/10/2026 : la case TVA quitte Mon profil ; ajouter dans Mon activité l'argent encaissé ailleurs ; barre pleine (37 500 €) = TVA activée toute seule. Fait le 18/10/2026 (schema_v30.sql, 444 tests). À vérifier à l'écran par Raphael.", etat: 'verifier' },
  { lot: '—', titre: 'Thème sombre au choix (Paramètres)', type: 'Écrans', desc: 'Demande du 17/10/2026 : choisir Automatique, Clair ou Sombre dans une nouvelle page Paramètres, sous le prénom en haut à droite. Construit le 17/10/2026, à vérifier à l\'écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Simplifier « Mon agenda › Calendrier »', type: 'Serveur + Écrans', desc: 'Maquette validée le 17/10/2026 et construite le même jour : fermer ou ouvrir des jours en un clic, clic droit pour les horaires d\'un jour, date d\'arrêt dans Mon profil. À vérifier à l\'écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Nouvelle présentation du site (style chaleureux)', type: 'Écrans', desc: 'Demande du 04/10/2026. Plusieurs étapes faites, à vérifier à l\'écran par Raphael.', etat: 'verifier' },
  { lot: '—', titre: 'Notifications de la barre de TVA', type: 'Serveur', desc: 'Demande du 17/10/2026 : une notification et un mail à 80 % du seuil de TVA, puis quand il est dépassé.', etat: 'verifier' },
  { lot: '—', titre: 'Adresse du compte et cadenas sans SIRET', type: 'Serveur + Écrans', desc: 'Demandes du 15/10/2026 : demandes près de l\'adresse du compte, bouton [Ajouter votre adresse], cadenas sur ce qu\'un prestataire sans SIRET ne peut pas faire.', etat: 'verifier' },
  { lot: '—', titre: 'Retrait des annonces', type: 'Serveur + Écrans', desc: 'Décision du 04/10/2026. Lots 9.1 à 9.4 faits le 17/10/2026 : tables des annonces supprimées. À vérifier par Raphael.', etat: 'verifier' },
]
const ETATS = { faire: 'À faire', cours: 'En cours', verifier: 'À vérifier', fait: 'Fait' }

const ech = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
const riche = (t) => ech(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`(.+?)`/g, '<code>$1</code>')

const niveaux = []
for (const l of md) {
  const n = l.match(/^## (Niveau \d+) — ([^(]+)/)
  if (n) niveaux.push({ nom: n[1], titre: n[2].trim(), lots: [] })
  const r = l.match(/^\| (\d+\.\d+[a-z]?) \|/)
  if (!r || !niveaux.length) continue
  const c = l.split('|').slice(1, -1).map((x) => x.trim())
  const fin = c[c.length - 1]
  const etat = fin.includes('✅') ? 'fait' : fin.includes('🔎') ? 'verifier' : fin.includes('🟡') ? 'cours' : 'faire'
  niveaux[niveaux.length - 1].lots.push({ lot: c[0], type: c[1], desc: c[2], etat, note: fin.replace(/[✅🔎🟡⬜]/gu, '').trim(), titre: TITRES[c[0]] || c[2].slice(0, 60) })
}
const tous = niveaux.flatMap((n) => n.lots)
const manquants = tous.filter((x) => !TITRES[x.lot]).map((x) => x.lot)
if (manquants.length) console.log('Lots sans titre court :', manquants.join(', '))
const compte = (l) => Object.fromEntries(Object.keys(ETATS).map((e) => [e, l.filter((x) => x.etat === e).length]))
const lignes = [...HORS_LOT, ...tous]
const total = compte(lignes)

const ligne = (x) => `<tr data-etat="${x.etat}">
  <td class="lot">${x.lot}</td>
  <td><span class="titre">${ech(x.titre)}</span><span class="type">${ech(x.type)}</span><p>${riche(x.desc)}</p></td>
  <td class="etat"><span class="badge ${x.etat}">${ETATS[x.etat]}</span>${x.note ? `<small>${ech(x.note)}</small>` : ''}</td>
</tr>`
const tableau = (lots) => `<div class="defile"><table><thead><tr><th>Lot</th><th>Titre</th><th>État</th></tr></thead><tbody>${lots.map(ligne).join('')}</tbody></table></div>`
const section = (nom, titre, lots, avecCompte) => {
  const c = compte(lots)
  return `<section><header><h2><span>${nom}</span>${ech(titre)}</h2>${avecCompte ? `<span class="avance">${c.fait} fait${c.fait > 1 ? 's' : ''} sur ${lots.length}</span>` : ''}</header>${tableau(lots)}</section>`
}
const jour = new Date().toLocaleDateString('fr-FR', { timeZone: 'Europe/Paris' })

const html = `<title>Suivi rafals</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@500;700;900&display=swap">
<style>
/* Une colonne : résumé et filtres en haut, puis un tableau par niveau. Couleurs de la charte rafals. */
:root{--fond:#F3F6F2;--surface:#FFFFFF;--texte:#1D2620;--doux:#58665C;--bord:#D8E1DA;--primaire:#2F6B4F;--primaire-texte:#FFFFFF;--primaire-doux:#E2EEE7;--accent:#D9793A;
  --fait:#2E7D4F;--fait-doux:#E3F2E8;--cours:#B26A00;--cours-doux:#FCF0DC;--verifier:#1D4A72;--verifier-doux:#DCEAF7;--faire:#5D6673;--faire-doux:#E8ECF1;--ombre:0 8px 28px rgba(31,77,56,.10)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--fond:#121713;--surface:#1A211C;--texte:#E7ECF2;--doux:#A3AEBD;--bord:#2C3730;--primaire:#79C49C;--primaire-texte:#0F1A13;--primaire-doux:#1C3024;--accent:#F0955A;
  --fait:#6CC592;--fait-doux:#17301F;--cours:#F0B35A;--cours-doux:#33260F;--verifier:#93C2EC;--verifier-doux:#17293A;--faire:#9AA5B4;--faire-doux:#262E39;--ombre:0 8px 28px rgba(0,0,0,.35);color-scheme:dark}}
:root[data-theme="dark"]{--fond:#121713;--surface:#1A211C;--texte:#E7ECF2;--doux:#A3AEBD;--bord:#2C3730;--primaire:#79C49C;--primaire-texte:#0F1A13;--primaire-doux:#1C3024;--accent:#F0955A;
  --fait:#6CC592;--fait-doux:#17301F;--cours:#F0B35A;--cours-doux:#33260F;--verifier:#93C2EC;--verifier-doux:#17293A;--faire:#9AA5B4;--faire-doux:#262E39;--ombre:0 8px 28px rgba(0,0,0,.35);color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--fond);color:var(--texte);font:500 15px/1.5 Nunito,system-ui,sans-serif;padding-inline:16px;padding-block:28px 56px}
.page{max-width:980px;margin:0 auto;display:flex;flex-direction:column;gap:22px}
h1,h2,p{margin:0}
h1{font-weight:900;font-size:clamp(28px,4.5vw,38px);line-height:1.1}
h1 i{font-style:normal;color:var(--accent)}
.doux{color:var(--doux)}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.barre{display:flex;height:14px;border-radius:99px;overflow:hidden;background:var(--faire-doux)}
.barre span{display:block}
.filtres{display:flex;flex-wrap:wrap;gap:8px}
.filtres button{font:inherit;font-weight:700;min-height:42px;padding:6px 16px;border-radius:99px;border:2px solid transparent;background:var(--surface);color:var(--texte);cursor:pointer;display:inline-flex;align-items:center;gap:8px;box-shadow:var(--ombre)}
.filtres button[aria-pressed="true"]{border-color:var(--primaire);background:var(--primaire-doux)}
.filtres b{font-weight:900;font-variant-numeric:tabular-nums}
.point{width:10px;height:10px;border-radius:50%;flex:none}
section{background:var(--surface);border-radius:20px;box-shadow:var(--ombre);padding:18px 20px;display:flex;flex-direction:column;gap:10px;min-width:0}
section header{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:baseline;justify-content:space-between}
h2{font-weight:900;font-size:19px;line-height:1.25;text-wrap:balance}
h2 span{display:block;font-size:12.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--doux)}
.avance{font-weight:700;color:var(--doux);font-variant-numeric:tabular-nums;white-space:nowrap}
.defile{overflow-x:auto}
table{width:100%;border-collapse:collapse}
th{text-align:left;font-size:12.5px;letter-spacing:.05em;text-transform:uppercase;color:var(--doux);padding:6px 10px 6px 0}
td{vertical-align:top;padding:11px 10px 11px 0;border-top:1px solid var(--bord)}
td:last-child,th:last-child{padding-right:0}
.lot{font-weight:900;font-size:16px;font-variant-numeric:tabular-nums;white-space:nowrap;width:56px}
.titre{font-weight:700;font-size:16px;margin-right:8px}
.type{font-size:12px;font-weight:700;color:var(--doux);border:1px solid var(--bord);border-radius:99px;padding:1px 8px;white-space:nowrap}
td p{color:var(--doux);font-size:13.5px;line-height:1.45;margin-top:3px;max-width:70ch}
code{font-size:.92em;background:var(--fond);border-radius:5px;padding:0 4px;overflow-wrap:anywhere}
.etat{width:128px}
.etat small{display:block;color:var(--doux);font-size:12px;line-height:1.3;margin-top:4px}
.badge{display:inline-block;border-radius:99px;padding:3px 12px;font-size:13px;font-weight:700;white-space:nowrap}
.badge.fait,.point.fait{background:var(--fait-doux);color:var(--fait)}
.badge.cours,.point.cours{background:var(--cours-doux);color:var(--cours)}
.badge.verifier,.point.verifier{background:var(--verifier-doux);color:var(--verifier)}
.badge.faire,.point.faire{background:var(--faire-doux);color:var(--faire)}
.point.fait,.barre .fait{background:var(--fait)}.point.cours,.barre .cours{background:var(--cours)}.point.verifier,.barre .verifier{background:var(--verifier)}.point.faire,.barre .faire{background:var(--faire)}
@media (max-width:560px){section{padding:14px}.lot{width:44px}.etat{width:auto}td p{display:none}tr.ouvert td p{display:block}.titre{display:block}}
</style>

<div class="page">
  <div>
    <h1>Suivi de rafals<i>.</i></h1>
    <p class="doux">D'après <code>.doc/SUIVI-DEV.md</code>, au ${jour}. ${tous.length} lots, du niveau 0 au niveau ${niveaux.length - 1}, et ${HORS_LOT.length} tâches hors lot.</p>
  </div>
  <div class="barre" role="img" aria-label="${total.fait} faits, ${total.verifier} à vérifier, ${total.cours} en cours, ${total.faire} à faire">
    ${['fait', 'verifier', 'cours', 'faire'].map((e) => `<span class="${e}" style="width:${(total[e] / lignes.length) * 100}%"></span>`).join('')}
  </div>
  <div class="filtres" role="group" aria-label="Montrer seulement un état">
    <button type="button" data-f="tout" aria-pressed="true">Tout <b>${lignes.length}</b></button>
    ${['faire', 'cours', 'verifier', 'fait'].map((e) => `<button type="button" data-f="${e}" aria-pressed="false"><span class="point ${e}"></span>${ETATS[e]} <b>${total[e]}</b></button>`).join('')}
  </div>
  <p class="doux" id="vide" hidden>Aucun lot dans cet état.</p>
  ${section('Hors lot', 'Travail en cours', HORS_LOT, false)}
  ${niveaux.map((n) => section(n.nom, n.titre, n.lots, true)).join('\n  ')}
</div>

<script>
  // Filtre par état : cache les lignes des autres états, et les niveaux qui n'ont plus de ligne
  const boutons = document.querySelectorAll('.filtres button')
  function filtrer(f) {
    let vus = 0
    document.querySelectorAll('section').forEach((s) => {
      let n = 0
      s.querySelectorAll('tbody tr').forEach((tr) => {
        tr.hidden = f !== 'tout' && tr.dataset.etat !== f
        if (!tr.hidden) n++
      })
      s.hidden = !n
      vus += n
    })
    document.getElementById('vide').hidden = vus > 0
    boutons.forEach((b) => b.setAttribute('aria-pressed', b.dataset.f === f))
  }
  boutons.forEach((b) => (b.onclick = () => filtrer(b.dataset.f)))
  // Sur téléphone, la description est repliée : un toucher sur la ligne la montre
  document.querySelectorAll('tbody tr').forEach((tr) => (tr.onclick = () => tr.classList.toggle('ouvert')))
</script>
`
fs.writeFileSync(path.join(__dirname, 'suivi-rafals.html'), html)
console.log(tous.length, 'lots', JSON.stringify(total))
