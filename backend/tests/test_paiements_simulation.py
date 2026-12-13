"""Simulation de paiements par carte (demande de Raphael du 13/12/2026 : « simuler un payement par carte […] meme plusieurs
pour voir si il peut y avoir un probleme par exemple une facture non automatique »). Les cas ordinaires, puis les pannes :
message de Stripe reçu deux fois, en retard ou perdu, mail ou facture qui plante. Stripe est simulé (conftest.py)."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from time import sleep

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeles.factures import Facture
from app.services import factures, mails, paiements
from tests.test_absences import passe
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_devis import au_debut_des_travaux, demander, envoyer, etat, paul, paul_carte  # noqa: F401 (fixtures)
from tests.test_paiements import appels, lea_carte, paiement, plus_tard, traiter  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, id_commune, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver, statut  # noqa: F401 (fixtures)

VRAI_ENVOI = mails.envoyer_mail  # (avant que les tests ne le remplacent)


def ventes(base: Session, rdv_id: int) -> list[Facture]:
    base.expire_all()
    return list(base.scalars(select(Facture).where(Facture.rendez_vous_id == rdv_id, Facture.sorte == "vente")))


def confirmations(mails_envoyes, compte) -> int:
    return len([m for m in mails_envoyes if m["a"] == compte.email and "confirmé" in m["sujet"]])


@pytest.fixture
def solde_a_payer(paul_carte, dupont, base: Session):  # noqa: F811
    """Devis de 1 190 € accepté par carte (sans arrhes), travaux terminés : il reste à payer le solde."""
    devis_id = envoyer(paul_carte, demander(dupont, paul_carte).json()["id"]).json()["demande"]["devis"]["id"]
    assert dupont.client.post(f"/api/moi/devis/{devis_id}/accepter", json={"mode_paiement": "carte"}).status_code == 200
    au_debut_des_travaux(base, devis_id)
    assert paul_carte.client.post(f"/api/moi/prestataire/devis/{devis_id}/termine").status_code == 200
    return devis_id


def payer_le_solde(dupont, devis_id: int, faux_stripe) -> str:  # noqa: F811
    """Ouvre la page de Stripe du solde ; renvoie le numéro de cette page."""
    sleep(1.1)  # la clé unique d'une page change à chaque seconde : deux pages ouvertes = deux numéros
    reponse = dupont.client.post(f"/api/moi/devis/{devis_id}/payer-solde")
    assert reponse.status_code == 200, reponse.text
    return list(faux_stripe.sessions)[-1]


# ---------- Les cas ordinaires ----------


def test_huit_paiements_de_montants_differents(lea_carte, fabrique_compte, client, base: Session, faux_stripe, mails_envoyes) -> None:
    """8 clients paient 8 prix : chacun a sa facture, les numéros se suivent, les comptes tombent juste au centime."""
    prix = [1000, 1501, 2999, 3333, 5000, 7777, 12000, 49999]
    rdvs = []
    for rang, montant in enumerate(prix):
        c = fabrique_compte()
        c.client.post("/api/moi/adresse", json={"ligne": f"{rang + 1} allée des Pins", "code_postal": "33400",
                                                "commune_id": id_commune(client, "33400", "Talence")})
        reponse = reserver(c, lea_carte, a(MARDI + timedelta(days=7 * (rang // 4)), 9 + 2 * (rang % 4)), prix_centimes=montant, mode_paiement="carte")
        assert reponse.status_code == 201, reponse.text
        assert faux_stripe.envoyer(client, faux_stripe.payer()).json() == {"resultat": "payé"}
        rdvs.append((c, reponse.json()["id"], montant))
    numeros = []
    for c, rdv, montant in rdvs:
        p = paiement(base, rdv)
        facture = c.client.get("/api/moi/factures").json()
        assert len(facture) == 1 and facture[0]["ttc_centimes"] == montant == p.montant_centimes
        assert c.client.get(f"/api/factures/{facture[0]['id']}/pdf").content.startswith(b"%PDF")
        assert p.commission_centimes == (montant * 5 + 50) // 100
        assert paiements.net(p) + p.commission_centimes + p.frais_stripe_centimes == montant
        assert confirmations(mails_envoyes, c) == 1
        numeros.append(int(facture[0]["numero"][-4:]))
    assert numeros == list(range(1, 9))
    solde = faux_stripe.soldes[lea_carte.compte_stripe]["available"]
    assert solde == sum(paiements.net(paiement(base, rdv)) for _, rdv, _ in rdvs)
    for _, rdv, _ in rdvs:
        passe(base, rdv, jours=3)
    traiter(base)
    traiter(base)
    assert {paiement(base, rdv).statut for _, rdv, _ in rdvs} == {"verse"}
    assert faux_stripe.soldes[lea_carte.compte_stripe]["available"] == 0  # tout est parti vers la banque de Léa, ni plus ni moins


def test_solde_d_un_devis_paye_une_facture(solde_a_payer, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    payer_le_solde(dupont, solde_a_payer, faux_stripe)
    faux_stripe.envoyer(client, faux_stripe.payer())

    facture = dupont.client.get("/api/moi/factures").json()
    assert etat(base, solde_a_payer).statut == "paye"
    assert [(f["sorte"], f["ttc_centimes"], f["moyen_paiement"]) for f in facture] == [("vente", 119000, "carte")]


def test_seulement_la_carte_sur_la_page_de_paiement(lea_carte, dupont, faux_stripe) -> None:
    """Sans le préciser, Stripe peut proposer le prélèvement bancaire : payé des jours après, rafals aurait déjà annulé."""
    reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte")

    assert appels(faux_stripe, "/v1/checkout/sessions")[0]["donnees"].get("payment_method_types") == ["card"]


def test_le_client_recoit_sa_facture(lea_carte, dupont, faux_stripe, client, mails_envoyes) -> None:
    reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte")
    faux_stripe.envoyer(client, faux_stripe.payer())

    assert any("facture" in m["texte"].lower() for m in mails_envoyes if m["a"] == dupont.email)


# ---------- Le message de Stripe arrive deux fois, en retard, ou jamais ----------


def test_message_recu_deux_fois_de_suite(lea_carte, dupont, base: Session, faux_stripe, client, mails_envoyes) -> None:
    rdv = reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte").json()["id"]
    message = faux_stripe.payer()
    faux_stripe.envoyer(client, message)
    faux_stripe.envoyer(client, message)

    assert len(ventes(base, rdv)) == 1 and confirmations(mails_envoyes, dupont) == 1
    assert appels(faux_stripe, "/v1/refunds") == []


def test_message_recu_deux_fois_en_meme_temps(lea_carte, dupont, base: Session, faux_stripe, client, mails_envoyes) -> None:
    """Stripe peut envoyer deux fois le même message à la même seconde : une seule facture, un seul mail."""
    rdv = reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte").json()["id"]
    message = faux_stripe.payer()
    with ThreadPoolExecutor(4) as bras:
        codes = [r.status_code for r in bras.map(lambda _: faux_stripe.envoyer(client, message), range(4))]

    assert codes == [200] * 4
    assert len(ventes(base, rdv)) == 1 and confirmations(mails_envoyes, dupont) == 1


def test_paye_mais_message_en_retard_la_reservation_est_gardee(lea_carte, dupont, base: Session, faux_stripe, client, mails_envoyes) -> None:
    """Mme Dupont paie, mais le serveur de rafals est éteint 1 heure : à son retour, il demande à Stripe avant d'annuler."""
    rdv = reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte").json()["id"]
    message = faux_stripe.payer()  # payé chez Stripe, mais rafals n'a pas reçu le message
    traiter(base, plus_tard(minutes=45))
    faux_stripe.envoyer(client, message)

    assert not any("Rien n'a été pris" in m["texte"] for m in mails_envoyes if m["a"] == dupont.email)
    assert paiement(base, rdv).statut == "paye" and statut(dupont, rdv) == "confirme" and len(ventes(base, rdv)) == 1


