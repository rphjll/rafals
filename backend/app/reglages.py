"""Valeurs des règles métier, à un seul endroit (jamais écrites en dur dans les calculs).

Source : .doc/regles-metier/RM-COMPTES.md (validé le 27/09/2026).
"""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

# Heure affichée aux utilisateurs (les dates sont enregistrées en UTC)
FUSEAU_AFFICHAGE = ZoneInfo("Europe/Paris")

# Plus d'âge minimum pour créer un compte (décision de Raphael du 11/12/2026) ; il faut 16 ans pour proposer ses services.
# Ex. Emma, 14 ans : compte créé, [Proposer mes services] refusé jusqu'à ses 16 ans.
AGE_MINIMUM_PRESTATAIRE = 16
# Avant AGE_MAJORITE : accord des parents vérifié avant de réserver ou publier
AGE_MAJORITE = 18
# Avant AGE_ACCORD_POUR_TOUT : sans l'accord des parents, le compte ne peut que regarder (décision de Raphael du
# 11/12/2026, « A » ; loi Informatique et libertés, art. 45)
AGE_ACCORD_POUR_TOUT = 15
ACCORD_LIEN_DUREE = timedelta(days=7)  # lien envoyé au parent pour signer en ligne
MOT_DE_PASSE_LONGUEUR_MIN = 6  # décision de Raphael du 03/12/2026 (avant : 10)

# Accord des parents : formats et taille acceptés (validé par Raphael le 28/09/2026)
ACCORD_TYPES_ACCEPTES = {"application/pdf": "PDF", "image/jpeg": "JPG", "image/png": "PNG"}
ACCORD_TAILLE_MAX_OCTETS = 5 * 1024 * 1024

# Profil prestataire (RM-PRESTATAIRES.md ; valeurs choisies par Claude le 28/09/2026 en mode « tout seul », à valider)
PRESTATAIRE_DISTANCE_MAX_KM = 100
# Prix de l'heure d'un métier (schema_v35, grande maquette) : de 1 € à 1 000 €, facultatif
PRIX_HEURE_CENTIMES = (100, 100_000)
PRESTATAIRE_METIERS_SECONDAIRES_MAX = 5
PRESTATAIRE_NOM_LONGUEUR = (2, 80)
PRESTATAIRE_PRESENTATION_MAX = 1000
PHOTO_TYPES_ACCEPTES = {"image/jpeg", "image/png"}
PHOTO_TAILLE_MAX_OCTETS = 5 * 1024 * 1024
# Photo réduite à l'envoi (25/11/2026) : 1600 pixels au plus sur le grand côté, JPEG qualité 85.
# Ex. photo de téléphone 4000 × 3000, 2,7 Mo → 1600 × 1200, environ 250 Ko ; à l'écran, la différence ne se voit pas.
PHOTO_COTE_MAX_PIXELS = 1600
PHOTO_QUALITE_JPEG = 85
# Photos de son travail sur le profil (RM-PRESTATAIRES § « Sans annonces »)
PRESTATAIRE_PHOTOS_MAX = 10

# Comptes inactifs (RM-CLIENTS.md, validé le 28/09/2026) : mail après 3 ans sans connexion, fermeture 30 jours après
INACTIVITE_DUREE = timedelta(days=3 * 365)
INACTIVITE_PREAVIS = timedelta(days=30)
ADRESSE_LIGNE_LONGUEUR = (3, 120)

# Agenda (RM-AGENDA.md, validé le 29/09/2026). Valeurs au départ : aussi dans db/schema_v8.sql (DEFAULT)
AGENDA_PAS_CHOIX = (15, 30, 60)
AGENDA_PAS_DEFAUT = 15
AGENDA_PAUSE_DEFAUT = 0
RESERVATION_DELAI_MIN_DEFAUT_MINUTES = 120
RESERVATION_DELAI_MAX_DEFAUT_MOIS = 2
# Bornes des réglages (proposées par Claude au lot 3.3, validées par Raphael le 30/09/2026)
AGENDA_PAUSE_MAX_MINUTES = 180
RESERVATION_DELAI_MIN_MAX_MINUTES = 7 * 24 * 60
RESERVATION_DELAI_MAX_MAX_MOIS = 12

