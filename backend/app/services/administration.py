"""Rôle administrateur. Règles : RM-COMPTES.md (administrateurs) : il reste toujours au moins un administrateur."""

from datetime import datetime

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modeles.comptes import Compte
from app.modeles.journal import JournalAction
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.modeles.retours import Retour
from app.services import journal
from app.services.erreurs import ErreurRegle


def changer_role_administrateur(
    db: Session, auteur: Compte, compte_id: int, *, est_administrateur: bool, maintenant: datetime
) -> Compte:
    # Verrouille les administrateurs le temps du calcul : deux retraits en même temps ne peuvent pas vider la liste
    administrateurs = db.scalars(select(Compte.id).where(Compte.est_administrateur).with_for_update()).all()
    cible = db.get(Compte, compte_id)
    if cible is None:
        raise ErreurRegle("Ce compte n'existe pas.", 404)
    if cible.est_administrateur == est_administrateur:
        return cible
    if est_administrateur and cible.ferme_le is not None:
        raise ErreurRegle("Ce compte est fermé : il ne peut pas devenir administrateur.")
    if not est_administrateur and len(administrateurs) <= 1:
        raise ErreurRegle("Il doit toujours rester au moins un administrateur.")

    cible.est_administrateur = est_administrateur
    journal.noter(
        db,
        auteur_id=auteur.id,
        action="nommer_administrateur" if est_administrateur else "retirer_administrateur",
        table_cible="compte",
        ligne_id=cible.id,
        avant={"est_administrateur": not est_administrateur},
        apres={"est_administrateur": est_administrateur},
        maintenant=maintenant,
    )
    return cible


# ---------- Écrans de lecture (lot 19.17, RM-ADMINISTRATION.md « Espaces de l'administrateur ») ----------

PAR_PAGE = 50


def _page(page: int) -> int:
    return max(page, 1) - 1


def journal_des_actions(db: Session, recherche: str, page: int) -> tuple[list[JournalAction], int]:
    """Le journal, le plus récent d'abord, 50 par page. Recherche dans l'action, la table ou l'e-mail de l'auteur.
    Ex. « bloquer » → les blocages de prestataires ; « marc@ » → tout ce que Marc a fait."""
    requete = select(JournalAction)
    if recherche.strip():
        motif = f"%{recherche.strip()}%"
        auteurs = select(Compte.id).where(Compte.email.ilike(motif))
        requete = requete.where(or_(JournalAction.action.ilike(motif), JournalAction.table_cible.ilike(motif),
                                    JournalAction.auteur_id.in_(auteurs)))
    total = db.scalar(select(func.count()).select_from(requete.subquery())) or 0
    lignes = db.scalars(requete.order_by(JournalAction.fait_le.desc(), JournalAction.id.desc())
                        .offset(_page(page) * PAR_PAGE).limit(PAR_PAGE))
    return list(lignes), total


def retours(db: Session, page: int) -> tuple[list[Retour], int]:
    """« Un problème ? Une idée ? », le plus récent d'abord, 50 par page (lecture seule ; la routine du soir les traite)."""
    total = db.scalar(select(func.count()).select_from(Retour)) or 0
    lignes = db.scalars(select(Retour).order_by(Retour.cree_le.desc(), Retour.id.desc())
                        .offset(_page(page) * PAR_PAGE).limit(PAR_PAGE))
    return list(lignes), total


def rendez_vous(db: Session, recherche: str, page: int) -> tuple[list[RendezVous], int]:
    """Toutes les réservations, la plus récente d'abord, 50 par page. Recherche dans le titre, le numéro, le nom du
    prestataire ou l'e-mail du client. Ex. « coupe » ; « 128 » ; « Léa »."""
    requete = select(RendezVous)
    if recherche.strip().isdigit():  # un numéro : cette réservation seulement (« 128 » ne cherche pas dans les e-mails)
        requete = requete.where(RendezVous.id == int(recherche.strip()))
    elif recherche.strip():
        motif = f"%{recherche.strip()}%"
        clients = select(Compte.id).where(or_(Compte.email.ilike(motif), Compte.nom.ilike(motif)))
        prestataires = select(Prestataire.id).where(Prestataire.nom_affiche.ilike(motif))
        requete = requete.where(or_(RendezVous.titre.ilike(motif),
                                    RendezVous.client_id.in_(clients), RendezVous.prestataire_id.in_(prestataires)))
    total = db.scalar(select(func.count()).select_from(requete.subquery())) or 0
    lignes = db.scalars(requete.order_by(RendezVous.id.desc()).offset(_page(page) * PAR_PAGE).limit(PAR_PAGE))
    return list(lignes), total
