"""Adresses de la réservation directe (règles et MLD validés par Raphael le 26/11/2026 ; services/reservations.py ;
maquette .doc/ihm/maquette-reservation-directe.html)."""

from datetime import date, datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.modeles.prestataires import Prestataire
from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.prestataires import mon_profil_ou_404
from app.routes.rendez_vous import Motif, RendezVousVisible, vu_par_le_prestataire
from app.services import messagerie, promotions
from app.services import paiements as service_paiements
from app.services import reservations as service
from app.services.erreurs import ErreurRegle
from app.services.prestataires import aujourd_hui, prix_du_metier

routeur = APIRouter(prefix="/api")


class JourLibre(BaseModel):
    jour: date
    debuts: list[datetime]  # ex. 2026-12-01T14:00:00+01:00


class Disponibilites(BaseModel):
    """Ce qu'il faut à la fenêtre « Réserver » pour un métier et une durée."""

    immediat: bool  # « ⚡ Immédiat » ; faux = « Sur demande »
    prix_heure_centimes: int
    prix_centimes: int  # pour la durée choisie : 2 h × 55 € = 11 000 (réduction déjà déduite)
    # Lot 18.4 : avec une réduction, le prix d'avant (barré à l'écran) et son texte « −20 % · jusqu'au 31/12 »
    prix_avant_reduction_centimes: int | None = None
    reduction: str | None = None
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
    # [Proposer un rendez-vous] (11/12/2026) : le prix du client, jour et heure au choix, toujours « Sur demande »
    prix_propose_centimes: int | None = None


class Reservee(BaseModel):
    rendez_vous_id: int
    statut: str  # confirme (⚡ Immédiat) ou en_attente (Sur demande)
    reponse_avant: datetime | None
    adresse_paiement: str | None  # par carte : la page de paiement de Stripe
    # La conversation où la réservation est écrite (11/12/2026) ; par carte : null, elle s'écrit une fois payée
    conversation_id: int | None = None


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
    total = service.prix(prix_heure, duree)
    promotion = promotions.en_cours(db, prestataire.id, metier_id, aujourd_hui(maintenant()))
    return Disponibilites(
        immediat=service.est_immediat(prestataire), prix_heure_centimes=prix_heure,
        prix_centimes=promotions.prix_reduit(total, promotion) if promotion and total else total,
        prix_avant_reduction_centimes=total if promotion and total else None,
        reduction=promotions.texte(promotion) if promotion and total else None,
        lieux=service.lieux_possibles(prestataire), modes_paiement=service.modes_possibles(prestataire),
        jours=[JourLibre(jour=j.jour, debuts=j.debuts) for j in jours],
    )


@routeur.post("/prestataires/{prestataire_id}/reserver", status_code=201)
def reserver(prestataire_id: int, donnees: Reservation, db: Base, compte: CompteConnecte) -> Reservee:
    rdv = service.reserver(db, compte, prestataire_id, **donnees.model_dump(), maintenant=maintenant())
    adresse = service_paiements.commencer(db, rdv, compte, maintenant()) if rdv.mode_paiement == "carte" else None
    conversation = None if adresse else messagerie.creer(db, compte.id, db.get_one(Prestataire, prestataire_id), maintenant())
    db.commit()
    return Reservee(rendez_vous_id=rdv.id, statut=rdv.statut, reponse_avant=rdv.reponse_avant, adresse_paiement=adresse,
                    conversation_id=conversation.id if conversation else None)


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


# ---------- Les réservations dans « Messages » (demande de Raphael du 11/12/2026) ----------


class ReservationDuFil(BaseModel):
    """La carte d'une réservation directe dans la conversation. Ex. Ménage, mardi 01/12 à 14 h, 2 h, 110 €, en attente."""

    id: int
    titre: str
    debut: datetime
    fin: datetime
    prix_centimes: int | None
    lieu: str  # chez_client, chez_moi
    mode_paiement: str
    statut: str  # en_attente, confirme, refuse, expire, annule…
    motif: str | None
    reponse_avant: datetime | None
    cree_le: datetime


@routeur.get("/conversations/{conversation_id}/reservations")
def reservations_de_la_conversation(conversation_id: int, db: Base, compte: CompteConnecte) -> list[ReservationDuFil]:
    """Chez les deux : le client voit « en attente de la réponse de Karim », le prestataire [Accepter] / [Refuser]."""
    conversation = messagerie.conversation_ou_404(db, compte, conversation_id)
    return [ReservationDuFil(id=r.id, titre=r.titre, debut=r.debut, fin=r.fin, prix_centimes=r.prix_centimes, lieu=r.lieu,
                             mode_paiement=r.mode_paiement, statut=r.statut, motif=r.motif, reponse_avant=r.reponse_avant,
                             cree_le=r.cree_le)
            for r in service.de_la_conversation(db, conversation.client_id, conversation.prestataire_id)]