# Recherche (RM-RECHERCHE.md) : depuis le lot 19.10, la vraie moyenne des avis (plus d'avis fictifs, décision du 03/12/2026)
RECHERCHE_RESULTATS_PAR_PAGE = 30
RECHERCHE_METIERS_VOISINS = 5
# « Trouver un prestataire » par service (RM-RECHERCHE § « Une rubrique par dossier », 07/10/2026)
RECHERCHE_CARTES_PAR_RUBRIQUE = 10
RECHERCHE_PHOTOS_SUR_CARTE = 2
# Position de l'adresse (schema_v36, 26/11/2026) : ignorée si elle tombe à plus de 20 km du centre de la ville choisie
# (ex. une position de Lille pour une adresse de Pessac : erreur du service, on garde le centre de la ville)
POSITION_ADRESSE_ECART_MAX_KM = 20
# Plan de « Trouver » (cahier des charges de Raphael du 26/11/2026, § 6 « Vie privée ») : l'épingle d'un particulier
# est décalée de 300 à 500 m, toujours de la même façon pour la même personne
PLAN_DECALAGE_MIN_M = 300
PLAN_DECALAGE_MAX_M = 500
# « Disponible » : au moins un créneau d'une heure libre dans le calendrier de son métier principal
PLAN_DUREE_DISPONIBLE_MINUTES = 60

# Rendez-vous (RM-RENDEZ-VOUS.md, validé le 30/09/2026). Valeurs au départ : aussi dans db/schema_v9.sql (DEFAULT)
ANNULATION_DELAI_CHOIX_HEURES = (2, 12, 24, 48)
DEMANDE_REPONSE_DELAI = timedelta(hours=24)
DEMANDE_RAPPEL_AVANT_FIN = timedelta(hours=2)
# Réservation directe (validée par Raphael le 26/11/2026, schema_v37) : durées proposées, jours montrés, délai de réponse
RESERVATION_DUREES_MINUTES = (60, 90, 120, 180, 240)
RESERVATION_JOURS_MONTRES = 14
RESERVATION_REPONSE_DELAI = DEMANDE_REPONSE_DELAI  # « Sur demande » : 24 h pour accepter
# [Proposer un rendez-vous] du client (11/12/2026) : au moins 1 h après maintenant, pour laisser le temps de répondre
PROPOSITION_CLIENT_DELAI_MIN = timedelta(hours=1)
RAPPEL_VEILLE_HEURE = 18  # la veille à 18 h (heure de Paris)
RAPPEL_JOUR_MEME_AVANT = timedelta(hours=2)
COORDONNEES_CLIENT_VISIBLES = 3  # mois après le dernier rendez-vous (RM-CLIENTS)
TACHE_RENDEZ_VOUS_MINUTES = 5

# Absences (RM-RENDEZ-VOUS.md, validé le 30/09/2026)
ABSENCE_CONTESTATION_DELAI = timedelta(days=7)
ABSENCE_SIGNALEMENT_DELAI = timedelta(days=7)  # après la fin du rendez-vous (validé par Raphael le 01/10/2026)
ANNULATION_TARDIVE = timedelta(hours=24)
ABSENCES_FENETRE_MOIS = 6
CONTESTATION_LONGUEUR_MIN = 10

# Avis (RM-AVIS.md, validé le 30/09/2026)
AVIS_DELAI = timedelta(days=30)
AVIS_TEXTE_MIN = 10
AVIS_TEXTE_MAX = 1000
REPONSE_TEXTE_MIN = 2
SIGNALEMENT_TEXTE_MIN = 5
AVIS_RAPPEL_HEURE = 10  # le lendemain du rendez-vous, à partir de 10 h (heure de Paris)
# IA de modération (lot 4.8) : au-dessus de cette note (0 à 1), l'avis ou la réponse est refusé comme injurieux.
# Réglage de départ, à ajuster après des essais en français.
AVIS_SEUIL_TOXICITE = 0.7

