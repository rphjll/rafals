"""Adresses de l'administration des comptes (écran Administration au lot 1.4)."""

from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import select

from app.modeles.comptes import Compte
from app.modeles.prestataires import Prestataire
from app.routes.dependances import Administrateur, Base, maintenant
from app.services import administration as service
from app.services import suspensions

routeur = APIRouter(prefix="/api/admin")


class CompteAdministre(BaseModel):
    id: int
    email: str
    prenom: str
    nom: str
    email_verifie: bool
    est_administrateur: bool
    ferme: bool
    cree_le: datetime


class Role(BaseModel):
    est_administrateur: bool


def visible(compte: Compte) -> CompteAdministre:
    return CompteAdministre(
        id=compte.id,
        email=compte.email,
        prenom=compte.prenom,
        nom=compte.nom,
        email_verifie=compte.email_verifie_le is not None,
        est_administrateur=compte.est_administrateur,
        ferme=compte.ferme_le is not None,
        cree_le=compte.cree_le,
    )


@routeur.get("/comptes")
def comptes(db: Base, _admin: Administrateur) -> list[CompteAdministre]:
    return [visible(c) for c in db.scalars(select(Compte).order_by(Compte.nom, Compte.prenom))]


@routeur.post("/comptes/{compte_id}/administrateur")
def changer_role(compte_id: int, role: Role, db: Base, admin: Administrateur) -> CompteAdministre:
    compte = service.changer_role_administrateur(
        db, admin, compte_id, est_administrateur=role.est_administrateur, maintenant=maintenant()
    )
    db.commit()
    return visible(compte)


# ---------- Comptes en attente de vérification (lot 19.13, RM-IA.md § 2.1) ----------


class TexteRefuse(BaseModel):
    quoi: str  # ex. « Votre message »
    texte: str
    grave: bool  # une menace
    cree_le: datetime


class CompteEnAttente(BaseModel):
    """Ex. Marc Durand, marc@…, depuis le 08/12 21 h, motif « Menace », 1 texte refusé."""

    compte_id: int
    nom: str
    email: str
    prestataire_id: int | None
    suspension_le: datetime
    motif: str
    textes: list[TexteRefuse]


@routeur.get("/suspensions")
def comptes_en_attente(db: Base, _admin: Administrateur) -> list[CompteEnAttente]:
    return [CompteEnAttente(
        compte_id=a.compte.id, nom=f"{a.compte.prenom} {a.compte.nom}", email=a.compte.email,
        prestataire_id=db.scalar(select(Prestataire.id).where(Prestataire.compte_id == a.compte.id)),
        suspension_le=a.compte.suspension_le or a.compte.cree_le, motif=a.compte.suspension_motif or "",
        textes=[TexteRefuse(quoi=t.quoi, texte=t.texte, grave=t.grave, cree_le=t.cree_le) for t in a.textes],
    ) for a in suspensions.en_attente(db)]


@routeur.post("/suspensions/{compte_id}/lever")
def lever_suspension(compte_id: int, db: Base, admin: Administrateur) -> dict[str, str]:
    suspensions.lever(db, admin, compte_id, maintenant())
    db.commit()
    return {"suspension": ""}


@routeur.post("/suspensions/{compte_id}/confirmer")
def confirmer_suspension(compte_id: int, db: Base, admin: Administrateur) -> dict[str, str]:
    suspensions.confirmer(db, admin, compte_id, maintenant())
    db.commit()
    return {"suspension": suspensions.CONFIRMEE}
