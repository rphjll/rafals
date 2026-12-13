"""Adresses du profil prestataire, des communes et de l'administration des prestataires (écrans au lot 2.5)."""

from datetime import date, datetime
from typing import Literal

from fastapi import APIRouter, Response, UploadFile
from pydantic import BaseModel
from sqlalchemy import select

from app.modeles.comptes import Compte
from app.modeles.fichiers import Fichier
from app.modeles.metiers import Metier
from app.modeles.prestataires import Commune, Prestataire
from app.routes.dependances import Administrateur, Base, CompteConnecte, CompteOuPersonne, maintenant
from app.services import communes as service_communes
from app.services import formules
from app.services import prestataires as service
from app.services import recherche
from app.services import stockage
from app.services.erreurs import ErreurRegle

routeur = APIRouter(prefix="/api")


class CommuneVisible(BaseModel):
    id: int
    nom: str
    codes_postaux: list[str]
    departement: str
    latitude: float  # centre de la ville (donnée publique) : plan de « Trouver un prestataire », 26/11/2026
    longitude: float


class ProfilDemande(BaseModel):
    nom_affiche: str
    metier_principal_id: int
    commune_id: int
    distance_km: int
    presentation: str | None = None
    siret: str | None = None
    metiers_secondaires: list[int] = []
    lieu: str = "chez_client"


class MetierCourt(BaseModel):
    id: int
    nom: str


class MetierExerce(BaseModel):
    id: int
    nom: str
    fin_le: date | None = None
    prix_centimes: int | None = None  # prix de l'heure (schema_v35), ex. 4500 = 45,00 €


class MetierAvecPrix(BaseModel):
    """Un métier sur la page publique : « Électricien », 45,00 € de l'heure (ou sans prix)."""

    id: int
    nom: str
    prix_centimes: int | None = None
    reservable: bool = False  # [Réserver] possible pour ce métier (page publique, réservation directe du 26/11/2026)
    diplome_id: int | None = None  # diplôme attesté sur l'honneur (sans SIRET) : [Signaler un faux diplôme] (10/12/2026)
    # Lot 18.4 : sa réduction en cours pour moi, ex. « −20 % · jusqu'au 31/12 », et le prix de l'heure réduit
    reduction: str | None = None
    prix_reduit_centimes: int | None = None


class PrixHeure(BaseModel):
    metier_id: int
    prix_centimes: int | None = None  # None : effacer le prix


class ProfilVisible(BaseModel):
    id: int
    nom_affiche: str
    presentation: str | None
    metier_principal: MetierExerce
    metier_principal_suivant: MetierCourt | None
    metiers_secondaires: list[MetierExerce]
    metiers_arretes: list[MetierExerce]
    commune: CommuneVisible
    distance_km: int
    lieu: str  # chez_client, chez_moi ou les_deux
    siret: str | None
    siret_statut: str
    statut: str
    a_une_photo: bool
    photos: list[int]  # rangs des photos de son travail, ex. [1, 2, 3] → /api/prestataires/12/photos/1
    cree_le: datetime
    facture_tva: bool  # TVA activée (par la barre de « Mon activité » depuis le 17/10/2026, RM-MON-ACTIVITE)
    # rafals gratuit ou prémium (RM-PAIEMENTS N15). premium : vrai si les fonctions prémium sont ouvertes aujourd'hui.
    formule: str  # formule du jour : gratuit ou premium
    premium: bool
    premium_ouvert: bool  # faux au lancement : personne ne peut encore choisir le prémium
    retour_gratuit_le: date | None  # retour au gratuit prévu (1er du mois), sinon vide
    # Ses métiers montrés qui n'ont aucun horaire dans son agenda : absents de Trouver (11/12/2026). Ex. [Plombier].
    metiers_sans_horaires: list[MetierCourt] = []


class ChoixFormule(BaseModel):
    formule: Literal["gratuit", "premium"]


class FinMetier(BaseModel):
    metier_id: int
    fin_le: date | None = None
    suivant_id: int | None = None


class ActionStatut(BaseModel):
    action: Literal["pause", "reprendre", "arreter"]


class Blocage(BaseModel):
    bloque: bool


class PrestataireAdministre(BaseModel):
    id: int
    nom_affiche: str
    metier_principal: str
    commune: str
    siret_statut: str
    statut: str
    email_compte: str
    cree_le: datetime