# Suspension par l'IA (lot 19.13, RM-IA.md § 2.1 ; seuils choisis par Claude) : 1 menace, ou 3 textes refusés en 24 h,
# met le compte « En attente de vérification ». Ex. Marc voit 3 messages refusés pour injure entre 21 h et 22 h → suspendu.
SUSPENSION_REFUS_MAX = 3
SUSPENSION_REFUS_FENETRE = timedelta(hours=24)

# Paiement par carte (RM-PAIEMENTS.md, validé par Raphael le 02/10/2026)
COMMISSION_POURCENT = 5  # prémium : pris par Stripe sur chaque paiement par carte (baisse à 2 ou 3 envisagée le 11/12/2026)
# Payé en direct (espèces…) : commission prise aussitôt sur la carte du prestataire (Raphael, 11/12/2026) ; sans carte,
# ou carte refusée, reprise sur les paiements par carte suivants
PRELEVEMENT_MINIMUM_CENTIMES = 50  # Stripe refuse moins de 0,50 € : attend la commission suivante
PRELEVEMENT_REESSAI = timedelta(days=3)  # après un refus de la carte
COMMISSION_DIRECTE_DEPUIS = datetime(2026, 12, 12, tzinfo=FUSEAU_AFFICHAGE)  # rien n'est réclamé pour avant
COMMISSION_DIRECTE_DELAI = timedelta(days=7)  # après la fin, si le prestataire n'a pas cliqué [Payé…]
COMMISSION_DIRECTE_DELAI_DEVIS = timedelta(days=30)  # après la fin prévue des travaux, si personne n'a cliqué
COMMISSION_MAX_POURCENT = 50  # rafals ne prend jamais plus de la moitié d'un paiement par carte
PAIEMENT_DELAI = timedelta(minutes=30)  # pour payer sur la page de Stripe ; ensuite la réservation est annulée (MLD 5.1)
VERSEMENT_APRES_FIN = timedelta(hours=48)  # l'argent part vers le prestataire 48 h après la fin du rendez-vous
ABSENCE_SIGNALEMENT_DELAI_CARTE = timedelta(hours=48)  # payé par carte : 48 h pour signaler l'absence du prestataire
TACHE_PAIEMENTS_MINUTES = 5

# Devis (RM-DEVIS.md, validé par Raphael le 02/10/2026 ; maxima validés avec le MLD 5.3 le 03/10/2026)
DEMANDE_DEVIS_TEXTE = (10, 2000)
DEMANDE_DEVIS_PHOTOS_MAX = 5
DEVIS_LIGNES_MAX = 20
DEVIS_LIBELLE = (2, 200)
DEVIS_VALIDITE_DEFAUT = timedelta(days=30)  # « Valable jusqu'au » rempli d'avance, modifiable
DEVIS_TAUX_TVA_POUR_MILLE = (55, 100, 200)  # 5,5 %, 10 %, 20 %
DEVIS_MENTION_SANS_TVA = "TVA non applicable, art. 293 B du CGI"
DEVIS_RELANCES_SOLDE = (timedelta(days=3), timedelta(days=10))  # rappels au client qui n'a pas payé le solde (choix de Claude)
DEVIS_RELANCE_SANS_REPONSE = timedelta(days=3)  # un seul mail au client qui n'a pas répondu à un devis (lot 10.3)

# Factures (RM-FACTURES.md, validé par Raphael le 02/10/2026 ; MLD 5.5 du 03/10/2026)
FACTURE_MENTION_SANS_TVA = DEVIS_MENTION_SANS_TVA
# ⚠️ À confirmer par un comptable : taux appliqué aux rendez-vous d'un prestataire qui facture la TVA (une proposition
# n'a pas de taux ; son prix est toutes taxes comprises). Choix de Claude : le taux normal, 20 %.
FACTURE_TVA_RENDEZ_VOUS_POUR_MILLE = 200
FACTURE_MOYENS_DIRECTS = ("especes", "cheque", "virement")

