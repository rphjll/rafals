"""rafals gratuit et rafals prémium (RM-PAIEMENTS.md § N15, décisions de Raphael du 08/12/2026)."""

from datetime import UTC, date, datetime

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import config
from app.services import formules
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)

pytestmark = pytest.mark.formule_reelle

PROFIL = "/api/moi/prestataire"


def profil(compte) -> dict:
    reponse = compte.client.get(PROFIL)
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def choisir(compte, formule: str) -> dict:
    reponse = compte.client.post(f"{PROFIL}/formule", json={"formule": formule})
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def refuse_en_gratuit(reponse) -> None:
    assert reponse.status_code == 403, reponse.text
    assert reponse.json()["detail"] == formules.MESSAGE_PREMIUM


def test_premier_du_mois_suivant() -> None:
    assert formules.premier_du_mois_suivant(date(2027, 4, 20)) == date(2027, 5, 1)
    assert formules.premier_du_mois_suivant(date(2027, 12, 15)) == date(2028, 1, 1)


def test_un_nouveau_prestataire_commence_en_gratuit(fabrique_prestataire) -> None:  # noqa: F811
    lea = fabrique_prestataire()
    vu = profil(lea)
    assert (vu["formule"], vu["premium"], vu["premium_ouvert"], vu["retour_gratuit_le"]) == ("gratuit", False, True, None)


def test_les_fonctions_premium_sont_refusees_en_gratuit(fabrique_prestataire) -> None:  # noqa: F811
    lea = fabrique_prestataire()
    refuse_en_gratuit(lea.client.get(f"{PROFIL}/carte-de-visite"))
    refuse_en_gratuit(lea.client.get(f"{PROFIL}/clients"))
    refuse_en_gratuit(lea.client.get(f"{PROFIL}/encaisse-ailleurs"))
    refuse_en_gratuit(lea.client.post(f"{PROFIL}/urssaf/estimation", json={"ailleurs_centimes": 0}))
    # « ⚡ Immédiat » : refusé ; « Sur demande » reste possible
    refuse_en_gratuit(lea.client.post(f"{PROFIL}/rendez-vous/reglages",
                                      json={"annulation_delai_heures": 24, "confirmation_automatique": True}))
    assert lea.client.post(f"{PROFIL}/rendez-vous/reglages",
                           json={"annulation_delai_heures": 48, "confirmation_automatique": False}).status_code == 200
    # Ce qui fait le travail reste ouvert : profil, agenda
    assert lea.client.get("/api/moi/agenda").status_code == 200


def test_passer_en_premium_compte_tout_de_suite(fabrique_prestataire) -> None:  # noqa: F811
    karim = fabrique_prestataire()
    vu = choisir(karim, "premium")
    assert (vu["formule"], vu["premium"], vu["retour_gratuit_le"]) == ("premium", True, None)
    assert karim.client.get(f"{PROFIL}/clients").status_code == 200
    assert karim.client.get(f"{PROFIL}/carte-de-visite").status_code == 200
    # La page publique le dit (bouton de devis, pastille ⚡…)
    assert karim.client.get(f"/api/prestataires/{vu['id']}").json()["premium"] is True


def test_revenir_au_gratuit_le_premier_du_mois_suivant(fabrique_prestataire, base: Session) -> None:  # noqa: F811
    karim = fabrique_prestataire()
    choisir(karim, "premium")
    vu = choisir(karim, "gratuit")
    attendu = formules.premier_du_mois_suivant(formules.aujourd_hui(datetime.now(UTC)))
    # Encore prémium jusqu'à la fin du mois
    assert (vu["formule"], vu["premium"], vu["retour_gratuit_le"]) == ("premium", True, attendu.isoformat())
    # Changer d'avis avant le 1er : le retour est annulé
    assert choisir(karim, "premium")["retour_gratuit_le"] is None
    choisir(karim, "gratuit")

    # Le 1er du mois suivant, la tâche du serveur enregistre le retour
    le_premier = datetime(attendu.year, attendu.month, 1, 12, tzinfo=UTC)
    assert formules.appliquer_retours(base, le_premier) >= 1
    base.commit()
    ligne = base.execute(text("SELECT formule, retour_gratuit_le FROM prestataire WHERE compte_id = :id"), {"id": karim.id}).one()
    assert (ligne.formule, ligne.retour_gratuit_le) == ("gratuit", None)
    assert profil(karim)["premium"] is False
    refuse_en_gratuit(karim.client.get(f"{PROFIL}/clients"))


