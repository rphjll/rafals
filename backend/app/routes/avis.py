"""Adresses des avis : le client, l'administrateur (mots interdits), les avis publics et les réponses en fils (lot 19.10).
Plus de signalement des avis depuis le lot 19.10 (décision de Raphael du 03/12/2026). Règles : RM-AVIS.md."""

from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from app.modeles.avis import Avis, AvisClient, ReponseAvis
from app.modeles.rendez_vous import RendezVous
from app.routes.dependances import Administrateur, Base, CompteConnecte, CompteOuPersonne, maintenant
from app.routes.recherche import prestataire_visible_ou_404
from app.services import avis as service
from app.services import avis_clients as service_avis_clients
from app.services import rendez_vous as service_rdv
from app.services import reponses_avis
from app.services.erreurs import ErreurRegle

routeur = APIRouter(prefix="/api")


class AvisDemande(BaseModel):
    note: int
    texte: str


class Texte(BaseModel):
    texte: str


class NouvelleReponse(BaseModel):
    texte: str
    parent_id: int | None = None  # vide : réponse directe à l'avis


class Mot(BaseModel):
    mot: str


class ReponseVisible(BaseModel):
    """Une réponse du fil. Supprimée : auteur et texte vides (« Réponse supprimée »), ses réponses restent."""

    id: int
    parent_id: int | None
    auteur_id: int | None  # pour que l'écran montre [Modifier] [Supprimer] sur les siennes
    auteur: str  # « Karim B. »
    role: str | None  # « prestataire » / « client » : une des deux personnes de l'avis
    texte: str
    cree_le: datetime
    modifiee: bool
    supprimee: bool


class AvisPublic(BaseModel):
    """Ce que voit tout le monde : « ★★★★★ Marie D., octobre 2026 : … » et le fil des réponses.
    Avis supprimé qui a des réponses : supprime = vrai, note 0 et texte vide (« Avis supprimé »)."""

    id: int
    note: int
    texte: str
    auteur: str
    mois: str
    supprime: bool
    reponses: list[ReponseVisible]


class AvisDetaille(AvisPublic):
    """Ce que voient son auteur et le prestataire concerné : en plus, les états."""

    rendez_vous_id: int
    modifiable_jusqu_au: datetime
    retire: bool
    cache_motif: str | None


class MotVisible(BaseModel):
    id: int
    mot: str


def reponses(db: Base, a: Avis | AvisClient) -> list[ReponseVisible]:
    """Le fil sous un avis (sur un prestataire ou sur un client), dans l'ordre d'écriture ; l'écran le range en arbre."""
    return [ReponseVisible(id=f.reponse.id, parent_id=f.reponse.parent_id,
                           auteur_id=None if f.supprimee else f.reponse.auteur_id, auteur=f.auteur, role=f.role,
                           texte="" if f.supprimee else f.reponse.texte, cree_le=f.reponse.cree_le,
                           modifiee=f.reponse.modifie_le > f.reponse.cree_le, supprimee=f.supprimee)
            for f in reponses_avis.fil(db, a)]


def public(db: Base, a: Avis) -> AvisPublic:
    supprime = a.retire_le is not None
    return AvisPublic(id=a.id, note=0 if supprime else a.note, texte="" if supprime else a.texte,
                      auteur="" if supprime else service.auteur(db, a), mois=service.mois(a.cree_le), supprime=supprime,
                      reponses=reponses(db, a))


def detaille(db: Base, a: Avis) -> AvisDetaille:
    rdv = db.get_one(RendezVous, a.rendez_vous_id)
    return AvisDetaille(**public(db, a).model_dump(), rendez_vous_id=rdv.id, modifiable_jusqu_au=service.limite(rdv),
                        retire=a.retire_le is not None, cache_motif=a.cache_motif)


# ---------- Pour tous ----------


@routeur.get("/prestataires/{prestataire_id}/avis")
def avis_d_un_prestataire(prestataire_id: int, db: Base, compte: CompteOuPersonne) -> list[AvisPublic]:
    """Les avis visibles (et les « Avis supprimé » qui ont des réponses), les plus récents d'abord, avec leurs fils ;
    comme sa page, cachés si l'activité ne l'est pas."""
    prestataire_visible_ou_404(db, prestataire_id, compte)
    return [public(db, a) for a in service.visibles(db, prestataire_id)]


# ---------- Le client ----------


