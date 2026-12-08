"""Adresses de l'administration des comptes (écran Administration au lot 1.4)."""

from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import select

from app.modeles.comptes import Compte
from app.modeles.prestataires import Prestataire
from app.routes.dependances import Administrateur, Base, maintenant
from app.services import administration as service
from app.services import communications, suspensions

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
    suspension: str | None = None  # « verification » ou « confirmee » (lots 19.13 et 19.17)
    suspension_motif: str | None = None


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
        suspension=compte.suspension,
        suspension_motif=compte.suspension_motif,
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


class Motif(BaseModel):
    motif: str


@routeur.post("/comptes/{compte_id}/suspendre")
def suspendre_compte(compte_id: int, donnees: Motif, db: Base, admin: Administrateur) -> CompteAdministre:
    """Suspension décidée par l'administrateur (lot 19.17) : confirmée tout de suite ; [Lever] la retire."""
    compte = suspensions.suspendre_par_administrateur(db, admin, compte_id, donnees.motif, maintenant())
    db.commit()
    return visible(compte)


# ---------- Journal, retours, réservations (lot 19.17 : écrans de lecture) ----------


class LigneJournal(BaseModel):
    """Ex. 08/12/2026 21:04 · Raphael Jallu · bloquer_prestataire · prestataire n° 12 · {statut: actif} → {statut: bloque}."""

    fait_le: datetime
    auteur: str  # « rafals » pour une action automatique
    action: str
    table_cible: str
    ligne_id: int | None
    avant: dict | None
    apres: dict | None


class PageJournal(BaseModel):
    lignes: list[LigneJournal]
    total: int
    par_page: int


def _noms(db: Base, ids: set[int]) -> dict[int, str]:
    return {c.id: f"{c.prenom} {c.nom}" for c in db.scalars(select(Compte).where(Compte.id.in_(ids)))} if ids else {}


@routeur.get("/journal")
def journal(db: Base, _admin: Administrateur, recherche: str = "", page: int = 1) -> PageJournal:
    lignes, total = service.journal_des_actions(db, recherche, page)
    noms = _noms(db, {j.auteur_id for j in lignes if j.auteur_id})
    return PageJournal(total=total, par_page=service.PAR_PAGE, lignes=[LigneJournal(
        fait_le=j.fait_le, auteur=noms.get(j.auteur_id, "?") if j.auteur_id else "rafals", action=j.action,
        table_cible=j.table_cible, ligne_id=j.ligne_id, avant=j.avant, apres=j.apres) for j in lignes])


class RetourAdministre(BaseModel):
    """Ex. Julie Martin · probleme · « Le bouton Publier ne répond pas » · /demandes/nouvelle · téléphone, Chrome."""

    id: int
    cree_le: datetime
    auteur: str
    email: str
    sorte: str
    texte: str
    page: str
    appareil: str
    navigateur: str
    statut: str  # a_traiter ou injurieux
    capture: bool


class PageRetours(BaseModel):
    lignes: list[RetourAdministre]
    total: int
    par_page: int


@routeur.get("/retours")
def retours(db: Base, _admin: Administrateur, page: int = 1) -> PageRetours:
    lignes, total = service.retours(db, page)
    comptes = {c.id: c for c in db.scalars(select(Compte).where(Compte.id.in_({r.auteur_id for r in lignes})))}
    return PageRetours(total=total, par_page=service.PAR_PAGE, lignes=[RetourAdministre(
        id=r.id, cree_le=r.cree_le, auteur=f"{comptes[r.auteur_id].prenom} {comptes[r.auteur_id].nom}",
        email=comptes[r.auteur_id].email, sorte=r.sorte, texte=r.texte, page=r.page, appareil=r.appareil,
        navigateur=r.navigateur, statut=r.statut, capture=r.fichier_id is not None) for r in lignes])