# Mon activité (RM-MON-ACTIVITE.md, lot 10.1)
# ⚠️ À confirmer par un comptable avant la mise en ligne : seuil de chiffre d'affaires au-delà duquel un auto-entrepreneur
# de services doit facturer la TVA (37 500 € en 2026). Fixe depuis le 01/01/2025 (plus de mise à jour tous les 3 ans) :
# il ne change que si une loi le change ; c'est alors cette seule ligne à modifier.
SEUIL_TVA_SERVICES_CENTIMES = 37_500_00
# Notification quand une facture fait passer ce pourcentage du seuil (demande de Raphael du 17/10/2026)
SEUIL_TVA_PREVENIR_POUR_CENT = 80

# Signalements et rappels URSSAF (RM-ADMINISTRATION.md, RM-DEMARCHES.md, validés par Raphael le 04/10/2026)
SIGNALEMENT_MOTIF = (10, 1000)
# Lot 18.2 (décision de Raphael du 03/12/2026) : un compte signalé par 5 personnes différentes → alerte à l'administrateur
SIGNALEMENTS_ALERTE = 5
RAPPEL_URSSAF_AVANT = timedelta(days=7)  # premier rappel 7 jours avant la date limite, le second la veille

# Création d'auto-entreprise depuis rafals (RM-CREATION-AUTO-ENTREPRISE.md, validé par Raphael le 04/10/2026)
CREATION_DESCRIPTION = (10, 250)
CREATION_DEBUT_MAX = timedelta(days=30)  # date de début : d'aujourd'hui à dans 1 mois
CREATION_PIECE_TYPES = {"application/pdf", "image/jpeg"}  # la photo JPG est rangée dans un PDF
CREATION_PIECE_TAILLE_MAX_OCTETS = 10 * 1024 * 1024  # limite du guichet de l'État
CREATION_BROUILLON_ABANDONNE = timedelta(days=30)  # un brouillon sans modification depuis 30 jours est effacé
CREATION_DELAI_CORRECTION = timedelta(days=15)  # ⚠️ à confirmer : délai laissé par l'administration pour corriger
CREATION_RAPPEL_CORRECTION = timedelta(days=3)  # rappel 3 jours avant la date limite de correction
CREATION_SIRET_DEMONSTRATION = "00000000000000"  # faux SIRET du mode démonstration, jamais recopié dans un profil
# ⚠️ Les 4 listes ci-dessous sont à faire relire par un professionnel avant la mise en ligne (codes de la table METIER).
# Métiers où il faut un diplôme ou 3 ans d'expérience : rafals demande le papier
CREATION_METIERS_REGLEMENTES = frozenset({
    "coiffure", "coiffure-domicile", "barbier", "estheticienne", "plombier", "electricien", "chauffagiste", "climatisation",
    "macon", "couvreur", "carreleur", "menuisier", "peintre", "plaquiste", "facadier", "ramoneur", "vitrier", "serrurier",
    "poseur-sols", "terrassier", "pisciniste", "mecanicien", "mecanicien-domicile", "carrossier", "moto", "velo",
    "marechal-ferrant", "depannage-auto",
})
# Métiers que rafals ne sait pas déclarer (agrément, ordre professionnel, statut à part) : renvoi vers le site de l'État
CREATION_CATEGORIES_RENVOYEES = frozenset({"sante"})
CREATION_METIERS_RENVOYES = frozenset({
    "veterinaire", "comptable", "assistante-maternelle", "moniteur-conduite", "controle-technique", "chauffeur",
    "diagnostiqueur", "elagueur", "paysagiste", "autre",
})
# Forme de l'activité pour le guichet, par dossier de métiers ; ARTISANALE devient « réglementée » si le métier l'est
CREATION_FORME_PAR_CATEGORIE = {
    "maison-travaux": "ARTISANALE", "beaute-bien-etre": "ARTISANALE", "auto-transport": "ARTISANALE",
    "menage-entretien": "ARTISANALE", "jardin-exterieur": "COMMERCIALE", "animaux": "COMMERCIALE",
    "evenements": "COMMERCIALE", "services-personne": "COMMERCIALE", "enfants-famille": "COMMERCIALE",
    "cours-formation": "INDEPENDANTE", "numerique-bureau": "INDEPENDANTE", "sport-loisirs": "INDEPENDANTE",
}

