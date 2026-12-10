"""Adresses des diplômes attestés sur l'honneur par un prestataire sans SIRET (10/12/2026, RM-METIERS-SANS-SIRET.md)."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Form, UploadFile
from pydantic import BaseModel

from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.prestataires import mon_profil_ou_404
from app.services import diplomes as service
from app.services.prestataires import aujourd_hui, metiers_exerces

routeur = APIRouter(prefix="/api")


class MetierADiplomeVisible(BaseModel):
    metier_id: int
    nom: str
    diplome_id: int | None  # vide : pas encore ajouté (cadenas)
    atteste_le: datetime | None
    bloque: bool  # retiré après 3 signalements de clients : il ne peut plus le redéposer


class MesDiplomes(BaseModel):
    attestation: str  # le texte de la case
    metiers: list[MetierADiplomeVisible]
    qualification: str  # SIRET vérifié : « J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers. »
    qualification_a_cocher: bool  # vrai tant qu'il ne l'a pas cochée (et seulement s'il exerce un métier qui demande un SIRET)


def _mes_diplomes(db: Base, compte: CompteConnecte) -> MesDiplomes:
    prestataire = mon_profil_ou_404(db, compte)
    ids = metiers_exerces(db, prestataire, aujourd_hui(maintenant()))
    lignes = [] if prestataire.siret_statut == "verifie" else service.mes_metiers_a_diplome(db, prestataire, ids)
    return MesDiplomes(attestation=service.ATTESTATION, metiers=[MetierADiplomeVisible(**vars(m)) for m in lignes],
                       qualification=service.QUALIFICATION,
                       qualification_a_cocher=service.qualification_a_cocher(db, prestataire, ids))


@routeur.get("/moi/prestataire/diplomes")
def mes_diplomes(db: Base, compte: CompteConnecte) -> MesDiplomes:
    """Ses métiers qui demandent un diplôme sans SIRET (vide avec un SIRET vérifié)."""
    return _mes_diplomes(db, compte)


@routeur.post("/moi/prestataire/diplomes", status_code=201)
async def ajouter(metier_id: Annotated[int, Form()], atteste: Annotated[bool, Form()], fichier: UploadFile,
                  db: Base, compte: CompteConnecte) -> MesDiplomes:
    """[Ajouter mon diplôme] : la photo et la case « J'atteste… » ; le cadenas s'en va tout de suite."""
    prestataire = mon_profil_ou_404(db, compte)
    service.attester(db, compte, prestataire, metier_id, metiers_exerces(db, prestataire, aujourd_hui(maintenant())),
                     atteste=atteste, nom_fichier=fichier.filename or "diplome", type_mime=fichier.content_type or "",
                     contenu=await fichier.read(), maintenant=maintenant())
    db.commit()
    return _mes_diplomes(db, compte)


@routeur.post("/moi/prestataire/qualification")
def cocher_qualification(db: Base, compte: CompteConnecte) -> MesDiplomes:
    """SIRET vérifié : la case « J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers. », cochée une fois."""
    service.attester_qualification(db, compte, mon_profil_ou_404(db, compte), maintenant())
    db.commit()
    return _mes_diplomes(db, compte)


@routeur.post("/moi/prestataire/diplomes/{diplome_id}/retirer")
def retirer(diplome_id: int, db: Base, compte: CompteConnecte) -> MesDiplomes:
    service.retirer(db, mon_profil_ou_404(db, compte), diplome_id, maintenant())
    db.commit()
    return _mes_diplomes(db, compte)


@routeur.post("/diplomes/{diplome_id}/signaler")
def signaler(diplome_id: int, db: Base, compte: CompteConnecte) -> dict[str, bool]:
    """« Signaler un faux diplôme » : seulement un client qui a eu un rendez-vous avec ce prestataire, une fois."""
    retire = service.signaler(db, compte, diplome_id, maintenant())
    db.commit()
    return {"signale": True, "retire": retire}
