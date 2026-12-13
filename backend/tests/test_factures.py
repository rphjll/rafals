"""Factures : créées toutes seules après un paiement, avoirs, [Payé] en espèces, devis (arrhes, solde, en direct),
commission mensuelle de rafals, PDF (RM-FACTURES.md ; lot 5.5). Stripe est simulé (conftest.py)."""

from datetime import UTC, datetime

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import config, reglages
from app.services import factures
from tests.test_absences import passe
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_prestataires import AUJOURD_HUI, fabrique_prestataire, metiers, siret_verifie  # noqa: F401
from tests.test_entreprise_documents import jean  # noqa: F401 (fixture)
from tests.test_devis import accepte_carte, au_debut_des_travaux, envoye, paul, paul_carte  # noqa: F401 (fixtures)
from tests.test_paiements import lea_carte, paye, traiter  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)

ANNEE = AUJOURD_HUI.year


def du_client(compte) -> list[dict]:
    return compte.client.get("/api/moi/factures").json()


def du_prestataire(compte) -> list[dict]:
    return compte.client.get("/api/moi/prestataire/factures").json()


# ---------- Rendez-vous ----------


def test_facture_creee_apres_un_paiement_par_carte(paye, lea_carte, dupont, fabrique_compte) -> None:  # noqa: F811
    facture = du_client(dupont)[0]
    pdf = dupont.client.get(f"/api/factures/{facture['id']}/pdf")
    curieux = fabrique_compte().client.get(f"/api/factures/{facture['id']}/pdf")

    assert (facture["numero"], facture["sorte"], facture["ttc_centimes"]) == (f"F-{ANNEE}-0001", "vente", 5000)
    assert facture["moyen_paiement"] == "carte" and facture["objet"].startswith("Coiffeur")
    assert facture["acheteur"] == "Essai ZZTEST" and "Karim Benali" in facture["vendeur"]
    assert [f["id"] for f in du_prestataire(lea_carte)] == [facture["id"]]
    assert pdf.status_code == 200 and pdf.headers["content-type"] == "application/pdf" and pdf.content.startswith(b"%PDF-1.4")
    assert f"F-{ANNEE}-0001".encode() in pdf.content and b"293 B" in pdf.content and b"au nom et pour le compte de" in pdf.content
    assert curieux.status_code == 404


@pytest.mark.parametrize(("qui_annule", "rendu"), [("client", -4900), ("prestataire", -5000)])
def test_un_remboursement_donne_un_avoir(qui_annule, rendu, paye, lea_carte, dupont, base: Session) -> None:  # noqa: F811
    if qui_annule == "client":
        dupont.client.post(f"/api/moi/rendez-vous/{paye}/annuler")
    else:
        lea_carte.client.post(f"/api/moi/prestataire/rendez-vous/{paye}/annuler", json={"motif": "Malade"})
    traiter(base)

    avoir, facture = du_client(dupont)[:2]
    assert (avoir["sorte"], avoir["numero"], avoir["ttc_centimes"]) == ("avoir", f"F-{ANNEE}-0002", rendu)
    assert avoir["avoir_de"] == facture["numero"] == f"F-{ANNEE}-0001"
    traiter(base)
    assert len(du_client(dupont)) == 2  # un seul avoir, même si la tâche repasse


def test_paye_en_especes_une_facture_avec_un_siret(lea, dupont, base: Session, mails_envoyes) -> None:  # noqa: F811
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()["id"]  # rendez-vous d'avant le SIRET : facture créée au [Payé…]
    passe(base, rdv)
    siret_verifie(base, lea)
    paye_ = lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/paye", json={"moyen": "especes"})
    deux_fois = lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/paye", json={"moyen": "especes"})

    assert paye_.status_code == 200 and paye_.json()["paye_direct_moyen"] == "especes"
    assert paye_.json()["facture_numero"] == f"F-{ANNEE}-0001" and paye_.json()["facture_id"]
    assert deux_fois.status_code == 400 and "déjà" in deux_fois.json()["detail"]
    facture = du_client(dupont)[0]
    assert (facture["ttc_centimes"], facture["moyen_paiement"]) == (5000, "especes")
    assert len(factures_par_mail(mails_envoyes, dupont)) == 1
    assert "esp" in dupont.client.get(f"/api/factures/{facture['id']}/pdf").content.decode("cp1252", errors="replace")


