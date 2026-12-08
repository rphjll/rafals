"""Page « Demandes » classée pour chaque prestataire (lot 19.1, RM-DEMANDES.md « Décisions du 03/12/2026 » § 4) :
ses métiers d'abord, dans son rayon d'abord, puis les métiers proches (même dossier), puis les autres ; la plus
récente départage. Sans compte : la plus récente d'abord."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.test_demandes import PESSAC, pelouse, publier
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)

ARCACHON = {"adresse_ligne": "1 Boulevard de la Plage", "code_postal": "33120", "code_insee": "33009",
            "latitude": "44.6586", "longitude": "-1.1689"}  # à une cinquantaine de km de Pessac


def test_ses_metiers_pres_de_chez_lui_d_abord(fabrique_prestataire, fabrique_compte, metiers, client, base: Session) -> None:
    karim = fabrique_prestataire()  # plombier et électricien, Pessac, se déplace jusqu'à 15 km
    dupont = fabrique_compte()
    siens = (metiers["Plombier"], metiers["Électricien"])
    dossiers = tuple(base.execute(text("SELECT DISTINCT categorie_id FROM metier WHERE id = ANY(:ids)"),
                                  {"ids": list(siens)}).scalars())
    proche = base.execute(text("SELECT id FROM metier WHERE categorie_id = ANY(:d) AND NOT id = ANY(:ids) AND est_active "
                               "ORDER BY id LIMIT 1"), {"d": list(dossiers), "ids": list(siens)}).scalar_one()
    autre = base.execute(text("SELECT id FROM metier WHERE NOT categorie_id = ANY(:d) AND est_active ORDER BY id LIMIT 1"),
                         {"d": list(dossiers)}).scalar_one()

    # Publiées de la plus ancienne à la plus récente
    ids = {}
    for nom, metier_id, lieu in (("plombier_pessac", metiers["Plombier"], PESSAC), ("autre", autre, PESSAC),
                                 ("proche", proche, PESSAC), ("plombier_loin", metiers["Plombier"], ARCACHON)):
        reponse = publier(dupont, pelouse(metier_id, titre=f"ZZTEST {nom}", **lieu))
        assert reponse.status_code == 201, reponse.text
        ids[reponse.json()["id"]] = nom

    pour_karim = [ids[d["id"]] for d in karim.client.get("/api/demandes").json() if d["id"] in ids]
    pour_un_visiteur = [ids[d["id"]] for d in client.get("/api/demandes").json() if d["id"] in ids]

    assert pour_karim == ["plombier_pessac", "plombier_loin", "proche", "autre"]
    assert pour_un_visiteur == ["plombier_loin", "proche", "autre", "plombier_pessac"]
