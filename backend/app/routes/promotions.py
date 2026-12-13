"""Lot 18.4 (11/12/2026 ; RM-PROMOTIONS.md § 3 ; services/promotions.py) : les réductions d'un prestataire,
« Mon profil › Mes réductions »."""

from datetime import date

from fastapi import APIRouter
from pydantic import BaseModel

from app.modeles.metiers import Metier
from app.modeles.promotions import Promotion
from app.modeles.prestataires import Prestataire
from app.routes.dependances import Administrateur, Base, CompteConnecte, maintenant
from app.routes.prestataires import mon_profil_ou_404
from app.services import promotions as service
from app.services.prestataires import aujourd_hui

routeur = APIRouter(prefix="/api")


class SaisieReduction(BaseModel):
    metier_id: int
    genre: str  # pourcentage ou montant
    valeur: int  # 20 (%) ou 1000 (centimes)
    fin_le: date
    debut_le: date | None = None
    utilisations_max: int | None = None


class ReductionVisible(BaseModel):
    id: int
    metier_id: int
    metier: str
    genre: str
    valeur: int
    debut_le: date | None
    fin_le: date
    utilisations_max: int | None
    utilisations: int  # réservations qui l'ont utilisée (refusées, expirées et annulées non comptées)
    texte: str  # « −20 % · jusqu'au 31/12 »
    commencee: bool  # faux : elle attend sa date de début


def _visible(db, promotion: Promotion) -> ReductionVisible:
    jour = aujourd_hui(maintenant())
    return ReductionVisible(
        id=promotion.id, metier_id=promotion.metier_id, metier=db.get_one(Metier, promotion.metier_id).nom,
        genre=promotion.genre, valeur=promotion.valeur,
        debut_le=promotion.debut_le, fin_le=promotion.fin_le, utilisations_max=promotion.utilisations_max,
        utilisations=service.utilisations(db, promotion.id), texte=service.texte(promotion),
        commencee=promotion.debut_le is None or promotion.debut_le <= jour,
    )


@routeur.get("/moi/prestataire/promotions")
def mes_reductions(db: Base, compte: CompteConnecte) -> list[ReductionVisible]:
    prestataire = mon_profil_ou_404(db, compte)
    return [_visible(db, p) for p in service.de_prestataire(db, prestataire, aujourd_hui(maintenant()))]


@routeur.post("/moi/prestataire/promotions", status_code=201)
def ajouter(donnees: SaisieReduction, db: Base, compte: CompteConnecte) -> ReductionVisible:
    """Ex. {"metier_id": 2, "genre": "pourcentage", "valeur": 20, "fin_le": "2026-12-31"}."""
    prestataire = mon_profil_ou_404(db, compte)
    promotion = service.enregistrer(db, prestataire, service.Saisie(**donnees.model_dump()), maintenant())
    db.commit()
    return _visible(db, promotion)


@routeur.post("/moi/prestataire/promotions/{promotion_id}/arreter")
def arreter(promotion_id: int, db: Base, compte: CompteConnecte) -> dict:
    service.arreter(db, mon_profil_ou_404(db, compte), promotion_id, maintenant())
    db.commit()
    return {"message": "Réduction arrêtée : elle n'est plus proposée."}


# ---------- Administration › Promotions ----------


class ReductionAdministree(ReductionVisible):
    prestataire_id: int
    prestataire: str  # « Karim Benali »
    prix_heure_centimes: int | None  # pour juger : un prix gonflé juste avant une grosse réduction


class Motif(BaseModel):
    motif: str


@routeur.get("/admin/promotions")
def toutes(db: Base, _admin: Administrateur) -> list[ReductionAdministree]:
    from app.services.prestataires import prix_du_metier

    resultat = []
    for promotion in service.toutes_en_cours(db, aujourd_hui(maintenant())):
        prestataire = db.get_one(Prestataire, promotion.prestataire_id)
        resultat.append(ReductionAdministree(
            **_visible(db, promotion).model_dump(), prestataire_id=prestataire.id, prestataire=prestataire.nom_affiche,
            prix_heure_centimes=prix_du_metier(db, prestataire, promotion.metier_id)))
    return resultat


@routeur.post("/admin/promotions/{promotion_id}/arreter")
def arreter_par_administrateur(promotion_id: int, donnees: Motif, db: Base, admin: Administrateur) -> dict:
    service.arreter_par_administrateur(db, admin.id, promotion_id, donnees.motif, maintenant())
    db.commit()
    return {"message": "Réduction arrêtée ; le prestataire est prévenu."}
