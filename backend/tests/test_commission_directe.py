"""Commission sur ce qui est payé en direct (espèces, chèque, virement), reprise sur les paiements par carte suivants
(RM-PAIEMENTS « Lot 19.5 », Raphael, 11/12/2026). Stripe est simulé."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.paiements import CommissionDirecte
from app.services import formules, paiements
from tests.test_absences import passe
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_paiements import appels, lea_carte, paiement, traiter  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)


@pytest.fixture(autouse=True)
def depuis_janvier(monkeypatch) -> None:
    monkeypatch.setattr(reglages, "COMMISSION_DIRECTE_DEPUIS", datetime(2026, 1, 1, tzinfo=UTC))


def en_especes(base: Session, dupont, lea, prix: int = 5000, jours: int = 8, heure: int = 10) -> int:  # noqa: F811
    """Un rendez-vous en espèces, terminé il y a `jours` jours."""
    rdv = reserver(dupont, lea, a(MARDI, heure), prix_centimes=prix).json()["id"]
    passe(base, rdv, jours)
    return rdv


def dette(base: Session, rdv_id: int) -> CommissionDirecte | None:
    base.expire_all()
    return base.scalar(select(CommissionDirecte).where(CommissionDirecte.rendez_vous_id == rdv_id))


def reste_du(lea) -> int:  # noqa: F811
    return lea.client.get("/api/moi/prestataire/commission-directe").json()["reste_du_centimes"]


def par_carte(dupont, lea, heure: int, prix: int) -> int:  # noqa: F811
    reponse = reserver(dupont, lea, a(MARDI, heure), mode_paiement="carte", prix_centimes=prix)
    assert reponse.status_code < 300, reponse.json()
    return reponse.json()["id"]


def test_especes_la_commission_est_prise_sur_le_paiement_par_carte_suivant(
        lea_carte, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    """50 € en espèces → 2,50 € dus, sans que Léa clique quoi que ce soit ; puis 100 € par carte → 5,00 € + 2,50 €."""
    rdv = en_especes(base, dupont, lea_carte)
    traiter(base)
    traiter(base)  # au passage suivant, rien de plus
    du = reste_du(lea_carte)

    carte = par_carte(dupont, lea_carte, 14, 10000)
    faux_stripe.envoyer(client, faux_stripe.payer())
    p = paiement(base, carte)

    assert dette(base, rdv).commission_centimes == 250 and du == 250
    assert (p.commission_centimes, p.commission_directe_centimes) == (500, 250) and reste_du(lea_carte) == 0
    page = appels(faux_stripe, "/v1/checkout/sessions")[-1]["donnees"]
    assert page["payment_intent_data"]["application_fee_amount"] == 750
    assert paiements.net(p) == 10000 - 750 - (p.frais_stripe_centimes or 0)
    vu = lea_carte.client.get("/api/moi/prestataire/paiements").json()[0]
    assert (vu["commission_centimes"], vu["commission_directe_centimes"]) == (750, 250)


def test_note_paye_due_tout_de_suite_sinon_7_jours_apres(lea, dupont, base: Session) -> None:  # noqa: F811
    attend = en_especes(base, dupont, lea, jours=3)
    note = en_especes(base, dupont, lea, jours=2, heure=14)
    lea.client.post(f"/api/moi/prestataire/rendez-vous/{note}/paye", json={"moyen": "especes"})
    traiter(base)

    assert dette(base, attend) is None and dette(base, note).commission_centimes == 250


def test_jamais_plus_de_la_moitie_d_un_paiement(lea_carte, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    """50,00 € dus, paiement de 40 € : 20 € au plus pour rafals (2 € + 18 €) ; 32 € restent dus."""
    en_especes(base, dupont, lea_carte, prix=100000)
    traiter(base)
    carte = par_carte(dupont, lea_carte, 14, 4000)

    p = paiement(base, carte)
    assert (p.commission_centimes, p.commission_directe_centimes) == (200, 1800) and reste_du(lea_carte) == 3200


def test_paiement_rembourse_ou_abandonne_la_commission_redevient_due(
        lea_carte, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    en_especes(base, dupont, lea_carte)
    traiter(base)
    abandonne = par_carte(dupont, lea_carte, 14, 5000)
    pendant = reste_du(lea_carte)
    traiter(base, datetime.now(UTC) + timedelta(hours=1))
    apres_abandon = reste_du(lea_carte)
    rembourse = par_carte(dupont, lea_carte, 16, 5000)
    faux_stripe.envoyer(client, faux_stripe.payer())
    assert dupont.client.post(f"/api/moi/rendez-vous/{rembourse}/annuler").status_code == 200
    traiter(base)

    assert paiement(base, abandonne).statut == "abandonne" and (pendant, apres_abandon) == (0, 250)
    assert paiement(base, rembourse).statut == "rembourse" and reste_du(lea_carte) == 250
    assert appels(faux_stripe, "/v1/application_fees")


def test_absence_signalee_aucune_commission(lea, dupont, base: Session) -> None:  # noqa: F811
    rdv = en_especes(base, dupont, lea, jours=2)
    assert lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/absent").status_code == 200
    traiter(base, datetime.now(UTC) + timedelta(days=30))

    assert dette(base, rdv) is None


def test_gratuit_zero_et_jamais_reclame_plus_tard(lea, dupont, base: Session, monkeypatch) -> None:  # noqa: F811
    rdv = en_especes(base, dupont, lea)
    with monkeypatch.context() as en_gratuit:  # (les tests mettent tout le monde en prémium, conftest.py)
        en_gratuit.setattr(formules, "a_le_premium", lambda _prestataire, _maintenant: False)
        traiter(base)
    traiter(base)  # Léa est passée en prémium entre-temps

    assert dette(base, rdv).commission_centimes == 0 and reste_du(lea) == 0


def test_rien_pour_avant_la_date_de_depart(lea, dupont, base: Session, monkeypatch) -> None:  # noqa: F811
    rdv = en_especes(base, dupont, lea)
    monkeypatch.setattr(reglages, "COMMISSION_DIRECTE_DEPUIS", datetime.now(UTC))
    traiter(base)

    assert dette(base, rdv) is None


def test_reste_du_reserve_au_prestataire(dupont) -> None:  # noqa: F811
    assert dupont.client.get("/api/moi/prestataire/commission-directe").status_code == 404
