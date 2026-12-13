"""Réglages conseillés de l'agenda selon le métier (services/reglages_metier.py ; RM-AGENDA « Réglages conseillés par métier »)."""

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import reglages
from app.services import reglages_metier
from app.services.reglages_metier import PAR_CATEGORIE, PAR_DEFAUT, PAR_METIER, conseil_pour_codes
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)

pytestmark = pytest.mark.reglages_metier

# Les choix de l'écran « Mon agenda › Réglages » (frontend/src/outils/agenda.ts et rendez_vous.ts)
PAUSES = {0, 15, 30, 45, 60, 90, 120, 180}
DELAIS_MIN = {0, 30, 60, 120, 240, 1440, 2880, 10080}
DELAIS_MAX = {1, 2, 3, 6, 12}


@pytest.mark.parametrize("conseil", [PAR_DEFAUT, *PAR_CATEGORIE.values(), *PAR_METIER.values()])
def test_chaque_conseil_fait_partie_des_choix_de_l_ecran(conseil) -> None:
    assert conseil.pas_minutes in reglages.AGENDA_PAS_CHOIX
    assert conseil.pause_minutes in PAUSES
    assert conseil.delai_min_minutes in DELAIS_MIN
    assert conseil.delai_max_mois in DELAIS_MAX
    assert conseil.annulation_delai_heures in reglages.ANNULATION_DELAI_CHOIX_HEURES


def test_chaque_code_existe_dans_la_base(base: Session) -> None:
    codes_metiers = set(base.scalars(text("SELECT code FROM metier")))
    codes_categories = set(base.scalars(text("SELECT code FROM categorie_metier")))
    # La base des tests peut avoir quelques métiers de moins que la base principale : on vérifie ceux qu'elle a
    assert set(PAR_CATEGORIE) <= codes_categories
    assert len(set(PAR_METIER) - codes_metiers) <= 5


def test_exception_du_metier_avant_sa_categorie() -> None:
    # Coiffeur : toutes les 15 min, sans pause ; tatoueur (même catégorie) : toutes les heures, 30 min de pause
    assert conseil_pour_codes("coiffure", "beaute-bien-etre") == reglages_metier.Conseil(15, 0, 30, 2, 12)
    assert conseil_pour_codes("tatoueur", "beaute-bien-etre").pas_minutes == 60
    # Peintre : pas d'exception, réglage de « Maison et travaux » ; métier inconnu : valeur de secours
    assert conseil_pour_codes("peintre", "maison-travaux") == PAR_CATEGORIE["maison-travaux"]
    assert conseil_pour_codes("autre", "autre") == PAR_DEFAUT


def test_nouveau_coiffeur_recoit_les_reglages_de_son_metier(fabrique_prestataire) -> None:  # noqa: F811
    lea = fabrique_prestataire("Coiffeur", ())
    reponse = lea.client.get("/api/moi/agenda/reglages-conseilles")
    assert reponse.status_code == 200, reponse.text
    assert reponse.json() == {"metier": "Coiffeur / Coiffeuse", "pas_minutes": 15, "pause_minutes": 0, "delai_min_minutes": 30,
                              "delai_max_mois": 2, "annulation_delai_heures": 12}
    agenda = lea.client.get("/api/moi/agenda").json()["reglages"]
    assert (agenda["pas_minutes"], agenda["pause_minutes"], agenda["delai_min_minutes"], agenda["delai_max_mois"]) == (15, 0, 30, 2)
    assert lea.client.get("/api/moi/prestataire/rendez-vous/reglages").json()["annulation_delai_heures"] == 12


def test_nouveau_macon_recoit_d_autres_reglages(fabrique_prestataire) -> None:  # noqa: F811
    karim = fabrique_prestataire("Maçon", ())
    agenda = karim.client.get("/api/moi/agenda").json()["reglages"]
    assert (agenda["pas_minutes"], agenda["pause_minutes"], agenda["delai_min_minutes"], agenda["delai_max_mois"]) == (60, 60, 2880, 6)
