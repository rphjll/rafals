"""Position de l'adresse (schema_v36, MLD validé par Raphael le 26/11/2026 ; services/clients.py) : trouvée par le
navigateur, gardée par le serveur si elle est à moins de 20 km du centre de la ville ; le repère du plan de « Trouver »
est posé dessus, sinon au centre de la ville de départ du prestataire."""

from sqlalchemy.orm import Session

from tests.test_prestataires import fabrique_prestataire, id_commune, metiers, ouvrir_horaires, siret_verifie  # noqa: F401 (fixtures)

# Pessac : « 60 avenue de beutre » (position d'exemple, à environ 2 km du centre de Pessac) ; Lille, à 700 km
BEUTRE = (44.7953, -0.6567)
LILLE = (50.6292, 3.0573)


def enregistrer(compte, client, ligne: str, position: tuple[float, float] | None):
    donnees = {"ligne": ligne, "commune_id": id_commune(client, "33600", "Pessac"), "code_postal": "33600"}
    if position:
        donnees |= {"latitude": position[0], "longitude": position[1]}
    reponse = compte.client.post("/api/moi/adresse", json=donnees)
    assert reponse.status_code == 200, reponse.text


def repere(compte, client, metiers) -> tuple[float, float]:  # noqa: F811
    """La position du repère de ce prestataire dans la recherche « Plombier » autour de Pessac (toutes les pages)."""
    moi = compte.client.get("/api/moi/prestataire").json()["id"]
    ouvrir_horaires(compte, [metiers["Plombier"]])  # sans horaires : absent de « Trouver » (11/12/2026)
    pessac, page = id_commune(client, "33600", "Pessac"), 1
    while True:
        r = client.get("/api/recherche", params={"metier_id": metiers["Plombier"], "commune_id": pessac, "page": page}).json()
        carte = next((c for c in r["resultats"] if c["prestataire_id"] == moi), None)
        if carte is not None:
            return carte["latitude"], carte["longitude"]
        assert page < r["pages"], "Le prestataire n'est pas dans la recherche"
        page += 1


def test_repere_sur_l_adresse(fabrique_prestataire, client, base: Session, metiers) -> None:  # noqa: F811
    # Professionnel (SIRET vérifié) : épingle exacte ; un particulier est décalé (test_trouver_plan.py)
    karim = fabrique_prestataire(adresse=False)
    siret_verifie(base, karim)
    enregistrer(karim, client, "60 avenue de beutre", BEUTRE)

    assert repere(karim, client, metiers) == BEUTRE


def test_sans_position_ou_trop_loin_le_centre_de_la_ville(fabrique_prestataire, client, base: Session, metiers) -> None:  # noqa: F811
    karim = fabrique_prestataire(adresse=False)
    siret_verifie(base, karim)
    enregistrer(karim, client, "60 avenue de beutre", LILLE)  # erreur du service : position à 700 km de Pessac
    trop_loin = repere(karim, client, metiers)
    enregistrer(karim, client, "60 avenue de beutre", None)  # service injoignable
    sans = repere(karim, client, metiers)
    centre = client.get("/api/recherche/rubriques", params={"commune_id": id_commune(client, "33600", "Pessac")}).json()["ville"]

    assert trop_loin == sans == (centre["latitude"], centre["longitude"])


def test_nouvelle_adresse_sans_position_efface_l_ancienne(fabrique_prestataire, client, base: Session, metiers) -> None:  # noqa: F811
    # Karim déménage ; la nouvelle adresse n'est pas trouvée : son repère ne doit plus montrer l'ancienne maison
    karim = fabrique_prestataire(adresse=False)
    siret_verifie(base, karim)
    enregistrer(karim, client, "60 avenue de beutre", BEUTRE)
    enregistrer(karim, client, "3 rue du Moulin", None)

    assert repere(karim, client, metiers) != BEUTRE
