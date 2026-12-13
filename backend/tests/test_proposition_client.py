"""Proposition libre du client (décision de Raphael du 11/12/2026, services/reservations.reserver avec
prix_propose_centimes ; [Proposer un rendez-vous…] dans « Messages ») : le client choisit le jour, l'heure et son prix,
même si le prestataire n'a ni prix de l'heure ni horaires ; c'est toujours « à accepter », même en ⚡ Immédiat.
Et le rappel de « Mon profil » : ses métiers sans horaires (absents de Trouver)."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from tests.test_prestataires import fabrique_prestataire, id_commune, metiers, ouvrir_horaires, siret_verifie  # noqa: F401 (fixtures)
from tests.test_reservations import cliente

PARIS = ZoneInfo("Europe/Paris")


def demain_a(heure: int) -> str:
    """Demain à « heure » h, heure de Paris, sans fuseau (comme l'écran l'envoie), ex. « 2026-12-12T15:00:00 »."""
    jour = datetime.now(PARIS).date() + timedelta(days=1)
    return datetime(jour.year, jour.month, jour.day, heure).isoformat()


def proposer(compte, prestataire_id: int, metier_id: int, debut: str, prix_centimes: int, duree: int = 60):
    return compte.client.post(f"/api/prestataires/{prestataire_id}/reserver", json={
        "metier_id": metier_id, "debut": debut, "duree_minutes": duree, "lieu": "chez_client", "mode_paiement": "especes",
        "risques_acceptes": True, "prix_propose_centimes": prix_centimes})


def immediat(compte) -> int:
    """Karim en ⚡ Immédiat, sans prix de l'heure ni horaires ; rend son numéro de prestataire."""
    reglage = compte.client.post("/api/moi/prestataire/rendez-vous/reglages", json={"annulation_delai_heures": 24, "confirmation_automatique": True})
    assert reglage.status_code == 200, reglage.text
    return compte.client.get("/api/moi/prestataire").json()["id"]


def test_sans_prix_ni_horaires_le_client_propose_son_prix(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    # Marion propose à Karim (Électricien, aucun prix, aucun horaire) : demain 15 h, 1 h, 40 €
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    karim_id = immediat(karim)
    marion = cliente(fabrique_compte, client)

    reponse = proposer(marion, karim_id, metiers["Électricien"], demain_a(15), 4000)

    assert reponse.status_code == 201, reponse.text
    rdv_id = reponse.json()["rendez_vous_id"]
    carte = marion.client.get(f"/api/conversations/{reponse.json()['conversation_id']}/reservations").json()[0]
    assert carte["id"] == rdv_id and carte["prix_centimes"] == 4000
    assert carte["statut"] == "en_attente"  # même en ⚡ Immédiat : Karim doit accepter le prix de Marion

    # Karim accepte : la même heure n'est plus libre pour Paul
    assert karim.client.post(f"/api/moi/prestataire/rendez-vous/{rdv_id}/accepter").status_code == 200
    paul = cliente(fabrique_compte, client)
    deja_pris = proposer(paul, karim_id, metiers["Électricien"], demain_a(15), 5000)
    assert deja_pris.status_code == 409, deja_pris.text


def test_propositions_refusees(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    karim_id = immediat(karim)
    marion = cliente(fabrique_compte, client)
    dans_30_minutes = (datetime.now(PARIS) + timedelta(minutes=30)).replace(tzinfo=None, microsecond=0).isoformat()

    trop_tot = proposer(marion, karim_id, metiers["Électricien"], dans_30_minutes, 4000)
    trop_bas = proposer(marion, karim_id, metiers["Électricien"], demain_a(15), 50)
    autre_metier = proposer(marion, karim_id, metiers["Plombier"], demain_a(15), 4000)

    assert trop_tot.status_code == 400 and "1 h" in trop_tot.json()["detail"]
    assert trop_bas.status_code == 400 and "entre 1 €" in trop_bas.json()["detail"]
    assert autre_metier.status_code == 400 and "ne propose pas ce métier" in autre_metier.json()["detail"]


def test_rappel_metiers_sans_horaires(fabrique_prestataire, base: Session, metiers) -> None:  # noqa: F811
    # Karim sans horaires : « Mon profil » lui rappelle qu'il est absent de Trouver ; avec ses horaires, plus de rappel
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)

    avant = karim.client.get("/api/moi/prestataire").json()["metiers_sans_horaires"]
    ouvrir_horaires(karim, [metiers["Électricien"]])
    apres = karim.client.get("/api/moi/prestataire").json()["metiers_sans_horaires"]

    assert [m["nom"] for m in avant] == ["Électricien"]
    assert apres == []
