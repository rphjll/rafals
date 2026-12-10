"""Réservation directe (règles et MLD validés par Raphael le 26/11/2026, schema_v37 ; services/reservations.py) :
« ⚡ Immédiat » → confirmé tout de suite ; « Sur demande » → en attente 24 h, [Accepter] / [Refuser], expiration ;
prix = prix de l'heure × durée ; seulement un créneau libre ; limites des particuliers."""

from datetime import UTC, datetime, timedelta

import pytest

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services import rendez_vous as service_rendez_vous
from tests.test_prestataires import devenir, fabrique_prestataire, id_commune, id_metier, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_trouver_plan import particulier

SEMAINE = {"plages": [{"jour_semaine": j, "debut": "08:00", "fin": "20:00"} for j in range(1, 8)]}


def installer(compte, client, metier_id: int, prix_euros: int, immediat: bool) -> int:
    """Prix de l'heure, semaine type 8 h-20 h tous les jours, réglage ⚡ Immédiat / Sur demande ; rend son numéro."""
    for appel in (
        compte.client.post("/api/moi/prestataire/prix", json={"metier_id": metier_id, "prix_centimes": prix_euros * 100}),
        compte.client.post("/api/moi/agenda/semaine", json=SEMAINE),
        compte.client.post("/api/moi/prestataire/rendez-vous/reglages", json={"annulation_delai_heures": 24, "confirmation_automatique": immediat}),
    ):
        assert appel.status_code == 200, appel.text
    return compte.client.get("/api/moi/prestataire").json()["id"]


def cliente(fabrique_compte, client):
    """Marion, avec son adresse à Pessac (le prestataire vient chez elle)."""
    marion = fabrique_compte()
    ajout = marion.client.post("/api/moi/adresse", json={"ligne": "18 rue des Poilus", "commune_id": id_commune(client, "33600", "Pessac"), "code_postal": "33600"})
    assert ajout.status_code == 200, ajout.text
    return marion


def creneau(compte, prestataire_id: int, metier_id: int, duree: int = 120, jour: int = 3) -> tuple[dict, str]:
    """Les disponibilités, et le premier créneau libre du jour n° « jour » (dans 3 jours : toujours libre)."""
    d = compte.client.get(f"/api/prestataires/{prestataire_id}/reservation", params={"metier_id": metier_id, "duree": duree})
    assert d.status_code == 200, d.text
    return d.json(), d.json()["jours"][jour]["debuts"][0]


def reserver(compte, prestataire_id: int, metier_id: int, debut: str, duree: int = 120):
    return compte.client.post(f"/api/prestataires/{prestataire_id}/reserver", json={
        "metier_id": metier_id, "debut": debut, "duree_minutes": duree, "lieu": "chez_client", "mode_paiement": "especes", "risques_acceptes": True})


