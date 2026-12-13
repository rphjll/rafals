"""Recherche d'un prestataire : un métier + la ville du client, ou tous les services d'une ville rangés par dossier.
Règles : .doc/regles-metier/RM-RECHERCHE.md (validé le 30/09/2026 ; « Sans annonces » et « Une rubrique par dossier », 07/10/2026).

Qui apparaît : un prestataire actif, qui exerce le métier, et dont le rayon couvre la ville du client (plus besoin d'annonce).
Ordre : métier principal d'abord ; puis les prestataires notés, du meilleur au moins bon selon la vraie moyenne de
leurs avis (lot 19.10 : plus d'avis fictifs) ; à note égale, celui qui a le plus d'avis ; puis les nouveaux (sans avis,
badge « Nouveau ») ; à égalité, le plus proche, puis le plus ancien sur rafals.
Aucune table : tout se calcule à partir des prestataires, de leurs avis et des communes."""

import hashlib
import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config, reglages
from app.modeles.agenda import PlageHoraire
from app.modeles.clients import Adresse
from app.modeles.metiers import CategorieMetier, Metier
from app.modeles.prestataires import Commune, Prestataire
from app.services import avis, communes, particuliers, stripe_api
from app.services.erreurs import ErreurRegle
from app.services.prestataires import aujourd_hui, en_cours, metiers_exerces


@dataclass
class Filtres:
    vient_chez_moi: bool = False
    carte: bool = False


@dataclass
class Resultat:
    prestataire: Prestataire
    commune: Commune
    distance_km: float
    principal: bool  # le métier cherché (ou montré) est son métier principal
    metier_id: int  # le métier écrit sur sa carte
    note: float | None = None  # vraie note moyenne : montrée au client et sert à l'ordre
    nombre_avis: int = 0

    @property
    def nouveau(self) -> bool:
        return self.nombre_avis == 0


@dataclass
class Page:
    resultats: list[Resultat]
    total: int
    page: int
    pages: int
    metiers_voisins: list[Metier]


@dataclass
class Rubrique:
    """Un dossier de métiers (ex. « Jardinage ») et ses prestataires pour une ville, déjà dans l'ordre."""

    dossier: CategorieMetier
    resultats: list[Resultat]


def _avis(db: Session, prestataires: list[Prestataire]) -> dict[int, tuple[int, int]]:
    """Par prestataire : (somme des notes, nombre d'avis visibles)."""
    return avis.notes(db, [p.id for p in prestataires])


def vient_chez_le_client(r: Resultat) -> bool:
    """Lu dans le profil : « chez le client » ou « les deux » (RM-PRESTATAIRES § « Sans annonces »)."""
    return r.prestataire.lieu != "chez_moi"


def carte_acceptee(prestataire: Prestataire) -> bool:
    """Paiement par carte activé (compte Stripe relié et prêt) : il peut proposer la carte dans ses propositions.
    Avec ou sans SIRET depuis le 25/11/2026 (demande de Raphael). Ex. Emma, sans SIRET, Stripe prêt : oui."""
    return bool(prestataire.stripe_pret) and stripe_api.disponible()


def _garder(r: Resultat, filtres: Filtres) -> bool:
    if filtres.vient_chez_moi and not vient_chez_le_client(r):
        return False
    return not (filtres.carte and not carte_acceptee(r.prestataire))


def metiers_montres(db: Session, prestataire: Prestataire, jour: date) -> list[int]:
    """Ses métiers exercés, sans ceux qui demandent un SIRET qu'il n'a pas : il ne pourrait rien y proposer
    (audit du 14/11/2026). Ex. Karim sans SIRET, « Plombier » et « Montage de meubles » → seulement Montage de meubles."""
    return [m for m in metiers_exerces(db, prestataire, jour) if particuliers.metier_interdit(db, prestataire, m) is None]