def test_devis_paye_deux_fois_le_second_est_rendu(solde_a_payer, dupont, base: Session, faux_stripe, client, mails_envoyes) -> None:  # noqa: F811
    """Le 1er paiement arrive en retard, le client a repayé entre-temps : il ne doit pas payer deux fois 1 190 €."""
    premiere = payer_le_solde(dupont, solde_a_payer, faux_stripe)
    p = paiements.du_devis(base, solde_a_payer, "solde")
    p.statut = "abandonne"  # 30 minutes passées sans message de Stripe
    base.commit()
    seconde = payer_le_solde(dupont, solde_a_payer, faux_stripe)
    faux_stripe.envoyer(client, faux_stripe.payer(premiere))
    faux_stripe.envoyer(client, faux_stripe.payer(seconde))

    faux_stripe.envoyer(client, faux_stripe.evenement("checkout.session.completed", {  # et Stripe le redit une 2e fois
        "id": seconde, "payment_status": "paid", "payment_intent": faux_stripe.sessions[seconde]["payment_intent"],
        "metadata": faux_stripe.sessions[seconde]["metadata"]}))

    rendus = [c["donnees"]["payment_intent"] for c in appels(faux_stripe, "/v1/refunds")]
    assert etat(base, solde_a_payer).statut == "paye" and rendus == [faux_stripe.sessions[seconde]["payment_intent"]]
    assert len([m for m in mails_envoyes if "deux fois" in m["sujet"] and m["a"] == dupont.email]) == 1
    base.expire_all()
    assert base.scalar(select(func.count()).select_from(Facture).where(Facture.devis_id == solde_a_payer, Facture.sorte == "vente")) == 1


