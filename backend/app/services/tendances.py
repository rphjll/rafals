"""Lot 18.6 (11/12/2026) : recommandations et analyses, par de simples calculs (aucune IA, gratuit). Raphael : « fait
le 18.6 », après l'exemple « Les clients de Pessac réservent souvent un jardinier en avril ».

Ce qui se demande près d'une ville : les rendez-vous pris et les demandes publiées dans les 20 km, ces 60 derniers jours,
comptés par métier. Ex. autour de Pessac : Jardinier 12, Femme / Homme de ménage 8, Plombier 5.
- Le client voit « Souvent demandé près de chez vous » (accueil), un clic ouvre « Trouver » sur ce métier.
- Le prestataire voit « Les métiers les plus demandés » (accueil), sans ses propres rendez-vous : sinon « Électricien »
  arrive 1er seulement parce que lui en a beaucoup (12/12/2026).
Rien de personnel : seulement des nombres par métier, et un métier n'est montré qu'à partir de 3 (personne n'est
reconnaissable)."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.demandes import Demande
from app.modeles.metiers import Metier
from app.modeles.prestataires import Commune, Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import communes

GARDES = ("en_attente", "confirme", "deplace")  # pas les rendez-vous refusés, expirés ou annulés


@dataclass
class Tendance:
    metier_id: int
    nom: str
    nombre: int  # rendez-vous + demandes, ex. 12 : l'écran dit « 12 demandes et rendez-vous »


def autour(db: Session, ville: Commune, maintenant: datetime, sans_compte_id: int | None = None) -> list[Tendance]:
    """Les métiers les plus demandés autour de cette ville, du plus demandé au moins demandé (6 au plus).
    `sans_compte_id` : le compte du prestataire qui regarde ; les rendez-vous pris chez lui (toutes ses agences) ne comptent pas."""
    depuis = maintenant - reglages.TENDANCES_PERIODE
    lieux: list[tuple[int, int]] = list(
        db.execute(select(Demande.metier_id, Demande.commune_id).where(Demande.cree_le >= depuis)).all())
    # Un rendez-vous compte là où il a lieu (chez le client), sinon dans la ville du prestataire
    for metier_id, commune_id, ville_prestataire, compte_id in db.execute(
        select(RendezVous.metier_id, RendezVous.commune_id, Prestataire.commune_id, Prestataire.compte_id)
        .join(Prestataire, Prestataire.id == RendezVous.prestataire_id)
        .where(RendezVous.cree_le >= depuis, RendezVous.statut.in_(GARDES))
    ).all():
        if compte_id != sans_compte_id:
            lieux.append((metier_id, commune_id or ville_prestataire))
    proches: dict[int, bool] = {}
    comptes: dict[int, int] = {}
    for metier_id, commune_id in lieux:
        if commune_id not in proches:
            commune = db.get(Commune, commune_id)
            proches[commune_id] = commune is not None and communes.distance_km(ville, commune) <= reglages.TENDANCES_RAYON_KM
        if proches[commune_id]:
            comptes[metier_id] = comptes.get(metier_id, 0) + 1
    gardes = sorted(((n, i) for i, n in comptes.items() if n >= reglages.TENDANCES_MINIMUM), reverse=True)[:6]
    resultat = []
    for nombre, metier_id in gardes:
        metier = db.get_one(Metier, metier_id)
        if metier.est_active and metier.code != "autre":
            resultat.append(Tendance(metier_id, metier.nom, nombre))
    return resultat
