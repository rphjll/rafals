"""Tableau de bord de l'administrateur et suivi des paiements (RM-ADMINISTRATION.md, lot 6.1 ; choix proposés par
Claude le 03/10/2026, à valider par Raphael). Lecture seule : rien n'est enregistré, tout se calcule à la demande."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.avis import Avis
from app.modeles.demandes import Demande
from app.modeles.comptes import Compte
from app.modeles.fichiers import AccordParental
from app.modeles.metiers import PropositionMetier
from app.modeles.paiements import Paiement, PrelevementCommission
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import absences, devis, signalements
from app.services import avis as service_avis

PARIS = reglages.FUSEAU_AFFICHAGE
PAYES = ("paye", "verse")  # paiements par carte gardés (ni abandonnés, ni remboursés)
PAIEMENTS_PAR_PAGE = 30
# Sa commission sur le paiement, et la part reprise pour les paiements en direct d'avant (paiements.pour_rafals)
POUR_RAFALS = Paiement.commission_centimes + Paiement.commission_directe_centimes



def commission_prelevee(db: Session, de: datetime, a: datetime | None = None) -> int:
    """Prise sur la carte des prestataires pour leurs paiements en direct (espèces…), en plus de POUR_RAFALS."""
    conditions = [PrelevementCommission.statut == "reussi", PrelevementCommission.regle_le >= de]
    if a is not None:
        conditions.append(PrelevementCommission.regle_le < a)
    return db.scalar(select(func.coalesce(func.sum(PrelevementCommission.montant_centimes), 0)).where(*conditions)) or 0


@dataclass
class ATraiter:
    """Ce qui attend une décision de l'administrateur ; la clé est l'onglet de l'écran."""

    accords: int
    absences: int
    devis: int
    propositions: int
    signalements: int


@dataclass
class Activite:
    """L'activité depuis le 1er du mois (heure de Paris), et ce qui est en ligne en ce moment."""

    mois: str  # « 2026-10 »
    nouveaux_comptes: int
    prestataires_actifs: int
    demandes_ouvertes: int
    rendez_vous: int
    paiements: int
    paiements_centimes: int
    commission_centimes: int
    rembourses: int


def a_traiter(db: Session) -> ATraiter:
    """Ex. « 2 accords, 1 absence contestée, 0 problème de devis » (plus d'avis signalés depuis le lot 19.10)."""
    def compter(requete) -> int:
        return db.scalar(requete) or 0

    return ATraiter(
        accords=compter(select(func.count()).select_from(AccordParental).where(AccordParental.statut == "en_attente")),
        absences=len(absences.contestations_a_trancher(db)),
        devis=len(devis.problemes_a_traiter(db)),
        propositions=compter(select(func.count()).select_from(PropositionMetier).where(PropositionMetier.statut == "en_attente")),
        signalements=len(signalements.a_traiter(db)),
    )


def debut_du_mois(maintenant: datetime) -> datetime:
    return maintenant.astimezone(PARIS).replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def activite(db: Session, maintenant: datetime) -> Activite:
    """Ex. « Octobre 2026 : 14 paiements par carte · 812,00 € · commission 40,60 € »."""
    depuis = debut_du_mois(maintenant)

    def compter(modele, *conditions) -> int:
        return db.scalar(select(func.count()).select_from(modele).where(*conditions)) or 0

    payes = (Paiement.statut.in_(PAYES), Paiement.paye_le >= depuis)
    return Activite(
        mois=f"{depuis:%Y-%m}",
        nouveaux_comptes=compter(Compte, Compte.cree_le >= depuis),
        prestataires_actifs=compter(Prestataire, Prestataire.statut == "actif"),
        demandes_ouvertes=compter(Demande, Demande.statut == "ouverte"),
        rendez_vous=compter(RendezVous, RendezVous.cree_le >= depuis),
        paiements=compter(Paiement, *payes),
        paiements_centimes=db.scalar(select(func.coalesce(func.sum(Paiement.montant_centimes), 0)).where(*payes)) or 0,
        commission_centimes=(db.scalar(select(func.coalesce(func.sum(POUR_RAFALS), 0)).where(*payes)) or 0)
        + commission_prelevee(db, depuis),
        rembourses=compter(Paiement, Paiement.statut == "rembourse", Paiement.rembourse_le >= depuis),
    )


