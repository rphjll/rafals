"""Qui a le droit de faire quoi. Règles : RM-COMPTES.md (inscription, âge minimum)."""

from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.comptes import Compte
from app.modeles.fichiers import AccordParental
from app.services.comptes import age_le
from app.services.erreurs import ErreurRegle


def accord_parental_necessaire(compte: Compte, maintenant: datetime) -> bool:
    """Vrai pour un compte de moins de 18 ans. Compte fermé (date effacée) : faux."""
    if compte.date_naissance is None:
        return False
    return age_le(compte.date_naissance, maintenant.date()) < reglages.AGE_MAJORITE


def accord_parental_accepte(db: Session, compte: Compte) -> bool:
    return (
        db.scalar(
            select(AccordParental.id).where(AccordParental.compte_id == compte.id, AccordParental.statut == "accepte")
        )
        is not None
    )


def peut_reserver_ou_publier(db: Session, compte: Compte, maintenant: datetime) -> bool:
    """Adresse vérifiée ET (18 ans ou plus, OU accord des parents accepté).
    Ex. Lucas, 16 ans, adresse vérifiée, accord en attente → non ; accord accepté → oui."""
    if compte.email_verifie_le is None:
        return False
    return not accord_parental_necessaire(compte, maintenant) or accord_parental_accepte(db, compte)


# ---------- Moins de 15 ans : l'accord des parents avant tout (décision de Raphael du 11/12/2026, « A ») ----------


def en_attente_des_parents(db: Session, compte: Compte, maintenant: datetime) -> bool:
    """Moins de 15 ans sans accord des parents accepté : le compte peut seulement regarder (ni message, ni abonnement,
    ni réservation). Ex. Noé, 14 ans, accord en attente → vrai ; signé par sa mère → faux ; Lucas, 16 ans → faux."""
    if compte.date_naissance is None or age_le(compte.date_naissance, maintenant.date()) >= reglages.AGE_ACCORD_POUR_TOUT:
        return False
    return not accord_parental_accepte(db, compte)


def exiger_accord_avant_15_ans(db: Session, compte: Compte, maintenant: datetime) -> None:
    if en_attente_des_parents(db, compte, maintenant):
        raise ErreurRegle(
            f"Tu as moins de {reglages.AGE_ACCORD_POUR_TOUT} ans : il faut d'abord l'accord de tes parents "
            "(Mon profil › Mon compte › Accord de tes parents). En attendant, tu peux seulement regarder.",
            403,
        )


# ---------- 16 ans pour proposer ses services (décision de Raphael du 11/12/2026) ----------


def proposer_possible_le(compte: Compte, maintenant: datetime) -> date | None:
    """Le jour de ses 16 ans s'il ne les a pas encore, sinon None. Né un 29 février : le 1er mars.
    Ex. Emma, née le 12/05/2012, le 11/12/2026 → 12/05/2028 ; Lucas, 17 ans → None."""
    naissance = compte.date_naissance
    if naissance is None or age_le(naissance, maintenant.date()) >= reglages.AGE_MINIMUM_PRESTATAIRE:
        return None
    annee = naissance.year + reglages.AGE_MINIMUM_PRESTATAIRE
    try:
        return naissance.replace(year=annee)
    except ValueError:  # 29 février d'une année qui n'en a pas
        return date(annee, 3, 1)


def exiger_age_prestataire(compte: Compte, maintenant: datetime) -> None:
    """« Proposer mes services » refusé avant 16 ans. La date de naissance ne se change pas : si elle est fausse,
    il faut créer un nouveau compte."""
    jour = proposer_possible_le(compte, maintenant)
    if jour is not None:
        raise ErreurRegle(
            f"Il faut avoir au moins {reglages.AGE_MINIMUM_PRESTATAIRE} ans pour proposer vos services sur rafals : "
            f"vous pourrez le faire à partir du {jour:%d/%m/%Y}. La date de naissance d'un compte ne peut pas être "
            "changée : si la vôtre est fausse, il faut créer un nouveau compte.",
            403,
        )