def test_ancienne_page_fermee_ne_touche_pas_la_nouvelle(solde_a_payer, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    premiere = payer_le_solde(dupont, solde_a_payer, faux_stripe)
    p = paiements.du_devis(base, solde_a_payer, "solde")
    p.statut = "abandonne"
    base.commit()
    payer_le_solde(dupont, solde_a_payer, faux_stripe)
    ancienne = faux_stripe.sessions[premiere]
    faux_stripe.envoyer(client, faux_stripe.evenement("checkout.session.expired", {"id": premiere, "metadata": ancienne["metadata"]}))

    base.expire_all()
    assert paiements.du_devis(base, solde_a_payer, "solde").statut == "a_payer"


def test_pas_paye_la_page_est_fermee_chez_stripe(lea_carte, dupont, base: Session, faux_stripe) -> None:
    """Après l'annulation, la page restée ouverte sur le téléphone ne permet plus de payer."""
    rdv = reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte").json()["id"]
    page = list(faux_stripe.sessions)[-1]
    faux_stripe.panne = True
    traiter(base, plus_tard(minutes=31))
    pendant_la_panne = paiement(base, rdv).statut
    faux_stripe.panne = False
    traiter(base, plus_tard(minutes=36))

    assert pendant_la_panne == "a_payer"  # Stripe ne répond pas : on ne décide rien à l'aveugle
    assert paiement(base, rdv).statut == "abandonne" and faux_stripe.sessions[page]["status"] == "expired"


# ---------- Un mail ou une facture qui plante ----------


def test_les_mails_en_panne_n_empechent_pas_le_paiement(lea_carte, dupont, base: Session, faux_stripe, client, monkeypatch) -> None:
    rdv = reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte").json()["id"]

    def en_panne(*_, **__) -> None:
        raise OSError("service de mails injoignable")

    monkeypatch.setattr(mails, "envoyer_mail", VRAI_ENVOI)
    monkeypatch.setattr(mails.smtplib, "SMTP", en_panne)
    client_web = type(client)(client.app, raise_server_exceptions=False)
    reponse = faux_stripe.envoyer(client_web, faux_stripe.payer())

    assert reponse.status_code == 200
    assert paiement(base, rdv).statut == "paye" and len(ventes(base, rdv)) == 1


def test_facture_ratee_refaite_toute_seule(lea_carte, dupont, base: Session, faux_stripe, client, monkeypatch) -> None:
    """La facture plante au moment du paiement : le paiement est gardé, la facture arrive au passage suivant (5 minutes)."""
    rdv = reserver(dupont, lea_carte, a(MARDI, 10), mode_paiement="carte").json()["id"]
    vraie = factures._creer

    def en_panne(*_, **__) -> None:
        raise RuntimeError("facture impossible")

    monkeypatch.setattr(factures, "_creer", en_panne)
    client_web = type(client)(client.app, raise_server_exceptions=False)
    reponse = faux_stripe.envoyer(client_web, faux_stripe.payer())
    pendant = (reponse.status_code, paiement(base, rdv).statut, len(ventes(base, rdv)))
    monkeypatch.setattr(factures, "_creer", vraie)
    traiter(base)
    traiter(base)

    assert pendant == (200, "paye", 0)
    assert len(ventes(base, rdv)) == 1
