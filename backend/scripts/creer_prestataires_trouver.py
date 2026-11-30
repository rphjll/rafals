"""Crée 30 prestataires d'essai autour de Pessac, Talence, Mérignac et Bordeaux dans la VRAIE base (rafals_db), pour
essayer la page « Trouver » avec sa carte (cahier des charges de Raphael du 26/11/2026, § 9), plus 8 clients d'essai
qui leur laissent des avis.

Tout passe par les adresses du serveur, comme si de vraies personnes utilisaient le site : les règles sont respectées
(métiers sans SIRET pour les particuliers, 100 € au plus par proposition, avis après un rendez-vous tenu…).
Tout est marqué : les comptes ont une adresse en @example.com, les prestataires s'appellent « ZZTEST … ».
Mot de passe de tous les comptes : 123. nettoyer-donnees-test.bat efface le tout.

Les seules écritures directes dans la base portent sur les lignes créées ici : mail marqué « vérifié », mot de passe
« 123 » (le site en exige 10 caractères), SIRET d'essai marqué « vérifié » pour les professionnels, rendez-vous
reculés dans le passé pour qu'ils comptent comme « faits », et date d'inscription étalée (tri « Plus récent »).

Les positions des adresses ont été demandées une fois au service d'adresses de l'État (le 26/11/2026).

Lancer :  docker compose exec backend python -m scripts.creer_prestataires_trouver
"""

import io
import sys
from datetime import date, datetime, time, timedelta

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from sqlalchemy import text

from app import reglages
from app.db import moteur
from app.main import app
from app.services import securite

PARIS = reglages.FUSEAU_AFFICHAGE
MOT_DE_PASSE = "123"
MOT_DE_PASSE_LONG = "MaisonBleue44"  # seulement le temps de créer le compte

# (rue, code postal, ville, latitude, longitude) — 10 place de la Victoire sert deux fois (même adresse : éventail),
# 25 et 27 rue Lamartine sont à 15 m l'un de l'autre (regroupement)
ADRESSES = [
    ("12 avenue Jean Jaurès", "33600", "Pessac", 44.810077, -0.62111),  # 0
    ("5 rue de Madran", "33600", "Pessac", 44.805546, -0.650001),  # 1
    ("45 avenue de Canéjan", "33600", "Pessac", 44.793773, -0.645528),  # 2
    ("18 rue des Poilus", "33600", "Pessac", 44.8051, -0.632401),  # 3
    ("60 avenue Pasteur", "33600", "Pessac", 44.805939, -0.633552),  # 4
    ("3 rue Pierre Castaing", "33600", "Pessac", 44.795855, -0.668065),  # 5
    ("20 avenue du Haut-Lévêque", "33600", "Pessac", 44.797602, -0.662461),  # 6
    ("9 avenue Roger Chaumet", "33600", "Pessac", 44.799955, -0.637498),  # 7
    ("10 cours de la Libération", "33400", "Talence", 44.804028, -0.594351),  # 8
    ("25 rue Lamartine", "33400", "Talence", 44.814024, -0.586968),  # 9
    ("27 rue Lamartine", "33400", "Talence", 44.813879, -0.586959),  # 10
    ("4 avenue de Thouars", "33400", "Talence", 44.797408, -0.592545),  # 11
    ("30 rue Peydavant", "33400", "Talence", 44.805615, -0.585707),  # 12
    ("12 rue Frédéric Sévène", "33400", "Talence", 44.806102, -0.580084),  # 13
    ("15 avenue de la Marne", "33700", "Mérignac", 44.835322, -0.630138),  # 14
    ("40 avenue Pierre Mendès France", "33700", "Mérignac", 44.830116, -0.63965),  # 15
    ("8 rue Armand Gayral", "33700", "Mérignac", 44.833894, -0.617669),  # 16
    ("22 avenue du Truc", "33700", "Mérignac", 44.846499, -0.649586),  # 17
    ("5 place Charles de Gaulle", "33700", "Mérignac", 44.842001, -0.646458),  # 18
    ("20 cours de l'Argonne", "33000", "Bordeaux", 44.829774, -0.573168),  # 19
    ("45 rue Sainte-Catherine", "33000", "Bordeaux", 44.840232, -0.574295),  # 20
    ("10 place de la Victoire", "33000", "Bordeaux", 44.83052, -0.572034),  # 21
    ("3 rue de Pessac", "33000", "Bordeaux", 44.828623, -0.583437),  # 22
    ("80 cours de la Somme", "33800", "Bordeaux", 44.827722, -0.572317),  # 23
    ("12 rue du Tondu", "33000", "Bordeaux", 44.832596, -0.580872),  # 24
    ("14 rue Bergeret", "33000", "Bordeaux", 44.832828, -0.569186),  # 25
]