@dataclass
class Mois:
    """Une ligne des « 12 derniers mois » (statistiques détaillées, décision de Claude du 09/12/2026, point 7 « ok »)."""

    mois: str  # « 2026-12 »
    nouveaux_comptes: int
    nouveaux_prestataires: int
    demandes: int  # demandes publiées
    rendez_vous: int  # rendez-vous pris (tous, même annulés ensuite)
    annules: int  # rendez-vous annulés (par le client ou le prestataire)
    paiements_centimes: int  # payé par carte, gardé
    commission_centimes: int  # prise par rafals sur ces paiements (remboursés exclus)
    avis: int
    note_moyenne: float | None  # moyenne des avis du mois (même calcul que partout)


def _mois_avant(debut: datetime, n: int) -> datetime:
    annee, mois = divmod(debut.year * 12 + debut.month - 1 - n, 12)
    return debut.replace(year=annee, month=mois + 1)


def douze_mois(db: Session, maintenant: datetime) -> list[Mois]:
    """Les 12 derniers mois, le plus récent d'abord, mois en cours compris (heure de Paris).
    Ex. « Décembre 2026 : 14 nouveaux comptes dont 3 prestataires · 22 rendez-vous, 2 annulés · 812,00 € par carte ·
    6 avis, 4,7 ★ »."""
    ce_mois = debut_du_mois(maintenant)
    lignes = []
    for n in range(12):
        de, a = _mois_avant(ce_mois, n), _mois_avant(ce_mois, n - 1)

        def compter(modele, *conditions) -> int:
            return db.scalar(select(func.count()).select_from(modele).where(*conditions)) or 0

        somme_avis, nombre_avis = db.execute(select(func.coalesce(func.sum(Avis.note), 0), func.count()).where(
            Avis.cree_le >= de, Avis.cree_le < a, Avis.retire_le.is_(None), Avis.cache_le.is_(None))).one()
        lignes.append(Mois(
            mois=f"{de:%Y-%m}",
            nouveaux_comptes=compter(Compte, Compte.cree_le >= de, Compte.cree_le < a),
            nouveaux_prestataires=compter(Prestataire, Prestataire.cree_le >= de, Prestataire.cree_le < a),
            demandes=compter(Demande, Demande.cree_le >= de, Demande.cree_le < a),
            rendez_vous=compter(RendezVous, RendezVous.cree_le >= de, RendezVous.cree_le < a),
            annules=compter(RendezVous, RendezVous.statut.in_(("annule_client", "annule_prestataire")),
                            RendezVous.statut_change_le >= de, RendezVous.statut_change_le < a),
            paiements_centimes=db.scalar(select(func.coalesce(func.sum(Paiement.montant_centimes), 0)).where(
                Paiement.statut.in_(PAYES), Paiement.paye_le >= de, Paiement.paye_le < a)) or 0,
            commission_centimes=(db.scalar(select(func.coalesce(func.sum(POUR_RAFALS), 0)).where(
                Paiement.statut.in_(PAYES), Paiement.paye_le >= de, Paiement.paye_le < a)) or 0) + commission_prelevee(db, de, a),
            avis=int(nombre_avis), note_moyenne=service_avis.moyenne(int(somme_avis), int(nombre_avis)),
        ))
    return lignes


def paiements(db: Session, page: int) -> tuple[list[Paiement], int]:
    """Tous les paiements par carte, le plus récent d'abord, 30 par page ; et le nombre total."""
    total = db.scalar(select(func.count()).select_from(Paiement)) or 0
    lignes = db.scalars(select(Paiement).order_by(Paiement.id.desc()).limit(PAIEMENTS_PAR_PAGE)
                        .offset((max(page, 1) - 1) * PAIEMENTS_PAR_PAGE))
    return list(lignes), total
