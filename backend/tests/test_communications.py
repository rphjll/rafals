"""Communications de l'administrateur (lot 19.4, RM-NOTIFICATIONS.md § 4) : un, plusieurs, tous les clients, tous
les prestataires ; notification, e-mail ou les deux ; historique (envoyés, échecs) ; supprimer de l'historique."""

from app.services import mails
from tests.test_agenda import lea  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import dupont  # noqa: F401 (fixtures)


def envoyer(admin, **champs):
    message = {"destinataires": "plusieurs", "emails": [], "canal": "notification", "titre": "ZZTEST Maintenance",
               "texte": "Le site sera coupé dimanche de 8 h à 9 h."} | champs
    return admin.client.post("/api/admin/communications", json=message)


def test_plusieurs_comptes_par_notification(dupont, lea, fabrique_compte, mails_envoyes) -> None:
    raphael = fabrique_compte(administrateur=True)
    mails_envoyes.clear()  # (les mails de création des comptes ne comptent pas)

    reponse = envoyer(raphael, emails=[dupont.email, lea.email.upper()])

    assert reponse.status_code == 201
    ligne = reponse.json()[0]
    assert ligne["envoyes"] == 2 and ligne["echecs"] == 0 and ligne["nombre_choisis"] == 2
    assert dupont.client.get("/api/moi/notifications").json()["notifications"][0]["titre"] == "ZZTEST Maintenance"
    assert mails_envoyes == []  # notification seulement


def test_tous_les_prestataires_par_e_mail(dupont, lea, fabrique_compte, mails_envoyes) -> None:
    raphael = fabrique_compte(administrateur=True)
    mails_envoyes.clear()  # (les mails de création des comptes ne comptent pas)

    ligne = envoyer(raphael, destinataires="prestataires", canal="email").json()[0]

    envois = [m for m in mails_envoyes if m["sujet"] == "rafals : ZZTEST Maintenance"]
    destinataires = {m["a"] for m in envois}
    assert lea.email in destinataires and dupont.email not in destinataires
    assert ligne["envoyes"] == len(envois) and "Il n'est pas possible d'y répondre" in envois[0]["texte"]


def test_un_echec_d_envoi_est_compte(dupont, fabrique_compte, monkeypatch) -> None:
    raphael = fabrique_compte(administrateur=True)

    def panne(*_args) -> None:
        raise OSError("serveur d'envoi injoignable")

    monkeypatch.setattr(mails, "envoyer_mail", panne)
    ligne = envoyer(raphael, destinataires="un", emails=[dupont.email], canal="les_deux").json()[0]

    assert ligne["envoyes"] == 0 and ligne["echecs"] == 1
    assert dupont.client.get("/api/moi/notifications/non-lues").json() == {"non_lues": 1}  # la notification part


def test_adresses_inconnues_ou_mauvais_nombre(dupont, fabrique_compte) -> None:
    raphael = fabrique_compte(administrateur=True)

    inconnue = envoyer(raphael, destinataires="un", emails=["zztest-personne@example.com"])
    deux_pour_un = envoyer(raphael, destinataires="un", emails=[dupont.email, raphael.email])
    titre_court = envoyer(raphael, destinataires="un", emails=[dupont.email], titre="ok")

    assert inconnue.status_code == 400 and "zztest-personne@example.com" in inconnue.json()["detail"]
    assert deux_pour_un.status_code == 400 and titre_court.status_code == 400
    assert dupont.client.post("/api/admin/communications", json={}).status_code in (403, 422)


def test_supprimer_de_l_historique(dupont, fabrique_compte) -> None:
    raphael = fabrique_compte(administrateur=True)
    ligne = envoyer(raphael, destinataires="un", emails=[dupont.email]).json()[0]

    restant = raphael.client.post(f"/api/admin/communications/{ligne['id']}/supprimer").json()

    assert all(c["id"] != ligne["id"] for c in restant)
    assert dupont.client.get("/api/moi/notifications/non-lues").json() == {"non_lues": 1}  # reçue, elle reste
