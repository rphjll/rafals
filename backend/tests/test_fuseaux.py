"""Lot 18.5 (11/12/2026 ; services/fuseaux.py) : un prestataire d'outre-mer travaille à l'heure de sa ville. Karim, à
Saint-Denis de La Réunion, ouvre de 8 h à 20 h : son premier créneau est à 8 h heure de La Réunion (5 h ou 6 h à Paris).
Chaque compte reçoit son fuseau, et voit celui de la personne en face (l'écran montre les deux heures)."""

from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.test_prestataires import fabrique_prestataire, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_reservations import cliente, creneau, installer, reserver

REUNION = ZoneInfo("Indian/Reunion")


def a_la_reunion(base: Session, compte) -> None:
    base.execute(text("UPDATE prestataire SET commune_id = (SELECT id FROM commune WHERE code_insee = '97411')"
                      " WHERE compte_id = :id"), {"id": compte.id})
    base.commit()


def test_prestataire_de_la_reunion(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=(), adresse=False)
    a_la_reunion(base, karim)
    siret_verifie(base, karim)
    karim_id = installer(karim, client, metiers["Électricien"], 55, immediat=True)
    marion = cliente(fabrique_compte, client)  # à Pessac

    # Ses horaires « 8 h-20 h » sont à l'heure de La Réunion
    dispo, debut = creneau(marion, karim_id, metiers["Électricien"])
    assert datetime.fromisoformat(debut).astimezone(REUNION).hour == 8
    reponse = reserver(marion, karim_id, metiers["Électricien"], debut)
    assert reponse.status_code == 201, reponse.text

    # Une heure sans fuseau (« 2026-12-17T09:00 ») est lue à l'heure du prestataire
    jour = dispo["jours"][4]["jour"]
    sans_fuseau = reserver(marion, karim_id, metiers["Électricien"], f"{jour}T09:00:00")
    assert sans_fuseau.status_code == 201, sans_fuseau.text
    debut_base = base.execute(text("SELECT debut FROM rendez_vous WHERE id = :id"),
                              {"id": sans_fuseau.json()["rendez_vous_id"]}).scalar_one()
    assert debut_base.astimezone(REUNION).hour == 9

    # Chacun son heure, et celle de l'autre
    assert karim.client.get("/api/moi").json()["fuseau"] == {"code": "Indian/Reunion", "nom": "La Réunion"}
    assert marion.client.get("/api/moi").json()["fuseau"] == {"code": "Europe/Paris", "nom": "Paris"}
    rdv_marion = marion.client.get("/api/moi/rendez-vous").json()
    assert all(r["autre"]["fuseau"]["nom"] == "La Réunion" for r in rdv_marion if r["autre"].get("prestataire_id") == karim_id)
    rdv_karim = karim.client.get("/api/moi/prestataire/rendez-vous").json()
    assert rdv_karim and all(r["autre"]["fuseau"]["code"] == "Europe/Paris" for r in rdv_karim)
