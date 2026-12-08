"""Adresses des notifications sur le téléphone (lot 8.7) et de l'onglet « Notifications » du site (lot 19.3).
Règles : RM-ALERTES.md, RM-APPLICATION.md, RM-NOTIFICATIONS.md."""

from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app import config
from app.routes.comptes import Message
from app.routes.dependances import Base, CompteConnecte, maintenant
from app.services import boite_notifications as boite
from app.services import notifications as service

routeur = APIRouter(prefix="/api")


class Cle(BaseModel):
    """La clé publique que le navigateur demande pour s'abonner ; None = notifications pas encore branchées."""

    cle: str | None


class NouvelAppareil(BaseModel):
    """Ce que le navigateur donne quand on clique « Autoriser »."""

    adresse: str = Field(min_length=10, max_length=2000)
    cle_publique: str = Field(min_length=10, max_length=500)
    cle_secrete: str = Field(min_length=10, max_length=500)


class AdresseAppareil(BaseModel):
    adresse: str = Field(min_length=10, max_length=2000)


class EtatAppareil(BaseModel):
    """Cet appareil est-il enregistré pour ce compte ?"""

    active: bool


@routeur.get("/notifications/cle")
def cle() -> Cle:
    return Cle(cle=config.VAPID_PUBLIQUE if service.disponible() else None)


@routeur.post("/moi/appareils/etat")
def etat(donnees: AdresseAppareil, db: Base, compte: CompteConnecte) -> EtatAppareil:
    appareil = service.appareil_de(db, donnees.adresse)
    return EtatAppareil(active=appareil is not None and appareil.compte_id == compte.id)


@routeur.post("/moi/appareils")
def activer(donnees: NouvelAppareil, db: Base, compte: CompteConnecte) -> Message:
    moment = maintenant()
    service.enregistrer(db, compte, donnees.adresse, donnees.cle_publique, donnees.cle_secrete, moment)
    service.prevenir(db, compte.id, "rafals", "Les notifications sont activées sur cet appareil.", "/parametres#notifications", moment)
    db.commit()
    return Message(message="Notifications activées sur cet appareil.")


@routeur.post("/moi/appareils/couper")
def couper(donnees: AdresseAppareil, db: Base, compte: CompteConnecte) -> Message:
    service.couper(db, compte, donnees.adresse)
    db.commit()
    return Message(message="Notifications coupées sur cet appareil.")


# ---------- Onglet « Notifications » (lot 19.3) ----------


class NotificationVisible(BaseModel):
    """Ex. « Rendez-vous annulé », « Votre rendez-vous Coupe femme du mardi 15/12… », « /mon-agenda », non lue."""

    id: int
    titre: str
    texte: str
    lien: str | None
    cree_le: datetime
    lue: bool


class MesNotifications(BaseModel):
    notifications: list[NotificationVisible]
    non_lues: int


def _miennes(db: Base, compte) -> MesNotifications:
    return MesNotifications(non_lues=boite.non_lues(db, compte), notifications=[NotificationVisible(
        id=n.id, titre=n.titre, texte=n.texte, lien=n.lien, cree_le=n.cree_le, lue=n.lue_le is not None)
        for n in boite.liste(db, compte)])


@routeur.get("/moi/notifications")
def mes_notifications(db: Base, compte: CompteConnecte) -> MesNotifications:
    return _miennes(db, compte)


@routeur.get("/moi/notifications/non-lues")
def nombre_non_lues(db: Base, compte: CompteConnecte) -> dict[str, int]:
    """La pastille du menu. Ex. {"non_lues": 3}."""
    return {"non_lues": boite.non_lues(db, compte)}


@routeur.post("/moi/notifications/tout-lire")
def tout_lire(db: Base, compte: CompteConnecte) -> MesNotifications:
    boite.tout_lire(db, compte, maintenant())
    db.commit()
    return _miennes(db, compte)


@routeur.post("/moi/notifications/tout-supprimer")
def tout_supprimer(db: Base, compte: CompteConnecte) -> MesNotifications:
    boite.tout_supprimer(db, compte)
    db.commit()
    return _miennes(db, compte)


@routeur.post("/moi/notifications/{notification_id}/lue")
def lire(notification_id: int, db: Base, compte: CompteConnecte) -> MesNotifications:
    boite.lire(db, compte, notification_id, maintenant())
    db.commit()
    return _miennes(db, compte)


@routeur.post("/moi/notifications/{notification_id}/supprimer")
def supprimer(notification_id: int, db: Base, compte: CompteConnecte) -> MesNotifications:
    boite.supprimer(db, compte, notification_id)
    db.commit()
    return _miennes(db, compte)
