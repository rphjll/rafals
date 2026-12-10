"""Adresses de la réservation directe (règles et MLD validés par Raphael le 26/11/2026 ; services/reservations.py ;
maquette .doc/ihm/maquette-reservation-directe.html)."""

from datetime import date, datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.modeles.prestataires import Prestataire
from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.prestataires import mon_profil_ou_404
from app.routes.rendez_vous import Motif, RendezVousVisible, vu_par_le_prestataire
from app.services import paiements as service_paiements
from app.services import reservations as service
from app.services.erreurs import ErreurRegle
from app.services.prestataires import prix_du_metier

routeur = APIRouter(prefix="/api")


class JourLibre(BaseModel):
    jour: date
    debuts: list[datetime]  # ex. 2026-12-01T14:00:00+01:00


class Disponibilites(BaseModel):
    """Ce qu'il faut à la fenêtre « Réserver » pour un métier et une durée."""

    immediat: bool  # « ⚡ Immédiat » ; faux = « Sur demande »
    prix_heure_centimes: int
    prix_centimes: int  # pour la durée choisie : 2 h × 55 € = 11 000
    lieux: list[str]  # chez_client, chez_moi
    modes_paiement: list[str]  # especes, carte
    jours: list[JourLibre]  # les 14 prochains jours


class Reservation(BaseModel):
    metier_id: int
    debut: datetime
    duree_minutes: int
    lieu: str
    mode_paiement: str
    risques_acceptes: bool = False  # la case du client, obligatoire avec un prestataire sans SIRET (10/12/2026)


class Reservee(BaseModel):
    rendez_vous_id: int
    statut: str  # confirme (⚡ Immédiat) ou en_attente (Sur demande)
    reponse_avant: datetime | None
    adresse_paiement: str | None  # par carte : la page de paiement de Stripe


def _prestataire(db: Base, prestataire_id: int) -> Prestataire:
    prestataire = db.get(Prestataire, prestataire_id)
    if prestataire is None or prestataire.statut != "actif":
        raise ErreurRegle("Ce prestataire n'est pas disponible en ce moment.", 404)
    return prestataire


@routeur.get("/prestataires/{prestataire_id}/reservation")
def disponibilites(prestataire_id: int, metier_id: int, duree: int, db: Base) -> Disponibilites:
    """Ex. /api/prestataires/19/reservation?metier_id=2&duree=120 : créneaux libres de 2 h des 14 prochains jours."""
    prestataire = _prestataire(db, prestataire_id)
    jours = service.creneaux(db, prestataire, metier_id, duree, maintenant())
    prix_heure = prix_du_metier(db, prestataire, metier_id) or 0
    return Disponibilites(
        immediat=service.est_immediat(prestataire), prix_heure_centimes=prix_heure, prix_centimes=service.prix(prix_heure, duree),
        lieux=service.lieux_possibles(prestataire), modes_paiement=service.modes_possibles(prestataire),
        jours=[JourLibre(jour=j.jour, debuts=j.debuts) for j in jours],
    )


@routeur.post("/prestataires/{prestataire_id}/reserver", status_code=201)
def reserver(prestataire_id: int, donnees: Reservation, db: Base, compte: CompteConnecte) -> Reservee:
    rdv = service.reserver(db, compte, prestataire_id, **donnees.model_dump(), maintenant=maintenant())
    adresse = service_paiements.commencer(db, rdv, compte, maintenant()) if rdv.mode_paiement == "carte" else None
    db.commit()
    return Reservee(rendez_vous_id=rdv.id, statut=rdv.statut, reponse_avant=rdv.reponse_avant, adresse_paiement=adresse)


@routeur.post("/moi/prestataire/rendez-vous/{rdv_id}/accepter")
def accepter(rdv_id: int, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    prestataire = mon_profil_ou_404(db, compte)
    rdv = service.accepter(db, prestataire, rdv_id, maintenant())
    db.commit()
    return vu_par_le_prestataire(db, prestataire, rdv)


@routeur.post("/moi/prestataire/rendez-vous/{rdv_id}/refuser")
def refuser(rdv_id: int, donnees: Motif, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    prestataire = mon_profil_ou_404(db, compte)
    rdv = service.refuser(db, prestataire, rdv_id, donnees.motif, maintenant())
    db.commit()
    return vu_par_le_prestataire(db, prestataire, rdv)
