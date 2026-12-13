"""16 ans pour proposer ses services (décision de Raphael du 11/12/2026 ; services/droits.py) : plus d'âge minimum
pour créer un compte, mais « Proposer mes services » est refusé avant 16 ans, même avec l'accord des parents."""

from datetime import date, datetime

from app.modeles.comptes import Compte
from app.services import droits
from tests.test_prestataires import devenir, id_commune, metiers  # noqa: F401 (fixtures)


def profil(client, metiers) -> dict:  # noqa: F811
    return {"nom_affiche": "Emma Petit", "metier_principal_id": metiers["Plombier"],
            "commune_id": id_commune(client, "33600", "Pessac"), "distance_km": 10, "metiers_secondaires": []}


def test_a_14_ans_proposer_ses_services_est_refuse(fabrique_compte, client, metiers) -> None:  # noqa: F811
    # Emma, 14 ans : son compte existe, mais elle ne peut pas devenir prestataire ; le message donne le jour de ses 16 ans
    emma = fabrique_compte(age=14)
    reponse = devenir(emma, profil(client, metiers))
    moi = emma.client.get("/api/moi").json()

    assert reponse.status_code == 403
    assert "au moins 16 ans" in reponse.json()["detail"] and "créer un nouveau compte" in reponse.json()["detail"]
    assert moi["proposer_possible_le"] == f"{date.today().year + 2}-01-01"  # née un 1er janvier il y a 14 ans
    assert moi["prestataire_id"] is None


def test_a_16_ans_seul_l_accord_des_parents_manque(fabrique_compte, client, metiers) -> None:  # noqa: F811
    # Lucas, 16 ans : l'âge passe ; il lui manque seulement l'accord de ses parents (règle d'avant, inchangée)
    lucas = fabrique_compte(age=16)
    reponse = devenir(lucas, profil(client, metiers))

    assert reponse.status_code == 403 and "accord de tes parents" in reponse.json()["detail"]
    assert lucas.client.get("/api/moi").json()["proposer_possible_le"] is None


def test_jour_des_16_ans() -> None:
    # Emma, née le 12/05/2012 : le 11/12/2026, elle pourra proposer ses services le 12/05/2028
    assert droits.proposer_possible_le(Compte(date_naissance=date(2012, 5, 12)), datetime(2026, 12, 11)) == date(2028, 5, 12)
    # Le jour même de ses 16 ans : plus de date, c'est permis
    assert droits.proposer_possible_le(Compte(date_naissance=date(2012, 5, 12)), datetime(2028, 5, 12)) is None
    # Né un 29 février dont les 16 ans tombent une année sans 29 février (2100) : le 1er mars
    assert droits.proposer_possible_le(Compte(date_naissance=date(2084, 2, 29)), datetime(2090, 1, 1)) == date(2100, 3, 1)
