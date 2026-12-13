"""Lot 18.4 (11/12/2026 ; RM-PROMOTIONS.md § 3 ; db/schema_v58.sql) : réductions offertes par les prestataires.
Raphael, le 11/12/2026 : « oui » à deux sortes (pourcentage ou montant), puis « doit y avoir toujours la réduction » :
le client a la réduction à chaque réservation, pas seulement la première (plus d'option « première fois »).

- Une réduction est liée à un métier : pourcentage (−20 %) ou montant (−10 €), date de fin obligatoire, date de début et
  nombre d'utilisations facultatifs, pour tous les clients et à chaque réservation. Une seule en cours par métier : une
  nouvelle remplace l'ancienne. (La colonne `premiere_fois` de schema_v58 reste toujours fausse.)
- Elle s'applique à la réservation directe (prix de l'heure × durée), au moment où le client réserve. Le prestataire la
  finance ; la commission et les limites des particuliers se calculent sur le prix réduit (l'argent réellement payé).
- Pas sur une proposition, un devis ou un prix proposé par le client : là, le prix est fixé à la main.
Ex. 1 : Karim, coiffeur, « −20 % » jusqu'au 31/12 : chaque coupe de Paul à 25 € → 20 €.
Ex. 2 : Léa, ménage, « −10 € » du 01/12 au 31/12 : 2 h à 30 €/h → 50 € au lieu de 60 €, pour tout le monde."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeles.prestataires import Prestataire
from app.modeles.promotions import Promotion
from app.modeles.rendez_vous import RendezVous
from app.services import recherche
from app.services.erreurs import ErreurRegle
from app.services.paiements import euros
from app.services.prestataires import aujourd_hui

GENRES = ("pourcentage", "montant")
UTILISEES = ("en_attente", "confirme", "deplace")  # une réservation refusée, expirée ou annulée rend sa place
POURCENT_MIN, POURCENT_MAX = 5, 90
MONTANT_MIN, MONTANT_MAX = 100, 100_000  # 1 € à 1 000 €
DUREE_MAX = timedelta(days=366)  # fin au plus dans un an
PRIX_MINIMUM = 100  # une réservation coûte au moins 1 € après réduction


@dataclass
class Saisie:
    metier_id: int
    genre: str
    valeur: int  # 20 (%) ou 1000 (centimes)
    fin_le: date
    debut_le: date | None = None
    utilisations_max: int | None = None


def utilisations(db: Session, promotion_id: int) -> int:
    return db.scalar(select(func.count()).select_from(RendezVous).where(
        RendezVous.promotion_id == promotion_id, RendezVous.statut.in_(UTILISEES))) or 0


def _valable(db: Session, promotion: Promotion, jour: date) -> bool:
    if promotion.arretee_le is not None or promotion.fin_le < jour:
        return False
    if promotion.debut_le is not None and promotion.debut_le > jour:
        return False
    return promotion.utilisations_max is None or utilisations(db, promotion.id) < promotion.utilisations_max


def en_cours(db: Session, prestataire_id: int, metier_id: int, jour: date) -> Promotion | None:
    """La réduction valable aujourd'hui pour ce métier, s'il y en a une."""
    promotion = db.scalar(select(Promotion).where(
        Promotion.prestataire_id == prestataire_id, Promotion.metier_id == metier_id, Promotion.arretee_le.is_(None)))
    return promotion if promotion is not None and _valable(db, promotion, jour) else None


def prix_reduit(prix_centimes: int, promotion: Promotion) -> int:
    """Ex. 6 000 et −10 % → 5 400 ; 6 000 et −10 € → 5 000 ; jamais moins de 1 €."""
    if promotion.genre == "pourcentage":
        reduit = round(prix_centimes * (100 - promotion.valeur) / 100)
    else:
        reduit = prix_centimes - promotion.valeur
    return min(prix_centimes, max(reduit, PRIX_MINIMUM))


def texte(promotion: Promotion) -> str:
    """Ex. « −20 % · jusqu'au 31/12 » ; « −10,00 € · du 01/12 au 31/12 »."""
    combien = f"−{promotion.valeur} %" if promotion.genre == "pourcentage" else f"−{euros(promotion.valeur)}"
    quand = promotion.fin_le.strftime("%d/%m")
    periode = f"du {promotion.debut_le.strftime('%d/%m')} au {quand}" if promotion.debut_le else f"jusqu'au {quand}"
    return f"{combien} · {periode}"


def de_prestataire(db: Session, prestataire: Prestataire, jour: date) -> list[Promotion]:
    """Ses réductions pas arrêtées et pas finies (celles qui attendent leur date de début comprises)."""
    return list(db.scalars(select(Promotion).where(
        Promotion.prestataire_id == prestataire.id, Promotion.arretee_le.is_(None), Promotion.fin_le >= jour)
        .order_by(Promotion.metier_id)))


