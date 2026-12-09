"""Adresses de « Mon entreprise » › « À faire » (lot 20.3) : les tâches du prestataire.
Réservé aux prestataires au SIRET vérifié ET en prémium (routes/entreprise_acces.py, décision de Raphael du 08/12/2026).
Règles : RM-ENTREPRISE-TACHES.md."""

from dataclasses import asdict
from datetime import date, datetime, time
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.entreprise_acces import prestataire_entreprise
from app.services import entreprise_taches as service

routeur = APIRouter(prefix="/api/moi/entreprise/taches")


class TacheVisible(BaseModel):
    id: int
    titre: str
    detail: str | None
    echeance: date
    heure: time | None
    priorite: Literal["normale", "urgente"]
    faite_le: datetime | None
    groupe: Literal["en_retard", "aujourd_hui", "cette_semaine", "plus_tard", "faites"]
    lien_sorte: Literal["client", "prospect", "devis"] | None
    lien_id: int | None
    lien_texte: str | None
    cree_le: datetime


class Compteurs(BaseModel):
    en_retard: int
    aujourd_hui: int
    a_venir: int


class ListeTaches(BaseModel):
    taches: list[TacheVisible]
    faites_cachees: int  # tâches faites il y a plus de 30 jours, montrées seulement sur demande
    compteurs: Compteurs


class SaisieTache(BaseModel):
    titre: str
    echeance: date
    detail: str | None = None
    heure: time | None = None
    priorite: str = "normale"
    client_compte_id: int | None = None
    prospect_id: int | None = None
    devis_id: int | None = None


class Cocher(BaseModel):
    faite: bool


class Choix(BaseModel):
    id: int
    texte: str


class ChoixDeLiens(BaseModel):
    clients: list[Choix]
    prospects: list[Choix]
    prospects_disponibles: bool
    devis: list[Choix]


def _visible(vue: service.TacheVue) -> TacheVisible:
    return TacheVisible(**asdict(vue))


@routeur.get("")
def mes_taches(db: Base, compte: CompteConnecte, toutes_faites: bool = False) -> ListeTaches:
    """Toutes mes tâches, déjà rangées (« groupe ») et dans l'ordre d'affichage."""
    prestataire = prestataire_entreprise(db, compte)
    vues, cachees = service.liste(db, prestataire, maintenant(), toutes_faites)
    return ListeTaches(taches=[_visible(v) for v in vues], faites_cachees=cachees,
                       compteurs=Compteurs(**service.compter_taches(db, prestataire.id, maintenant())))


@routeur.get("/choix")
def choix_de_liens(db: Base, compte: CompteConnecte) -> ChoixDeLiens:
    """Les listes de la fenêtre d'une tâche : mes clients, mes prospects, mes devis."""
    choix = service.choix_de_liens(db, prestataire_entreprise(db, compte), maintenant())
    return ChoixDeLiens(**asdict(choix))


@routeur.get("/{tache_id}")
def une_tache(tache_id: int, db: Base, compte: CompteConnecte) -> TacheVisible:
    """Une tâche (sert aussi au lot 20.4 pour montrer la tâche liée à un document)."""
    return _visible(service.une_tache(db, prestataire_entreprise(db, compte), tache_id, maintenant()))


@routeur.post("", status_code=201)
def ajouter(donnees: SaisieTache, db: Base, compte: CompteConnecte) -> TacheVisible:
    prestataire = prestataire_entreprise(db, compte)
    tache = service.ajouter(db, prestataire, service.Saisie(**donnees.model_dump()), maintenant())
    db.commit()
    return _visible(service.une_tache(db, prestataire, tache.id, maintenant()))


@routeur.put("/{tache_id}")
def modifier(tache_id: int, donnees: SaisieTache, db: Base, compte: CompteConnecte) -> TacheVisible:
    prestataire = prestataire_entreprise(db, compte)
    tache = service.tache_du_prestataire(db, prestataire, tache_id)
    service.modifier(db, prestataire, tache, service.Saisie(**donnees.model_dump()), maintenant())
    db.commit()
    return _visible(service.une_tache(db, prestataire, tache_id, maintenant()))


@routeur.post("/{tache_id}/faite")
def cocher(tache_id: int, donnees: Cocher, db: Base, compte: CompteConnecte) -> TacheVisible:
    """La case ronde : {"faite": true} coche, {"faite": false} décoche."""
    prestataire = prestataire_entreprise(db, compte)
    service.cocher(service.tache_du_prestataire(db, prestataire, tache_id), donnees.faite, maintenant())
    db.commit()
    return _visible(service.une_tache(db, prestataire, tache_id, maintenant()))


@routeur.post("/{tache_id}/retirer")
def retirer(tache_id: int, db: Base, compte: CompteConnecte) -> dict[str, bool]:
    prestataire = prestataire_entreprise(db, compte)
    service.retirer(db, service.tache_du_prestataire(db, prestataire, tache_id))
    db.commit()
    return {"retiree": True}