# (prénom, nom, professionnel, adresse, métier principal, métiers secondaires, prix de l'heure en €, photo, avis, agenda)
# agenda : « tous » = 8 h-20 h tous les jours (disponible aujourd'hui) ; « weekend » = samedi et dimanche ; « aucun »
PRESTATAIRES = [
    ("Karim", "Haddad", True, 0, "Électricien", ["Domotique / Alarmes"], 55, True, 23, "tous"),
    ("Sophie", "Lambert", False, 1, "Femme / Homme de ménage", ["Repassage"], 18, True, 12, "tous"),
    ("Lucas", "Morel", False, 2, "Jardinier", ["Taille de haies"], 22, False, 5, "weekend"),
    ("Nadia", "Cherif", True, 3, "Coiffeur / Coiffeuse", [], 40, True, 8, "tous"),
    ("Thomas", "Garnier", False, 4, "Soutien scolaire", ["Aide aux devoirs"], 25, True, 3, "weekend"),
    ("Emma", "Roux", False, 5, "Pet-sitter / Garde d'animaux", ["Promeneur de chiens"], 15, True, 0, "tous"),
    ("Julien", "Faure", True, 6, "Chauffagiste", ["Climatisation / Pompe à chaleur"], 65, False, 1, "aucun"),
    ("Léa", "Fontaine", False, 7, "Garde d'enfants / Baby-sitting", [], 14, True, 6, "tous"),
    ("Hugo", "Chevalier", True, 8, "Mécanicien", [], 60, False, 4, "weekend"),
    ("Chloé", "Girard", False, 9, "Cours de langues", ["Traducteur"], 30, True, 2, "tous"),
    ("Maxime", "Bonnet", True, 10, "Coach sportif", [], 45, True, 9, "aucun"),
    ("Inès", "Mercier", False, 11, "Dépannage informatique", ["Cours d'informatique"], 28, False, 0, "weekend"),
    ("Antoine", "Blanc", True, 12, "Peintre en bâtiment", ["Carreleur"], 42, False, 7, "tous"),
    ("Camille", "Guerin", False, 13, "Couturière / Retouches", [], 20, True, 4, "aucun"),
    ("Mehdi", "Benali", True, 14, "Déménageur", [], 50, False, 0, "tous"),
    ("Manon", "Leclerc", False, 15, "Promeneur de chiens", ["Toiletteur"], 12, True, 15, "tous"),
    ("Nicolas", "Perrin", True, 16, "Maçon", [], 48, False, 2, "weekend"),
    ("Sarah", "Dumas", True, 17, "Esthéticienne", [], 38, True, 11, "tous"),
    ("Paul", "Robin", False, 18, "Montage de meubles", ["Homme toutes mains / Multiservices"], 25, False, 1, "aucun"),
    ("Alice", "Marchand", True, 19, "Ostéopathe", [], 60, True, 6, "tous"),
    ("Yanis", "Lefort", False, 20, "Photographe", ["Vidéaste"], 35, True, 0, "weekend"),
    ("Clara", "Noel", False, 21, "Cours de musique", [], 30, True, 3, "tous"),
    ("Romain", "Arnaud", True, 21, "Création de sites web", ["Graphiste"], 55, False, 5, "aucun"),
    ("Zoé", "Picard", False, 22, "Lavage / Nettoyage auto", [], 20, False, 0, "tous"),
    ("Bastien", "Renaud", True, 23, "Paysagiste", ["Jardinier"], 45, True, 10, "weekend"),
    ("Jade", "Colin", False, 24, "Cours de cuisine / Pâtisserie", [], 32, True, 2, "aucun"),
    ("Mathis", "Brunet", True, 25, "Éducateur canin", ["Pet-sitter / Garde d'animaux"], 40, False, 0, "tous"),
    ("Lina", "Gauthier", False, 9, "Repassage", ["Femme / Homme de ménage"], 16, False, 1, "tous"),
    ("Victor", "Masson", True, 2, "Professeur de yoga / Pilates", [], 35, True, 4, "weekend"),
    ("Eva", "Rolland", False, 16, "DJ / Animation musicale", [], 40, True, 0, "aucun"),
]

RELECTEURS = [("Marion", "Fabre"), ("Olivier", "Duval"), ("Julie", "Martin"), ("Hélène", "Petit"),
              ("Kevin", "Lemoine"), ("Aurélie", "Hamon"), ("Samir", "Aziz"), ("Pauline", "Vidal")]