def _confirme(lea, dupont, base: Session) -> int:  # noqa: F811
    """Léa a un SIRET vérifié ; Mme Dupont réserve une coupe à 50 € en espèces, Léa accepte si besoin."""
    siret_verifie(base, lea)
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()
    if rdv["statut"] == "en_attente":
        assert lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv['id']}/accepter").status_code == 200
    return rdv["id"]


def test_document_cree_des_la_confirmation_a_regler(lea, dupont, base: Session) -> None:  # noqa: F811
    """Lot 19.6 : la facture existe dès que les deux ont accepté, « À régler » ; [Payé…] ne crée pas de 2e facture."""
    rdv = _confirme(lea, dupont, base)
    avant = du_client(dupont)
    pdf_avant = dupont.client.get(f"/api/factures/{avant[0]['id']}/pdf").content.decode("cp1252", errors="replace")
    passe(base, rdv)
    paye_ = lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/paye", json={"moyen": "especes"})
    pdf_apres = dupont.client.get(f"/api/factures/{avant[0]['id']}/pdf").content.decode("cp1252", errors="replace")

    assert [(f["sorte"], f["ttc_centimes"], f["moyen_paiement"]) for f in avant] == [("vente", 5000, None)]
    assert "régler" in pdf_avant and "Payé" not in pdf_avant  # jamais « payé » avant le paiement
    assert paye_.status_code == 200 and paye_.json()["facture_id"] == avant[0]["id"]
    assert [f["id"] for f in du_client(dupont)] == [avant[0]["id"]] and "Réglé par espèces" in pdf_apres


def factures_par_mail(mails_envoyes, compte) -> list[str]:
    return [m["texte"] for m in mails_envoyes if m["a"] == compte.email and "votre facture F-" in m["sujet"]]


@pytest.mark.parametrize(("moyen", "ecrit"), [("especes", "payé en espèces"), ("cheque", "payé par chèque"), ("virement", "payé par virement")])
def test_paye_en_direct_le_client_recoit_sa_facture_par_mail(moyen, ecrit, lea, dupont, base: Session, mails_envoyes) -> None:  # noqa: F811
    """Raphael, 13/12/2026 : le mail part au clic [Payé…], pas avant (la facture « À régler » n'est pas envoyée), une seule fois."""
    rdv = _confirme(lea, dupont, base)
    avant = factures_par_mail(mails_envoyes, dupont)
    passe(base, rdv)
    for _ in range(2):
        lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/paye", json={"moyen": moyen})

    recus = factures_par_mail(mails_envoyes, dupont)
    assert avant == [] and len(recus) == 1
    assert ecrit in recus[0] and "50,00" in recus[0] and "/devis?onglet=factures" in recus[0]
    assert factures_par_mail(mails_envoyes, lea) == []


@pytest.mark.parametrize("qui_annule", ["client", "prestataire"])
def test_rendez_vous_annule_apres_le_document_un_avoir(qui_annule, lea, dupont, base: Session) -> None:  # noqa: F811
    rdv = _confirme(lea, dupont, base)
    if qui_annule == "client":
        dupont.client.post(f"/api/moi/rendez-vous/{rdv}/annuler")
    else:
        lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/annuler", json={"motif": "Malade"})

    avoir, facture = du_client(dupont)
    assert (avoir["sorte"], avoir["ttc_centimes"], avoir["avoir_de"]) == ("avoir", -5000, facture["numero"])


def test_sans_siret_un_recu_de_paiement_seulement_une_fois_paye(lea, dupont, base: Session, fabrique_compte, mails_envoyes) -> None:  # noqa: F811
    """10/12/2026 : sans SIRET, pas de facture ; [Payé…] note le paiement, puis le « Reçu de paiement » (sans TVA)."""
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()
    if rdv["statut"] == "en_attente":
        lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv['id']}/accepter")
    avant = dupont.client.get(f"/api/rendez-vous/{rdv['id']}/recu")
    passe(base, rdv["id"])
    paye_ = lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv['id']}/paye", json={"moyen": "especes"})
    recu = dupont.client.get(f"/api/rendez-vous/{rdv['id']}/recu")
    texte = recu.content.decode("cp1252", errors="replace")
    liste = lea.client.get("/api/moi/prestataire/recus").json()

    assert avant.status_code == 400 and "une fois le rendez-vous payé" in avant.json()["detail"]
    assert paye_.status_code == 200 and paye_.json()["facture_id"] is None and paye_.json()["paye_direct_moyen"] == "especes"
    assert du_client(dupont) == [] and du_prestataire(lea) == [] and factures_par_mail(mails_envoyes, dupont) == []
    assert recu.status_code == 200 and recu.content.startswith(b"%PDF") and lea.client.get(
        f"/api/rendez-vous/{rdv['id']}/recu").status_code == 200
    assert "REÇU DE PAIEMENT" in texte and "pas une facture" in texte and "espèces" in texte and "TVA" in texte
    assert "FACTURE" not in texte and "SIRET :" not in texte
    assert [(r["rendez_vous_id"], r["montant_centimes"], r["moyen"]) for r in liste] == [(rdv["id"], 5000, "especes")]
    assert fabrique_compte().client.get(f"/api/rendez-vous/{rdv['id']}/recu").status_code == 404