# Déclarer à l'URSSAF depuis rafals (RM-DEMARCHES.md, lot 7.3). Taux utilisés SEULEMENT en mode démonstration (sans accès
# à l'URSSAF, c'est rafals qui estime) : 21,2 % pour les prestations de services, 25,6 % pour les activités libérales.
# ⚠️ À faire relire : les taux changent chaque année ; en vrai, c'est l'URSSAF qui répond le montant.
URSSAF_TAUX_DEMONSTRATION_POUR_MILLE = {"services": 212, "liberale": 256}

# SIRET resté « à vérifier » (service de l'État en panne) : nouvel essai automatique (lot 2.4)
SIRET_REVERIFICATION_MINUTES = 30

SESSION_DUREE = timedelta(days=183)  # 6 mois, décision de Raphael du 03/12/2026 (avant : 30 jours)
LIEN_MOT_DE_PASSE_DUREE = timedelta(hours=1)
LIEN_VERIFICATION_DUREE = timedelta(hours=24)  # décision de Raphael du 03/12/2026 (avant : 7 jours)
# Attente entre deux liens du même genre ; un nouveau lien rend l'ancien inutilisable (03/12/2026)
LIEN_ATTENTE = timedelta(seconds=30)

# Blocage après des erreurs de mot de passe (décision de Raphael du 03/12/2026, lot 19.7) : rien avant la 10e erreur,
# puis 1 min, 5 min, 15 min, et 1 h pour chaque erreur suivante ; le compteur revient à 0 après une connexion réussie
ECHECS_AVANT_BLOCAGE = 10
BLOCAGE_DUREES = (timedelta(minutes=1), timedelta(minutes=5), timedelta(minutes=15), timedelta(hours=1))

NOM_COOKIE_SESSION = "rafals_session"

# Double authentification (lot 19.8, décision de Raphael du 05/12/2026 : code par e-mail, seulement sur un appareil nouveau)
# Ex. Julie se connecte sur un téléphone inconnu → code 482913 par e-mail, valable 10 min, 5 essais ; ensuite ce
# téléphone est reconnu 1 an (le cookie est prolongé à chaque connexion).
DOUBLE_AUTHENTIFICATION_PAR_DEFAUT = True
CODE_CONNEXION_DUREE = timedelta(minutes=10)
CODE_CONNEXION_ESSAIS_MAX = 5
APPAREIL_RECONNU_DUREE = timedelta(days=365)
NOM_COOKIE_APPAREIL = "rafals_appareil"
# Changer son adresse e-mail une fois connecté : lien envoyé à la nouvelle adresse
LIEN_CHANGER_EMAIL_DUREE = timedelta(hours=24)
# Adresse de secours (lot 19.9, décision de Raphael du 08/12/2026) : lien de confirmation envoyé à cette adresse
LIEN_EMAIL_SECOURS_DUREE = timedelta(hours=24)

# Messagerie (RM-MESSAGERIE.md, validé par Raphael le 04/10/2026)
MESSAGE_TEXTE_MAX = 2000
MESSAGE_PHOTOS_MAX = 5
MESSAGE_MAIL_APRES = timedelta(minutes=15)  # mail seulement si le message n'est pas lu au bout de 15 minutes
MESSAGE_MAIL_ECART = timedelta(hours=1)  # au plus un e-mail par conversation et par heure
MESSAGE_MAIL_AU_PLUS_TARD = timedelta(days=2)  # au-delà, on ne prévient plus pour un vieux message
MESSAGE_CONSERVATION = timedelta(days=3 * 365)  # une conversation sans message depuis 3 ans est effacée
COORDONNEE_DONNEE_VISIBLE = timedelta(days=90)  # téléphone ou e-mail donné dans la messagerie : affiché 3 mois (lot 19.2)
TACHE_MESSAGERIE_MINUTES = 5

