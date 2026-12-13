"""Lot 18.5 (11/12/2026) : l'heure de chaque lieu, outre-mer compris. Raphael : « il faudrait qu'il y ait […] son heure,
et l'heure de l'autre. Mais en gras […] la sienne et l'autre pas en gras ».

- Un prestataire travaille à l'heure de sa ville : à Saint-Denis de La Réunion, « 8 h-12 h » dans son agenda veut dire
  8 h-12 h heure de La Réunion (5 h-9 h à Paris en hiver).
- Un rendez-vous a lieu à l'heure de son lieu : chez le client s'il y a une adresse, sinon dans la ville du prestataire.
- Chaque compte voit les heures à son heure à lui (ville de son adresse, sinon de son profil de prestataire, sinon Paris).
Tout ce qui n'est pas outre-mer est à l'heure de Paris. Les numéros de département viennent de l'INSEE."""

from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.comptes import Compte
from app.modeles.prestataires import Commune, Prestataire

PARIS = reglages.FUSEAU_AFFICHAGE

# Département (INSEE) → fuseau et nom montré, ex. « 974 » → La Réunion (Paris + 3 h en hiver, + 2 h en été)
OUTRE_MER = {
    "971": ("America/Guadeloupe", "la Guadeloupe"),
    "972": ("America/Martinique", "la Martinique"),
    "973": ("America/Cayenne", "la Guyane"),
    "974": ("Indian/Reunion", "La Réunion"),
    "975": ("America/Miquelon", "Saint-Pierre-et-Miquelon"),
    "976": ("Indian/Mayotte", "Mayotte"),
    "977": ("America/St_Barthelemy", "Saint-Barthélemy"),
    "978": ("America/Marigot", "Saint-Martin"),
    "984": ("Indian/Kerguelen", "les Terres australes"),
    "986": ("Pacific/Wallis", "Wallis-et-Futuna"),
    "987": ("Pacific/Tahiti", "la Polynésie"),
    "988": ("Pacific/Noumea", "la Nouvelle-Calédonie"),
}
NOMS = {cle: nom for cle, nom in OUTRE_MER.values()} | {"Europe/Paris": "Paris"}


def de_commune(commune: Commune | None) -> ZoneInfo:
    if commune is None:
        return PARIS
    trouve = OUTRE_MER.get((commune.departement or "")[:3])
    return ZoneInfo(trouve[0]) if trouve else PARIS


def du_prestataire(db: Session, prestataire: Prestataire) -> ZoneInfo:
    return de_commune(db.get(Commune, prestataire.commune_id))


def du_rendez_vous(db: Session, rdv) -> ZoneInfo:
    """Le lieu du rendez-vous : l'adresse du client (commune_id), sinon la ville du prestataire."""
    if getattr(rdv, "commune_id", None):
        return de_commune(db.get(Commune, rdv.commune_id))
    return du_prestataire(db, db.get_one(Prestataire, rdv.prestataire_id))


def du_compte(db: Session, compte: Compte) -> ZoneInfo:
    """La ville de son profil de prestataire (son agenda est à cette heure-là), sinon celle de son adresse, sinon Paris."""
    from app.modeles.clients import Adresse  # ici : évite une boucle d'imports

    prestataire = db.scalar(select(Prestataire).where(Prestataire.compte_id == compte.id).order_by(Prestataire.id).limit(1))
    if prestataire is not None:
        return du_prestataire(db, prestataire)
    adresse = db.scalar(select(Adresse).where(Adresse.compte_id == compte.id).limit(1))
    if adresse is not None and adresse.commune_id:
        return de_commune(db.get(Commune, adresse.commune_id))
    return PARIS


def visible(fuseau: ZoneInfo) -> dict:
    """Pour les écrans : {"code": "Indian/Reunion", "nom": "La Réunion"}."""
    return {"code": str(fuseau), "nom": nom(fuseau)}


def nom(fuseau: ZoneInfo) -> str:
    """Ex. ZoneInfo("Indian/Reunion") → « La Réunion » ; Paris → « Paris »."""
    return NOMS.get(str(fuseau), str(fuseau))