def commune_visible(commune: Commune) -> CommuneVisible:
    return CommuneVisible(id=commune.id, nom=commune.nom, codes_postaux=commune.codes_postaux, departement=commune.departement,
        latitude=commune.latitude, longitude=commune.longitude,
    )


def visible(db: Base, prestataire: Prestataire) -> ProfilVisible:
    """Métiers secondaires encore exercés (avec leur date de fin éventuelle) et métiers arrêtés (date de fin passée)."""
    jour = service.aujourd_hui(maintenant())
    principal = db.get_one(Metier, prestataire.metier_principal_id)
    suivant = db.get(Metier, prestataire.metier_principal_suivant_id) if prestataire.metier_principal_suivant_id else None
    lignes = [(ligne, db.get_one(Metier, ligne.metier_id)) for ligne in service.lignes_secondaires(db, prestataire)]
    return ProfilVisible(
        id=prestataire.id,
        nom_affiche=prestataire.nom_affiche,
        presentation=prestataire.presentation,
        metier_principal=MetierExerce(id=principal.id, nom=principal.nom, fin_le=prestataire.metier_principal_fin_le,
                                      prix_centimes=prestataire.metier_principal_prix_centimes),
        metier_principal_suivant=MetierCourt(id=suivant.id, nom=suivant.nom) if suivant else None,
        metiers_secondaires=[
            MetierExerce(id=m.id, nom=m.nom, fin_le=ligne.fin_le, prix_centimes=ligne.prix_centimes)
            for ligne, m in lignes if service.en_cours(ligne.fin_le, jour)
        ],
        metiers_arretes=[
            MetierExerce(id=m.id, nom=m.nom, fin_le=ligne.fin_le, prix_centimes=ligne.prix_centimes)
            for ligne, m in lignes if not service.en_cours(ligne.fin_le, jour)
        ],
        commune=commune_visible(db.get_one(Commune, prestataire.commune_id)),
        distance_km=prestataire.distance_km,
        lieu=prestataire.lieu,
        siret=prestataire.siret,
        siret_statut=prestataire.siret_statut,
        statut=prestataire.statut,
        a_une_photo=prestataire.photo_id is not None,
        photos=[p.ordre for p in service.photos_de(db, prestataire.id)],
        cree_le=prestataire.cree_le,
        facture_tva=prestataire.facture_tva,
        formule=formules.formule_du_jour(prestataire, maintenant()),
        premium=formules.a_le_premium(prestataire, maintenant()),
        premium_ouvert=formules.premium_ouvert(),
        retour_gratuit_le=prestataire.retour_gratuit_le,
        metiers_sans_horaires=sans_horaires(db, prestataire, jour),
    )


def sans_horaires(db: Base, prestataire: Prestataire, jour: date) -> list[MetierCourt]:
    """Rappel de « Mon profil » (11/12/2026) : ses métiers montrés sans aucun horaire, donc absents de Trouver."""
    montres = recherche.metiers_montres(db, prestataire, jour)
    avec = set(recherche.metiers_avec_horaires(db, prestataire, montres))
    return [MetierCourt(id=m.id, nom=m.nom) for m in (db.get_one(Metier, i) for i in montres if i not in avec)]


def mon_profil_ou_404(db: Base, compte: Compte) -> Prestataire:
    prestataire = service.profil_de(db, compte)
    if prestataire is None:
        raise ErreurRegle("Vous ne proposez pas encore vos services.", 404)
    return prestataire


def mon_profil_premium(db: Base, compte: Compte) -> Prestataire:
    """Pour une fonction de rafals prémium (RM-PAIEMENTS N15) : refusée (403) à un prestataire en gratuit."""
    prestataire = mon_profil_ou_404(db, compte)
    formules.exiger_premium(prestataire, maintenant())
    return prestataire


# ---------- Communes (pour tous) ----------


@routeur.get("/communes/recherche")
def communes(q: str, db: Base) -> list[CommuneVisible]:
    return [commune_visible(c) for c in service_communes.rechercher(db, q)]


@routeur.get("/communes/de-l-adresse")
def commune_de_l_adresse(db: Base, code_insee: str = "", code_postal: str = "") -> CommuneVisible:
    """Lot 16.4 : l'adresse choisie pendant la frappe (« 12 rue des Lilas, 33600 Pessac ») remplit aussi la ville.
    Ex. code_insee=33318 → Pessac ; code_insee=75111 et code_postal=75011 → Paris."""
    commune = service_communes.commune_de_l_adresse(db, code_insee, code_postal)
    if commune is None:
        raise ErreurRegle("Cette ville n'est pas dans la liste des communes.", 404)
    return commune_visible(commune)