class RendezVousAdministre(BaseModel):
    """Ex. n° 128 · Coupe femme · mardi 15/12 10 h · Léa Martin · Marie Dupont · 35,00 € · confirme."""

    id: int
    titre: str
    debut: datetime
    prestataire_id: int
    prestataire: str
    client: str
    client_email: str
    prix_centimes: int | None
    statut: str
    absent: str | None


class PageRendezVous(BaseModel):
    lignes: list[RendezVousAdministre]
    total: int
    par_page: int


@routeur.get("/rendez-vous")
def rendez_vous(db: Base, _admin: Administrateur, recherche: str = "", page: int = 1) -> PageRendezVous:
    lignes, total = service.rendez_vous(db, recherche, page)
    clients = {c.id: c for c in db.scalars(select(Compte).where(Compte.id.in_({r.client_id for r in lignes})))}
    prestataires = {p.id: p.nom_affiche for p in db.scalars(select(Prestataire).where(
        Prestataire.id.in_({r.prestataire_id for r in lignes})))}
    return PageRendezVous(total=total, par_page=service.PAR_PAGE, lignes=[RendezVousAdministre(
        id=r.id, titre=r.titre, debut=r.debut, prestataire_id=r.prestataire_id, prestataire=prestataires[r.prestataire_id],
        client=f"{clients[r.client_id].prenom} {clients[r.client_id].nom}", client_email=clients[r.client_id].email,
        prix_centimes=r.prix_centimes, statut=r.statut, absent=r.absent) for r in lignes])


# ---------- Communications de l'administrateur (lot 19.4, RM-NOTIFICATIONS.md § 4) ----------


class NouvelleCommunication(BaseModel):
    """Ex. destinataires « prestataires », canal « les_deux », titre « Nouvelle fonction : les réductions »."""

    destinataires: str  # un, plusieurs, clients, prestataires
    emails: list[str] = []  # pour « un » ou « plusieurs »
    canal: str  # notification, email, les_deux
    titre: str
    texte: str


class CommunicationVisible(BaseModel):
    id: int
    cree_le: datetime
    auteur: str
    destinataires: str
    nombre_choisis: int | None  # « un » ou « plusieurs » : combien de comptes
    canal: str
    titre: str
    texte: str
    envoyes: int
    echecs: int


def _historique(db: Base) -> list[CommunicationVisible]:
    lignes = communications.historique(db)
    noms = _noms(db, {c.auteur_id for c in lignes})
    return [CommunicationVisible(
        id=c.id, cree_le=c.cree_le, auteur=noms.get(c.auteur_id, "?"), destinataires=c.destinataires,
        nombre_choisis=len(c.comptes_ids) if c.comptes_ids is not None else None, canal=c.canal, titre=c.titre,
        texte=c.texte, envoyes=c.envoyes, echecs=c.echecs) for c in lignes]


@routeur.get("/communications")
def historique_communications(db: Base, _admin: Administrateur) -> list[CommunicationVisible]:
    return _historique(db)


@routeur.post("/communications", status_code=201)
def envoyer_communication(donnees: NouvelleCommunication, db: Base, admin: Administrateur) -> list[CommunicationVisible]:
    communications.envoyer(db, admin, destinataires=donnees.destinataires, emails=donnees.emails, canal=donnees.canal,
                           titre=donnees.titre, texte=donnees.texte, maintenant=maintenant())
    db.commit()
    return _historique(db)


@routeur.post("/communications/tout-supprimer")
def vider_communications(db: Base, admin: Administrateur) -> list[CommunicationVisible]:
    communications.tout_supprimer(db, admin, maintenant())
    db.commit()
    return _historique(db)


@routeur.post("/communications/{communication_id}/supprimer")
def supprimer_communication(communication_id: int, db: Base, admin: Administrateur) -> list[CommunicationVisible]:
    communications.supprimer(db, admin, communication_id, maintenant())
    db.commit()
    return _historique(db)
