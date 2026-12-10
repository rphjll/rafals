"""Diplômes attestés sur l'honneur par un prestataire sans SIRET (10/12/2026, RM-METIERS-SANS-SIRET.md).

Un métier « diplome » (ex. Coiffeur / Coiffeuse, Infirmier) reste sous cadenas pour un prestataire sans SIRET vérifié,
tant qu'il n'a pas envoyé la photo de son diplôme ET coché « J'atteste avoir ce diplôme… ». Aucune vérification par
l'administrateur (décision de Raphael du 10/12/2026, choix B) : la photo est gardée. Au 3e signalement « faux diplôme »
venu de 3 clients différents qui ont eu un rendez-vous avec lui, le diplôme est retiré tout seul et le cadenas revient.
- Exemple 1 : Sarah, CAP coiffure, sans SIRET : photo + case → elle répond aux demandes de coiffure, « Coiffeur (diplômé) ».
- Exemple 2 : 3 clientes de Tom signalent son diplôme de coach sportif → retiré, Tom est prévenu, cadenas.
"""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.comptes import Compte
from app.modeles.diplomes import Diplome, SignalementDiplome
from app.modeles.metiers import Metier
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import fichiers, journal, mails, notifications
from app.services.erreurs import ErreurRegle

ATTESTATION = "J'atteste avoir ce diplôme. Un faux diplôme entraîne la fermeture de mon compte."

# Avec un SIRET vérifié (choix C de Raphael du 10/12/2026 : « la phrase doit etre simple et claire ») : une seule case,
# sans photo ni cadenas, pour un professionnel qui exerce un métier qui demande un SIRET (ex. Plombier, Coiffeur).
# La loi demande un diplôme ou de l'expérience pour ces métiers, même en auto-entreprise ; rafals l'a dit, il l'a coché.
QUALIFICATION = "J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers."


def qualification_a_cocher(db: Session, prestataire: Prestataire, metier_ids: list[int]) -> bool:
    """Vrai pour un SIRET vérifié qui n'a pas encore coché la case et exerce au moins un métier qui demande un SIRET.
    Ex. Karim, SIRET vérifié, Plombier → vrai ; Emma, SIRET vérifié, Jardinier seulement → faux."""
    if prestataire.siret_statut != "verifie" or prestataire.qualification_attestee_le is not None or not metier_ids:
        return False
    return db.scalar(select(func.count()).select_from(Metier).where(
        Metier.id.in_(metier_ids), Metier.acces_sans_siret != "libre")) > 0


def attester_qualification(db: Session, compte: Compte, prestataire: Prestataire, maintenant: datetime) -> None:
    if prestataire.siret_statut != "verifie":
        raise ErreurRegle("Cette case est pour un professionnel dont le SIRET est vérifié.")
    if prestataire.qualification_attestee_le is None:
        prestataire.qualification_attestee_le = maintenant
        journal.noter(db, auteur_id=compte.id, action="qualification_attestee", table_cible="prestataire",
                      ligne_id=prestataire.id, maintenant=maintenant)


def en_cours(db: Session, prestataire: Prestataire, metier_id: int) -> Diplome | None:
    return db.scalar(select(Diplome).where(Diplome.prestataire_id == prestataire.id, Diplome.metier_id == metier_id,
                                           Diplome.retire_le.is_(None)))


def metiers_diplomes(db: Session, prestataire: Prestataire) -> set[int]:
    """Les métiers pour lesquels il a un diplôme attesté en ce moment."""
    return set(db.scalars(select(Diplome.metier_id).where(Diplome.prestataire_id == prestataire.id,
                                                          Diplome.retire_le.is_(None))))


def _signalements(db: Session, diplome_id: int) -> int:
    return db.scalar(select(func.count()).select_from(SignalementDiplome).where(SignalementDiplome.diplome_id == diplome_id)) or 0


def _retire_apres_signalements(db: Session, prestataire: Prestataire, metier_id: int) -> bool:
    """Un diplôme de ce métier a déjà été retiré après 3 signalements : il ne peut pas le redéposer."""
    retires = db.scalars(select(Diplome.id).where(Diplome.prestataire_id == prestataire.id, Diplome.metier_id == metier_id,
                                                  Diplome.retire_le.is_not(None)))
    return any(_signalements(db, i) >= reglages.DIPLOME_SIGNALEMENTS_POUR_RETIRER for i in retires)


@dataclass
class MetierADiplome:
    """Une ligne de « Mon profil › Mes diplômes ». Ex. Coiffeur / Coiffeuse, attesté le 10/12/2026."""

    metier_id: int
    nom: str
    diplome_id: int | None
    atteste_le: datetime | None
    bloque: bool  # retiré après 3 signalements : il ne peut plus le redéposer


def mes_metiers_a_diplome(db: Session, prestataire: Prestataire, metier_ids: list[int]) -> list[MetierADiplome]:
    """Parmi ses métiers, ceux qui demandent un diplôme sans SIRET, avec leur état."""
    lignes = []
    for metier_id in metier_ids:
        metier = db.get_one(Metier, metier_id)
        if metier.acces_sans_siret != "diplome":
            continue
        diplome = en_cours(db, prestataire, metier_id)
        lignes.append(MetierADiplome(metier_id, metier.nom, diplome.id if diplome else None,
                                     diplome.atteste_le if diplome else None,
                                     diplome is None and _retire_apres_signalements(db, prestataire, metier_id)))
    return lignes


