"""Pastilles de comportement (lot 19.11, RM-AVIS.md § « Pastilles de comportement ») : positives seulement,
calculées sur les messages (90 jours) et les rendez-vous (6 mois)."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from sqlalchemy.orm import Session

from app.modeles.messagerie import Message
from app.services import pastilles
from tests.test_absences import passe
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_messagerie import commencer
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)

MAINTENANT = datetime.now(UTC)


def echanges(base: Session, conversation_id: int, de: int, vers: int, delais_minutes: list[int], a_partir_du_jour: int = 1) -> None:
    """Un message de « de », puis la réponse de « vers » après le délai donné, un échange par jour."""
    for n, minutes in enumerate(delais_minutes):
        envoye = MAINTENANT - timedelta(days=n + a_partir_du_jour)
        base.add(Message(conversation_id=conversation_id, auteur_id=de, texte="ZZTEST question", genre="texte", cree_le=envoye))
        base.add(Message(conversation_id=conversation_id, auteur_id=vers, texte="ZZTEST réponse", genre="texte",
                         cree_le=envoye + timedelta(minutes=minutes)))
    base.commit()


def page_de(client, lea) -> dict:
    return client.get(f"/api/prestataires/{lea.client.get('/api/moi/prestataire').json()['id']}").json()


def test_repond_rapidement_avec_5_reponses_en_moins_de_2_h(lea, dupont, client, base: Session) -> None:
    conversation = commencer(dupont, lea)
    echanges(base, conversation["id"], dupont.id, lea.id, [10, 30, 45, 200, 300, 20])

    assert pastilles.REPOND in page_de(client, lea)["pastilles"]  # moitié des réponses en 30 à 45 min


def test_pas_de_pastille_avec_trop_peu_d_occasions_ou_trop_lent(lea, dupont, client, base: Session) -> None:
    conversation = commencer(dupont, lea)
    echanges(base, conversation["id"], dupont.id, lea.id, [5, 5, 5, 5])  # 4 occasions seulement
    avant = page_de(client, lea)["pastilles"]
    echanges(base, conversation["id"], dupont.id, lea.id, [300, 400, 500, 600, 700, 800], a_partir_du_jour=10)  # 5 h et plus

    assert pastilles.REPOND not in avant and pastilles.REPOND not in page_de(client, lea)["pastilles"]


def test_une_suite_de_messages_compte_pour_une_seule_occasion() -> None:
    debut = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
    # Le calcul ne lit que les colonnes : on rejoue l'ordre « Marie, Marie, Karim » d'une même conversation
    marie, karim = 1, 2
    lignes = [(7, marie, debut), (7, marie, debut + timedelta(minutes=5)), (7, karim, debut + timedelta(minutes=40))]

    class Base:
        def execute(self, _requete):
            return SimpleNamespace(all=lambda: lignes)

    assert pastilles.delais_de_reponse(Base(), karim, [7], debut + timedelta(hours=1)) == [timedelta(minutes=40)]  # type: ignore[arg-type]


def test_respecte_ses_rendez_vous_et_annule_rarement() -> None:
    debut = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
    tenu = SimpleNamespace(statut="confirme", absent=None, debut=debut, statut_change_le=debut - timedelta(days=3))
    tardif = SimpleNamespace(statut="annule_client", absent=None, debut=debut, statut_change_le=debut - timedelta(hours=2))

    assert pastilles._sur_les_rendez_vous([tenu] * 3, "annule_client", 0) == [pastilles.RESPECTE]
    assert pastilles._sur_les_rendez_vous([tenu] * 3, "annule_client", 1) == []  # une absence comptée : rien
    assert pastilles._sur_les_rendez_vous([tenu] * 10, "annule_client", 0) == [pastilles.RESPECTE, pastilles.ANNULE_PEU]
    # 1 annulation de dernière minute sur 6 : plus de 1 sur 10 → pas « Annule rarement »
    assert pastilles.ANNULE_PEU not in pastilles._sur_les_rendez_vous([tenu] * 5 + [tardif], "annule_client", 0)
    # Une annulation par l'autre personne ne compte pas contre lui
    assert pastilles.ANNULE_PEU in pastilles._sur_les_rendez_vous([tenu] * 5 + [tardif], "annule_prestataire", 0)


def test_le_prestataire_voit_les_pastilles_du_client(lea, dupont, client, base: Session) -> None:
    for heure in (9, 10, 11):
        rdv = reserver(dupont, lea, a(MARDI, heure))
        assert rdv.status_code == 201, rdv.text
        passe(base, rdv.json()["id"])

    lignes = lea.client.get("/api/moi/prestataire/rendez-vous").json()
    publique = client.get(f"/api/clients/{dupont.id}/avis").json()

    assert all(pastilles.RESPECTE in r["autre"]["pastilles"] for r in lignes)
    assert pastilles.RESPECTE in publique["pastilles"]
