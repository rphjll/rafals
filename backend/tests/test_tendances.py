"""Lot 18.6 (11/12/2026 ; services/tendances.py, GET /api/tendances) : les métiers souvent demandés autour d'une ville,
ces 60 derniers jours, dans les 20 km ; un métier n'apparaît qu'à partir de 3 demandes ou rendez-vous."""

from sqlalchemy.orm import Session

from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_demandes import avancer, pelouse, publier
from tests.test_prestataires import fabrique_prestataire, id_commune, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)


def nombre(client, commune_id: int, nom: str) -> int:
    reponse = client.get("/api/tendances", params={"commune_id": commune_id})
    assert reponse.status_code == 200, reponse.text
    return next((t["nombre"] for t in reponse.json()["tendances"] if t["nom"] == nom), 0)


def test_demandes_comptees_autour_de_la_ville(fabrique_compte, metiers, client, base: Session) -> None:  # noqa: F811
    pessac = id_commune(client, "33600", "Pessac")
    avant = nombre(client, pessac, "Électricien")
    dupont = fabrique_compte()
    ids = []
    for rang in range(3):
        reponse = publier(dupont, pelouse(metiers["Électricien"], titre=f"ZZTEST Installer une prise n° {rang + 1}"))
        assert reponse.status_code == 201, reponse.text
        ids.append(reponse.json()["id"])

    # À Bordeaux (à 6 km de Pessac) : les 3 demandes comptent ; en dessous de 3 en tout, le métier n'apparaît pas
    assert nombre(client, id_commune(client, "33000", "Bordeaux"), "Électricien") >= 3
    if avant:  # déjà montré avant : exactement 3 de plus
        assert nombre(client, pessac, "Électricien") == avant + 3
    else:  # 0 à 2 avant (pas montré) : maintenant au moins 3
        assert nombre(client, pessac, "Électricien") >= 3

    # Une demande publiée il y a plus de 60 jours ne compte plus
    apres = nombre(client, pessac, "Électricien")
    avancer(base, ids[0], cree=61)
    assert nombre(client, pessac, "Électricien") in (apres - 1, 0)


def test_le_prestataire_ne_compte_pas_ses_propres_rendez_vous(lea, dupont, client) -> None:  # noqa: F811
    # 3 rendez-vous pris chez Léa : tout le monde les voit dans le nombre, sauf Léa elle-même (12/12/2026)
    talence = id_commune(client, "33400", "Talence")
    for heure in (9, 10, 11):
        reponse = reserver(dupont, lea, a(MARDI, heure))
        assert reponse.status_code == 201, reponse.text
    tous = nombre(client, talence, "Coiffeur / Coiffeuse") or nombre(client, talence, "Coiffeur")
    pour_lea = nombre(lea.client, talence, "Coiffeur / Coiffeuse") or nombre(lea.client, talence, "Coiffeur")
    assert tous >= 3
    assert pour_lea == (tous - 3 if tous - 3 >= 3 else 0)


def test_ville_inconnue(client) -> None:
    assert client.get("/api/tendances", params={"commune_id": 999999999}).status_code == 404
