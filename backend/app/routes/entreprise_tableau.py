"""Adresse de « Mon entreprise › Tableau de bord » (lot 20.1). Règles : .doc/regles-metier/RM-ENTREPRISE-TABLEAU.md.
Réservée, comme tout « Mon entreprise », aux prestataires au SIRET vérifié ET en rafals prémium (contrôle commun :
routes/entreprise_acces.py, décision de Raphael du 08/12/2026)."""

from dataclasses import asdict
from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.entreprise_acces import prestataire_entreprise
from app.services import entreprise_tableau as service

routeur = APIRouter(prefix="/api")


class Somme(BaseModel):
    nombre: int
    montant_centimes: int


class Mois(BaseModel):
    cle: str
    libelle: str
    libelle_long: str
    encaisse_centimes: int
    ailleurs_centimes: int
    rendez_vous: int


class ProchainRendezVous(BaseModel):
    id: int
    debut: datetime
    titre: str
    client: str


class RepartitionDevis(BaseModel):
    en_attente: int
    acceptes: int
    refuses: int
    sans_suite: int


class Avertissement(BaseModel):
    niveau: str
    texte: str
    lien: str


class Evenement(BaseModel):
    quand: datetime
    sorte: str
    texte: str
    montant_centimes: int | None
    lien: str


class TableauDeBord(BaseModel):
    mois_en_cours: str
    mois_precedent: str
    encaisse_mois_centimes: int
    encaisse_mois_precedent_centimes: int
    evolution_pour_cent: int | None
    encaisse_annee_centimes: int
    annee: int
    ailleurs_annee_centimes: int
    devis_en_attente: Somme
    a_encaisser: Somme
    versements_a_venir: Somme
    prochain_rendez_vous: ProchainRendezVous | None
    rendez_vous_semaine: int
    rendez_vous_a_confirmer: int
    note_moyenne_dixiemes: int | None
    nombre_avis: int
    demandes_pres: int
    mois: list[Mois]
    devis: RepartitionDevis
    a_savoir: list[Avertissement]
    recent: list[Evenement]


@routeur.get("/moi/entreprise/tableau")
def mon_tableau_de_bord(db: Base, compte: CompteConnecte) -> TableauDeBord:
    """Ex. {"encaisse_mois_centimes": 124000, "evolution_pour_cent": 18, "devis_en_attente": {"nombre": 3, …}, …}.
    401 sans connexion ; 404 sans profil de prestataire ; 403 sans SIRET vérifié ou en rafals gratuit."""
    prestataire = prestataire_entreprise(db, compte)
    return TableauDeBord(**asdict(service.calculer(db, prestataire, maintenant())))