# Demandes publiées par les clients (RM-DEMANDES.md, validé par Raphael le 04/10/2026)
DEMANDE_TITRE = (5, 80)
DEMANDE_DESCRIPTION = (20, 1000)
DEMANDE_PHOTOS_MAX = 5
DEMANDE_OUVERTES_MAX = 5  # demandes ouvertes en même temps, par client
DEMANDE_DUREE = timedelta(days=30)
DEMANDE_RAPPEL_AVANT = timedelta(days=3)  # mail « votre demande se ferme dans 3 jours »
DEMANDE_LISTE_MAX = 100  # demandes montrées sur l'accueil
TACHE_DEMANDES_MINUTES = 15
DEMANDE_REPONSES_MAX = 10  # prestataires qui peuvent répondre à une même demande
PROPOSITION_DUREE_MINUTES = (15, 12 * 60)  # durée d'un service proposé
# Bornes ajoutées après l'audit du 14/11/2026 (choix de Claude, à confirmer par Raphael)
PROPOSITION_PRIX_CENTIMES = (100, 50_000_00)  # une proposition : de 1 € à 50 000 € (au-delà : un devis)
PROPOSITION_AVANCE_MAX = timedelta(days=365)  # un rendez-vous se propose au plus 1 an à l'avance
DEMANDE_BUDGET_MAX_CENTIMES = 50_000_00  # budget d'une demande : 50 000 € au plus
DEMANDE_JOUR_AVANCE_MAX = timedelta(days=365)  # « un jour précis » : dans l'année qui vient
# Prix habituel sous « Publier une demande » (lot 16.2, 26/11/2026 ; RM-DEMANDES.md § « Prix habituel »)
PRIX_HABITUEL_RAYON_KM = 30  # propositions de prestataires partis d'une ville à 30 km au plus de l'adresse
PRIX_HABITUEL_PERIODE = timedelta(days=365)  # propositions des 12 derniers mois
PRIX_HABITUEL_PROPOSITIONS_MIN = 5  # moins de 5 propositions : rien affiché
PRIX_HABITUEL_PRESTATAIRES_MIN = 3  # venues d'au moins 3 prestataires (le prix d'un seul ne se devine pas)
PRIX_HABITUEL_ARRONDI_CENTIMES = 5_00  # « 30 à 50 € » : arrondi à 5 €
DEVIS_TOTAL_MAX_CENTIMES = 1_000_000_00  # total d'un devis : 1 000 000 € au plus
DEVIS_TRAVAUX_AVANCE_MAX = timedelta(days=2 * 365)  # les travaux commencent au plus tard dans 2 ans
# Inscription (audit du 14/11/2026)
AGE_MAXIMUM = 120
NOM_LONGUEUR_MAX = 60
MOT_DE_PASSE_LONGUEUR_MAX = 200

# Limites d'un prestataire sans SIRET vérifié (RM-PRESTATAIRES.md § « Limites d'un prestataire sans SIRET », 09/10/2026)
PARTICULIER_PRIX_MAX_CENTIMES = 100_00  # 100 € au plus par proposition
# (Plus de limite de 2 rendez-vous par mois : retirée par Raphael le 25/11/2026)
PARTICULIER_TOTAL_CENTIMES = 2000_00  # 2 000 € de rendez-vous qui ont eu lieu (1 000 € jusqu'au 25/11/2026)…
PARTICULIER_TOTAL_SUR = timedelta(days=365)  # … sur les 12 derniers mois
# Diplôme attesté sur l'honneur (RM-METIERS-SANS-SIRET.md, 10/12/2026) : retiré au 3e signalement de 3 clients différents
DIPLOME_SIGNALEMENTS_POUR_RETIRER = 3