def test_premium_ferme_tout_le_monde_en_gratuit(fabrique_prestataire, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    karim = fabrique_prestataire()
    choisir(karim, "premium")
    monkeypatch.setattr(config, "PREMIUM_OUVERT", False)
    vu = profil(karim)
    assert (vu["premium"], vu["premium_ouvert"]) == (False, False)
    ferme = karim.client.get(f"{PROFIL}/clients")  # on ne propose pas « Ma formule » : personne ne peut encore y passer
    assert (ferme.status_code, ferme.json()["detail"]) == (403, "Cette fonction ouvre bientôt.")
    lea = fabrique_prestataire()
    refus = lea.client.post(f"{PROFIL}/formule", json={"formule": "premium"})
    assert refus.status_code == 409
    assert refus.json()["detail"] == "rafals prémium n'est pas encore ouvert."


def test_commission_de_5_pourcent_seulement_en_premium() -> None:
    """Raphael, 08/12/2026 : « dans le gratuit, il n'y a plus de commission […] dans le payant, je toucherai les 5 % »."""
    from app.modeles.prestataires import Prestataire
    from app.services import paiements

    moment = datetime(2027, 1, 15, 12, tzinfo=UTC)
    assert paiements.commission(10000, Prestataire(formule="gratuit"), moment) == 0  # Léa reçoit 100 €
    assert paiements.commission(10000, Prestataire(formule="premium"), moment) == 500  # rafals garde 5 €
    # Retour au gratuit arrivé : plus rien
    assert paiements.commission(10000, Prestataire(formule="premium", retour_gratuit_le=date(2027, 1, 1)), moment) == 0


def test_creer_son_auto_entreprise_est_premium(fabrique_prestataire) -> None:  # noqa: F811
    """Raphael, 08/12/2026 : « mon auto entreprise on peut la créer que avec […] le premium »."""
    lea = fabrique_prestataire()
    situation = lea.client.get("/api/moi/creation-entreprise").json()
    assert (situation["peut_commencer"], situation["premium_requis"], situation["raison"]) == (False, True, formules.MESSAGE_PREMIUM)
    refus = lea.client.post("/api/moi/creation-entreprise")
    assert refus.status_code == 400 and refus.json()["detail"] == formules.MESSAGE_PREMIUM
    choisir(lea, "premium")
    assert lea.client.get("/api/moi/creation-entreprise").json()["peut_commencer"] is True


def test_recu_apres_commission_comme_le_serveur() -> None:
    """L'écran écrit « Vous recevrez 99,75 € » pour 105 € : même arrondi que paiements.commission."""
    from app.modeles.prestataires import Prestataire
    from app.services import paiements

    karim, moment = Prestataire(formule="premium"), datetime(2027, 1, 15, 12, tzinfo=UTC)
    assert 10500 - paiements.commission(10500, karim, moment) == 9975
    assert 10526 - paiements.commission(10526, karim, moment) == 10000  # 105,26 € → 100,00 € pile


def test_premium_ferme_auto_entreprise_sans_parler_de_premium(fabrique_prestataire, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """Raphael, 13/12/2026 : prémium fermé, aucun cadenas prémium (RM-PAIEMENTS N19) ; le guide reste proposé."""
    monkeypatch.setattr(config, "PREMIUM_OUVERT", False)
    situation = fabrique_prestataire().client.get("/api/moi/creation-entreprise").json()
    assert (situation["peut_commencer"], situation["premium_requis"], situation["premium_ouvert"]) == (False, True, False)
    assert "arrive bientôt" in situation["raison"] and "prémium" not in situation["raison"]