def attester(db: Session, compte: Compte, prestataire: Prestataire, metier_id: int, metier_ids: list[int], *, atteste: bool,
             nom_fichier: str, type_mime: str, contenu: bytes, maintenant: datetime) -> Diplome:
    """[Ajouter mon diplôme] : la photo (PDF, JPG ou PNG, 5 Mo au plus) et la case. Le cadenas s'en va tout de suite."""
    if prestataire.siret_statut == "verifie":
        raise ErreurRegle("Avec un SIRET vérifié, vous exercez tous vos métiers : pas besoin d'ajouter un diplôme ici.")
    metier = db.get(Metier, metier_id)
    if metier is None or metier_id not in metier_ids:
        raise ErreurRegle("Ajoutez d'abord ce métier à votre profil.", 404)
    if metier.acces_sans_siret != "diplome":
        raise ErreurRegle(f"« {metier.nom} » ne demande pas de diplôme : vous pouvez déjà l'exercer.")
    if en_cours(db, prestataire, metier_id) is not None:
        raise ErreurRegle(f"Votre diplôme pour « {metier.nom} » est déjà ajouté.", 409)
    if _retire_apres_signalements(db, prestataire, metier_id):
        raise ErreurRegle(f"Votre diplôme pour « {metier.nom} » a été retiré après plusieurs signalements de clients : "
                          "créez votre auto-entreprise pour exercer ce métier.", 403)
    if not atteste:
        raise ErreurRegle(f"Cochez la case : « {ATTESTATION} »")
    fichiers.verifier(contenu, type_mime, types_acceptes=set(reglages.ACCORD_TYPES_ACCEPTES),
                      taille_max_octets=reglages.ACCORD_TAILLE_MAX_OCTETS)
    fichier = fichiers.enregistrer(db, compte, nom_fichier=nom_fichier, type_mime=type_mime, contenu=contenu,
                                   maintenant=maintenant)
    diplome = Diplome(prestataire_id=prestataire.id, metier_id=metier_id, fichier_id=fichier.id, atteste_le=maintenant)
    db.add(diplome)
    db.flush()
    journal.noter(db, auteur_id=compte.id, action="attester_diplome", table_cible="diplome", ligne_id=diplome.id,
                  apres={"metier_id": metier_id, "fichier_id": fichier.id}, maintenant=maintenant)
    return diplome


def retirer(db: Session, prestataire: Prestataire, diplome_id: int, maintenant: datetime) -> None:
    """Il retire lui-même son diplôme (ex. mauvaise photo) : le cadenas revient, il peut en redéposer un."""
    diplome = db.get(Diplome, diplome_id)
    if diplome is None or diplome.prestataire_id != prestataire.id or diplome.retire_le is not None:
        raise ErreurRegle("Ce diplôme n'existe pas.", 404)
    diplome.retire_le = maintenant
    journal.noter(db, auteur_id=prestataire.compte_id, action="retirer_diplome", table_cible="diplome", ligne_id=diplome.id,
                  maintenant=maintenant)


def signaler(db: Session, client: Compte, diplome_id: int, maintenant: datetime) -> bool:
    """« Signaler un faux diplôme », par un client qui a eu un rendez-vous confirmé avec ce prestataire. Renvoie vrai si
    ce signalement est le 3e : le diplôme est retiré et le prestataire prévenu (rafals n'a rien d'autre à faire)."""
    diplome = db.get(Diplome, diplome_id)
    if diplome is None or diplome.retire_le is not None:
        raise ErreurRegle("Ce diplôme n'existe pas.", 404)
    prestataire = db.get_one(Prestataire, diplome.prestataire_id)
    a_eu_rdv = db.scalar(select(RendezVous.id).where(RendezVous.client_id == client.id,
                                                     RendezVous.prestataire_id == prestataire.id,
                                                     RendezVous.statut == "confirme").limit(1))
    if a_eu_rdv is None:
        raise ErreurRegle("Seul un client qui a eu un rendez-vous avec ce prestataire peut signaler son diplôme.", 403)
    try:
        with db.begin_nested():
            db.add(SignalementDiplome(diplome_id=diplome.id, compte_id=client.id, cree_le=maintenant))
            db.flush()
    except IntegrityError:
        raise ErreurRegle("Vous avez déjà signalé ce diplôme.", 409) from None
    if _signalements(db, diplome.id) < reglages.DIPLOME_SIGNALEMENTS_POUR_RETIRER:
        return False
    diplome.retire_le = maintenant
    metier = db.get_one(Metier, diplome.metier_id)
    journal.noter(db, auteur_id=None, action="diplome_retire_signalements", table_cible="diplome", ligne_id=diplome.id,
                  maintenant=maintenant)
    texte = (f"Plusieurs clients ont signalé votre diplôme pour « {metier.nom} » : il est retiré, et ce métier est de nouveau "
             "sous cadenas. Pour l'exercer, créez votre auto-entreprise depuis « Mon activité ».")
    notifications.prevenir(db, prestataire.compte_id, "Diplôme retiré", texte, "/profil", maintenant)
    compte = db.get_one(Compte, prestataire.compte_id)
    if compte.ferme_le is None:
        mails.envoyer_mail(compte.email, "rafals : votre diplôme est retiré", texte)
    return True
