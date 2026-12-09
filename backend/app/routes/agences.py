"""Adresses des agences et de leurs employés (lot 19.18). Règles : RM-PRESTATAIRES.md « Lot 19.18 »."""

from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.modeles.comptes import Compte
from app.modeles.prestataires import Prestataire
from app.routes.dependances import Base, CompteConnecte, maintenant
from app.services import agences as service
from app.services import prestataires as service_prestataires
from app.services.messagerie import nom_du_client

routeur = APIRouter(prefix="/api")


class EmployeVisible(BaseModel):
    id: int
    nom: str  # « Sarah M. »
    email: str
    statut: str  # « invite » ou « actif »
    invite_le: datetime


class AgenceVisible(BaseModel):
    id: int
    nom_affiche: str
    ville: str
    siret: str | None
    siret_statut: str
    statut: str
    active: bool  # celle qu'il gère en ce moment
    stripe_commun: bool  # même compte Stripe qu'une autre de ses agences
    employes: list[EmployeVisible]


class InvitationVisible(BaseModel):
    id: int
    agence_id: int
    agence: str  # « Coiffure Léa Talence »
    statut: str  # « invite » : à accepter ; « actif » : j'y suis employé
    invite_le: datetime


class MesAgences(BaseModel):
    agences: list[AgenceVisible]  # vide : pas prestataire
    invitations: list[InvitationVisible]  # les agences qui m'invitent ou m'emploient


class Ajout(BaseModel):
    nom_affiche: str
    commune_id: int
    siret: str
    stripe_commun: bool = True


class Invitation(BaseModel):
    email: str


class Reponse(BaseModel):
    accepter: bool


class Creneau(BaseModel):
    debut: datetime
    fin: datetime
    motif: str | None = None
    metier_id: int | None = None


class RendezVousAgence(BaseModel):
    id: int
    debut: datetime
    fin: datetime
    statut: str
    client: str  # « Marie D. »


class AgendaAgence(BaseModel):
    agence_id: int
    agence: str
    rendez_vous: list[RendezVousAgence]
    creneaux_fermes: list[dict]


def _mes_agences(db: Base, compte: Compte) -> MesAgences:
    agences = service_prestataires.agences_de(db, compte)
    villes = service.villes_des_agences(db, [a.id for a in agences])
    active = service_prestataires.profil_de(db, compte)
    stripes = [a.stripe_compte for a in agences if a.stripe_compte]

    def employes(agence: Prestataire) -> list[EmployeVisible]:
        lignes = []
        for e in service.employes_de(db, agence):
            personne = db.get_one(Compte, e.compte_id)
            lignes.append(EmployeVisible(id=e.id, nom=nom_du_client(personne), email=personne.email, statut=e.statut,
                                         invite_le=e.invite_le))
        return lignes

    invitations = []
    for e in service.invitations_recues(db, compte):
        agence = db.get_one(Prestataire, e.prestataire_id)
        invitations.append(InvitationVisible(id=e.id, agence_id=agence.id, agence=agence.nom_affiche, statut=e.statut,
                                             invite_le=e.invite_le))
    return MesAgences(
        agences=[AgenceVisible(id=a.id, nom_affiche=a.nom_affiche, ville=villes.get(a.id, ""), siret=a.siret,
                               siret_statut=a.siret_statut, statut=a.statut, active=active is not None and a.id == active.id,
                               stripe_commun=bool(a.stripe_compte) and stripes.count(a.stripe_compte) > 1,
                               employes=employes(a)) for a in agences],
        invitations=invitations,
    )


@routeur.get("/moi/agences")
def mes_agences(db: Base, compte: CompteConnecte) -> MesAgences:
    return _mes_agences(db, compte)


@routeur.post("/moi/agences", status_code=201)
def ajouter(donnees: Ajout, db: Base, compte: CompteConnecte) -> MesAgences:
    service.ajouter(db, compte, service.NouvelleAgence(**donnees.model_dump()), maintenant())
    db.commit()
    return _mes_agences(db, compte)


@routeur.post("/moi/agences/{agence_id}/choisir")
def choisir(agence_id: int, db: Base, compte: CompteConnecte) -> MesAgences:
    service.choisir(db, compte, agence_id, maintenant())
    db.commit()
    return _mes_agences(db, compte)


@routeur.post("/moi/agences/{agence_id}/employes", status_code=201)
def inviter(agence_id: int, donnees: Invitation, db: Base, compte: CompteConnecte) -> MesAgences:
    service.inviter(db, compte, agence_id, donnees.email, maintenant())
    db.commit()
    return _mes_agences(db, compte)


@routeur.post("/moi/employes/{employe_id}/retirer")
def retirer(employe_id: int, db: Base, compte: CompteConnecte) -> MesAgences:
    """Le responsable retire un employé ; l'employé quitte l'agence ; ou une invitation est annulée."""
    service.retirer(db, compte, employe_id, maintenant())
    db.commit()
    return _mes_agences(db, compte)


@routeur.post("/moi/invitations/{employe_id}")
def repondre(employe_id: int, donnees: Reponse, db: Base, compte: CompteConnecte) -> MesAgences:
    service.repondre(db, compte, employe_id, donnees.accepter, maintenant())
    db.commit()
    return _mes_agences(db, compte)


# ---------- L'agenda d'une agence, pour son employé ----------


def _agenda(db: Base, agence: Prestataire) -> AgendaAgence:
    quand = maintenant()
    from app.services import agenda as service_agenda

    fermes = []
    for metier_id in {agence.metier_principal_id}:
        for b in service_agenda.blocages_a_venir(db, agence, metier_id, quand):
            fermes.append({"id": b.id, "debut": b.debut, "fin": b.fin, "motif": b.motif})
    return AgendaAgence(
        agence_id=agence.id, agence=agence.nom_affiche,
        rendez_vous=[RendezVousAgence(id=r.id, debut=r.debut, fin=r.fin, statut=r.statut,
                                      client=nom_du_client(db.get_one(Compte, r.client_id)))
                     for r in service.rendez_vous_a_venir(db, agence, quand)],
        creneaux_fermes=sorted(fermes, key=lambda f: f["debut"]),
    )


@routeur.get("/agences/{agence_id}/agenda")
def agenda_agence(agence_id: int, db: Base, compte: CompteConnecte) -> AgendaAgence:
    return _agenda(db, service.agence_de_travail(db, compte, agence_id))


@routeur.post("/agences/{agence_id}/creneaux-fermes", status_code=201)
def fermer(agence_id: int, donnees: Creneau, db: Base, compte: CompteConnecte) -> AgendaAgence:
    agence = service.agence_de_travail(db, compte, agence_id)
    service.fermer_creneau(db, compte, agence, donnees.debut, donnees.fin, donnees.motif, donnees.metier_id, maintenant())
    db.commit()
    return _agenda(db, agence)


@routeur.post("/agences/{agence_id}/creneaux-fermes/{blocage_id}/rouvrir")
def rouvrir(agence_id: int, blocage_id: int, db: Base, compte: CompteConnecte) -> AgendaAgence:
    agence = service.agence_de_travail(db, compte, agence_id)
    service.rouvrir_creneau(db, compte, agence, blocage_id, maintenant())
    db.commit()
    return _agenda(db, agence)