def enregistrer(db: Session, prestataire: Prestataire, saisie: Saisie, maintenant: datetime) -> Promotion:
    """[Ajouter une réduction] sur un métier : remplace celle qui était en cours sur ce métier (règle 1)."""
    jour = aujourd_hui(maintenant)
    if saisie.metier_id not in recherche.metiers_montres(db, prestataire, jour):
        raise ErreurRegle("Choisissez un de vos métiers.")
    if saisie.genre not in GENRES:
        raise ErreurRegle("Choisissez un pourcentage ou un montant.")
    if saisie.genre == "pourcentage" and not POURCENT_MIN <= saisie.valeur <= POURCENT_MAX:
        raise ErreurRegle(f"La réduction va de {POURCENT_MIN} % à {POURCENT_MAX} %.")
    if saisie.genre == "montant" and not MONTANT_MIN <= saisie.valeur <= MONTANT_MAX:
        raise ErreurRegle("La réduction va de 1 € à 1 000 €.")
    if saisie.fin_le < jour:
        raise ErreurRegle("La date de fin est déjà passée.")
    if saisie.fin_le > jour + DUREE_MAX:
        raise ErreurRegle("La date de fin doit être dans moins d'un an.")
    if saisie.debut_le is not None and saisie.debut_le > saisie.fin_le:
        raise ErreurRegle("La date de début doit être avant la date de fin.")
    if saisie.utilisations_max is not None and saisie.utilisations_max < 1:
        raise ErreurRegle("Le nombre de réservations doit être d'au moins 1.")
    for ancienne in db.scalars(select(Promotion).where(
            Promotion.prestataire_id == prestataire.id, Promotion.metier_id == saisie.metier_id,
            Promotion.arretee_le.is_(None))):
        ancienne.arretee_le = maintenant
    db.flush()  # l'index « une par métier » voit l'ancienne arrêtée avant la nouvelle
    promotion = Promotion(
        prestataire_id=prestataire.id, metier_id=saisie.metier_id, genre=saisie.genre, valeur=saisie.valeur,
        premiere_fois=False, debut_le=saisie.debut_le, fin_le=saisie.fin_le,
        utilisations_max=saisie.utilisations_max, cree_le=maintenant,
    )
    db.add(promotion)
    db.flush()
    return promotion


def arreter(db: Session, prestataire: Prestataire, promotion_id: int, maintenant: datetime) -> None:
    """[Arrêter] : la réduction disparaît tout de suite ; les réservations déjà faites gardent leur prix."""
    promotion = db.get(Promotion, promotion_id)
    if promotion is None or promotion.prestataire_id != prestataire.id:
        raise ErreurRegle("Cette réduction n'existe pas.", 404)
    if promotion.arretee_le is None:
        promotion.arretee_le = maintenant


# ---------- Administration (« Promotions ») ----------


def toutes_en_cours(db: Session, jour: date) -> list[Promotion]:
    """Toutes les réductions pas arrêtées et pas finies, la plus récente d'abord."""
    return list(db.scalars(select(Promotion).where(Promotion.arretee_le.is_(None), Promotion.fin_le >= jour)
                           .order_by(Promotion.cree_le.desc(), Promotion.id.desc())))


def arreter_par_administrateur(db: Session, admin_id: int, promotion_id: int, motif: str, maintenant: datetime) -> Promotion:
    """Une réduction trompeuse (ex. prix gonflé puis « −50 % ») : l'administrateur l'arrête, avec un motif ; le
    prestataire est prévenu ; l'action est écrite au journal."""
    from app.modeles.metiers import Metier
    from app.services import boite_notifications, journal

    motif = " ".join((motif or "").split())
    if len(motif) < 5:
        raise ErreurRegle("Écrivez le motif (au moins 5 caractères) : le prestataire le lira.")
    promotion = db.get(Promotion, promotion_id)
    if promotion is None:
        raise ErreurRegle("Cette réduction n'existe pas.", 404)
    if promotion.arretee_le is not None:
        raise ErreurRegle("Cette réduction est déjà arrêtée.")
    promotion.arretee_le = maintenant
    prestataire = db.get_one(Prestataire, promotion.prestataire_id)
    metier = db.get_one(Metier, promotion.metier_id).nom
    boite_notifications.ajouter(db, prestataire.compte_id, "Réduction arrêtée",
                                f"Votre réduction {texte(promotion)} sur « {metier} » a été arrêtée par rafals : {motif}",
                                "/profil", maintenant)
    journal.noter(db, auteur_id=admin_id, action="arreter_promotion", table_cible="promotion", ligne_id=promotion.id,
                  maintenant=maintenant, apres={"motif": motif})
    return promotion
