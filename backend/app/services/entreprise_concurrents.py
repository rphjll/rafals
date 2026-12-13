"""« Mon entreprise › Concurrents » (lot 20.5) : pour chacun des métiers du prestataire connecté, un comparatif avec
les autres prestataires rafals du même métier près de chez lui. Règles : .doc/regles-metier/RM-ENTREPRISE-CONCURRENTS.md.

Seulement ce qu'un visiteur voit déjà sur rafals (« Trouver » et la page publique d'un prestataire) : nom affiché,
ville, prix de l'heure, note et nombre d'avis, « ⚡ Immédiat ». Jamais une adresse, un téléphone ni un e-mail.
Qui compte : un prestataire visible (activité « active » : ni en pause, ni arrêtée, ni bloquée ou suspendue), qui
montre ce métier (comme dans « Trouver » : pas un métier à SIRET s'il n'a pas de SIRET) et dont la ville est à moins
du rayon choisi de la ville du prestataire connecté (à vol d'oiseau, de centre de ville à centre de ville).
Moins de 3 prix (ou 3 notes) dans la zone : pas de chiffres, pour ne jamais dévoiler une personne par une moyenne.

Ex. Karim, plombier à Pessac, 55 €/h, rayon 20 km : 4 plombiers (45, 50, 60 et 70 €/h) → « 45 à 70 €/h, la moitié
sous 55 € ; vous êtes à 55 € » et « Votre prix est dans la moyenne de votre zone. »
Accès (contrôlé par la route, routes/entreprise_acces.py) : SIRET vérifié et rafals prémium ; les concurrents comparés,
eux, sont tous les prestataires visibles, en gratuit comme en prémium.
Aucune table : tout se calcule à la demande."""

import statistics
from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles.clients import Adresse
from app.modeles.comptes import Compte
from app.modeles.metiers import Metier
from app.modeles.prestataires import Commune, Prestataire
from app.services import avis, communes
from app.services.erreurs import ErreurRegle
from app.services.prestataires import aujourd_hui, metiers_exerces, prix_du_metier
from app.services.recherche import distance_visible, metiers_montres, page_publique_visible, position_publique
from app.services.reservations import est_immediat

RAYONS_KM = (10, 20, 50)  # les 3 cases du sélecteur
RAYON_PAR_DEFAUT_KM = 20
SEUIL = 3  # au moins 3 prix (ou 3 notes) pour montrer un chiffre de la zone
CONCURRENTS_MONTRES = 5  # la courte liste, les plus proches d'abord


@dataclass
class Concurrent:
    """Un concurrent tel qu'un visiteur le voit dans « Trouver »."""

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


@dataclass
class Prix:
    """Les prix de l'heure de la zone (sans le sien), du plus bas au plus haut. Seulement s'il y en a au moins 3."""

    plus_bas: int
    median: int  # la moitié des concurrents demandent moins (ou autant)
    plus_haut: int
    tous: list[int]  # pour le petit graphique (chacun est déjà public dans « Trouver »)


@dataclass
class Comparatif:
    metier_id: int
    metier: str
    principal: bool
    mon_prix_centimes: int | None
    nombre_concurrents: int
    nombre_avec_prix: int
    prix: Prix | None  # None : moins de 3 prix dans la zone
    moins_chers: int  # concurrents dont le prix est plus bas que le sien
    plus_chers: int
    note_moyenne: float | None  # moyenne de tous les avis des concurrents notés ; None sous 3 concurrents notés
    nombre_notes: int  # concurrents qui ont au moins un avis
    immediats: int  # concurrents en « ⚡ Immédiat »
    concurrents: list[Concurrent] = field(default_factory=list)
    conseil: str = ""


@dataclass
class Comparaison:
    rayon_km: int
    ville: str
    ma_page_visible: bool
    ma_note: float | None
    mon_nombre_avis: int
    metiers: list[Comparatif]


def controler_rayon(rayon_km: int) -> int:
    if rayon_km not in RAYONS_KM:
        raise ErreurRegle("Choisissez un rayon de 10, 20 ou 50 km.")
    return rayon_km


def mediane(prix: list[int]) -> int:
    """Ex. [45, 50, 60, 70] → 55 (milieu des deux du centre) ; [45, 50, 70] → 50. Arrondi au centime."""
    return round(statistics.median(prix))


def _euros(centimes: int) -> str:
    """5500 → « 55 € » ; 5550 → « 55,50 € »."""
    euros, reste = divmod(centimes, 100)
    return f"{euros} €" if not reste else f"{euros},{reste:02d} €"


