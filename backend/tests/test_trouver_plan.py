"""« Trouver » avec le plan (cahier des charges de Raphael du 26/11/2026 ; services/recherche.py, autour et
position_publique ; route /api/recherche/autour) : tout le monde autour d'une ville en une fois ; un professionnel
sur son adresse, un particulier décalé de 300 à 500 m, toujours pareil ; distance au dixième ; disponibilité."""

import math

from sqlalchemy.orm import Session

from tests.test_prestataires import devenir, fabrique_prestataire, id_commune, id_metier, metiers, ouvrir_horaires, siret_verifie  # noqa: F401 (fixtures)

BEUTRE = (44.80073, -0.674792)  # 60 avenue de Beutre, Pessac


def metres(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lat2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(h))


def particulier(fabrique_compte, client):
    """Emma, particulière (sans SIRET), jardinière à Pessac : un métier permis sans SIRET, donc montrée."""
    compte = fabrique_compte()
    reponse = devenir(compte, {"nom_affiche": "Emma Roux", "metier_principal_id": id_metier(client, "Jardinier"),
                               "commune_id": id_commune(client, "33600", "Pessac"), "distance_km": 15, "metiers_secondaires": []})
    assert reponse.status_code == 201, reponse.text
    return compte


def installer(compte, client, horaires: bool = True) -> int:
    reponse = compte.client.post("/api/moi/adresse", json={"ligne": "60 avenue de beutre", "commune_id": id_commune(client, "33600", "Pessac"),
                                                           "code_postal": "33600", "latitude": BEUTRE[0], "longitude": BEUTRE[1]})
    assert reponse.status_code == 200, reponse.text
    profil = compte.client.get("/api/moi/prestataire").json()
    if horaires:
        ouvrir_horaires(compte, [profil["metier_principal"]["id"]])  # sans horaires : absent de « Trouver » (11/12/2026)
    return profil["id"]


def carte(client, prestataire_id: int) -> dict:
    page = client.get("/api/recherche/autour", params={"commune_id": id_commune(client, "33600", "Pessac")}).json()
    trouvee = next((c for c in page["resultats"] if c["prestataire_id"] == prestataire_id), None)
    assert trouvee is not None, "Le prestataire n'est pas autour de Pessac"
    return trouvee


def test_particulier_decale_toujours_pareil(fabrique_compte, client) -> None:
    # Emma, particulière, jardinière : jamais sur sa maison, mais toujours au même endroit
    emma = particulier(fabrique_compte, client)
    emma_id = installer(emma, client)
    une, deux = carte(client, emma_id), carte(client, emma_id)
    ecart = metres(BEUTRE, (une["latitude"], une["longitude"]))

    assert une["zone"] is True and not une["siret_verifie"]
    assert 295 <= ecart <= 505
    assert (une["latitude"], une["longitude"]) == (deux["latitude"], deux["longitude"])


def test_professionnel_sur_son_adresse(fabrique_prestataire, client, base: Session, metiers) -> None:  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=(), adresse=False)
    siret_verifie(base, karim)
    karim_id = installer(karim, client)
    c = carte(client, karim_id)

    assert c["zone"] is False and (c["latitude"], c["longitude"]) == BEUTRE
    assert c["metiers"][0]["nom"] == "Électricien" and c["metiers"][0]["dossier_code"]
    # Du centre de Pessac (44,786 ; -0,681) au 60 avenue de Beutre : environ 1,7 km, écrit au dixième
    assert c["distance_km"] == round(c["distance_km"], 1) and 1.0 <= c["distance_km"] <= 2.5


def test_disponibilite_lue_dans_le_calendrier(fabrique_compte, client) -> None:
    # Décision de Raphael du 11/12/2026 : sans horaires dans l'agenda, Emma n'est plus sur le plan ; avec, « dispo »
    sans = particulier(fabrique_compte, client)
    sans_id = installer(sans, client, horaires=False)
    avec = particulier(fabrique_compte, client)
    avec_id = installer(avec, client)

    autour = client.get("/api/recherche/autour", params={"commune_id": id_commune(client, "33600", "Pessac")}).json()
    assert all(c["prestataire_id"] != sans_id for c in autour["resultats"])
    assert carte(client, avec_id)["dispo_semaine"] is True


def test_ville_inconnue(client) -> None:
    reponse = client.get("/api/recherche/autour", params={"commune_id": 999_999_999})
    assert reponse.status_code == 400 and reponse.json()["detail"] == "Choisissez votre ville dans la liste."