def test_facture_recue_comme_client_dans_mes_documents(lea, jean, base: Session) -> None:  # noqa: F811
    """10/12/2026 : plus de Porte-monnaie pour SIRET + prémium ; ce qu'il achète comme client est dans « Documents »."""
    siret_verifie(base, lea)
    rdv = reserver(jean, lea, a(MARDI, 10)).json()
    if rdv["statut"] == "en_attente":
        assert lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv['id']}/accepter").status_code == 200
    facture = du_client(jean)[0]

    documents = jean.client.get("/api/moi/entreprise/documents").json()
    recue = next(d for d in documents if d["cle"] == f"facture-{facture['id']}")
    assert recue["nom"] == f"Facture reçue {facture['numero']} · {facture['vendeur']}"
    assert recue["lien"] == f"/api/factures/{facture['id']}/pdf"
    assert all(d["cle"] != f"facture-{facture['id']}" for d in lea.client.get("/api/moi/entreprise/documents").json()
               if d["nom"].startswith("Facture reçue"))


def test_avec_tva_le_total_reste_le_prix_paye(lea, dupont, base: Session) -> None:  # noqa: F811
    siret_verifie(base, lea)
    lea.client.post("/api/moi/prestataire/tva", json={"facture_tva": True})
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()["id"]
    passe(base, rdv)
    lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv}/paye", json={"moyen": "cheque"})

    facture = base.get_one(factures.Facture, du_client(dupont)[0]["id"])
    t = factures.totaux(base, facture)
    assert facture.mention_tva is None and (t.ht, t.tva, t.ttc) == (4167, 833, 5000)


# ---------- Devis ----------


def test_devis_par_carte_facture_d_arrhes_puis_de_solde(accepte_carte, paul_carte, dupont, base: Session, faux_stripe, client) -> None:  # noqa: F811
    au_debut_des_travaux(base, accepte_carte)
    paul_carte.client.post(f"/api/moi/prestataire/devis/{accepte_carte}/termine")
    dupont.client.post(f"/api/moi/devis/{accepte_carte}/payer-solde")
    faux_stripe.envoyer(client, faux_stripe.payer())

    solde, arrhes = du_client(dupont)[:2]
    assert (arrhes["numero"], arrhes["ttc_centimes"]) == (f"F-{ANNEE}-0001", 35700) and arrhes["objet"].startswith("Arrhes")
    assert (solde["numero"], solde["ttc_centimes"]) == (f"F-{ANNEE}-0002", 83300) and solde["objet"].startswith("Solde")
    lignes = [ligne.libelle for ligne in factures.lignes_de(base, base.get_one(factures.Facture, solde["id"]))]
    assert lignes[:3] == ["Parpaings", "Main-d'œuvre", "Enduit"] and lignes[3].startswith("Arrhes déjà payées")


def test_devis_paye_en_direct_une_facture_du_total(paul, dupont, envoye, base: Session, mails_envoyes) -> None:  # noqa: F811
    dupont.client.post(f"/api/moi/devis/{envoye}/accepter", json={"mode_paiement": "direct"})
    paul.client.post(f"/api/moi/prestataire/devis/{envoye}/paye", json={"moyen": "cheque"})

    facture = du_client(dupont)[0]
    assert (facture["ttc_centimes"], facture["moyen_paiement"]) == (119000, "cheque") and "Devis D-" in facture["objet"]
    assert len(factures_par_mail(mails_envoyes, dupont)) == 1


# ---------- Commission de rafals ----------


