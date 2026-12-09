"""Adresses de « Mon entreprise › Clients » (lot 20.2) : la liste unique clients rafals + prospects, les prospects et
l'historique des échanges. Réservé aux prestataires au SIRET vérifié et en prémium (routes/entreprise_acces.py). Règles : RM-ENTREPRISE-PROSPECTS.md."""

from dataclasses import asdict
from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.modeles.entreprise_prospects import NoteEchange, Prospect
from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.entreprise_acces import prestataire_entreprise
from app.services import entreprise_prospects as service

routeur = APIRouter(prefix="/api/moi/entreprise")


class PersonneVisible(BaseModel):
    cle: str
    client_id: int | None
    prospect_id: int | None
    nom: str
    telephone: str | None
    email: str | None
    ville: str | None
    etat: str
    source: str | None
    rendez_vous: int
    devis: int
    paye_centimes: int
    prochain_rendez_vous: datetime | None
    peut_ecrire: bool
    notes: int
    derniere_note: str | None
    derniere_note_le: datetime | None
    vu_le: datetime


class ProspectSaisi(BaseModel):
    nom: str
    telephone: str | None = None
    email: str | None = None
    ville: str | None = None
    etat: str = "a_contacter"
    source: str | None = None
    client_id: int | None = None


class ProspectVisible(BaseModel):
    id: int
    nom: str
    telephone: str | None
    email: str | None
    ville: str | None
    etat: str
    source: str | None
    client_id: int | None
    cree_le: datetime


class NoteSaisie(BaseModel):
    prospect_id: int | None = None
    client_id: int | None = None
    texte: str


class TexteDeNote(BaseModel):
    texte: str


class NoteVisible(BaseModel):
    id: int
    prospect_id: int | None
    client_id: int | None
    texte: str
    cree_le: datetime


def _prospect(prospect: Prospect) -> ProspectVisible:
    return ProspectVisible(id=prospect.id, nom=prospect.nom, telephone=prospect.telephone, email=prospect.email,
                           ville=prospect.ville, etat=prospect.etat, source=prospect.source,
                           client_id=prospect.client_compte_id, cree_le=prospect.cree_le)


def _note(note: NoteEchange) -> NoteVisible:
    return NoteVisible(id=note.id, prospect_id=note.prospect_id, client_id=note.client_compte_id, texte=note.texte,
                       cree_le=note.cree_le)


class MoisClientsVisible(BaseModel):
    cle: str
    libelle: str
    libelle_long: str
    nouveaux: int
    revenus: int


class EvolutionClientsVisible(BaseModel):
    total: int
    nouveaux_mois: int
    nouveaux_mois_precedent: int
    fideles: int
    mois: list[MoisClientsVisible]


# ---------- Liste et prospects ----------


@routeur.get("/prospects")
def ma_liste(db: Base, compte: CompteConnecte) -> list[PersonneVisible]:
    """Clients rafals et prospects, en une seule liste sans doublon, la dernière nouvelle d'abord."""
    personnes = service.liste(db, prestataire_entreprise(db, compte), maintenant())
    return [PersonneVisible(**asdict(p)) for p in personnes]


@routeur.get("/clients/evolution")
def evolution_des_clients(db: Base, compte: CompteConnecte) -> EvolutionClientsVisible:
    """Le petit graphique de l'onglet « Clients » : nouveaux clients et clients revenus, mois par mois sur 12 mois."""
    return EvolutionClientsVisible(**asdict(service.evolution(db, prestataire_entreprise(db, compte), maintenant())))


@routeur.post("/prospects", status_code=201)
def ajouter_prospect(donnees: ProspectSaisi, db: Base, compte: CompteConnecte) -> ProspectVisible:
    prospect = service.ajouter(db, prestataire_entreprise(db, compte), service.Saisie(**donnees.model_dump()), compte.id,
                               maintenant())
    db.commit()
    return _prospect(prospect)


@routeur.post("/prospects/{prospect_id}")
def modifier_prospect(prospect_id: int, donnees: ProspectSaisi, db: Base, compte: CompteConnecte) -> ProspectVisible:
    prospect = service.modifier(db, prestataire_entreprise(db, compte), prospect_id, service.Saisie(**donnees.model_dump()),
                                compte.id, maintenant())
    db.commit()
    return _prospect(prospect)


@routeur.post("/prospects/{prospect_id}/supprimer")
def supprimer_prospect(prospect_id: int, db: Base, compte: CompteConnecte) -> dict[str, int]:
    nombre = service.supprimer(db, prestataire_entreprise(db, compte), prospect_id, compte.id, maintenant())
    db.commit()
    return {"notes_supprimees": nombre}


# ---------- Historique des échanges ----------


@routeur.get("/notes")
def historique(db: Base, compte: CompteConnecte, prospect_id: int | None = None, client_id: int | None = None) -> list[NoteVisible]:
    """Ex. /notes?prospect_id=7 ; pour une ligne réunie : /notes?prospect_id=7&client_id=41."""
    return [_note(n) for n in service.notes(db, prestataire_entreprise(db, compte), prospect_id, client_id)]


@routeur.post("/notes", status_code=201)
def ajouter_note(donnees: NoteSaisie, db: Base, compte: CompteConnecte) -> NoteVisible:
    note = service.noter(db, prestataire_entreprise(db, compte), prospect_id=donnees.prospect_id, client_id=donnees.client_id,
                         texte=donnees.texte, maintenant=maintenant())
    db.commit()
    return _note(note)


@routeur.post("/notes/{note_id}")
def corriger_note(note_id: int, donnees: TexteDeNote, db: Base, compte: CompteConnecte) -> NoteVisible:
    note = service.corriger_note(db, prestataire_entreprise(db, compte), note_id, donnees.texte)
    db.commit()
    return _note(note)


@routeur.post("/notes/{note_id}/supprimer")
def supprimer_note(note_id: int, db: Base, compte: CompteConnecte) -> dict[str, bool]:
    service.supprimer_note(db, prestataire_entreprise(db, compte), note_id)
    db.commit()
    return {"supprimee": True}
