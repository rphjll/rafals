"""Adresses de la recherche et de la page publique d'un prestataire (écrans au lot 4.2). Règles : RM-RECHERCHE.md."""

from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import select

from app import reglages
from app.modeles.clients import Adresse
from app.modeles.comptes import Compte
from app.modeles.metiers import CategorieMetier, Metier
from app.modeles.prestataires import Commune, Prestataire
from app.routes.dependances import Base, CompteOuPersonne, maintenant
from app.routes.prestataires import CommuneVisible, MetierAvecPrix, MetierCourt, commune_visible
from app.services import abonnements as service_abonnements
from app.services import diplomes, formules, pastilles, particuliers, promotions
from app.services import avis as service_avis
from app.services import prestataires as service_prestataires
from app.services import recherche as service
from app.services import reservations as service_reservations
from app.services.erreurs import ErreurRegle
from app.services.prestataires import aujourd_hui, metiers_exerces

routeur = APIRouter(prefix="/api")


class CarteResultat(BaseModel):
    """Une carte par prestataire (RM-RECHERCHE) : jamais son téléphone, son mail ni la rue de son local."""

    prestataire_id: int
    nom_affiche: str
    a_une_photo: bool
    ville: str
    distance_km: float  # du centre de la ville cherchée à son épingle, au dixième : la même sur toutes les pages
    metier: str  # le métier écrit sur la carte, ex. « Plombier »
    principal: bool
    siret_verifie: bool  # coin de la carte : « SIRET vérifié » ou « Particulier »
    photos: list[int]  # rangs des 2 premières photos de son travail → /api/prestataires/12/photos/1
    note: float | None
    nombre_avis: int
    nouveau: bool
    vient_chez_vous: bool
    carte_possible: bool
    abonnes: int  # « 12 abonnés », visible par tous
    abonne: bool  # la personne connectée le suit : bouton [Abonné ✓]
    prix_centimes: int | None = None  # prix de l'heure du métier de la carte (schema_v35) : « 45 €/h »
    # Lot 18.4 : sa réduction en cours sur le métier de la carte (« −20 % · jusqu'au 31/12 ») et le prix de l'heure réduit
    reduction: str | None = None
    prix_reduit_centimes: int | None = None
    # Son épingle sur le plan : son adresse (schema_v36) ou le centre de sa ville ; décalée de 300 à 500 m pour un
    # particulier (cahier des charges du 26/11/2026). Jamais la rue en texte.
    latitude: float = 0
    longitude: float = 0


class PageResultats(BaseModel):
    metier: MetierCourt
    ville: CommuneVisible
    total: int
    page: int
    pages: int
    resultats: list[CarteResultat]
    metiers_voisins: list[MetierCourt]


class RubriqueVisible(BaseModel):
    """Un dossier de métiers et ses prestataires pour une ville (« Trouver un prestataire » par service)."""

    dossier_id: int
    code: str
    nom: str
    total: int
    page: int
    pages: int
    resultats: list[CarteResultat]


class PageRubriques(BaseModel):
    ville: CommuneVisible
    rubriques: list[RubriqueVisible]


class PrestatairePublic(BaseModel):
    id: int
    nom_affiche: str
    presentation: str | None
    a_une_photo: bool
    ville: str
    distance_km: int
    lieu: str  # chez_client, chez_moi ou les_deux
    metiers: list[MetierAvecPrix]
    siret_verifie: bool
    note: float | None
    nombre_avis: int
    pastilles: list[str]  # lot 19.11 : « Répond rapidement »… (positives seulement ; plus de compteur d'absences public)
    photos: list[int]  # rangs des photos de son travail (10 au plus)
    abonnes: int
    abonne: bool
    reservation_immediate: bool = False  # pastille « ⚡ Immédiat » / « Sur demande » (réservation directe, 26/11/2026)
    premium: bool = False  # rafals prémium : devis, abonnement… proposés (RM-PAIEMENTS N15)
    telephone: str | None = None  # seulement s'il a choisi de l'afficher (lot 19.15)
    email: str | None = None  # idem
    case_client: str | None = None  # sans SIRET : la case à cocher avant de réserver (10/12/2026)