TEXTES_AVIS = [
    (5, "Très professionnel, ponctuel et soigneux. Je recommande sans hésiter."),
    (5, "Super travail, rapide et efficace. Merci beaucoup !"),
    (4, "Bon travail, un petit retard mais rien de grave. Je referai appel."),
    (5, "Accueil chaleureux et résultat parfait, exactement ce que je voulais."),
    (4, "Très bien dans l'ensemble, prix correct."),
    (3, "Correct, mais la communication pourrait être meilleure."),
    (5, "Au top ! De bons conseils et un travail impeccable."),
    (4, "Sérieux et à l'écoute. Je recommande."),
]
COULEURS = [(62, 124, 177), (122, 79, 192), (59, 138, 85), (192, 71, 95), (201, 138, 18), (208, 106, 43),
            (47, 107, 79), (138, 90, 68), (43, 111, 143), (107, 47, 91)]


def sql(requete: str, **valeurs) -> None:
    with moteur.begin() as connexion:
        connexion.execute(text(requete), valeurs)


def lire(requete: str, **valeurs):
    with moteur.connect() as connexion:
        return connexion.execute(text(requete), valeurs).scalar()


def ok(reponse, attendu: tuple[int, ...] = (200, 201)):
    if reponse.status_code not in attendu:
        sys.exit(f"ARRET : {reponse.request.method} {reponse.request.url.path} a repondu {reponse.status_code} : {reponse.text}")
    return reponse.json()


def creer_compte(prenom: str, nom: str, email: str, telephone: str) -> tuple[TestClient, int]:
    """Un compte d'essai, adresse vérifiée, connecté, mot de passe « 123 ». Déjà créé (reprise) : on se connecte."""
    client = TestClient(app)
    deja = lire("SELECT id FROM compte WHERE email = :e", e=email)
    if deja is not None:
        ok(client.post("/api/connexion", json={"email": email, "mot_de_passe": MOT_DE_PASSE}))
        return client, deja
    identifiant = ok(client.post("/api/comptes", json={
        "email": email, "mot_de_passe": MOT_DE_PASSE_LONG, "prenom": prenom, "nom": nom, "telephone": telephone,
        "date_naissance": date(1988, 5, 12).isoformat()}))["id"]
    sql("UPDATE compte SET email_verifie_le = now(), mot_de_passe_hache = :h WHERE id = :id AND email = :e",
        h=securite.hacher_mot_de_passe(MOT_DE_PASSE), id=identifiant, e=email)
    ok(client.post("/api/connexion", json={"email": email, "mot_de_passe": MOT_DE_PASSE}))
    return client, identifiant


def commune(client: TestClient, code_postal: str, nom: str) -> int:
    return next(c["id"] for c in ok(client.get("/api/communes/recherche", params={"q": code_postal})) if c["nom"] == nom)


def metier(nom: str) -> int:
    identifiant = lire("SELECT id FROM metier WHERE nom = :n AND est_active", n=nom)
    if identifiant is None:
        sys.exit(f"ARRET : métier introuvable : {nom}")
    return identifiant


def portrait(rang: int) -> bytes:
    """Une photo de profil dessinée : fond de couleur et silhouette claire (aucune vraie personne)."""
    fond = COULEURS[rang % len(COULEURS)]
    image = Image.new("RGB", (320, 320), fond)
    dessin = ImageDraw.Draw(image)
    clair = tuple(min(255, c + 110) for c in fond)
    dessin.ellipse((110, 62, 210, 162), fill=clair)  # tête
    dessin.ellipse((60, 180, 260, 400), fill=clair)  # épaules
    tampon = io.BytesIO()
    image.save(tampon, "PNG")
    return tampon.getvalue()


def reculer(rdv_id: int, jours: int) -> None:
    """Comme si le rendez-vous avait eu lieu il y a « jours » jours."""
    sql("UPDATE rendez_vous SET debut = now() - make_interval(days => :j, hours => 3),"
        " fin = now() - make_interval(days => :j, hours => 3) + (fin - debut) WHERE id = :id", j=jours, id=rdv_id)