def test_commissions_du_mois_passe_une_seule_facture(paye, lea_carte, base: Session, monkeypatch) -> None:  # noqa: F811
    base.execute(text("UPDATE paiement SET paye_le = date_trunc('month', now()) - interval '10 days' WHERE rendez_vous_id = :id"),
                 {"id": paye})
    base.commit()
    sans_identite = factures.facturer_les_commissions(base, datetime.now(UTC))
    monkeypatch.setattr(config, "RAFALS_NOM", "ZZTEST rafals")
    monkeypatch.setattr(config, "RAFALS_SIRET", "12345678900012")
    monkeypatch.setattr(config, "RAFALS_ADRESSE", "1 rue ZZTEST, 33000 Bordeaux")
    premiere = factures.facturer_les_commissions(base, datetime.now(UTC))
    seconde = factures.facturer_les_commissions(base, datetime.now(UTC))
    base.commit()

    assert sans_identite["factures"] == 0  # rafals n'est pas encore une entreprise : rien n'est facturé
    assert premiere["factures"] >= 1 and seconde["factures"] == 0  # (tests passés : ventes déjà là)
    commission = next(f for f in du_prestataire(lea_carte) if f["sorte"] == "commission")
    assert commission["numero"].startswith(f"R-{ANNEE}-") and commission["ttc_centimes"] == 250
    assert commission["objet"].startswith("Commissions d") and commission["vendeur"] == "ZZTEST rafals"
    # Une ligne par paiement, et rien à régler : rafals a déjà touché sa commission (Raphael, 11/12/2026)
    lignes = factures.lignes_de(base, base.get_one(factures.Facture, commission["id"]))
    pdf = lea_carte.client.get(f"/api/factures/{commission['id']}/pdf").content.decode("cp1252", errors="replace")
    assert len(lignes) == 1 and "Coiffeur" in lignes[0].libelle and lignes[0].libelle.endswith("sur 50,00 €")
    assert "rien à régler" in pdf and "À régler" not in pdf


def test_longue_facture_de_commission_sur_plusieurs_pages() -> None:
    """60 paiements dans le mois : tout est imprimé, rien ne sort de la feuille."""
    from app.services import pdf_facture

    page = pdf_facture.Page()
    for n in range(60):
        page.garder_la_place(14)
        page.ligne(f"Paiement {n}")
    pdf = pdf_facture.assembler(page, "essai")

    assert b"/Kids [3 0 R 8 0 R] /Count 2" in pdf and b"Paiement 59" in pdf and page.y >= pdf_facture.MARGE


def test_commission_aussi_sur_ce_qui_est_paye_en_direct(paul, dupont, envoye, base: Session, monkeypatch) -> None:  # noqa: F811
    """Raphael, 11/12/2026 : « il doit payer sa commission ». Devis de 1 190,00 € payé par chèque → 59,50 € sur la facture."""
    monkeypatch.setattr(reglages, "COMMISSION_DIRECTE_DEPUIS", datetime(2026, 1, 1, tzinfo=UTC))
    dupont.client.post(f"/api/moi/devis/{envoye}/accepter", json={"mode_paiement": "direct"})
    paul.client.post(f"/api/moi/prestataire/devis/{envoye}/paye", json={"moyen": "cheque"})
    traiter(base)
    base.execute(text("UPDATE commission_directe SET due_le = date_trunc('month', now()) - interval '10 days' WHERE devis_id = :id"),
                 {"id": envoye})
    base.commit()
    monkeypatch.setattr(config, "RAFALS_NOM", "ZZTEST rafals")
    monkeypatch.setattr(config, "RAFALS_SIRET", "12345678900012")
    monkeypatch.setattr(config, "RAFALS_ADRESSE", "1 rue ZZTEST, 33000 Bordeaux")
    factures.facturer_les_commissions(base, datetime.now(UTC))
    base.commit()

    commission = next(f for f in du_prestataire(paul) if f["sorte"] == "commission")
    ligne = factures.lignes_de(base, base.get_one(factures.Facture, commission["id"]))[0].libelle
    pdf = paul.client.get(f"/api/factures/{commission['id']}/pdf").content.decode("cp1252", errors="replace")
    assert commission["ttc_centimes"] == 5950 and ligne.endswith("en direct, sur 1190,00 €")
    assert "prélevée sur votre carte" in pdf and "À régler" not in pdf


def test_mois_passe_en_janvier() -> None:
    debut, fin = factures._mois_passe(datetime(2027, 1, 3, 12, tzinfo=UTC))

    assert (debut.isoformat(), fin.isoformat()) == ("2026-12-01", "2027-01-01")
