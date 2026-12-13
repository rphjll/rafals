"""Relier son compte Stripe à rafals (RM-PAIEMENTS.md § N17, demande de Raphael du 13/12/2026 : « quand il crée le compte,
ça s'associe automatiquement »). Stripe est simulé (conftest.py) : aucun compte réel."""

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import config
from app.services import stripe_api
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_paiements import appels, lea_carte, paiement, paye, traiter  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)

ADRESSE = "/api/moi/prestataire/paiement-carte"


def relier(compte):
    return compte.client.post(ADRESSE, json={"mandat": True})


def etat(compte) -> dict:
    return compte.client.get(ADRESSE).json()


def compte_stripe(base: Session, compte) -> str | None:
    base.expire_all()
    return base.execute(text("SELECT stripe_compte FROM prestataire WHERE compte_id = :id"), {"id": compte.id}).scalar_one()


def test_sans_compte_stripe_de_rafals_rien_n_est_ouvert(lea, monkeypatch) -> None:  # noqa: F811
    """Aujourd'hui : Raphael n'a pas encore de compte Stripe. L'écran explique, le serveur refuse, rien n'est créé."""
    monkeypatch.setattr(config, "STRIPE_CLE_SECRETE", "")
    monkeypatch.setattr(stripe_api, "appeler", lambda *a, **k: pytest.fail("rafals a appelé Stripe sans clé"))
    vu, reponse = etat(lea), relier(lea)

    assert (vu["ouvert"], vu["etape"], vu["compte_cree"]) == (False, "a_activer", False)
    assert reponse.status_code == 400 and "pas encore ouvert" in reponse.json()["detail"]


def test_le_compte_est_relie_des_sa_creation(lea, base: Session, faux_stripe) -> None:  # noqa: F811
    reponse = relier(lea)
    lien = appels(faux_stripe, "/v1/account_links")[0]["donnees"]

    assert reponse.status_code == 200 and compte_stripe(base, lea) == list(faux_stripe.comptes)[-1] == lien["account"]
    assert lien["return_url"].endswith("/profil?onglet=activite&stripe=retour")
    assert lien["refresh_url"].endswith("/profil?onglet=activite&stripe=recommencer")


def test_reprendre_ne_cree_pas_un_deuxieme_compte(lea, base: Session, faux_stripe) -> None:  # noqa: F811
    relier(lea)
    premier = compte_stripe(base, lea)
    relier(lea)

    assert compte_stripe(base, lea) == premier
    assert len([c for c in appels(faux_stripe, "/v1/accounts") if c["methode"] == "POST"]) == 1


def test_la_page_de_stripe_en_panne_le_compte_reste_relie(lea, base: Session, faux_stripe, monkeypatch) -> None:  # noqa: F811
    """Le compte est créé, puis Stripe tombe en panne : il n'est pas perdu, le prestataire reprend où il en était."""
    normal = stripe_api.appeler

    def en_panne(methode, chemin, *args, **kw):
        if chemin == "/v1/account_links":
            raise stripe_api.StripeIndisponible("panne")
        return normal(methode, chemin, *args, **kw)

    monkeypatch.setattr(stripe_api, "appeler", en_panne)
    rate = relier(lea)
    relie = compte_stripe(base, lea)
    monkeypatch.setattr(stripe_api, "appeler", normal)

    assert rate.status_code >= 400 and relie is not None
    assert relier(lea).status_code == 200 and compte_stripe(base, lea) == relie


@pytest.mark.parametrize(("chez_stripe", "attendu"), [
    ({}, "a_finir"),
    ({"details_submitted": True, "requirements": {"currently_due": [], "pending_verification": ["individual.verification.document"]}}, "verification"),
    ({"details_submitted": True, "requirements": {"currently_due": ["individual.verification.document"]}}, "piece_demandee"),
    ({"details_submitted": True, "charges_enabled": True, "requirements": {"currently_due": ["external_account"]}}, "piece_demandee"),
    ({"details_submitted": True, "requirements": {"disabled_reason": "rejected.fraud"}}, "refuse"),
    ({"details_submitted": True, "charges_enabled": True, "payouts_enabled": True}, "pret"),
])
def test_l_ecran_dit_ou_en_est_le_compte(chez_stripe, attendu, lea, faux_stripe) -> None:  # noqa: F811
    relier(lea)
    faux_stripe.comptes[list(faux_stripe.comptes)[-1]].update(chez_stripe)

    vu = etat(lea)
    assert (vu["etape"], vu["pret"]) == (attendu, attendu == "pret")


def test_stripe_en_panne_un_compte_pret_le_reste(lea_carte, faux_stripe) -> None:  # noqa: F811
    faux_stripe.panne = True
    assert etat(lea_carte)["etape"] == "pret"


def test_liaison_coupee_il_est_prevenu_et_peut_en_relier_un_autre(lea_carte, base: Session, faux_stripe, client, mails_envoyes) -> None:  # noqa: F811
    ancien = lea_carte.compte_stripe
    assert faux_stripe.envoyer(client, faux_stripe.delier(ancien)).json()["resultat"] == "compte délié"
    faux_stripe.envoyer(client, faux_stripe.delier(ancien))  # reçu deux fois : un seul mail
    vu = etat(lea_carte)
    relier(lea_carte)

    assert (vu["etape"], vu["pret"]) == ("a_activer", False)
    assert len([m for m in mails_envoyes if m["a"] == lea_carte.email and "n'est plus relié" in m["sujet"]]) == 1
    assert compte_stripe(base, lea_carte) not in (None, ancien)


def test_apres_un_changement_de_compte_l_ancien_paiement_est_rendu_par_l_ancien_compte(
        paye, lea_carte, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    ancien = lea_carte.compte_stripe
    faux_stripe.envoyer(client, faux_stripe.delier(ancien))
    relier(lea_carte)
    dupont.client.post(f"/api/moi/rendez-vous/{paye}/annuler")
    traiter(base)

    assert paiement(base, paye).statut == "rembourse"
    assert [c["compte"] for c in appels(faux_stripe, "/v1/refunds")] == [ancien]


def test_sans_compte_relie_stripe_n_est_jamais_appele_sur_le_compte_de_rafals(
        paye, lea_carte, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    """Sans compte précisé, la demande partirait sur le compte de rafals : un versement viderait l'argent de rafals."""
    faux_stripe.envoyer(client, faux_stripe.delier(lea_carte.compte_stripe))
    base.execute(text("UPDATE paiement SET stripe_compte = NULL WHERE rendez_vous_id = :id"), {"id": paye})
    base.commit()
    faux_stripe.appels.clear()
    dupont.client.post(f"/api/moi/rendez-vous/{paye}/annuler")
    traiter(base)

    sans_compte = [c for c in faux_stripe.appels if c["chemin"] in ("/v1/refunds", "/v1/payouts", "/v1/balance") and not c["compte"]]
    assert sans_compte == [] and paiement(base, paye).statut == "paye"