def metiers_avec_horaires(db: Session, prestataire: Prestataire, metier_ids: list[int]) -> list[int]:
    """Les métiers qui ont au moins une plage d'horaires dans la semaine type de son agenda (décision de Raphael du
    11/12/2026 : « si il n'a pas d'horaire dans son agenda, il n'apparaît pas dans Trouver »). L'ordre est gardé.
    Ex. Karim, Électricien (lundi-vendredi 8 h-18 h) et Plombier (aucune plage) → seulement Électricien."""
    avec = set(db.scalars(select(PlageHoraire.metier_id).where(
        PlageHoraire.prestataire_id == prestataire.id, PlageHoraire.metier_id.in_(metier_ids))))
    return [m for m in metier_ids if m in avec]


def _dans_le_rayon(db: Session, client: Commune, jour: date) -> list[tuple[Prestataire, Commune, float, list[int]]]:
    """Les prestataires actifs dont le rayon couvre la ville du client, avec leur ville de départ, la distance et
    leurs métiers exercés qui ont des horaires. Ex. Karim, « Pessac, jusqu'à 15 km » : gardé pour Talence (5 km), pas
    pour Libourne ; sans aucun horaire dans son agenda : gardé nulle part (11/12/2026)."""
    trouves = []
    for prestataire in db.scalars(select(Prestataire).where(Prestataire.statut == "actif")):
        depart = db.get_one(Commune, prestataire.commune_id)
        distance = communes.distance_km(depart, client)
        if distance <= prestataire.distance_km:
            trouves.append((prestataire, depart, distance, metiers_avec_horaires(db, prestataire, metiers_montres(db, prestataire, jour))))
    return trouves


def _est_principal(prestataire: Prestataire, metier_id: int, jour: date) -> bool:
    return prestataire.metier_principal_id == metier_id and en_cours(prestataire.metier_principal_fin_le, jour)


def _noter(db: Session, resultats: list[Resultat]) -> None:
    notes = _avis(db, [r.prestataire for r in resultats])
    for r in resultats:
        somme, nombre = notes.get(r.prestataire.id, (0, 0))
        r.nombre_avis = nombre
        r.note = avis.moyenne(somme, nombre)  # arrondie au dixième : l'ordre suit la note affichée


def _cle_avis(r: Resultat) -> tuple:
    """Vraie moyenne, puis nombre d'avis (décision de Raphael du 03/12/2026). Ex. Julie, 1 avis à 5 ★, passe avant
    Sophie, 40 avis à 4,8 ★ ; Paul, 3 avis à 5 ★, passe avant Julie. La moyenne est celle qu'on voit (arrondie au
    dixième) : 4,86 et 4,9 affichent tous deux « 4,9 » → celui qui a le plus d'avis passe devant."""
    return (r.nouveau, -(r.note or 0), -r.nombre_avis)


def _cle_note(r: Resultat) -> tuple:
    return (not r.principal, *_cle_avis(r), r.distance_km, r.prestataire.cree_le)


def _cle_distance(r: Resultat) -> tuple:
    return (r.distance_km, not r.principal, *_cle_avis(r), r.prestataire.cree_le)


def par_dossier(db: Session, *, commune_id: int, maintenant: datetime) -> list[Rubrique]:
    """« Trouver un prestataire » pour une ville : une rubrique par dossier de métiers, sans les dossiers vides.
    Ex. à Pessac : « Bricolage » (Karim, plombier ; Sarah, électricienne), « Jardinage » (Sophie).
    Un prestataire est une seule fois dans une rubrique, avec son métier principal s'il est dans ce dossier,
    sinon son premier métier secondaire de ce dossier ; il peut être dans deux rubriques (plombier et jardinier)."""
    client = db.get(Commune, commune_id)
    if client is None:
        raise ErreurRegle("Choisissez votre ville dans la liste.")
    jour = aujourd_hui(maintenant)
    dossier_du_metier = {m.id: m.categorie_id for m in db.scalars(select(Metier).where(Metier.est_active))}
    par_rubrique: dict[int, dict[int, Resultat]] = {}
    for prestataire, depart, distance, exerces in _dans_le_rayon(db, client, jour):
        for metier_id in exerces:  # le métier principal est le premier de la liste
            dossier_id = dossier_du_metier.get(metier_id)
            if dossier_id is not None:
                par_rubrique.setdefault(dossier_id, {}).setdefault(
                    prestataire.id, Resultat(prestataire, depart, distance, _est_principal(prestataire, metier_id, jour), metier_id)
                )
    rubriques = []
    for dossier in db.scalars(select(CategorieMetier).where(CategorieMetier.est_active).order_by(CategorieMetier.ordre)):
        resultats = list(par_rubrique.get(dossier.id, {}).values())
        if resultats:
            _noter(db, resultats)
            rubriques.append(Rubrique(dossier, sorted(resultats, key=_cle_note)))
    return rubriques


