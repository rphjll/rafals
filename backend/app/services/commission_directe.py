"""Commission de rafals sur ce qui est payé en direct (espèces, chèque, virement). Règles : RM-PAIEMENTS.md « Lot 19.5 »
(Raphael, 11/12/2026 : « la facture est faite automatiquement par rafale s'il est passé par le site. Et il doit payer sa
commission »).

Cet argent ne passe pas par rafals : la commission est notée comme due, puis prise aussitôt sur la carte enregistrée du
prestataire (services/prelevements.py). Sans carte, ou carte refusée, elle est reprise sur les paiements par carte de ses
clients. Ex. Paul donne 50 € en espèces à Léa → 2,50 € dus, pris sur la carte de Léa ; Léa n'a pas de carte, Marie paie
ensuite 100 € par carte → rafals prend 5,00 € + 2,50 €.

Ce qui reste dû n'est enregistré nulle part, il se calcule : commissions dues - prélèvements - parts reprises sur les
paiements par carte. Un prélèvement refusé, un paiement abandonné ou remboursé ne compte plus : sa part redevient due."""

from datetime import datetime

from sqlalchemy import Select, and_, func, or_, select, true
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.devis import DemandeDevis, Devis
from app.modeles.paiements import CommissionDirecte, Paiement, PrelevementCommission
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous

# Une absence signalée suspend la commission ; elle revient si l'administrateur décide que l'absence ne compte pas
_RENDEZ_VOUS_TENU = and_(RendezVous.statut == "confirme", or_(RendezVous.absent.is_(None), RendezVous.absence_decision == "ne_compte_pas"))
_DEVIS_TENU = Devis.statut.in_(("accepte", "termine", "paye"))


def noter(db: Session, maintenant: datetime, prestataire_id: int | None = None) -> int:
    """Lancé toutes les 5 minutes (paiements.traiter), sans rien demander au prestataire : dès [Payé…], sinon 7 jours
    après la fin (plus aucune absence ne peut alors être signalée). Devis en direct : [Payé…], sinon 7 jours après
    [Travaux terminés], ou 30 jours après la date de fin prévue si personne n'a cliqué.
    La commission est figée ce jour-là (0 en gratuit). Rien avant COMMISSION_DIRECTE_DEPUIS. Renvoie le nombre noté.
    `prestataire_id` : seulement lui, juste après son clic sur [Payé…]."""
    from app.services import devis as service_devis  # (import ici : ces modules se chargent entre eux)
    from app.services import paiements

    depuis, delai = reglages.COMMISSION_DIRECTE_DEPUIS, reglages.COMMISSION_DIRECTE_DELAI
    dues: list[tuple[int, int, dict[str, int]]] = []
    for rdv in db.scalars(select(RendezVous).outerjoin(CommissionDirecte, CommissionDirecte.rendez_vous_id == RendezVous.id).where(
            RendezVous.prestataire_id == prestataire_id if prestataire_id else true(),
            CommissionDirecte.id.is_(None), RendezVous.mode_paiement == "especes", RendezVous.prix_centimes > 0, _RENDEZ_VOUS_TENU,
            RendezVous.fin >= depuis, or_(RendezVous.paye_direct_le.is_not(None), RendezVous.fin <= maintenant - delai))):
        dues.append((rdv.prestataire_id, rdv.prix_centimes or 0, {"rendez_vous_id": rdv.id}))
    prevu = (maintenant - reglages.COMMISSION_DIRECTE_DELAI_DEVIS).date()
    for devis, son_prestataire in db.execute(
            select(Devis, DemandeDevis.prestataire_id).join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
            .outerjoin(CommissionDirecte, CommissionDirecte.devis_id == Devis.id).where(
                DemandeDevis.prestataire_id == prestataire_id if prestataire_id else true(),
                CommissionDirecte.id.is_(None), Devis.mode_paiement == "direct", _DEVIS_TENU, Devis.accepte_le >= depuis,
                or_(Devis.probleme_le.is_(None), Devis.probleme_traite_le.is_not(None), Devis.paye_le.is_not(None)),
                or_(Devis.paye_le.is_not(None), Devis.termine_le <= maintenant - delai,
                    and_(Devis.termine_le.is_(None), Devis.travaux_fin <= prevu)))):
        dues.append((son_prestataire, service_devis.totaux_du_devis(db, devis).ttc, {"devis_id": devis.id}))
    for qui, montant, sujet in dues:
        taux = paiements.commission(montant, db.get_one(Prestataire, qui), maintenant)
        db.add(CommissionDirecte(prestataire_id=qui, montant_centimes=montant, commission_centimes=taux,
                                 due_le=maintenant, **sujet))
    db.flush()
    return len(dues)


def _dues():
    """Les commissions à payer : pas celles d'un rendez-vous manqué ou d'un devis annulé ensuite."""
    return (select(CommissionDirecte).outerjoin(RendezVous, RendezVous.id == CommissionDirecte.rendez_vous_id)
            .outerjoin(Devis, Devis.id == CommissionDirecte.devis_id)
            .where(CommissionDirecte.commission_centimes > 0, or_(_RENDEZ_VOUS_TENU, _DEVIS_TENU)))


def dues_entre(db: Session, de: datetime, a: datetime) -> list[CommissionDirecte]:
    """Pour la facture du mois."""
    return list(db.scalars(_dues().where(CommissionDirecte.due_le >= de, CommissionDirecte.due_le < a)
                           .order_by(CommissionDirecte.due_le, CommissionDirecte.id)))


def prestataires_concernes() -> Select[tuple[int]]:
    return select(CommissionDirecte.prestataire_id).where(CommissionDirecte.commission_centimes > 0)


def reste_du(db: Session, prestataire_id: int) -> int:
    """Ex. 2,50 € + 6,00 € dus, 5,00 € déjà repris → 3,50 €."""
    dues = _dues().where(CommissionDirecte.prestataire_id == prestataire_id).subquery()
    total = db.scalar(select(func.coalesce(func.sum(dues.c.commission_centimes), 0))) or 0
    repris = db.scalar(
        select(func.coalesce(func.sum(Paiement.commission_directe_centimes), 0))
        .outerjoin(RendezVous, RendezVous.id == Paiement.rendez_vous_id).outerjoin(Devis, Devis.id == Paiement.devis_id)
        .outerjoin(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
        .where(Paiement.statut.in_(("a_payer", "paye", "verse")),
               or_(RendezVous.prestataire_id == prestataire_id, DemandeDevis.prestataire_id == prestataire_id))) or 0
    preleve = db.scalar(select(func.coalesce(func.sum(PrelevementCommission.montant_centimes), 0)).where(
        PrelevementCommission.prestataire_id == prestataire_id, PrelevementCommission.statut.in_(("en_cours", "reussi")))) or 0
    return max(0, int(total) - int(repris) - int(preleve))


def a_reprendre(db: Session, prestataire: Prestataire, montant: int, commission: int) -> int:
    """La part à reprendre sur un nouveau paiement par carte : au plus la moitié du prix avec la commission normale, pour
    que le prestataire touche toujours quelque chose ; le reste attend le paiement suivant.
    Ex. 60 € dus, paiement de 100 € : 50 € - 5 € = 45 € repris, 15 € restent dus."""
    db.scalar(select(Prestataire.id).where(Prestataire.id == prestataire.id).with_for_update())  # deux clients au même moment
    plafond = montant * reglages.COMMISSION_MAX_POURCENT // 100 - commission
    return max(0, min(reste_du(db, prestataire.id), plafond))