# Avis d'un prestataire sur un client (RM-AVIS.md § « Notation dans les deux sens », validé le 04/10/2026)
AVIS_CLIENT_TEXTE = (10, 500)

# Alertes des nouvelles demandes (RM-ALERTES.md, validé le 04/10/2026)
ALERTE_MAILS_PAR_JOUR = 20  # au-delà, les demandes suivantes vont dans le résumé du soir
ALERTE_RESUME_HEURE = 18  # heure de Paris

# Abonnements à un prestataire (demande de Raphael du 21/10/2026, MLD validé le 21/10/2026)
ABONNEMENT_CRENEAU_ECART = timedelta(hours=6)  # au plus une notification « créneau libre » par prestataire en 6 h
ABONNEMENT_ABSENCE_MIN = timedelta(days=2)  # une fermeture de 2 jours ou plus compte comme une absence
ABONNEMENT_RETOUR_HEURE = 8  # heure de Paris : « Karim est de retour » part à 8 h le jour de la reprise
ABONNEMENT_RETOUR_RATTRAPAGE = timedelta(days=2)  # serveur arrêté : on rattrape les retours des 2 derniers jours

# « Un problème ? Une idée ? » (RM-RETOURS.md, lot 13.1, validé par Raphael le 09/11/2026)
RETOUR_SORTES = ("probleme", "idee")
RETOUR_TEXTE = (10, 2000)
RETOURS_PAR_JOUR = 5  # par compte, de minuit à minuit (heure de Paris)
RETOUR_PAGE_MAX = 300  # l'adresse de la page, ex. /demandes/nouvelle

# Pastilles de comportement (lot 19.11, RM-AVIS.md § « Pastilles ») : positives seulement, calculées sur le passé récent
PASTILLE_REPONSE_MAX = timedelta(hours=2)  # « Répond rapidement » : la moitié des réponses en moins de 2 h…
PASTILLE_REPONSE_PERIODE = timedelta(days=90)  # … sur les 90 derniers jours…
PASTILLE_REPONSE_OCCASIONS_MIN = 5  # … et au moins 5 messages reçus auxquels il a répondu
PASTILLE_RDV_TENUS_MIN = 3  # « Respecte ses rendez-vous » : au moins 3 rendez-vous tenus en 6 mois, aucune absence comptée
PASTILLE_ANNULATION_RDV_MIN = 5  # « Annule rarement » : au moins 5 rendez-vous en 6 mois…
PASTILLE_ANNULATION_TAUX_MAX = 0.1  # … et moins de 1 annulation de dernière minute (moins de 24 h avant) sur 10

# Lot 12.1 (11/12/2026) : l'IA « du sens » devine le métier d'une demande (services/devine_metier.py).
# Seuils mesurés sur des phrases d'essai (tests/donnees/phrases_metiers.json) : proximité de 0 (aucun rapport) à 1.
DEVINE_LONGUEUR_MIN = 8  # en dessous (ex. « aide »), on attend que le client écrive plus
DEVINE_SEUIL_SUR = 0.80  # « Métier trouvé » si le 1er métier est au moins aussi proche… (IA e5 : scores de 0,78 à 0,90)
DEVINE_ECART = 0.025  # … et nettement devant le 2ᵉ (essai du 11/12/2026 sur 50 phrases : aucune erreur à 0,025)
DEVINE_SEUIL_PROPOSITION = 0.80  # sinon « C'est peut-être : … » pour les métiers au moins aussi proches (3 au plus)
DEVINE_DELAI_SECONDES = 20  # le 1er appel calcule tout le catalogue (quelques secondes), les suivants sont rapides

# Lot 18.6 (11/12/2026) : ce qui se demande près de chez vous (services/tendances.py), sans IA
TENDANCES_PERIODE = timedelta(days=60)
TENDANCES_RAYON_KM = 20
TENDANCES_MINIMUM = 3  # un métier n'est montré qu'à partir de 3 rendez-vous ou demandes : personne n'est reconnaissable
