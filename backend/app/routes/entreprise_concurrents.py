"""« Mon entreprise › Concurrents » (lot 20.5). Règles : .doc/regles-metier/RM-ENTREPRISE-CONCURRENTS.md."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.entreprise_acces import prestataire_entreprise
from app.services import entreprise_concurrents as service

routeur = APIRouter(prefix="/api")


class ConcurrentVisible(BaseModel):
    """Ce qu'un visiteur voit déjà dans « Trouver » : jamais d'adresse, de téléphone ni d'e-mail."""

    prestataire_id: int
    nom_affiche: str
    a_une_photo: bool
    ville: str
    distance_km: float
    prix_centimes: int | None
    note: float | None
    nombre_avis: int
    siret_verifie: bool
    reservation_immediate: bool


class PrixVisibles(BaseModel):
    plus_bas: int
    median: int
    plus_haut: int
    tous: list[int]


class ComparatifVisible(BaseModel):
    metier_id: int
    metier: str
    principal: bool
    mon_prix_centimes: int | None
    nombre_concurrents: int
    nombre_avec_prix: int
    prix: PrixVisibles | None
    moins_chers: int
    plus_chers: int
    note_moyenne: float | None
    nombre_notes: int
    immediats: int
    concurrents: list[ConcurrentVisible]
    conseil: str


class ComparaisonVisible(BaseModel):
    rayon_km: int
    rayons_km: list[int]
    seuil: int
    ville: str
    ma_page_visible: bool
    ma_note: float | None
    mon_nombre_avis: int
    metiers: list[ComparatifVisible]


@routeur.get("/moi/entreprise/concurrents")
def concurrents(db: Base, compte: CompteConnecte, rayon_km: int = service.RAYON_PAR_DEFAUT_KM) -> ComparaisonVisible:
    """Ex. /api/moi/entreprise/concurrents?rayon_km=20. Réservé au prestataire connecté avec SIRET vérifié et rafals
    prémium (contrôle commun de « Mon entreprise », 403 sinon)."""
    c = service.comparer(db, prestataire_entreprise(db, compte), rayon_km=rayon_km, maintenant=maintenant())
    return ComparaisonVisible(
        rayon_km=c.rayon_km, rayons_km=list(service.RAYONS_KM), seuil=service.SEUIL, ville=c.ville,
        ma_page_visible=c.ma_page_visible, ma_note=c.ma_note, mon_nombre_avis=c.mon_nombre_avis,
        metiers=[ComparatifVisible(
            metier_id=m.metier_id, metier=m.metier, principal=m.principal, mon_prix_centimes=m.mon_prix_centimes,
            nombre_concurrents=m.nombre_concurrents, nombre_avec_prix=m.nombre_avec_prix,
            prix=PrixVisibles(**vars(m.prix)) if m.prix else None, moins_chers=m.moins_chers, plus_chers=m.plus_chers,
            note_moyenne=m.note_moyenne, nombre_notes=m.nombre_notes, immediats=m.immediats,
            concurrents=[ConcurrentVisible(**vars(x)) for x in m.concurrents], conseil=m.conseil,
        ) for m in c.metiers],
    )
