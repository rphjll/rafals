"""Lot 18.6 : « Souvent demandé près de chez vous » (services/tendances.py). Public : seulement des nombres par métier."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.modeles.comptes import Compte
from app.modeles.prestataires import Commune
from app.routes.dependances import Base, compte_facultatif, maintenant
from app.services import tendances
from app.services.erreurs import ErreurRegle

routeur = APIRouter(prefix="/api")


class TendanceVisible(BaseModel):
    metier_id: int
    nom: str
    nombre: int


class Tendances(BaseModel):
    ville: str
    tendances: list[TendanceVisible]


@routeur.get("/tendances")
def autour(commune_id: int, db: Base, compte: Annotated[Compte | None, Depends(compte_facultatif)]) -> Tendances:
    """Ex. ?commune_id=33318 (Pessac) → Jardinier 12, Femme / Homme de ménage 8, Plombier 5.
    Un prestataire connecté : sans les rendez-vous pris chez lui."""
    ville = db.get(Commune, commune_id)
    if ville is None:
        raise ErreurRegle("Cette ville n'existe pas.", 404)
    liste = tendances.autour(db, ville, maintenant(), sans_compte_id=compte.id if compte else None)
    return Tendances(ville=ville.nom, tendances=[TendanceVisible(metier_id=t.metier_id, nom=t.nom, nombre=t.nombre) for t in liste])
