"""Lot 18.2 (décision de Raphael du 03/12/2026 ; services/signalements.py) : un compte signalé par 5 personnes
différentes → chaque administrateur est prévenu (notification et mail) ; rien n'est suspendu tout seul. L'administrateur
peut suspendre la personne visée, client ou prestataire, depuis le signalement."""

from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)

TITRE = "Compte signalé plusieurs fois"


def alertes(compte) -> list[dict]:
    return [n for n in compte.client.get("/api/moi/notifications").json()["notifications"] if n["titre"] == TITRE]


def signaler(compte, prestataire_id: int):
    return compte.client.post("/api/signalements", json={"prestataire_id": prestataire_id, "motif": "ZZTEST Photos volées sur un autre site"})


def test_alerte_a_5_personnes_differentes_puis_suspension(fabrique_prestataire, fabrique_compte, mails_envoyes) -> None:  # noqa: F811
    admin = fabrique_compte(administrateur=True)
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    karim_id = karim.client.get("/api/moi/prestataire").json()["id"]
    clients = [fabrique_compte() for _ in range(5)]

    for client in clients[:4]:
        assert signaler(client, karim_id).status_code == 201
    assert signaler(clients[0], karim_id).status_code == 400  # la même personne ne compte qu'une fois
    assert alertes(admin) == []

    assert signaler(clients[4], karim_id).status_code == 201
    assert len(alertes(admin)) == 1 and "5 personnes différentes" in alertes(admin)[0]["texte"]
    assert any(m["a"] == admin.email and "signalé plusieurs fois" in m["sujet"] for m in mails_envoyes)
    assert karim.client.get("/api/moi").json()["suspension"] is None  # rien de suspendu tout seul

    liste = [s for s in admin.client.get("/api/admin/signalements").json() if s["prestataire_id"] == karim_id]
    assert len(liste) == 5 and all(s["signale_par"] == 5 for s in liste)

    suspendu = admin.client.post(f"/api/admin/signalements/{liste[0]['id']}",
                                 json={"action": "suspendre_compte", "decision": "ZZTEST Faux profil signalé 5 fois"})
    assert suspendu.status_code == 200, suspendu.text
    assert karim.client.get("/api/moi").json()["suspension"]
    assert all(s["vise_suspendu"] for s in admin.client.get("/api/admin/signalements").json() if s["prestataire_id"] == karim_id)


def test_suspendre_un_client_depuis_une_conversation_signalee(fabrique_prestataire, fabrique_compte) -> None:  # noqa: F811
    # Karim signale la conversation de Paul : c'est Paul, client, qui est visé ; l'administrateur peut le suspendre
    admin = fabrique_compte(administrateur=True)
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    karim_id = karim.client.get("/api/moi/prestataire").json()["id"]
    paul = fabrique_compte()
    conversation = paul.client.post("/api/conversations", json={"prestataire_id": karim_id}).json()["id"]
    assert karim.client.post(f"/api/conversations/{conversation}/signaler", json={"motif": "ZZTEST Il m'insulte dans chaque message"}).status_code == 201

    signalement = next(s for s in admin.client.get("/api/admin/signalements").json() if s["conversation_id"] == conversation)
    assert signalement["prestataire_id"] is None and signalement["signale_par"] == 1
    reponse = admin.client.post(f"/api/admin/signalements/{signalement['id']}",
                                json={"action": "suspendre_compte", "decision": "ZZTEST Insultes répétées"})

    assert reponse.status_code == 200, reponse.text
    assert paul.client.get("/api/moi").json()["suspension"]
