"""Onglet « Notifications » (lot 19.3, RM-NOTIFICATIONS.md § 2 et § 3) : non lues d'abord, tout marquer comme lu,
supprimer une ou toutes ; clients prévenus quand le rendez-vous est annulé parce que le prestataire est suspendu."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.services import boite_notifications
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_messagerie import commencer, ecrire
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)


def miennes(compte) -> dict:
    return compte.client.get("/api/moi/notifications").json()


def test_non_lues_d_abord_puis_tout_lire_et_supprimer(dupont, base: Session) -> None:
    maintenant = datetime.now(UTC)
    for numero in (1, 2, 3):
        boite_notifications.ajouter(base, dupont.id, f"ZZTEST n° {numero}", "Texte d'essai", None, maintenant)
    base.commit()
    premiere = miennes(dupont)["notifications"][-1]  # la plus ancienne

    apres_clic = dupont.client.post(f"/api/moi/notifications/{premiere['id']}/lue").json()
    assert apres_clic["non_lues"] == 2 and apres_clic["notifications"][-1]["lue"] is True  # les lues en dernier

    assert dupont.client.post("/api/moi/notifications/tout-lire").json()["non_lues"] == 0
    restantes = dupont.client.post(f"/api/moi/notifications/{premiere['id']}/supprimer").json()["notifications"]
    assert len(restantes) == 2
    assert dupont.client.post("/api/moi/notifications/tout-supprimer").json()["notifications"] == []


def test_on_ne_touche_pas_aux_notifications_des_autres(dupont, fabrique_compte, base: Session) -> None:
    notification = boite_notifications.ajouter(base, dupont.id, "ZZTEST à moi", "Texte", None, datetime.now(UTC))
    base.commit()
    autre = fabrique_compte()

    assert autre.client.post(f"/api/moi/notifications/{notification.id}/supprimer").status_code == 404
    assert autre.client.get("/api/moi/notifications/non-lues").json() == {"non_lues": 0}


def test_prestataire_suspendu_ses_clients_sont_prevenus(lea, dupont) -> None:
    assert reserver(dupont, lea, a(MARDI, 10)).status_code == 201
    conversation = commencer(dupont, lea)
    ecrire(dupont, conversation["id"], "Bonjour")
    ecrire(lea, conversation["id"], "Je vais vous tuer")

    cliente = miennes(dupont)
    prestataire = miennes(lea)

    assert cliente["non_lues"] == 1 and cliente["notifications"][0]["titre"] == "Rendez-vous annulé"
    assert prestataire["notifications"][0]["titre"] == "Compte en attente de vérification"