def conseil(c: Comparatif, rayon_km: int) -> str:
    """Une phrase, tirée des chiffres seulement. Ex. « Votre prix est dans la moyenne de votre zone. »"""
    if c.nombre_concurrents == 0:
        return f"Aucun autre prestataire rafals de ce métier à moins de {rayon_km} km : vous êtes seul ici pour l'instant."
    if c.prix is None:
        plus_grand = " Essayez un rayon plus grand." if rayon_km < max(RAYONS_KM) else ""
        return f"Pas assez de prestataires dans votre zone pour comparer les prix.{plus_grand}"
    if c.mon_prix_centimes is None:
        return (f"Indiquez votre prix de l'heure dans « Mon profil » pour vous situer : ici, la moitié demandent "
                f"{_euros(c.prix.median)} ou moins.")
    n = c.nombre_avec_prix
    if c.mon_prix_centimes < c.prix.plus_bas:
        return "Vous êtes le moins cher de votre zone."
    if c.mon_prix_centimes > c.prix.plus_haut:
        return "Vous êtes le plus cher de votre zone."
    if c.plus_chers / n >= 0.75:
        return "Votre prix est parmi les plus bas de votre zone."
    if c.moins_chers / n >= 0.75:
        return "Votre prix est parmi les plus hauts de votre zone."
    return "Votre prix est dans la moyenne de votre zone."


def _voisins(db: Session, moi: Prestataire, depart: Commune, rayon_km: int, jour) -> list[tuple[Prestataire, Commune, float, list[int]]]:
    """Les prestataires visibles (sauf lui) dont la ville est à moins du rayon, avec leurs métiers montrés."""
    trouves = []
    # La distance écrite est celle de « Trouver » (12/12/2026) : jusqu'à son épingle, pas jusqu'au centre de sa ville
    adresses = {a.compte_id: (a.latitude, a.longitude) for a in db.scalars(select(Adresse).where(Adresse.latitude.is_not(None)))}
    for autre in db.scalars(select(Prestataire).where(Prestataire.statut == "actif", Prestataire.id != moi.id)):
        if not page_publique_visible(autre) or db.get_one(Compte, autre.compte_id).ferme_le is not None:
            continue
        ville = db.get_one(Commune, autre.commune_id)
        if communes.distance_km(depart, ville) <= rayon_km:
            latitude, longitude, _ = position_publique(autre, adresses.get(autre.compte_id), ville)
            distance = distance_visible(depart, latitude, longitude)
            trouves.append((autre, ville, distance, metiers_montres(db, autre, jour)))
    return trouves


def comparer(db: Session, moi: Prestataire, *, rayon_km: int, maintenant: datetime) -> Comparaison:
    """Ex. Karim, plombier et électricien à Pessac, 20 km → un comparatif « Plombier » et un « Électricien »."""
    controler_rayon(rayon_km)
    jour = aujourd_hui(maintenant)
    depart = db.get_one(Commune, moi.commune_id)
    voisins = _voisins(db, moi, depart, rayon_km, jour)
    notes = avis.notes(db, [moi.id] + [p.id for p, *_ in voisins])
    ma_somme, mon_nombre = notes.get(moi.id, (0, 0))

    comparatifs = []
    for metier_id in metiers_exerces(db, moi, jour):
        du_metier = sorted(
            ((p, ville, distance) for p, ville, distance, montres in voisins if metier_id in montres),
            key=lambda v: (v[2], v[0].cree_le),
        )
        concurrents = []
        for p, ville, distance in du_metier:
            somme, nombre = notes.get(p.id, (0, 0))
            concurrents.append(Concurrent(
                p.id, p.nom_affiche, p.photo_id is not None, ville.nom, distance, prix_du_metier(db, p, metier_id),
                avis.moyenne(somme, nombre), nombre, p.siret_statut == "verifie", est_immediat(p),
            ))
        tous_prix = sorted(c.prix_centimes for c in concurrents if c.prix_centimes is not None)
        mon_prix = prix_du_metier(db, moi, metier_id)
        notes_zone = [notes[c.prestataire_id] for c in concurrents if c.nombre_avis]
        somme_zone, nombre_zone = sum(s for s, _ in notes_zone), sum(n for _, n in notes_zone)
        comparatif = Comparatif(
            metier_id=metier_id, metier=db.get_one(Metier, metier_id).nom, principal=metier_id == moi.metier_principal_id,
            mon_prix_centimes=mon_prix, nombre_concurrents=len(concurrents), nombre_avec_prix=len(tous_prix),
            prix=Prix(tous_prix[0], mediane(tous_prix), tous_prix[-1], tous_prix) if len(tous_prix) >= SEUIL else None,
            moins_chers=sum(1 for p in tous_prix if mon_prix is not None and p < mon_prix),
            plus_chers=sum(1 for p in tous_prix if mon_prix is not None and p > mon_prix),
            note_moyenne=avis.moyenne(somme_zone, nombre_zone) if len(notes_zone) >= SEUIL else None,
            nombre_notes=len(notes_zone), immediats=sum(1 for c in concurrents if c.reservation_immediate),
            concurrents=concurrents[:CONCURRENTS_MONTRES],
        )
        if comparatif.prix is None:  # sous le seuil, on ne dit pas non plus où il se place
            comparatif.moins_chers = comparatif.plus_chers = 0
        comparatif.conseil = conseil(comparatif, rayon_km)
        comparatifs.append(comparatif)

    return Comparaison(
        rayon_km=rayon_km, ville=depart.nom, ma_page_visible=page_publique_visible(moi),
        ma_note=avis.moyenne(ma_somme, mon_nombre), mon_nombre_avis=mon_nombre, metiers=comparatifs,
    )