def cartes(db: Base, resultats: list[service.Resultat], compte: Compte | None, commune_id: int) -> list[CarteResultat]:
    """Les cartes d'une page, avec le nombre d'abonnés compté en une seule fois pour toute la page."""
    client = db.get_one(Commune, commune_id)
    ids = [r.prestataire.id for r in resultats]
    nombres, suivis = service_abonnements.nombres(db, ids), service_abonnements.suivis(db, compte, ids)
    comptes = [r.prestataire.compte_id for r in resultats]
    positions = {
        a.compte_id: (a.latitude, a.longitude)
        for a in db.scalars(select(Adresse).where(Adresse.compte_id.in_(comptes), Adresse.latitude.is_not(None)))
    }
    return [
        carte(db, r, client, nombres.get(r.prestataire.id, 0), r.prestataire.id in suivis, positions.get(r.prestataire.compte_id))
        for r in resultats
    ]


def carte(db: Base, r: service.Resultat, client: Commune, abonnes: int, abonne: bool, position: tuple | None = None) -> CarteResultat:
    photos = service_prestataires.photos_de(db, r.prestataire.id)[: reglages.RECHERCHE_PHOTOS_SUR_CARTE]
    # Professionnel : son adresse ; particulier : décalée de 300 à 500 m (services/recherche.py, position_publique)
    latitude, longitude, _ = service.position_publique(r.prestataire, position, r.commune)
    return CarteResultat(
        prestataire_id=r.prestataire.id, nom_affiche=r.prestataire.nom_affiche, a_une_photo=r.prestataire.photo_id is not None,
        ville=r.commune.nom, distance_km=service.distance_visible(client, latitude, longitude),
        metier=particuliers.nom_du_metier(r.prestataire, db.get_one(Metier, r.metier_id)),
        principal=r.principal, siret_verifie=r.prestataire.siret_statut == "verifie", photos=[p.ordre for p in photos],
        note=r.note, nombre_avis=r.nombre_avis,
        nouveau=r.nouveau, vient_chez_vous=service.vient_chez_le_client(r),
        carte_possible=service.carte_acceptee(r.prestataire), abonnes=abonnes, abonne=abonne,
        prix_centimes=service_prestataires.prix_du_metier(db, r.prestataire, r.metier_id),
        **_reduction(db, r.prestataire, r.metier_id, maintenant()),
        latitude=latitude, longitude=longitude,
    )


@routeur.get("/recherche")
def rechercher(
    metier_id: int, commune_id: int, db: Base, compte: CompteOuPersonne, tri: str = "note", page: int = 1,
    vient_chez_moi: bool = False, carte_bancaire: bool = False,
) -> PageResultats:
    """Ex. /api/recherche?metier_id=3&commune_id=33522&carte_bancaire=true. Ouvert à tous."""
    filtres = service.Filtres(vient_chez_moi=vient_chez_moi, carte=carte_bancaire)
    resultat = service.rechercher(
        db, metier_id=metier_id, commune_id=commune_id, maintenant=maintenant(), filtres=filtres, tri=tri, page=page
    )
    metier = db.get_one(Metier, metier_id)
    return PageResultats(
        metier=MetierCourt(id=metier.id, nom=metier.nom), ville=commune_visible(db.get_one(Commune, commune_id)),
        total=resultat.total,
        page=resultat.page, pages=resultat.pages, resultats=cartes(db, resultat.resultats, compte, commune_id),
        metiers_voisins=[MetierCourt(id=m.id, nom=m.nom) for m in resultat.metiers_voisins],
    )