# ---------- Mon profil de prestataire ----------


@routeur.get("/moi/prestataire")
def mon_profil(db: Base, compte: CompteConnecte) -> ProfilVisible:
    return visible(db, mon_profil_ou_404(db, compte))


@routeur.post("/moi/prestataire", status_code=201)
def devenir(donnees: ProfilDemande, db: Base, compte: CompteConnecte) -> ProfilVisible:
    prestataire = service.devenir_prestataire(db, compte, service.Profil(**donnees.model_dump()), maintenant())
    db.commit()
    return visible(db, prestataire)


@routeur.post("/moi/prestataire/prix")
def prix_heure(donnees: PrixHeure, db: Base, compte: CompteConnecte) -> ProfilVisible:
    """« Mes métiers › [Changer le prix] » : le prix de l'heure d'un métier (schema_v35)."""
    prestataire = service.fixer_prix(db, mon_profil_ou_404(db, compte), donnees.metier_id, donnees.prix_centimes, maintenant())
    db.commit()
    return visible(db, prestataire)


@routeur.post("/moi/prestataire/modifier")
def modifier(donnees: ProfilDemande, db: Base, compte: CompteConnecte) -> ProfilVisible:
    prestataire = service.modifier_profil(db, mon_profil_ou_404(db, compte), service.Profil(**donnees.model_dump()), maintenant())
    db.commit()
    return visible(db, prestataire)


@routeur.post("/moi/prestataire/photo")
async def photo(fichier: UploadFile, db: Base, compte: CompteConnecte) -> ProfilVisible:
    prestataire = service.deposer_photo(
        db, compte, mon_profil_ou_404(db, compte),
        nom_fichier=fichier.filename or "photo", type_mime=fichier.content_type or "",
        contenu=await fichier.read(), maintenant=maintenant(),
    )
    db.commit()
    return visible(db, prestataire)


@routeur.post("/moi/prestataire/metiers/fin")
def fin_metier(donnees: FinMetier, db: Base, compte: CompteConnecte) -> ProfilVisible:
    """Date de fin d'un métier (vide = l'enlever, ou reprendre un métier arrêté)."""
    prestataire = service.fixer_fin_metier(
        db, mon_profil_ou_404(db, compte), donnees.metier_id, donnees.fin_le, donnees.suivant_id, maintenant()
    )
    db.commit()
    return visible(db, prestataire)


@routeur.post("/moi/prestataire/formule")
def formule(donnees: ChoixFormule, db: Base, compte: CompteConnecte) -> ProfilVisible:
    """« Paramètres › Ma formule » : prémium tout de suite, ou retour au gratuit le 1er du mois suivant (RM-PAIEMENTS N15)."""
    prestataire = mon_profil_ou_404(db, compte)
    if donnees.formule == "premium":
        formules.passer_en_premium(db, compte, prestataire, maintenant())
    else:
        formules.revenir_au_gratuit(db, compte, prestataire, maintenant())
    db.commit()
    return visible(db, prestataire)


@routeur.post("/moi/prestataire/statut")
def statut(donnees: ActionStatut, db: Base, compte: CompteConnecte) -> ProfilVisible:
    prestataire = service.changer_statut(db, mon_profil_ou_404(db, compte), donnees.action, maintenant())
    db.commit()
    return visible(db, prestataire)


# ---------- Photo d'un prestataire (pour tous) ----------


@routeur.post("/moi/prestataire/photos")
async def ajouter_photo_travail(fichier: UploadFile, db: Base, compte: CompteConnecte) -> ProfilVisible:
    """Une photo de son travail de plus (10 au plus), montrée sur son profil et sur sa carte."""
    prestataire = mon_profil_ou_404(db, compte)
    service.ajouter_photo_travail(
        db, compte, prestataire, nom_fichier=fichier.filename or "photo", type_mime=fichier.content_type or "",
        contenu=await fichier.read(), maintenant=maintenant(),
    )
    db.commit()
    return visible(db, prestataire)


@routeur.post("/moi/prestataire/photos/{ordre}/retirer")
def retirer_photo_travail(ordre: int, db: Base, compte: CompteConnecte) -> ProfilVisible:
    prestataire = mon_profil_ou_404(db, compte)
    service.retirer_photo_travail(db, prestataire, ordre, maintenant())
    db.commit()
    return visible(db, prestataire)


