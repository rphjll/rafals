"""rafals gratuit et rafals prémium. Règles : RM-PAIEMENTS.md § N15 (décisions de Raphael du 08/12/2026).

- gratuit : le minimum pour travailler, aucune commission ; prémium : tout, avec la commission mensuelle (N14).
- Chaque prestataire choisit. Passer en prémium compte tout de suite ; revenir au gratuit compte le 1er du mois suivant.
- Tant que config.PREMIUM_OUVERT est faux (lancement), tout le monde est en gratuit, quelle que soit la formule enregistrée.
"""

from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config
from app.modeles.comptes import Compte
from app.modeles.prestataires import Prestataire
from app.services import journal
from app.services.erreurs import ErreurRegle
from app.services.prestataires import aujourd_hui

GRATUIT = "gratuit"
PREMIUM = "premium"

# Message montré quand un prestataire en gratuit essaie une fonction prémium.
MESSAGE_PREMIUM = "Réservé à rafals prémium. Vous pouvez y passer dans « Paramètres › Ma formule »."
# Le même, tant que le prémium est fermé (N19) : personne ne peut encore y passer.
MESSAGE_FERME = "Cette fonction ouvre bientôt."
# Message montré à un client qui demande une fonction prémium à un prestataire en gratuit.
MESSAGE_PRESTATAIRE_GRATUIT = "Ce prestataire utilise rafals gratuit : cette fonction n'est pas proposée. Écrivez-lui pour vous mettre d'accord."


def premium_ouvert() -> bool:
    return config.PREMIUM_OUVERT


def premier_du_mois_suivant(jour: date) -> date:
    """20/04/2027 → 01/05/2027 ; 15/12/2027 → 01/01/2028."""
    return date(jour.year + 1, 1, 1) if jour.month == 12 else date(jour.year, jour.month + 1, 1)


def formule_du_jour(prestataire: Prestataire, maintenant: datetime) -> str:
    """La formule qui s'applique aujourd'hui (un retour au gratuit prévu compte dès sa date, même avant la tâche du jour).
    Ex. Karim, prémium, retour le 01/05 : « premium » le 30/04, « gratuit » le 01/05."""
    if prestataire.retour_gratuit_le is not None and aujourd_hui(maintenant) >= prestataire.retour_gratuit_le:
        return GRATUIT
    return prestataire.formule


def a_le_premium(prestataire: Prestataire | None, maintenant: datetime) -> bool:
    return prestataire is not None and premium_ouvert() and formule_du_jour(prestataire, maintenant) == PREMIUM


def a_le_premium_aujourdhui(prestataire: Prestataire | None) -> bool:
    """Pareil que a_le_premium, à l'heure actuelle (pour les calculs qui ne reçoivent pas l'heure)."""
    return a_le_premium(prestataire, datetime.now(UTC))


def exiger_premium(prestataire: Prestataire, maintenant: datetime) -> None:
    """Pour une action du prestataire lui-même (faire un devis, activer la carte…)."""
    if not a_le_premium(prestataire, maintenant):
        raise ErreurRegle(MESSAGE_PREMIUM if premium_ouvert() else MESSAGE_FERME, 403)


def exiger_prestataire_premium(prestataire: Prestataire, maintenant: datetime) -> None:
    """Pour une action d'un client envers un prestataire (demander un devis, s'abonner…)."""
    if not a_le_premium(prestataire, maintenant):
        raise ErreurRegle(MESSAGE_PRESTATAIRE_GRATUIT, 403)


def passer_en_premium(db: Session, compte: Compte, prestataire: Prestataire, maintenant: datetime) -> Prestataire:
    """Tout de suite. Annule aussi un retour au gratuit prévu (le prestataire a changé d'avis)."""
    if not premium_ouvert():
        raise ErreurRegle("rafals prémium n'est pas encore ouvert.", 409)
    avant = {"formule": prestataire.formule, "retour_gratuit_le": _texte(prestataire.retour_gratuit_le)}
    if formule_du_jour(prestataire, maintenant) == PREMIUM and prestataire.retour_gratuit_le is None:
        return prestataire
    prestataire.formule = PREMIUM
    prestataire.retour_gratuit_le = None
    journal.noter(db, auteur_id=compte.id, action="passer_premium", table_cible="prestataire", ligne_id=prestataire.id,
                  avant=avant, apres={"formule": PREMIUM, "retour_gratuit_le": None}, maintenant=maintenant)
    db.flush()
    return prestataire


def revenir_au_gratuit(db: Session, compte: Compte, prestataire: Prestataire, maintenant: datetime) -> Prestataire:
    """Le 1er du mois suivant. Ex. demandé le 20/04 → prémium jusqu'au 30/04, gratuit à partir du 01/05."""
    if formule_du_jour(prestataire, maintenant) == GRATUIT:
        return prestataire
    if prestataire.retour_gratuit_le is not None:
        return prestataire
    prestataire.retour_gratuit_le = premier_du_mois_suivant(aujourd_hui(maintenant))
    journal.noter(db, auteur_id=compte.id, action="revenir_gratuit", table_cible="prestataire", ligne_id=prestataire.id,
                  avant={"retour_gratuit_le": None}, apres={"retour_gratuit_le": _texte(prestataire.retour_gratuit_le)},
                  maintenant=maintenant)
    db.flush()
    return prestataire


def appliquer_retours(db: Session, maintenant: datetime) -> int:
    """Tâche du serveur (toutes les heures) : enregistre les retours au gratuit arrivés à leur date. Renvoie leur nombre."""
    jour = aujourd_hui(maintenant)
    faits = 0
    for prestataire in db.scalars(
        select(Prestataire).where(Prestataire.retour_gratuit_le.is_not(None), Prestataire.retour_gratuit_le <= jour)
    ).all():
        date_prevue = prestataire.retour_gratuit_le
        prestataire.formule = GRATUIT
        prestataire.retour_gratuit_le = None
        journal.noter(db, auteur_id=None, action="retour_gratuit_applique", table_cible="prestataire",
                      ligne_id=prestataire.id, avant={"formule": PREMIUM, "retour_gratuit_le": _texte(date_prevue)},
                      apres={"formule": GRATUIT}, maintenant=maintenant)
        faits += 1
    return faits


def _texte(jour: date | None) -> str | None:
    return jour.isoformat() if jour else None