def rechercher(
    db: Session, *, metier_id: int, commune_id: int, maintenant: datetime, filtres: Filtres | None = None,
    tri: str = "note", page: int = 1,
) -> Page:
    """Ex. « Plombier » + Talence → les plombiers actifs dont le rayon couvre Talence."""
    metier = db.get(Metier, metier_id)
    client = db.get(Commune, commune_id)
    if metier is None:
        raise ErreurRegle("Choisissez un métier dans la liste.")
    if client is None:
        raise ErreurRegle("Choisissez votre ville dans la liste.")
    if tri not in ("note", "distance"):
        raise ErreurRegle("Tri inconnu.")
    filtres = filtres or Filtres()
    jour = aujourd_hui(maintenant)

    resultats = []
    for prestataire, depart, distance, exerces in _dans_le_rayon(db, client, jour):
        if metier_id in exerces:
            resultats.append(Resultat(prestataire, depart, distance, _est_principal(prestataire, metier_id, jour), metier_id))
    _noter(db, resultats)
    resultats = [r for r in resultats if _garder(r, filtres)]
    resultats.sort(key=_cle_note if tri == "note" else _cle_distance)

    par_page = reglages.RECHERCHE_RESULTATS_PAR_PAGE
    pages = max(1, -(-len(resultats) // par_page))
    page = min(max(1, page), pages)
    voisins: list[Metier] = []
    if not resultats:
        # Aucun résultat : les autres métiers du même dossier (ex. Plombier → Chauffagiste…)
        voisins = list(db.scalars(
            select(Metier).where(Metier.categorie_id == metier.categorie_id, Metier.id != metier.id, Metier.est_active)
            .order_by(Metier.nom).limit(reglages.RECHERCHE_METIERS_VOISINS)
        ))
    return Page(resultats[(page - 1) * par_page: page * par_page], len(resultats), page, pages, voisins)


def page_publique_visible(prestataire: Prestataire) -> bool:
    """Page publique d'un prestataire : visible si son activité est active (en pause, bloquée ou arrêtée : cachée).
    Un prestataire dont le seul métier est arrêté reste visible."""
    return prestataire.statut == "actif"


# ---------- « Trouver » avec le plan (cahier des charges de Raphael du 26/11/2026) ----------


@dataclass
class Autour:
    """Un prestataire autour d'une ville, pour la liste et le plan de « Trouver »."""

    resultat: Resultat
    metiers: list[int]  # ses métiers montrés, le principal d'abord
    latitude: float  # son épingle : l'adresse (professionnel) ou l'adresse décalée (particulier)
    longitude: float
    zone: bool  # particulier : position décalée, montrée en cercle de zone quand on zoome fort
    distance_km: float  # du centre de la ville cherchée à son épingle, au dixième (« 1,2 km »)
    dispo_aujourdhui: bool
    dispo_semaine: bool


def position_publique(prestataire: Prestataire, position: tuple[float, float] | None, depart: Commune) -> tuple[float, float, bool]:
    """L'épingle d'un prestataire sur le plan. Professionnel (SIRET vérifié) : son adresse, sinon le centre de sa ville.
    Particulier : la même chose décalée de 300 à 500 m, dans une direction tirée de son numéro et d'une clé secrète ;
    le décalage est toujours le même pour la même personne (sinon, en revenant plusieurs fois, on devinerait le vrai
    point au milieu). Ex. Emma, particulière, 8 allée des Pins → épingle à 420 m au nord-est, à chaque visite."""
    latitude, longitude = position or (depart.latitude, depart.longitude)
    if prestataire.siret_statut == "verifie":
        return latitude, longitude, False
    empreinte = hashlib.sha256(f"{config.CLE_PLAN}|plan|{prestataire.id}".encode()).digest()
    angle = int.from_bytes(empreinte[:4], "big") / 2**32 * 2 * math.pi
    ecart = reglages.PLAN_DECALAGE_MIN_M + int.from_bytes(empreinte[4:8], "big") / 2**32 * (
        reglages.PLAN_DECALAGE_MAX_M - reglages.PLAN_DECALAGE_MIN_M)
    metres_par_degre = 111_320
    return (
        latitude + ecart * math.cos(angle) / metres_par_degre,
        longitude + ecart * math.sin(angle) / (metres_par_degre * math.cos(math.radians(latitude))),
        True,
    )


def distance_visible(client: Commune, latitude: float, longitude: float) -> float:
    """La distance écrite sur les cartes, partout la même (12/12/2026) : du centre de la ville cherchée à l'épingle du
    prestataire, au dixième. Ex. Karim depuis Pessac : 1,2 km sur l'accueil, dans « Trouver » et dans « Concurrents »."""
    return round(communes.distance_entre(client.latitude, client.longitude, latitude, longitude), 1)


def _disponible(db: Session, prestataire: Prestataire, metier_id: int, jours: list[date], maintenant: datetime) -> bool:
    """Un créneau d'une heure libre l'un de ces jours dans le calendrier du métier (lecture seule de l'agenda)."""
    from app.services import agenda

    duree = timedelta(minutes=reglages.PLAN_DUREE_DISPONIBLE_MINUTES)
    return any(agenda.horaires_libres(db, prestataire, metier_id, duree, jour, maintenant) for jour in jours)


def autour(db: Session, *, commune_id: int, maintenant: datetime) -> list[Autour]:
    """Tous les prestataires dont le rayon couvre la ville, une seule fois chacun (avec son métier principal s'il le
    montre), du plus proche au plus loin. Les filtres (service, distance, type, note, disponibilité) et le tri se font
    sur la page. Ex. Pessac → Karim (électricien, 1,2 km), Emma (ménage, 2,4 km)…"""
    client = db.get(Commune, commune_id)
    if client is None:
        raise ErreurRegle("Choisissez votre ville dans la liste.")
    jour = aujourd_hui(maintenant)
    trouves = [(p, depart, distance, montres) for p, depart, distance, montres in _dans_le_rayon(db, client, jour) if montres]
    adresses = {
        a.compte_id: (a.latitude, a.longitude)
        for a in db.scalars(select(Adresse).where(
            Adresse.compte_id.in_([p.compte_id for p, *_ in trouves]), Adresse.latitude.is_not(None)))
    }
    resultats = []
    for prestataire, depart, distance, montres in trouves:
        r = Resultat(prestataire, depart, distance, _est_principal(prestataire, montres[0], jour), montres[0])
        latitude, longitude, zone = position_publique(prestataire, adresses.get(prestataire.compte_id), depart)
        semaine = [jour + timedelta(days=n) for n in range(7)]
        aujourdhui = _disponible(db, prestataire, montres[0], semaine[:1], maintenant)
        resultats.append(Autour(
            r, montres, latitude, longitude, zone,
            distance_visible(client, latitude, longitude),
            aujourdhui, aujourdhui or _disponible(db, prestataire, montres[0], semaine[1:], maintenant),
        ))
    _noter(db, [a.resultat for a in resultats])
    return sorted(resultats, key=lambda a: (a.distance_km, a.resultat.prestataire.cree_le))
