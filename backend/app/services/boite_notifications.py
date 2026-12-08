"""Onglet « Notifications » du site (lot 19.3, RM-NOTIFICATIONS.md § 2) : ce que rafals annonce à la personne.
Elles restent après lecture ; non lues en gras et en premier ; [Tout marquer comme lu] ; supprimer une ou toutes ;
on ne peut pas y répondre. Chaque notification part aussi sur le téléphone (Web Push) si la personne l'a activé.

Ce qui y va (choix de Claude du 08/12/2026, question « à décider » de la règle) : les annonces de rafals qui ne sont
pas une étape d'une demande ou d'une réservation (celles-là restent dans la Messagerie et les e-mails) :
- compte suspendu, en attente de vérification, suspension levée ou confirmée (lots 19.13 et 19.17) ;
- rendez-vous annulé parce que le prestataire est suspendu ou bloqué (RM-NOTIFICATIONS.md § 3) ;
- décisions de l'administrateur sur un signalement (profil bloqué, demande cachée, avertissement).
Conservation : jusqu'à ce que la personne les supprime (pas d'effacement automatique).

Ex. 1 : Marie a 3 non lues et 12 lues → pastille « 3 » ; [Tout marquer comme lu] → « 0 ».
Ex. 2 : Karim clique [Tout supprimer] → plus aucune notification."""

from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from app.modeles.comptes import Compte
from app.modeles.notifications import Notification
from app.modeles.rendez_vous import RendezVous
from app.services import notifications as appareils
from app.services.erreurs import ErreurRegle
from app.services.rendez_vous_communs import texte_moment

AFFICHEES_MAX = 200


def ajouter(db: Session, compte_id: int, titre: str, texte: str, lien: str | None, maintenant: datetime) -> Notification:
    """Ajoute la notification et la pousse sur les appareils activés. Le texte poussé ne contient jamais de nom complet
    ni de coordonnées (règle du lot 8.7) : rester général. Ex. titre « Rendez-vous annulé »."""
    notification = Notification(compte_id=compte_id, titre=titre, texte=texte, lien=lien, cree_le=maintenant)
    db.add(notification)
    db.flush()
    appareils.prevenir(db, compte_id, titre, texte, lien or "/notifications", maintenant)
    return notification


def liste(db: Session, compte: Compte) -> list[Notification]:
    """Non lues d'abord, puis les lues ; dans chaque groupe, la plus récente d'abord."""
    return list(db.scalars(select(Notification).where(Notification.compte_id == compte.id).order_by(
        Notification.lue_le.is_not(None), Notification.cree_le.desc(), Notification.id.desc()).limit(AFFICHEES_MAX)))


def non_lues(db: Session, compte: Compte) -> int:
    return db.scalar(select(func.count()).select_from(Notification).where(
        Notification.compte_id == compte.id, Notification.lue_le.is_(None))) or 0


def _la_mienne(db: Session, compte: Compte, notification_id: int) -> Notification:
    notification = db.get(Notification, notification_id)
    if notification is None or notification.compte_id != compte.id:
        raise ErreurRegle("Cette notification n'existe pas.", 404)
    return notification


def lire(db: Session, compte: Compte, notification_id: int, maintenant: datetime) -> None:
    """Un clic sur une notification la marque lue."""
    notification = _la_mienne(db, compte, notification_id)
    if notification.lue_le is None:
        notification.lue_le = maintenant


def tout_lire(db: Session, compte: Compte, maintenant: datetime) -> None:
    db.execute(update(Notification).where(Notification.compte_id == compte.id, Notification.lue_le.is_(None))
               .values(lue_le=maintenant))


def supprimer(db: Session, compte: Compte, notification_id: int) -> None:
    db.delete(_la_mienne(db, compte, notification_id))


def tout_supprimer(db: Session, compte: Compte) -> int:
    """Rend le nombre de notifications supprimées. Ex. 15."""
    return db.execute(delete(Notification).where(Notification.compte_id == compte.id)).rowcount or 0


def rendez_vous_annule(db: Session, rdv: RendezVous, maintenant: datetime) -> None:
    """Le client d'un prestataire suspendu ou bloqué (RM-NOTIFICATIONS.md § 3), en plus de l'e-mail.
    Ex. « Votre rendez-vous « Coupe femme » du mardi 15/12/2026 à 10 h 00 est annulé : … »."""
    ajouter(db, rdv.client_id, "Rendez-vous annulé",
            f"Votre rendez-vous « {rdv.titre} » du {texte_moment(rdv.debut)} est annulé : ce prestataire n'est plus "
            "disponible sur rafals pour le moment.", "/mon-agenda?calendrier=client", maintenant)