def test_immediat_confirme_tout_de_suite(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    # Karim, électricien professionnel à 55 €/h, « ⚡ Immédiat » ; Marion réserve 2 h
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    karim_id = installer(karim, client, metiers["Électricien"], 55, immediat=True)
    marion = cliente(fabrique_compte, client)
    dispo, debut = creneau(marion, karim_id, metiers["Électricien"])
    reponse = reserver(marion, karim_id, metiers["Électricien"], debut)
    _, apres = creneau(marion, karim_id, metiers["Électricien"])
    page = client.get(f"/api/prestataires/{karim_id}").json()

    assert dispo["immediat"] is True and dispo["prix_centimes"] == 11_000 and dispo["prix_heure_centimes"] == 5_500
    assert reponse.status_code == 201, reponse.text
    assert reponse.json()["statut"] == "confirme" and reponse.json()["reponse_avant"] is None
    assert apres != debut  # le créneau est pris : il n'est plus proposé
    assert page["reservation_immediate"] is True and page["metiers"][0]["reservable"] is True
    rdv = base.execute(text("SELECT proposition_id, prix_centimes, fin - debut AS duree FROM rendez_vous WHERE id = :id"),
                       {"id": reponse.json()["rendez_vous_id"]}).one()
    assert rdv.proposition_id is None and rdv.prix_centimes == 11_000 and rdv.duree == timedelta(hours=2)
    # Le même créneau une 2e fois : refusé
    autre = cliente(fabrique_compte, client)
    deja = reserver(autre, karim_id, metiers["Électricien"], debut)
    assert deja.status_code == 409 and "plus libre" in deja.json()["detail"]


def test_sur_demande_accepter_refuser_expirer(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    karim_id = installer(karim, client, metiers["Électricien"], 55, immediat=False)
    marion = cliente(fabrique_compte, client)
    jours = creneau(marion, karim_id, metiers["Électricien"])[0]["jours"]
    une, deux, trois = jours[3]["debuts"][0], jours[4]["debuts"][0], jours[5]["debuts"][0]

    r1 = reserver(marion, karim_id, metiers["Électricien"], une).json()
    r2 = reserver(marion, karim_id, metiers["Électricien"], deux).json()
    r3 = reserver(marion, karim_id, metiers["Électricien"], trois).json()
    accepte = karim.client.post(f"/api/moi/prestataire/rendez-vous/{r1['rendez_vous_id']}/accepter")
    refuse = karim.client.post(f"/api/moi/prestataire/rendez-vous/{r2['rendez_vous_id']}/refuser", json={"motif": "Pas libre finalement"})
    # La 3e : 24 h passent sans réponse
    base.execute(text("UPDATE rendez_vous SET reponse_avant = now() - interval '1 minute' WHERE id = :id"), {"id": r3["rendez_vous_id"]})
    base.commit()
    service_rendez_vous.traiter(base, datetime.now(UTC))
    base.commit()
    statut3 = base.execute(text("SELECT statut FROM rendez_vous WHERE id = :id"), {"id": r3["rendez_vous_id"]}).scalar()
    trop_tard = karim.client.post(f"/api/moi/prestataire/rendez-vous/{r3['rendez_vous_id']}/accepter")

    assert r1["statut"] == "en_attente" and r1["reponse_avant"] is not None
    delai = datetime.fromisoformat(r1["reponse_avant"]) - datetime.now(UTC)
    assert timedelta(hours=23) < delai <= timedelta(hours=24)
    assert accepte.status_code == 200 and accepte.json()["statut"] == "confirme"
    assert refuse.status_code == 200 and refuse.json()["statut"] == "refuse"
    assert statut3 == "expire" and trop_tard.status_code == 400
    # Refusé ou expiré : le créneau redevient libre
    libres = creneau(marion, karim_id, metiers["Électricien"])[0]["jours"]
    assert deux in libres[4]["debuts"] and trois in libres[5]["debuts"]


def test_pas_reservable_sans_prix_ou_sans_agenda(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    karim_id = karim.client.get("/api/moi/prestataire").json()["id"]
    marion = cliente(fabrique_compte, client)
    sans_rien = marion.client.get(f"/api/prestataires/{karim_id}/reservation", params={"metier_id": metiers["Électricien"], "duree": 60})
    karim.client.post("/api/moi/prestataire/prix", json={"metier_id": metiers["Électricien"], "prix_centimes": 5500})
    sans_agenda = marion.client.get(f"/api/prestataires/{karim_id}/reservation", params={"metier_id": metiers["Électricien"], "duree": 60})
    page = client.get(f"/api/prestataires/{karim_id}").json()

    assert sans_rien.status_code == 404 and "écrivez-lui" in sans_rien.json()["detail"]
    assert sans_agenda.status_code == 404
    assert page["metiers"][0]["reservable"] is False
    assert page["reservation_immediate"] is False  # un nouveau prestataire commence « Sur demande »


@pytest.mark.limites_particulier  # les limites sans SIRET s'appliquent (coupées par défaut dans les tests)
def test_regles_refusees(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    # Emma, particulière, jardinière à 60 €/h : 2 h = 120 € > 100 € (limite sans SIRET) ; 1 h 30 = 90 € passe
    emma = particulier(fabrique_compte, client)
    emma.client.post("/api/moi/adresse", json={"ligne": "8 allée des Pins", "commune_id": id_commune(client, "33600", "Pessac"), "code_postal": "33600"})
    emma.client.post("/api/moi/prestataire/activite-occasionnelle")
    jardinier = id_metier(client, "Jardinier")
    emma_id = installer(emma, client, jardinier, 60, immediat=True)
    marion = cliente(fabrique_compte, client)
    _, debut = creneau(marion, emma_id, jardinier, duree=120)
    trop_cher = reserver(marion, emma_id, jardinier, debut, duree=120)
    _, debut90 = creneau(marion, emma_id, jardinier, duree=90)
    ok = reserver(marion, emma_id, jardinier, debut90, duree=90)
    soi_meme = reserver(emma, emma_id, jardinier, debut90, duree=90)
    mauvaise_duree = marion.client.get(f"/api/prestataires/{emma_id}/reservation", params={"metier_id": jardinier, "duree": 45})
    hors_agenda = reserver(marion, emma_id, jardinier, (datetime.fromisoformat(debut) .replace(hour=3)).isoformat(), duree=60)

    assert trop_cher.status_code == 400 and "100" in trop_cher.json()["detail"]
    assert ok.status_code == 201, ok.text
    assert soi_meme.status_code == 400 and "vous-même" in soi_meme.json()["detail"]
    assert mauvaise_duree.status_code == 400
    assert hors_agenda.status_code == 409
