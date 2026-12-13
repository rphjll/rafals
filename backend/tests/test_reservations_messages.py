"""Réservations dans « Messages » (demande de Raphael du 11/12/2026 ; rendez_vous.ecrire_dans_la_conversation,
reservations.de_la_conversation, GET /api/conversations/{id}/reservations) : une réservation directe crée la
conversation, y écrit une ligne et y montre sa carte ; accepter et refuser y écrivent aussi."""

from sqlalchemy.orm import Session

from tests.test_prestataires import fabrique_prestataire, id_commune, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_reservations import cliente, creneau, installer, reserver


def lignes(compte, conversation_id: int) -> list[str]:
    fil = compte.client.get(f"/api/conversations/{conversation_id}")
    assert fil.status_code == 200, fil.text
    return [m["texte"] for m in fil.json()["messages"] if m["genre"] == "information"]


def cartes(compte, conversation_id: int) -> list[dict]:
    reponse = compte.client.get(f"/api/conversations/{conversation_id}/reservations")
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def test_sur_demande_dans_messages_puis_acceptee(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    # Marion réserve Karim (Sur demande) sans lui avoir jamais écrit : la conversation naît avec la réservation
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    karim_id = installer(karim, client, metiers["Électricien"], 55, immediat=False)
    marion = cliente(fabrique_compte, client)
    _, debut = creneau(marion, karim_id, metiers["Électricien"])
    reponse = reserver(marion, karim_id, metiers["Électricien"], debut)
    assert reponse.status_code == 201, reponse.text
    conversation_id = reponse.json()["conversation_id"]

    assert conversation_id is not None
    assert any(c["id"] == conversation_id for c in karim.client.get("/api/moi/conversations").json())
    assert lignes(karim, conversation_id)[-1].startswith("Réservation demandée : Électricien,")
    carte = cartes(karim, conversation_id)[0]
    assert carte["statut"] == "en_attente" and carte["prix_centimes"] == 11_000 and carte["reponse_avant"] is not None
    assert cartes(marion, conversation_id)[0]["id"] == carte["id"]  # les deux voient la même carte

    # Karim accepte depuis la carte de la conversation
    assert karim.client.post(f"/api/moi/prestataire/rendez-vous/{carte['id']}/accepter").status_code == 200
    assert cartes(marion, conversation_id)[0]["statut"] == "confirme"
    assert lignes(marion, conversation_id)[-1].startswith("Réservation acceptée : Électricien,")


def test_refusee_avec_motif(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    karim_id = installer(karim, client, metiers["Électricien"], 55, immediat=False)
    marion = cliente(fabrique_compte, client)
    _, debut = creneau(marion, karim_id, metiers["Électricien"])
    reponse = reserver(marion, karim_id, metiers["Électricien"], debut)
    conversation_id, rdv_id = reponse.json()["conversation_id"], reponse.json()["rendez_vous_id"]

    refus = karim.client.post(f"/api/moi/prestataire/rendez-vous/{rdv_id}/refuser", json={"motif": "Déjà pris ce jour-là"})

    assert refus.status_code == 200, refus.text
    assert cartes(marion, conversation_id)[0]["statut"] == "refuse"
    assert "« Déjà pris ce jour-là »" in lignes(marion, conversation_id)[-1]


def test_une_conversation_d_un_autre_est_refusee(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    # Paul n'est ni le client ni le prestataire : il ne voit pas les réservations de cette conversation
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    karim_id = installer(karim, client, metiers["Électricien"], 55, immediat=False)
    marion = cliente(fabrique_compte, client)
    _, debut = creneau(marion, karim_id, metiers["Électricien"])
    conversation_id = reserver(marion, karim_id, metiers["Électricien"], debut).json()["conversation_id"]
    paul = fabrique_compte()

    assert paul.client.get(f"/api/conversations/{conversation_id}/reservations").status_code == 404
