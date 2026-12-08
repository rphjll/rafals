"""Suspension d'un compte par l'IA de modération (lot 19.13, RM-IA.md § 2.1) : une menace ou 3 textes refusés en 24 h
→ « En attente de vérification » ; l'administrateur lève ou confirme."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles.comptes import RefusTexte
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import suspensions
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_demandes import pelouse, publier
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)


def ecrire(compte, texte: str):
    """Un texte libre relu par l'IA : la description d'une demande (la messagerie n'a plus de texte libre, lot 19.2)."""
    from app.modeles.metiers import Metier
    from app.db import moteur
    with Session(moteur) as db:
        metier_id = db.scalar(select(Metier.id).where(Metier.est_active).order_by(Metier.id).limit(1))
    return publier(compte, pelouse(metier_id, description=texte))


def suspension(compte) -> str | None:
    return compte.client.get("/api/moi").json()["suspension"]


def test_les_menaces_reperees_sans_ia() -> None:
    for menace in ("Je vais te retrouver, tu vas le regretter.", "JE SAIS OÙ TU HABITES !", "je vais vous tuer", "T'es un homme mort",
                   "Je vais brûler ta voiture"):
        assert suspensions.menace_dans(menace), menace
    for banal in ("Mon pneu est crevé, je vais être en retard", "Je vais vous retrouver un créneau samedi",
                  "Travail bâclé, je ne recommande pas", "Je suis mort de fatigue"):
        assert not suspensions.menace_dans(banal), banal


def test_une_menace_suspend_tout_de_suite(lea, dupont, mails_envoyes, fabrique_compte) -> None:

    refus = ecrire(dupont, "Je sais où tu habites, fais attention")

    assert refus.status_code == 400 and "injurieux" in refus.json()["detail"]
    assert "attente de vérification" in suspension(dupont)
    assert any("en attente de vérification" in m["sujet"] and m["a"] == dupont.email for m in mails_envoyes)
    # Plus rien d'écrit ni de réservé pendant l'attente
    poli = ecrire(dupont, "Bonjour, pouvez-vous tondre ma pelouse samedi ?")
    resa = reserver(dupont, lea, a(MARDI, 10))
    assert poli.status_code == 403 and resa.status_code == 403 and "attente de vérification" in resa.json()["detail"]
    # L'administrateur voit le texte refusé
    raphael = fabrique_compte(administrateur=True)
    ligne = next(c for c in raphael.client.get("/api/admin/suspensions").json() if c["compte_id"] == dupont.id)
    assert ligne["motif"] == suspensions.MOTIF_MENACE and ligne["textes"][0]["grave"] is True
    assert ligne["textes"][0]["texte"] == "Je sais où tu habites, fais attention"


def test_trois_textes_injurieux_en_24_h(lea, dupont, base: Session) -> None:
    for _ in range(2):
        ecrire(dupont, "Une arnaqueuse ZZINJURE qui vole les gens")
    assert suspension(dupont) is None  # 2 refus : rien

    ecrire(dupont, "Encore une ZZINJURE qui vole les gens")

    assert "attente de vérification" in suspension(dupont)
    assert len(base.scalars(select(RefusTexte).where(RefusTexte.compte_id == dupont.id)).all()) == 3


def test_prestataire_suspendu_puis_leve(lea, dupont, fabrique_compte, base: Session, mails_envoyes) -> None:
    rdv = reserver(dupont, lea, a(MARDI, 10))
    assert rdv.status_code == 201, rdv.text
    ecrire(lea, "Je vais vous tuer si vous ne payez pas")

    prestataire = base.scalar(select(Prestataire).where(Prestataire.compte_id == lea.id))
    assert prestataire is not None and prestataire.statut == "bloque"  # hors de la recherche
    assert base.get_one(RendezVous, rdv.json()["id"]).statut == "annule_prestataire"
    assert any(m["a"] == dupont.email and "annulé" in m["sujet"] for m in mails_envoyes)

    raphael = fabrique_compte(administrateur=True)
    assert dupont.client.post(f"/api/admin/suspensions/{lea.id}/lever").status_code == 403
    assert raphael.client.post(f"/api/admin/suspensions/{lea.id}/lever").status_code == 200

    base.expire_all()
    assert suspension(lea) is None and base.get_one(Prestataire, prestataire.id).statut == "actif"
    assert base.get_one(RendezVous, rdv.json()["id"]).statut == "annule_prestataire"  # ne revient pas
    assert base.scalars(select(RefusTexte).where(RefusTexte.compte_id == lea.id)).all() == []
    assert any(m["a"] == lea.email and "de nouveau actif" in m["sujet"] for m in mails_envoyes)


def test_suspension_confirmee(lea, dupont, fabrique_compte) -> None:
    ecrire(dupont, "Je vais te retrouver et tu vas le regretter")
    raphael = fabrique_compte(administrateur=True)

    assert raphael.client.post(f"/api/admin/suspensions/{dupont.id}/confirmer").status_code == 200

    assert "suspendu" in suspension(dupont)
    assert ecrire(dupont, "Bonjour, pouvez-vous tondre ma pelouse samedi ?").status_code == 403
    assert all(c["compte_id"] != dupont.id for c in raphael.client.get("/api/admin/suspensions").json())
    # L'administrateur peut toujours revenir en arrière (lot 19.17)
    assert raphael.client.post(f"/api/admin/suspensions/{dupont.id}/lever").status_code == 200
    assert suspension(dupont) is None
    assert raphael.client.post(f"/api/admin/suspensions/{dupont.id}/lever").status_code == 404
