"""« Mon entreprise › Tableau de bord » (lot 20.1). Règles : .doc/regles-metier/RM-ENTREPRISE-TABLEAU.md.
Le prestataire de test a un SIRET vérifié ; il est en rafals prémium grâce à la fixture commune `tout_en_premium`."""

from datetime import UTC, date, datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services import entreprise_tableau, formules
from tests.test_absences import passe
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_prestataires import AUJOURD_HUI, fabrique_prestataire, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_devis import demander, envoyer, paul  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)

ADRESSE = "/api/moi/entreprise/tableau"


def tableau(compte, base: Session) -> dict:
    # Le SIRET d'essai est remis juste avant : les tests lancés en même temps par d'autres le retirent à tous (conftest)
    siret_verifie(base, compte)
    reponse = compte.client.get(ADRESSE)
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def noter_paye(compte, base: Session, rdv_id: int) -> None:
    siret_verifie(base, compte)  # il faut un SIRET vérifié pour faire la facture
    reponse = compte.client.post(f"/api/moi/prestataire/rendez-vous/{rdv_id}/paye", json={"moyen": "especes"})
    assert reponse.status_code == 200, reponse.text


# ---------- Calculs simples ----------


def test_evolution_en_pour_cent() -> None:
    assert entreprise_tableau.evolution(124000, 105000) == 18  # 1 240 € contre 1 050 € : +18 %
    assert entreprise_tableau.evolution(50000, 100000) == -50
    assert entreprise_tableau.evolution(50000, 0) is None  # rien le mois d'avant : pas de pourcentage


def test_les_douze_derniers_mois() -> None:
    decembre = entreprise_tableau.douze_mois(date(2026, 12, 8))
    mars = entreprise_tableau.douze_mois(date(2026, 3, 15))

    assert [m.cle for m in decembre][:2] == ["2026-01", "2026-02"] and decembre[-1].cle == "2026-12"
    assert (decembre[-1].libelle, decembre[-1].libelle_long) == ("déc.", "décembre 2026")
    assert len(mars) == 12 and (mars[0].cle, mars[-1].cle) == ("2025-04", "2026-03")  # à cheval sur deux années


# ---------- Qui y entre ----------


def test_reserve_aux_prestataires_au_siret_verifie_et_en_premium(client, lea, dupont, base: Session, monkeypatch) -> None:  # noqa: F811
    sans_siret = lea.client.get(ADRESSE)
    siret_verifie(base, lea)
    monkeypatch.setattr(formules, "formule_du_jour", lambda _p, _m: formules.GRATUIT)
    en_gratuit = lea.client.get(ADRESSE)

    assert client.get(ADRESSE).status_code == 401  # pas connecté
    assert dupont.client.get(ADRESSE).status_code == 404  # cliente : pas de profil de prestataire
    assert sans_siret.status_code == 403 and "SIRET" in sans_siret.json()["detail"]
    assert en_gratuit.status_code == 403 and en_gratuit.json()["detail"] == formules.MESSAGE_PREMIUM


# ---------- Les chiffres ----------


def test_tableau_vide_d_un_nouveau_prestataire(lea, base: Session) -> None:  # noqa: F811
    siret_verifie(base, lea)
    vu = tableau(lea, base)

    assert len(vu["mois"]) == 12 and vu["mois"][-1]["cle"] == f"{AUJOURD_HUI:%Y-%m}"
    assert all((m["encaisse_centimes"], m["ailleurs_centimes"], m["rendez_vous"]) == (0, 0, 0) for m in vu["mois"])
    assert (vu["encaisse_mois_centimes"], vu["evolution_pour_cent"], vu["encaisse_annee_centimes"], vu["annee"]) == (0, None, 0, AUJOURD_HUI.year)
    assert vu["devis_en_attente"] == vu["a_encaisser"] == vu["versements_a_venir"] == {"nombre": 0, "montant_centimes": 0}
    assert (vu["prochain_rendez_vous"], vu["note_moyenne_dixiemes"], vu["nombre_avis"], vu["recent"]) == (None, None, 0, [])
    assert vu["devis"] == {"en_attente": 0, "acceptes": 0, "refuses": 0, "sans_suite": 0}