@routeur.get("/prestataires/{prestataire_id}/photos/{ordre}")
def voir_photo_travail(prestataire_id: int, ordre: int, db: Base, compte: CompteOuPersonne) -> Response:
    """Pour tous, comme la page publique : cachée si l'activité est en pause, arrêtée ou bloquée (sauf pour son auteur)."""
    prestataire = db.get(Prestataire, prestataire_id)
    auteur = prestataire is not None and compte is not None and compte.id == prestataire.compte_id
    photo = next((p for p in service.photos_de(db, prestataire_id) if p.ordre == ordre), None)
    if prestataire is None or photo is None or not (auteur or prestataire.statut == "actif"):
        raise ErreurRegle("Cette photo n'existe pas.", 404)
    fichier = db.get_one(Fichier, photo.fichier_id)
    return Response(content=stockage.lire(fichier.cle_stockage), media_type=fichier.type_mime)


@routeur.get("/prestataires/{prestataire_id}/photo")
def voir_photo(prestataire_id: int, db: Base) -> Response:
    prestataire = db.get(Prestataire, prestataire_id)
    if prestataire is None or prestataire.photo_id is None:
        raise ErreurRegle("Pas de photo.", 404)
    fichier = db.get_one(Fichier, prestataire.photo_id)
    return Response(content=stockage.lire(fichier.cle_stockage), media_type=fichier.type_mime)


# ---------- Administrateur ----------


@routeur.get("/admin/prestataires")
def prestataires(db: Base, _admin: Administrateur) -> list[PrestataireAdministre]:
    lignes = db.execute(
        select(Prestataire, Compte, Metier, Commune)
        .join(Compte, Compte.id == Prestataire.compte_id)
        .join(Metier, Metier.id == Prestataire.metier_principal_id)
        .join(Commune, Commune.id == Prestataire.commune_id)
        .order_by(Prestataire.cree_le.desc())
    ).all()
    return [
        PrestataireAdministre(
            id=p.id, nom_affiche=p.nom_affiche, metier_principal=m.nom, commune=c.nom, siret_statut=p.siret_statut,
            statut=p.statut, email_compte=compte.email, cree_le=p.cree_le,
        )
        for p, compte, m, c in lignes
    ]


@routeur.post("/admin/prestataires/{prestataire_id}/siret-valide")
def valider_siret(prestataire_id: int, db: Base, admin: Administrateur) -> dict[str, str]:
    prestataire = service.valider_siret_a_la_main(db, admin, prestataire_id, maintenant())
    db.commit()
    return {"siret_statut": prestataire.siret_statut}


@routeur.post("/admin/prestataires/{prestataire_id}/blocage")
def blocage(prestataire_id: int, donnees: Blocage, db: Base, admin: Administrateur) -> dict[str, str]:
    prestataire = service.bloquer(db, admin, prestataire_id, bloque=donnees.bloque, maintenant=maintenant())
    db.commit()
    return {"statut": prestataire.statut}


# ---------- Coordonnées sur ma page publique (lot 19.15) ----------


class Coordonnees(BaseModel):
    """Ex. téléphone coché (« 0612345678 »), e-mail décoché (karim@…)."""

    telephone: bool
    email: bool
    numero: str | None = None  # son numéro (« Mes informations ») ; vide = il faut d'abord l'ajouter
    adresse: str = ""  # son e-mail


def _coordonnees(db: Base, prestataire: Prestataire) -> Coordonnees:
    compte = db.get_one(Compte, prestataire.compte_id)
    return Coordonnees(telephone=prestataire.montrer_telephone, email=prestataire.montrer_email,
                       numero=compte.telephone, adresse=compte.email)


@routeur.get("/moi/prestataire/coordonnees")
def mes_coordonnees(db: Base, compte: CompteConnecte) -> Coordonnees:
    return _coordonnees(db, mon_profil_ou_404(db, compte))


@routeur.post("/moi/prestataire/coordonnees")
def regler_coordonnees(donnees: Coordonnees, db: Base, compte: CompteConnecte) -> Coordonnees:
    prestataire = mon_profil_ou_404(db, compte)
    service.regler_coordonnees(db, prestataire, telephone=donnees.telephone, email=donnees.email, maintenant=maintenant())
    db.commit()
    return _coordonnees(db, prestataire)
