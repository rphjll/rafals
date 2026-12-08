"""Communications de l'administrateur (lot 19.4, RM-NOTIFICATIONS.md § 4) : un message à un compte, à plusieurs, à
tous les clients ou à tous les prestataires ; par notification (onglet « Notifications » + téléphone si activé), par
e-mail, ou les deux. On ne peut pas y répondre. L'historique garde le résultat technique (envoyés, échecs), pas « lu ».

Choix de Claude (08/12/2026, « tout faire sans question ») :
- « tous les clients » = tous les comptes ouverts (tout compte peut réserver) ;
- « tous les prestataires » = les comptes ouverts qui ont un profil de prestataire pas arrêté ;
- « un » ou « plusieurs » : l'administrateur tape les adresses e-mail ;
- envoi tout de suite (pas de file d'attente : pas d'état « En attente ») ;
- l'e-mail est une information de service : il dit pourquoi on le reçoit et qu'on ne peut pas y répondre.

Ex. 1 : « Tous les prestataires », « Les deux », « Nouvelle fonction : les réductions » → 412 envoyés, 3 échecs.
Ex. 2 : « Plusieurs », marie@…, karim@…, « Notification » → 2 envoyés."""

import logging
import smtplib
from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.modeles.comptes import Compte
from app.modeles.notifications import Communication
from app.modeles.prestataires import Prestataire
from app.services import boite_notifications, journal, mails
from app.services.erreurs import ErreurRegle

journal_technique = logging.getLogger(__name__)

DESTINATAIRES = ("un", "plusieurs", "clients", "prestataires")
CANAUX = ("notification", "email", "les_deux")
TITRE = (3, 120)
TEXTE = (5, 2000)
PIED_EMAIL = ("\n\n—\nVous recevez ce message d'information parce que vous avez un compte rafals. "
              "Il n'est pas possible d'y répondre.")


def _comptes_choisis(db: Session, destinataires: str, emails: list[str]) -> list[Compte]:
    adresses = sorted({e.strip().lower() for e in emails if e.strip()})
    trouves = list(db.scalars(select(Compte).where(func.lower(Compte.email).in_(adresses), Compte.ferme_le.is_(None))))
    inconnues = sorted(set(adresses) - {c.email.lower() for c in trouves})
    if inconnues:
        raise ErreurRegle(f"Aucun compte ouvert pour : {', '.join(inconnues)}.")
    if destinataires == "un" and len(trouves) != 1:
        raise ErreurRegle("Écrivez une seule adresse e-mail (ou choisissez « Plusieurs »).")
    if destinataires == "plusieurs" and len(trouves) < 2:
        raise ErreurRegle("Écrivez au moins 2 adresses e-mail (ou choisissez « Un compte »).")
    return trouves


def destinataires_de(db: Session, destinataires: str, emails: list[str]) -> list[Compte]:
    if destinataires not in DESTINATAIRES:
        raise ErreurRegle("Choisissez à qui envoyer le message.")
    if destinataires in ("un", "plusieurs"):
        return _comptes_choisis(db, destinataires, emails)
    requete = select(Compte).where(Compte.ferme_le.is_(None))
    if destinataires == "prestataires":
        requete = requete.where(Compte.id.in_(select(Prestataire.compte_id).where(Prestataire.statut != "arrete")))
    return list(db.scalars(requete.order_by(Compte.id)))


def envoyer(db: Session, administrateur: Compte, *, destinataires: str, emails: list[str], canal: str, titre: str,
            texte: str, maintenant: datetime) -> Communication:
    titre, texte = (titre or "").strip(), (texte or "").strip()
    if canal not in CANAUX:
        raise ErreurRegle("Choisissez comment envoyer le message : notification, e-mail ou les deux.")
    if not TITRE[0] <= len(titre) <= TITRE[1]:
        raise ErreurRegle(f"Le titre doit faire entre {TITRE[0]} et {TITRE[1]} caractères.")
    if not TEXTE[0] <= len(texte) <= TEXTE[1]:
        raise ErreurRegle(f"Le message doit faire entre {TEXTE[0]} et {TEXTE[1]} caractères.")
    cibles = destinataires_de(db, destinataires, emails)
    if not cibles:
        raise ErreurRegle("Personne ne correspond à ce choix pour l'instant.")
    envoyes = echecs = 0
    for compte in cibles:
        reussi = True
        if canal in ("notification", "les_deux"):
            boite_notifications.ajouter(db, compte.id, titre, texte, None, maintenant)
        if canal in ("email", "les_deux"):
            try:
                mails.envoyer_mail(compte.email, f"rafals : {titre}", f"Bonjour {compte.prenom},\n\n{texte}{PIED_EMAIL}")
            except (OSError, smtplib.SMTPException):  # un serveur d'envoi en panne n'arrête pas les autres
                journal_technique.exception("Communication : e-mail non envoyé au compte %s", compte.id)
                reussi = False
        envoyes, echecs = envoyes + reussi, echecs + (not reussi)
    communication = Communication(
        auteur_id=administrateur.id, destinataires=destinataires, canal=canal, titre=titre, texte=texte,
        comptes_ids=[c.id for c in cibles] if destinataires in ("un", "plusieurs") else None,
        envoyes=envoyes, echecs=echecs, cree_le=maintenant)
    db.add(communication)
    db.flush()
    journal.noter(db, auteur_id=administrateur.id, action="envoyer_communication", table_cible="communication",
                  ligne_id=communication.id, apres={"destinataires": destinataires, "canal": canal, "titre": titre,
                                                    "envoyes": envoyes, "echecs": echecs}, maintenant=maintenant)
    return communication


def historique(db: Session) -> list[Communication]:
    return list(db.scalars(select(Communication).order_by(Communication.cree_le.desc(), Communication.id.desc())))


def supprimer(db: Session, administrateur: Compte, communication_id: int, maintenant: datetime) -> None:
    """Retire le message de l'historique seulement : les notifications déjà reçues restent chez les gens."""
    communication = db.get(Communication, communication_id)
    if communication is None:
        raise ErreurRegle("Ce message n'existe pas.", 404)
    journal.noter(db, auteur_id=administrateur.id, action="supprimer_communication", table_cible="communication",
                  ligne_id=communication.id, avant={"titre": communication.titre}, maintenant=maintenant)
    db.delete(communication)


def tout_supprimer(db: Session, administrateur: Compte, maintenant: datetime) -> int:
    nombre = db.execute(delete(Communication)).rowcount or 0
    journal.noter(db, auteur_id=administrateur.id, action="vider_communications", table_cible="communication",
                  ligne_id=None, avant={"nombre": nombre}, maintenant=maintenant)
    return nombre