def _rubrique(db: Base, rubrique: service.Rubrique, compte: Compte | None, commune_id: int, *, par_page: int, page: int = 1) -> RubriqueVisible:
    pages = max(1, -(-len(rubrique.resultats) // par_page))
    page = min(max(1, page), pages)
    return RubriqueVisible(
        dossier_id=rubrique.dossier.id, code=rubrique.dossier.code, nom=rubrique.dossier.nom, total=len(rubrique.resultats),
        page=page, pages=pages, resultats=cartes(db, rubrique.resultats[(page - 1) * par_page: page * par_page], compte, commune_id),
    )


@routeur.get("/recherche/rubriques")
def rubriques(commune_id: int, db: Base, compte: CompteOuPersonne) -> PageRubriques:
    """Ex. /api/recherche/rubriques?commune_id=33318 → « Bricolage » (14, les 10 premiers), « Jardinage » (9)… Ouvert à tous."""
    trouvees = service.par_dossier(db, commune_id=commune_id, maintenant=maintenant())
    return PageRubriques(
        ville=commune_visible(db.get_one(Commune, commune_id)),
        rubriques=[_rubrique(db, r, compte, commune_id, par_page=reglages.RECHERCHE_CARTES_PAR_RUBRIQUE) for r in trouvees],
    )


@routeur.get("/recherche/rubriques/{dossier_id}")
def rubrique_entiere(dossier_id: int, commune_id: int, db: Base, compte: CompteOuPersonne, page: int = 1) -> PageRubriques:
    """[Voir tout] : tous les prestataires d'un dossier pour une ville, 30 par page. Dossier vide : aucune rubrique."""
    trouvees = service.par_dossier(db, commune_id=commune_id, maintenant=maintenant())
    return PageRubriques(
        ville=commune_visible(db.get_one(Commune, commune_id)),
        rubriques=[_rubrique(db, r, compte, commune_id, par_page=reglages.RECHERCHE_RESULTATS_PAR_PAGE, page=page)
                   for r in trouvees if r.dossier.id == dossier_id],
    )


def prestataire_visible_ou_404(db: Base, prestataire_id: int, compte: Compte | None) -> Prestataire:
    """Page publique (et ses avis) : visible si l'activité est active ; son auteur la voit toujours (aperçu)."""
    prestataire = db.get(Prestataire, prestataire_id)
    auteur = prestataire is not None and compte is not None and compte.id == prestataire.compte_id
    if prestataire is None or not (auteur or service.page_publique_visible(prestataire)):
        raise ErreurRegle("Ce prestataire n'existe pas.", 404)
    return prestataire


def _reduction(db: Base, prestataire, metier_id: int, moment) -> dict:
    """Lot 18.4 : sa réduction en cours sur ce métier, pour tous les clients."""
    promotion = promotions.en_cours(db, prestataire.id, metier_id, aujourd_hui(moment))
    if promotion is None:
        return {}
    prix = service_prestataires.prix_du_metier(db, prestataire, metier_id)
    return {"reduction": promotions.texte(promotion), "prix_reduit_centimes": promotions.prix_reduit(prix, promotion) if prix else None}


@routeur.get("/prestataires/{prestataire_id}")
def page_publique(prestataire_id: int, db: Base, compte: CompteOuPersonne) -> PrestatairePublic:
    """Profil, note et photos du travail d'un prestataire."""
    prestataire = prestataire_visible_ou_404(db, prestataire_id, compte)
    maintenant_ = maintenant()
    metiers = [db.get_one(Metier, i) for i in service.metiers_montres(db, prestataire, aujourd_hui(maintenant_))]
    somme, nombre = service_avis.notes(db, [prestataire.id]).get(prestataire.id, (0, 0))
    note = service_avis.moyenne(somme, nombre)
    telephone, email = service_prestataires.coordonnees_publiques(db, prestataire)
    return PrestatairePublic(
        id=prestataire.id, nom_affiche=prestataire.nom_affiche, presentation=prestataire.presentation,
        a_une_photo=prestataire.photo_id is not None, ville=db.get_one(Commune, prestataire.commune_id).nom,
        distance_km=prestataire.distance_km, lieu=prestataire.lieu,
        metiers=[MetierAvecPrix(id=m.id, nom=particuliers.nom_du_metier(prestataire, m),
                                prix_centimes=service_prestataires.prix_du_metier(db, prestataire, m.id),
                                reservable=service_reservations.metier_reservable(db, prestataire, m.id, aujourd_hui(maintenant_)),
                                diplome_id=diplome.id if (diplome := diplomes.en_cours(db, prestataire, m.id)) else None,
                                **_reduction(db, prestataire, m.id, maintenant_))
                 for m in metiers],
        reservation_immediate=service_reservations.est_immediat(prestataire),
        premium=formules.a_le_premium(prestataire, maintenant_),
        siret_verifie=prestataire.siret_statut == "verifie", note=note, nombre_avis=nombre,
        pastilles=pastilles.du_prestataire(db, prestataire, maintenant_),
        photos=[p.ordre for p in service_prestataires.photos_de(db, prestataire.id)],
        abonnes=service_abonnements.nombres(db, [prestataire.id]).get(prestataire.id, 0),
        abonne=prestataire.id in service_abonnements.suivis(db, compte, [prestataire.id]),
        telephone=telephone, email=email,
        case_client=particuliers.CASE_CLIENT.format(nom=prestataire.nom_affiche) if particuliers.est_particulier(prestataire) else None,
    )


# ---------- « Trouver » avec le plan (cahier des charges de Raphael du 26/11/2026) ----------


class MetierDeLaCarte(BaseModel):
    id: int
    nom: str
    dossier_id: int
    dossier_code: str  # petit dessin de l'épingle et des pastilles, ex. « maison-travaux »
    prix_centimes: int | None
    reservable: bool = False  # réservation directe possible pour ce métier (prix de l'heure + agenda), 26/11/2026
    reduction: str | None = None  # lot 18.4 : « −20 % · jusqu'au 31/12 »
    prix_reduit_centimes: int | None = None


class CarteAutour(CarteResultat):
    """La carte de « Trouver » : celle de la recherche, plus ce qu'il faut au plan et aux filtres de la page.
    `latitude`/`longitude` : l'épingle (décalée de 300 à 500 m pour un particulier) ; jamais la rue."""

    metiers: list[MetierDeLaCarte]  # le principal d'abord
    zone: bool
    dispo_aujourdhui: bool
    dispo_semaine: bool
    inscrit_le: datetime
    reservation_immediate: bool  # pastille « ⚡ Immédiat » (vrai) ou « Sur demande » (faux), si le métier est réservable


class PageAutour(BaseModel):
    ville: CommuneVisible
    resultats: list[CarteAutour]


@routeur.get("/recherche/autour")
def autour(commune_id: int, db: Base, compte: CompteOuPersonne) -> PageAutour:
    """Ex. /api/recherche/autour?commune_id=12575 : tous les prestataires autour de Pessac. Ouvert à tous."""
    liste = service.autour(db, commune_id=commune_id, maintenant=maintenant())
    client = db.get_one(Commune, commune_id)
    ids = [a.resultat.prestataire.id for a in liste]
    nombres, suivis = service_abonnements.nombres(db, ids), service_abonnements.suivis(db, compte, ids)
    dossiers = {c.id: c for c in db.scalars(select(CategorieMetier))}
    jour = aujourd_hui(maintenant())
    resultats = []
    for a in liste:
        p = a.resultat.prestataire
        base = carte(db, a.resultat, client, nombres.get(p.id, 0), p.id in suivis).model_dump()
        metiers = []
        for metier_id in a.metiers:
            m = db.get_one(Metier, metier_id)
            metiers.append(MetierDeLaCarte(
                id=m.id, nom=particuliers.nom_du_metier(p, m), dossier_id=m.categorie_id, dossier_code=dossiers[m.categorie_id].code,
                prix_centimes=service_prestataires.prix_du_metier(db, p, m.id),
                reservable=service_reservations.metier_reservable(db, p, m.id, jour),
                **_reduction(db, p, m.id, maintenant())))
        resultats.append(CarteAutour(**base | {
            "latitude": a.latitude, "longitude": a.longitude, "distance_km": a.distance_km, "metiers": metiers,
            "zone": a.zone, "dispo_aujourdhui": a.dispo_aujourdhui, "dispo_semaine": a.dispo_semaine, "inscrit_le": p.cree_le,
            "reservation_immediate": service_reservations.est_immediat(p),
        }))
    return PageAutour(ville=commune_visible(client), resultats=resultats)
