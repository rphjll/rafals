"""Écrans d'administration du lot 19.17 (RM-ADMINISTRATION.md « Espaces de l'administrateur ») : journal, retours,
réservations en lecture ; suspension d'un compte décidée par l'administrateur."""

from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)
from tests.test_retours import envoyer


def test_reserve_aux_administrateurs(dupont) -> None:
    for adresse in ("/api/admin/journal", "/api/admin/retours", "/api/admin/rendez-vous"):
        assert dupont.client.get(adresse).status_code == 403
    assert dupont.client.post(f"/api/admin/comptes/{dupont.id}/suspendre", json={"motif": "Essai ZZTEST"}).status_code == 403


def test_journal_cherche_par_e_mail_de_l_auteur(dupont, lea, fabrique_compte) -> None:
    assert reserver(dupont, lea, a(MARDI, 10)).status_code == 201
    raphael = fabrique_compte(administrateur=True)

    page = raphael.client.get("/api/admin/journal", params={"recherche": dupont.email}).json()

    assert page["total"] >= 1 and page["par_page"] == 50
    assert all(ligne["auteur"] != "rafals" for ligne in page["lignes"])
    assert any(ligne["table_cible"] == "rendez_vous" for ligne in page["lignes"])


def test_retours_et_reservations_lisibles(dupont, lea, fabrique_compte) -> None:
    assert envoyer(dupont, texte="ZZTEST le bouton ne répond pas").status_code == 201
    rdv = reserver(dupont, lea, a(MARDI, 11)).json()
    raphael = fabrique_compte(administrateur=True)

    retour = raphael.client.get("/api/admin/retours").json()["lignes"][0]
    trouves = raphael.client.get("/api/admin/rendez-vous", params={"recherche": str(rdv["id"])}).json()

    assert retour["texte"] == "ZZTEST le bouton ne répond pas" and retour["email"] == dupont.email
    assert trouves["total"] == 1 and trouves["lignes"][0]["client_email"] == dupont.email


def test_l_administrateur_suspend_puis_leve(dupont, fabrique_compte, mails_envoyes) -> None:
    raphael = fabrique_compte(administrateur=True)
    chemin = f"/api/admin/comptes/{dupont.id}/suspendre"

    court = raphael.client.post(chemin, json={"motif": "non"})
    soi_meme = raphael.client.post(f"/api/admin/comptes/{raphael.id}/suspendre", json={"motif": "Essai ZZTEST"})
    fait = raphael.client.post(chemin, json={"motif": "Insultes répétées ZZTEST"})

    assert court.status_code == 400 and soi_meme.status_code == 400
    assert fait.status_code == 200 and fait.json()["suspension"] == "confirmee"
    assert "suspendu" in dupont.client.get("/api/moi").json()["suspension"]
    assert any(m["a"] == dupont.email and "Insultes répétées ZZTEST" in m["texte"] for m in mails_envoyes)
    assert raphael.client.post(chemin, json={"motif": "Encore ZZTEST"}).status_code == 400  # déjà suspendu

    assert raphael.client.post(f"/api/admin/suspensions/{dupont.id}/lever").status_code == 200
    assert dupont.client.get("/api/moi").json()["suspension"] is None