@routeur.post("/moi/rendez-vous/{rdv_id}/avis", status_code=201)
def laisser(rdv_id: int, donnees: AvisDemande, db: Base, compte: CompteConnecte) -> AvisDetaille:
    rdv = service_rdv.rendez_vous_du_client(db, compte, rdv_id)
    a = service.laisser(db, compte, rdv, donnees.note, donnees.texte, maintenant())
    db.commit()
    return detaille(db, a)


@routeur.post("/moi/avis/{avis_id}/modifier")
def modifier(avis_id: int, donnees: AvisDemande, db: Base, compte: CompteConnecte) -> AvisDetaille:
    a = service.modifier(db, compte, avis_id, donnees.note, donnees.texte, maintenant())
    db.commit()
    return detaille(db, a)


@routeur.post("/moi/avis/{avis_id}/retirer")
def retirer(avis_id: int, db: Base, compte: CompteConnecte) -> AvisDetaille:
    a = service.retirer(db, compte, avis_id, maintenant())
    db.commit()
    return detaille(db, a)


# ---------- Les réponses en fils (lot 19.10) : tout compte vérifié ----------


def _avis_ou_404(db: Base, avis_id: int, compte) -> Avis:
    a = db.get(Avis, avis_id)
    if a is None:
        raise ErreurRegle("Cet avis n'existe pas.", 404)
    prestataire_visible_ou_404(db, a.prestataire_id, compte)
    return a


def _avis_client_ou_404(db: Base, avis_id: int) -> AvisClient:
    a = db.get(AvisClient, avis_id)
    if a is None:
        raise ErreurRegle("Cet avis n'existe pas.", 404)
    service_avis_clients.client_public_ou_404(db, a.client_id)
    return a


@routeur.post("/avis/{avis_id}/reponses", status_code=201)
def repondre(avis_id: int, donnees: NouvelleReponse, db: Base, compte: CompteConnecte) -> list[ReponseVisible]:
    """Répondre à un avis sur un prestataire, ou à une réponse de son fil. Rend le fil à jour."""
    a = _avis_ou_404(db, avis_id, compte)
    reponses_avis.ecrire(db, compte, a, donnees.parent_id, donnees.texte, maintenant())
    db.commit()
    return reponses(db, a)


@routeur.post("/avis-clients/{avis_id}/reponses", status_code=201)
def repondre_avis_client(avis_id: int, donnees: NouvelleReponse, db: Base, compte: CompteConnecte) -> list[ReponseVisible]:
    """Même chose sous un avis laissé sur un client (sa page publique /clients/12/avis)."""
    a = _avis_client_ou_404(db, avis_id)
    reponses_avis.ecrire(db, compte, a, donnees.parent_id, donnees.texte, maintenant())
    db.commit()
    return reponses(db, a)


@routeur.post("/reponses-avis/{reponse_id}/modifier")
def modifier_reponse(reponse_id: int, donnees: Texte, db: Base, compte: CompteConnecte) -> list[ReponseVisible]:
    r = reponses_avis.modifier(db, compte, reponse_id, donnees.texte, maintenant())
    db.commit()
    return reponses(db, reponses_avis.avis_de(db, r))


@routeur.post("/reponses-avis/{reponse_id}/supprimer")
def supprimer_reponse(reponse_id: int, db: Base, compte: CompteConnecte) -> list[ReponseVisible]:
    r: ReponseAvis = reponses_avis.supprimer(db, compte, reponse_id, maintenant())
    db.commit()
    return reponses(db, reponses_avis.avis_de(db, r))


# ---------- L'administrateur : la liste des mots interdits ----------


@routeur.get("/admin/mots-interdits")
def mots(db: Base, _admin: Administrateur) -> list[MotVisible]:
    return [MotVisible(id=m.id, mot=m.mot) for m in service.mots_interdits(db)]


@routeur.post("/admin/mots-interdits", status_code=201)
def ajouter_mot(donnees: Mot, db: Base, admin: Administrateur) -> MotVisible:
    m = service.ajouter_mot(db, admin, donnees.mot, maintenant())
    db.commit()
    return MotVisible(id=m.id, mot=m.mot)


@routeur.post("/admin/mots-interdits/{mot_id}/retirer")
def retirer_mot(mot_id: int, db: Base, admin: Administrateur) -> dict[str, str]:
    service.retirer_mot(db, admin, mot_id, maintenant())
    db.commit()
    return {"message": "Mot retiré de la liste."}