def test_rendez_vous_a_encaisser_puis_encaisse(lea, dupont, base: Session) -> None:  # noqa: F811
    siret_verifie(base, lea)
    matin, apres_midi = (reserver(dupont, lea, a(MARDI, heure)).json() for heure in (10, 14))
    a_venir = tableau(lea, base)
    passe(base, matin["id"])
    a_noter = tableau(lea, base)
    noter_paye(lea, base, matin["id"])
    paye = tableau(lea, base)

    # Prochain rendez-vous : le plus tôt ; le nom du client reste abrégé (« Essai Z. »)
    assert (a_venir["prochain_rendez_vous"]["id"], a_venir["prochain_rendez_vous"]["client"]) == (matin["id"], "Essai Z.")
    assert [e["sorte"] for e in a_venir["recent"]] == ["rendez_vous", "rendez_vous"]
    assert a_venir["recent"][0]["lien"] == "/mon-agenda" and "Essai Z." in a_venir["recent"][0]["texte"]
    # Passé, payé en espèces mais pas encore noté : « à encaisser », et une information importante
    assert a_noter["prochain_rendez_vous"]["id"] == apres_midi["id"]
    assert a_noter["a_encaisser"] == {"nombre": 1, "montant_centimes": 5000}
    assert any("à noter comme payé" in i["texte"] and i["lien"] == "/mon-agenda" for i in a_noter["a_savoir"])
    # Noté « Payé » : la facture compte dans l'encaissé du mois et apparaît en tête de l'activité récente
    assert paye["a_encaisser"]["nombre"] == 0
    assert (paye["encaisse_mois_centimes"], paye["mois"][-1]["encaisse_centimes"], paye["encaisse_annee_centimes"]) == (5000, 5000, 5000)
    assert (paye["recent"][0]["sorte"], paye["recent"][0]["montant_centimes"], paye["recent"][0]["lien"]) == (
        "facture", 5000, "/devis?onglet=factures")
    assert sum(m["rendez_vous"] for m in paye["mois"]) == 2


def test_comparaison_avec_le_mois_d_avant_a_la_meme_date(lea, dupont, base: Session) -> None:  # noqa: F811
    siret_verifie(base, lea)
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()["id"]
    passe(base, rdv)
    noter_paye(lea, base, rdv)
    base.execute(text("UPDATE facture SET emise_le = emise_le - interval '1 month' WHERE rendez_vous_id = :id"), {"id": rdv})
    base.execute(text("UPDATE rendez_vous SET paye_direct_le = paye_direct_le - interval '1 month' WHERE id = :id"), {"id": rdv})
    base.commit()

    vu = tableau(lea, base)

    assert (vu["encaisse_mois_centimes"], vu["encaisse_mois_precedent_centimes"], vu["evolution_pour_cent"]) == (0, 5000, -100)
    assert vu["mois"][-2]["encaisse_centimes"] == 5000 and vu["mois"][-1]["encaisse_centimes"] == 0


def test_encaisse_hors_de_rafals_dans_la_barre_du_mois(lea, base: Session) -> None:  # noqa: F811
    siret_verifie(base, lea)
    aujourd_hui = datetime.now(UTC).astimezone(entreprise_tableau.PARIS).date()
    ajout = lea.client.post("/api/moi/prestataire/encaisse-ailleurs", json={"montant_centimes": 20000, "encaisse_le": aujourd_hui.isoformat()})
    assert ajout.status_code == 201, ajout.text

    vu = tableau(lea, base)

    assert (vu["mois"][-1]["ailleurs_centimes"], vu["ailleurs_annee_centimes"]) == (20000, 20000)
    assert vu["encaisse_mois_centimes"] == 0  # « encaissé » ne compte que les factures de rafals ; l'ailleurs est à part


def test_devis_en_attente_puis_refuse(paul, dupont, base: Session) -> None:  # noqa: F811
    siret_verifie(base, paul)
    demande = demander(dupont, paul).json()
    siret_verifie(base, paul)
    reponse = envoyer(paul, demande["id"])
    assert reponse.status_code in (200, 201), reponse.text
    envoye = reponse.json()["demande"]["devis"]["id"]
    attente = tableau(paul, base)
    dupont.client.post(f"/api/moi/devis/{envoye}/refuser", json={"motif": "Trop cher"})
    refuse = tableau(paul, base)

    assert attente["devis_en_attente"] == {"nombre": 1, "montant_centimes": 119000}  # 1 190 €
    assert attente["devis"]["en_attente"] == 1
    assert attente["recent"][0]["texte"].startswith("Devis D-") and attente["recent"][0]["lien"] == "/devis?onglet=recus"
    assert refuse["devis_en_attente"]["nombre"] == 0
    assert (refuse["devis"]["en_attente"], refuse["devis"]["refuses"]) == (0, 1)
    assert "a refusé le devis" in refuse["recent"][0]["texte"]


def test_un_prestataire_ne_voit_que_ses_chiffres(lea, dupont, fabrique_prestataire, base: Session) -> None:  # noqa: F811
    siret_verifie(base, lea)
    reserver(dupont, lea, a(MARDI, 10))
    karim = fabrique_prestataire()
    siret_verifie(base, karim)

    vu = tableau(karim, base)

    assert vu["prochain_rendez_vous"] is None and vu["recent"] == []
