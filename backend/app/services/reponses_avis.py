"""Réponses en fils sous un avis, comme sur un réseau social (lot 19.10). Règles : RM-AVIS.md § « Décisions de Raphael
du 03/12/2026 » (tout compte vérifié répond, pas de limite de nombre ni de profondeur, chacun modifie ou supprime ses
réponses). Un avis sur un prestataire (table avis) ou sur un client (table avis_client) : mêmes fils, même table.

Ex. Thomas B. laisse « ★★ En retard d'une heure » sur Karim → Karim répond « Bouchon sur la rocade » → Thomas répond
à Karim « D'accord, merci de l'explication » → Léa M., qui n'a rien à voir, répond à Thomas. Rien n'est jamais effacé :
une réponse supprimée qui a des réponses s'affiche « Réponse supprimée » ; sans réponse, elle disparaît."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.avis import Avis, AvisClient, ReponseAvis
from app.modeles.comptes import Compte
from app.modeles.prestataires import Prestataire
from app.services import journal
from app.services.avis import verifier_texte
from app.services.erreurs import ErreurRegle

QUOI = "Votre réponse"


@dataclass
class Fil:
    """Une réponse telle qu'on l'affiche. Supprimée : sans texte ni auteur (« Réponse supprimée »)."""

    reponse: ReponseAvis
    auteur: str  # « Karim B. » ; compte fermé : « Membre ayant quitté rafals »
    role: str | None  # « prestataire » ou « client » quand c'est une des deux personnes de l'avis
    supprimee: bool


def nom_court(compte: Compte) -> str:
    """« Karim B. » ; compte fermé : « Membre ayant quitté rafals »."""
    if compte.ferme_le is not None:
        return "Membre ayant quitté rafals"
    initiale = compte.nom.strip()[:1].upper()
    return f"{compte.prenom} {initiale}." if initiale else compte.prenom


def _personnes(db: Session, avis: Avis | AvisClient) -> dict[int, str]:
    """Les deux personnes de l'avis : { compte du prestataire : « prestataire », compte du client : « client » }."""
    prestataire = db.get_one(Prestataire, avis.prestataire_id)
    return {prestataire.compte_id: "prestataire", avis.client_id: "client"}


def _colonne(avis: Avis | AvisClient):
    return ReponseAvis.avis_id if isinstance(avis, Avis) else ReponseAvis.avis_client_id


def toutes(db: Session, avis: Avis | AvisClient) -> list[ReponseAvis]:
    return list(db.scalars(select(ReponseAvis).where(_colonne(avis) == avis.id).order_by(ReponseAvis.cree_le, ReponseAvis.id)))


def _gardees(lignes: list[ReponseAvis]) -> set[int]:
    """Les réponses à montrer : toutes les vivantes, et les supprimées qui ont encore une réponse vivante en dessous."""
    enfants: dict[int | None, list[ReponseAvis]] = {}
    for r in lignes:
        enfants.setdefault(r.parent_id, []).append(r)
    gardees: set[int] = set()

    def descendre(r: ReponseAvis) -> bool:
        vivante_dessous = False
        for e in enfants.get(r.id, []):
            vivante_dessous = descendre(e) or vivante_dessous
        if r.supprime_le is None or vivante_dessous:
            gardees.add(r.id)
            return True
        return False

    for r in enfants.get(None, []):
        descendre(r)
    return gardees


def a_des_reponses(db: Session, avis: Avis | AvisClient) -> bool:
    """Au moins une réponse encore visible : un avis supprimé reste alors affiché « Avis supprimé »."""
    return bool(_gardees(toutes(db, avis)))


def fil(db: Session, avis: Avis | AvisClient) -> list[Fil]:
    """Toutes les réponses à montrer sous un avis, dans l'ordre d'écriture ; l'écran les range en arbre par parent_id."""
    lignes = toutes(db, avis)
    gardees = _gardees(lignes)
    personnes = _personnes(db, avis)
    resultat = []
    for r in lignes:
        if r.id not in gardees:
            continue
        supprimee = r.supprime_le is not None
        auteur = "" if supprimee else nom_court(db.get_one(Compte, r.auteur_id))
        resultat.append(Fil(reponse=r, auteur=auteur, role=None if supprimee else personnes.get(r.auteur_id), supprimee=supprimee))
    return resultat


