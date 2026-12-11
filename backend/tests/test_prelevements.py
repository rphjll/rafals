"""Commission des paiements en direct, prise tout de suite sur la carte du prestataire (RM-PAIEMENTS « Lot 19.5 »,
Raphael, 11/12/2026). Stripe est simulé : aucune vraie carte."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.modeles.paiements import PrelevementCommission
from tests.test_agenda import lea  # noqa: F401 (fixture)
from tests.test_commission_directe import depuis_janvier, dette, en_especes, reste_du  # noqa: F401 (fixture)
from tests.test_devis import envoye, paul  # noqa: F401 (fixtures)
from tests.test_paiements import appels, traiter
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import dupont  # noqa: F401 (fixture)

CARTE = "/api/moi/prestataire/carte-commission"


def donner_sa_carte(prestataire, faux_stripe, fin: str = "4242"):
    assert prestataire.client.post(CARTE).json()["adresse"].startswith("https://checkout.stripe.com/")
    return prestataire.client.post(f"{CARTE}/retour", json={"session": faux_stripe.donner_sa_carte(fin)})


@pytest.fixture
def lea_avec_carte(lea, faux_stripe):  # noqa: F811
    assert donner_sa_carte(lea, faux_stripe).json()["carte"] == "Visa •••• 4242"
    return lea


def encaisser(lea, rdv: int) -> None:  # noqa: F811
    assert lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/paye", json={"moyen": "especes"}).status_code == 200


def prelevements_de(base: Session, rdv: int) -> list[PrelevementCommission]:
    base.expire_all()
    return list(base.scalars(select(PrelevementCommission).where(
        PrelevementCommission.prestataire_id == dette(base, rdv).prestataire_id).order_by(PrelevementCommission.id)))


def test_paye_en_especes_la_commission_part_tout_de_suite(lea_avec_carte, dupont, base: Session, faux_stripe) -> None:  # noqa: F811
    """50 € en espèces, [Payé…] → 2,50 € pris aussitôt sur la carte de Léa ; jamais deux fois."""
    rdv = en_especes(base, dupont, lea_avec_carte, jours=1)
    encaisser(lea_avec_carte, rdv)
    pris = list(faux_stripe.prelevements)
    traiter(base)
    traiter(base)

    assert [(p["amount"], p["off_session"], p["confirm"]) for p in pris] == [(250, True, True)]
    assert faux_stripe.prelevements == pris and reste_du(lea_avec_carte) == 0
    assert [(p.statut, p.montant_centimes) for p in prelevements_de(base, rdv)] == [("reussi", 250)]


def test_devis_paye_par_cheque(paul, dupont, envoye, faux_stripe) -> None:  # noqa: F811
    donner_sa_carte(paul, faux_stripe)
    dupont.client.post(f"/api/moi/devis/{envoye}/accepter", json={"mode_paiement": "direct"})
    reponse = paul.client.post(f"/api/moi/prestataire/devis/{envoye}/paye", json={"moyen": "cheque"})

    assert reponse.status_code == 200 and [p["amount"] for p in faux_stripe.prelevements] == [5950]  # 5 % de 1 190 €


def test_sans_clic_pris_7_jours_apres(lea_avec_carte, dupont, base: Session, faux_stripe) -> None:  # noqa: F811
    en_especes(base, dupont, lea_avec_carte, jours=8)
    traiter(base)  # noté et préparé
    avant = len(faux_stripe.prelevements)
    traiter(base)  # demandé à Stripe au passage suivant, 5 minutes après

    assert avant == 0 and [p["amount"] for p in faux_stripe.prelevements] == [250]


def test_sans_carte_du_puis_pris_des_que_la_carte_est_enregistree(lea, dupont, base: Session, faux_stripe) -> None:  # noqa: F811
    encaisser(lea, en_especes(base, dupont, lea, jours=1))
    avant = reste_du(lea)
    apres = donner_sa_carte(lea, faux_stripe).json()

    assert avant == 250 and apres["reste_du_centimes"] == 0 and [p["amount"] for p in faux_stripe.prelevements] == [250]


def test_carte_refusee_mail_puis_nouvel_essai_3_jours_apres(
        lea_avec_carte, dupont, base: Session, faux_stripe, mails_envoyes) -> None:  # noqa: F811
    rdv = en_especes(base, dupont, lea_avec_carte, jours=1)
    faux_stripe.refus = True
    encaisser(lea_avec_carte, rdv)  # le paiement du client est noté quand même
    etat = lea_avec_carte.client.get("/api/moi/prestataire/commission-directe").json()
    traiter(base, datetime.now(UTC) + timedelta(days=1))
    essais = len(prelevements_de(base, rdv))
    faux_stripe.refus = False
    for minutes in (0, 5):
        traiter(base, datetime.now(UTC) + timedelta(days=3, minutes=10 + minutes))

    assert etat["refusee"] is True and etat["reste_du_centimes"] == 250 and essais == 1
    assert [m["sujet"] for m in mails_envoyes].count("rafals : votre carte a été refusée") == 1
    assert [p.statut for p in prelevements_de(base, rdv)] == ["refuse", "reussi"] and reste_du(lea_avec_carte) == 0


def test_nouvelle_carte_apres_un_refus_prise_tout_de_suite(lea_avec_carte, dupont, base: Session, faux_stripe) -> None:  # noqa: F811
    faux_stripe.refus = True
    encaisser(lea_avec_carte, en_especes(base, dupont, lea_avec_carte, jours=1))
    faux_stripe.refus = False
    apres = donner_sa_carte(lea_avec_carte, faux_stripe, "1881").json()

    assert apres == {"ouvert": True, "carte": "Visa •••• 1881", "refusee": False, "reste_du_centimes": 0}


def test_stripe_en_panne_redemande_avec_la_meme_cle(lea_avec_carte, dupont, base: Session, faux_stripe) -> None:  # noqa: F811
    rdv = en_especes(base, dupont, lea_avec_carte, jours=1)
    faux_stripe.panne = True
    encaisser(lea_avec_carte, rdv)
    en_panne = [p.statut for p in prelevements_de(base, rdv)]
    faux_stripe.panne = False
    traiter(base)

    cles = {a["cle"] for a in appels(faux_stripe, "/v1/payment_intents") if a["methode"] == "POST"}
    assert en_panne == ["en_cours"] and len(cles) == 1 and len(faux_stripe.prelevements) == 1
    assert [p.statut for p in prelevements_de(base, rdv)] == ["reussi"]


def test_panne_de_plus_d_un_jour_on_cherche_avant_de_reprendre(lea_avec_carte, dupont, base: Session, faux_stripe) -> None:  # noqa: F811
    """Stripe avait pris l'argent, mais la réponse s'est perdue ; sa clé unique est oubliée après 24 h."""
    rdv = en_especes(base, dupont, lea_avec_carte, jours=1)
    encaisser(lea_avec_carte, rdv)
    base.execute(text("UPDATE prelevement_commission SET statut = 'en_cours', regle_le = NULL, stripe_paiement = NULL,"
                      " cree_le = now() - interval '2 days' WHERE id = :id"), {"id": prelevements_de(base, rdv)[0].id})
    base.commit()
    faux_stripe._deja.clear()
    traiter(base)

    assert len(faux_stripe.prelevements) == 1 and [p.statut for p in prelevements_de(base, rdv)] == ["reussi"]


def test_moins_de_50_centimes_attend_la_suivante(lea_avec_carte, dupont, base: Session, faux_stripe) -> None:  # noqa: F811
    """8 € → 0,40 € : le minimum de Stripe est 0,50 €. Puis 50 € → 2,90 € en une fois."""
    encaisser(lea_avec_carte, en_especes(base, dupont, lea_avec_carte, prix=800, jours=1))
    avant = (len(faux_stripe.prelevements), reste_du(lea_avec_carte))
    encaisser(lea_avec_carte, en_especes(base, dupont, lea_avec_carte, jours=2, heure=14))

    assert avant == (0, 40) and [p["amount"] for p in faux_stripe.prelevements] == [290]


def test_la_carte_d_un_autre_est_refusee(lea, paul, dupont, faux_stripe) -> None:  # noqa: F811
    lea.client.post(CARTE)
    page = faux_stripe.donner_sa_carte()
    paul.client.post(CARTE)

    assert paul.client.post(f"{CARTE}/retour", json={"session": page}).status_code == 400
    assert paul.client.post(f"{CARTE}/retour", json={"session": "cs_x/../../v1/balance"}).status_code == 400
    assert dupont.client.post(CARTE).status_code == 404  # une cliente n'a pas de commission


def test_stripe_previent_aussi_de_la_carte(lea, faux_stripe, client) -> None:  # noqa: F811
    """L'onglet a été fermé avant le retour sur rafals : le message de Stripe suffit."""
    lea.client.post(CARTE)
    page = faux_stripe.sessions[faux_stripe.donner_sa_carte()]
    reponse = faux_stripe.envoyer(client, faux_stripe.evenement("checkout.session.completed", page))

    assert reponse.json()["resultat"] == "carte enregistrée"
    assert lea.client.get("/api/moi/prestataire/commission-directe").json()["carte"] == "Visa •••• 4242"