def main() -> None:
    # Reprise possible : un prestataire déjà complet (il a son calendrier ou sa date d'inscription étalée) est sauté

    visiteur = TestClient(app)
    villes = {v: commune(visiteur, cp, v) for _, cp, v, _, _ in ADRESSES}

    # --- Les 8 clients qui laissent des avis, avec leur adresse à Pessac
    relecteurs = []
    for n, (prenom, nom) in enumerate(RELECTEURS, start=1):
        client, _ = creer_compte(prenom, nom, f"zztest.trouver.client{n}@example.com", f"07000000{n:02d}")
        ok(client.post("/api/moi/adresse", json={"ligne": "18 rue des Poilus", "commune_id": villes["Pessac"], "code_postal": "33600",
                                                 "latitude": 44.8051, "longitude": -0.632401}))
        relecteurs.append(client)

    aujourdhui = datetime.now(PARIS).date()
    total_avis = 0
    for rang, (prenom, nom, pro, adresse, principal, secondaires, prix, photo, nb_avis, agenda) in enumerate(PRESTATAIRES, start=1):
        ligne, cp, ville, latitude, longitude = ADRESSES[adresse]
        if lire("SELECT count(*) FROM prestataire p JOIN compte c ON c.id = p.compte_id WHERE c.email = :e",
                e=f"zztest.trouver{rang:02d}@example.com"):
            print(f"  {rang:2d}. déjà créé, sauté")
            continue
        compte, compte_id = creer_compte(prenom, nom, f"zztest.trouver{rang:02d}@example.com", f"06000000{rang:02d}")
        principal_id = metier(principal)
        ok(compte.post("/api/moi/prestataire", json={
            "nom_affiche": f"ZZTEST {prenom} {nom}", "metier_principal_id": principal_id, "commune_id": villes[ville],
            "distance_km": 30, "metiers_secondaires": [metier(m) for m in secondaires]}))
        if pro:
            sql("UPDATE prestataire SET siret = :s, siret_statut = 'verifie', siret_verifie_le = now() WHERE compte_id = :id",
                s=f"9{rang:02d}00000000001", id=compte_id)
        ok(compte.post("/api/moi/adresse", json={"ligne": ligne, "commune_id": villes[ville], "code_postal": cp,
                                                 "latitude": latitude, "longitude": longitude}))
        if not pro:
            ok(compte.post("/api/moi/prestataire/activite-occasionnelle"))
        ok(compte.post("/api/moi/prestataire/prix", json={"metier_id": principal_id, "prix_centimes": prix * 100}))
        if photo:
            ok(compte.post("/api/moi/prestataire/photo", files={"fichier": ("portrait.png", portrait(rang), "image/png")}))
        prestataire_id = ok(compte.get("/api/moi/prestataire"))["id"]

        # Avis : chaque client écrit, reçoit une proposition, l'accepte en espèces ; le rendez-vous passe dans le passé
        conversations: dict[int, int] = {}
        for k in range(nb_avis):
            n = k % len(relecteurs)
            client = relecteurs[n]
            if n not in conversations:
                conversations[n] = ok(client.post("/api/conversations", json={"prestataire_id": prestataire_id}))["id"]
            debut = datetime.combine(aujourdhui + timedelta(days=40 + k), time(10), tzinfo=PARIS)
            proposition = ok(compte.post(f"/api/conversations/{conversations[n]}/propositions", json={
                "prix_centimes": (30 if not pro else 60) * 100, "debut": debut.isoformat(), "duree_minutes": 60,
                "paiement_especes": True, "metier_id": principal_id, "lieu": "chez_client"}))["id"]
            rdv = ok(client.post(f"/api/propositions/{proposition}/accepter", json={"mode_paiement": "especes"}))["rendez_vous_id"]
            reculer(rdv, 2 + k % 25)
            note, texte = TEXTES_AVIS[(rang + k) % len(TEXTES_AVIS)]
            ok(client.post(f"/api/moi/rendez-vous/{rdv}/avis", json={"note": note, "texte": texte}))
            total_avis += 1

        # Calendrier (après les avis : les rendez-vous sont déjà dans le passé)
        jours = {"tous": range(1, 8), "weekend": (6, 7), "aucun": ()}[agenda]
        if jours:
            ok(compte.post("/api/moi/agenda/semaine", json={"plages": [{"jour_semaine": j, "debut": "08:00", "fin": "20:00"} for j in jours]}))
        # Inscriptions étalées sur 6 mois : le tri « Plus récent » a de quoi trier
        sql("UPDATE prestataire SET cree_le = now() - make_interval(days => :j) WHERE compte_id = :id", j=(rang * 37) % 180, id=compte_id)
        print(f"  {rang:2d}. ZZTEST {prenom} {nom} : {principal}, {ville}, {'pro' if pro else 'particulier'}, {nb_avis} avis, agenda {agenda}")

    print(f"\nFAIT : {len(PRESTATAIRES)} prestataires, {len(RELECTEURS)} clients, {total_avis} avis.")
    print("Comptes : zztest.trouver01@example.com … zztest.trouver30@example.com (mot de passe 123).")
    print("Pour tout effacer : nettoyer-donnees-test.bat")


if __name__ == "__main__":
    main()