def _peut_ecrire(compte: Compte) -> None:
    if compte.email_verifie_le is None:
        raise ErreurRegle("Confirmez d'abord votre adresse e-mail (lien reçu à l'inscription) pour répondre.", 403)


def ecrire(db: Session, compte: Compte, avis: Avis | AvisClient, parent_id: int | None, texte: str,
           maintenant: datetime) -> ReponseAvis:
    """Répondre à l'avis (parent_id vide) ou à une réponse du même fil. Un avis supprimé se répond seulement
    à travers son fil (« Avis supprimé » reste affiché tant qu'il y a des réponses)."""
    _peut_ecrire(compte)
    if avis.cache_le is not None:
        raise ErreurRegle("Cet avis n'existe pas.", 404)
    if parent_id is None:
        if avis.retire_le is not None:
            raise ErreurRegle("Cet avis a été supprimé : on ne peut plus y répondre.")
    else:
        parent = db.get(ReponseAvis, parent_id)
        if parent is None or parent.id not in {r.id for r in toutes(db, avis)}:
            raise ErreurRegle("Cette réponse n'existe pas.", 404)
        if parent.supprime_le is not None:
            raise ErreurRegle("Cette réponse a été supprimée : on ne peut plus y répondre.")
    texte = verifier_texte(db, texte, reglages.REPONSE_TEXTE_MIN, QUOI, auteur_id=compte.id)
    reponse = ReponseAvis(avis_id=avis.id if isinstance(avis, Avis) else None,
                          avis_client_id=avis.id if isinstance(avis, AvisClient) else None,
                          parent_id=parent_id, auteur_id=compte.id, texte=texte, cree_le=maintenant, modifie_le=maintenant)
    db.add(reponse)
    db.flush()
    journal.noter(db, auteur_id=compte.id, action="repondre_avis", table_cible="reponse_avis", ligne_id=reponse.id,
                  apres={"parent_id": parent_id}, maintenant=maintenant)
    return reponse


def _ma_reponse(db: Session, compte: Compte, reponse_id: int) -> ReponseAvis:
    reponse = db.get(ReponseAvis, reponse_id)
    if reponse is None or reponse.auteur_id != compte.id or reponse.supprime_le is not None:
        raise ErreurRegle("Cette réponse n'existe pas.", 404)
    return reponse


def modifier(db: Session, compte: Compte, reponse_id: int, texte: str, maintenant: datetime) -> ReponseAvis:
    """Seulement les siennes, à tout moment ; l'écran affiche alors « modifiée »."""
    reponse = _ma_reponse(db, compte, reponse_id)
    reponse.texte = verifier_texte(db, texte, reglages.REPONSE_TEXTE_MIN, QUOI, auteur_id=compte.id)
    reponse.modifie_le = maintenant
    journal.noter(db, auteur_id=compte.id, action="modifier_reponse_avis", table_cible="reponse_avis",
                  ligne_id=reponse.id, maintenant=maintenant)
    return reponse


def supprimer(db: Session, compte: Compte, reponse_id: int, maintenant: datetime) -> ReponseAvis:
    """Seulement les siennes, à tout moment. Le texte est gardé dans la base (jamais montré) ; les réponses
    en dessous restent, sous « Réponse supprimée »."""
    reponse = _ma_reponse(db, compte, reponse_id)
    reponse.supprime_le = maintenant
    journal.noter(db, auteur_id=compte.id, action="supprimer_reponse_avis", table_cible="reponse_avis",
                  ligne_id=reponse.id, maintenant=maintenant)
    return reponse


def avis_de(db: Session, reponse: ReponseAvis) -> Avis | AvisClient:
    return db.get_one(Avis, reponse.avis_id) if reponse.avis_id else db.get_one(AvisClient, reponse.avis_client_id)
