"""Avis d'un prestataire sur un client : le prestataire note (1 à 5 ★ + texte) après un rendez-vous tenu ; tout le monde
peut répondre en fils (services/reponses_avis.py, lot 19.10 ; plus de signalement depuis le lot 19.10).
La page publique d'un client montre sa moyenne et ses avis.
Règles : .doc/regles-metier/RM-AVIS.md § « Notation dans les deux sens » (validé par Raphael le 04/10/2026).
Ces avis n'entrent jamais dans le classement de la recherche (table à part : avis_client)."""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.avis import AvisClient, ReponseAvis
from app.modeles.comptes import Compte
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import avis as service_avis
from app.services import journal, mails
from app.services.erreurs import ErreurRegle
from app.services.messagerie import nom_du_client


def _noter(db: Session, auteur_id: int | None, action: str, avis: AvisClient, maintenant: datetime, **apres) -> None:
    journal.noter(db, auteur_id=auteur_id, action=action, table_cible="avis_client", ligne_id=avis.id,
                  apres=apres or None, maintenant=maintenant)


def _texte(db: Session, texte: str, auteur_id: int) -> str:
    mini, maxi = reglages.AVIS_CLIENT_TEXTE
    return service_avis.verifier_texte(db, texte, mini, "Votre avis", maxi, auteur_id)


# ---------- Le prestataire : noter, modifier, retirer ----------


def tenus_entre(db: Session, client_id: int, prestataire_id: int, maintenant: datetime) -> list[RendezVous]:
    """Rendez-vous tenus entre ce client et ce prestataire, encore dans les 30 jours (pour la carte « noter »)."""
    return [r for r in db.scalars(select(RendezVous).where(
        RendezVous.client_id == client_id, RendezVous.prestataire_id == prestataire_id, RendezVous.statut == "confirme",
        RendezVous.fin <= maintenant).order_by(RendezVous.fin)) if service_avis.peut_noter(r, maintenant)]


def du_rendez_vous(db: Session, rdv_id: int) -> AvisClient | None:
    return db.scalar(select(AvisClient).where(AvisClient.rendez_vous_id == rdv_id))


def peut_noter(db: Session, rdv: RendezVous, maintenant: datetime) -> bool:
    """Rendez-vous tenu (confirmé, terminé, sans absence), dans les 30 jours, pas encore noté, client toujours inscrit."""
    return (service_avis.peut_noter(rdv, maintenant) and du_rendez_vous(db, rdv.id) is None
            and db.get_one(Compte, rdv.client_id).ferme_le is None)


def laisser(db: Session, prestataire: Prestataire, rdv: RendezVous, note: int, texte: str, maintenant: datetime) -> AvisClient:
    """Ex. Karim note Mme Dupont : « ★★★★★ Accueillante, la fuite était bien décrite, payé tout de suite. »"""
    if rdv.prestataire_id != prestataire.id:
        raise ErreurRegle("Ce rendez-vous n'existe pas.", 404)
    if du_rendez_vous(db, rdv.id):
        raise ErreurRegle("Vous avez déjà noté ce client pour ce rendez-vous : modifiez votre avis.")
    if not service_avis.peut_noter(rdv, maintenant):
        raise ErreurRegle("Un avis se laisse après un rendez-vous tenu, dans les 30 jours.")
    client = db.get_one(Compte, rdv.client_id)
    if client.ferme_le is not None:
        raise ErreurRegle("Cette personne a quitté rafals : elle ne peut plus être notée.")
    if note not in range(1, 6):
        raise ErreurRegle("Choisissez une note de 1 à 5 étoiles.")
    avis = AvisClient(rendez_vous_id=rdv.id, prestataire_id=prestataire.id, client_id=rdv.client_id, note=note,
                      texte=_texte(db, texte, prestataire.compte_id), cree_le=maintenant, modifie_le=maintenant)
    db.add(avis)
    db.flush()
    _noter(db, prestataire.compte_id, "noter_client", avis, maintenant, note=note)
    mails.envoyer_mail(client.email, f"rafals : {prestataire.nom_affiche} vous a laissé un avis",
                       f"{prestataire.nom_affiche} vous a laissé un avis après « {rdv.titre} ». Pour le lire ou y répondre : "
                       "« Mon profil », rubrique « Mes avis reçus ».")
    return avis


def _mon_avis(db: Session, prestataire: Prestataire, avis_id: int) -> AvisClient:
    avis = db.get(AvisClient, avis_id)
    if avis is None or avis.prestataire_id != prestataire.id:
        raise ErreurRegle("Cet avis n'existe pas.", 404)
    return avis


def modifier(db: Session, prestataire: Prestataire, avis_id: int, note: int, texte: str, maintenant: datetime) -> AvisClient:
    """Possible pendant les 30 jours ; ensuite il est figé. Un avis retiré ou caché ne se modifie plus."""
    avis = _mon_avis(db, prestataire, avis_id)
    if avis.retire_le or avis.cache_le:
        raise ErreurRegle("Cet avis n'est plus affiché : il ne peut plus être modifié.")
    if maintenant > service_avis.limite(db.get_one(RendezVous, avis.rendez_vous_id)):
        raise ErreurRegle("Les 30 jours sont passés : votre avis ne peut plus être modifié.")
    if note not in range(1, 6):
        raise ErreurRegle("Choisissez une note de 1 à 5 étoiles.")
    avis.note, avis.texte, avis.modifie_le = note, _texte(db, texte, prestataire.compte_id), maintenant
    _noter(db, prestataire.compte_id, "modifier_avis_client", avis, maintenant, note=note)
    return avis


def retirer(db: Session, prestataire: Prestataire, avis_id: int, maintenant: datetime) -> AvisClient:
    """Supprimer son avis, à tout moment : pas effacé, sa note ne compte plus ; « Avis supprimé » s'il a des réponses."""
    avis = _mon_avis(db, prestataire, avis_id)
    if avis.retire_le is None:
        avis.retire_le = maintenant
        _noter(db, prestataire.compte_id, "retirer_avis_client", avis, maintenant)
    return avis


# ---------- Le client : ses avis reçus ----------


def _pas_supprime():
    """Pas supprimé par le prestataire, ou supprimé mais avec des réponses (« Avis supprimé »)."""
    return AvisClient.retire_le.is_(None) | service_avis.avec_reponse(ReponseAvis.avis_client_id == AvisClient.id)


def recus(db: Session, client: Compte) -> list[AvisClient]:
    """« Mes avis reçus » : tous sauf ceux que le prestataire a supprimés sans réponse ; un ancien avis caché par
    l'administrateur (avant le lot 19.10) reste montré avec son motif."""
    return list(db.scalars(select(AvisClient).where(AvisClient.client_id == client.id, _pas_supprime())
                           .order_by(AvisClient.cree_le.desc())))


def non_vus(db: Session, client: Compte) -> int:
    """Le compteur rouge de « Mes avis reçus » : avis visibles arrivés depuis sa dernière visite."""
    depuis = [AvisClient.cree_le > client.avis_recus_vus_le] if client.avis_recus_vus_le else []
    return db.scalar(select(func.count()).select_from(AvisClient).where(
        AvisClient.client_id == client.id, AvisClient.retire_le.is_(None), AvisClient.cache_le.is_(None), *depuis)) or 0


def marquer_vus(client: Compte, maintenant: datetime) -> None:
    client.avis_recus_vus_le = maintenant


# ---------- Ce que tout le monde voit ----------


def visibles(db: Session, client_id: int) -> list[AvisClient]:
    """Pas cachés, et pas supprimés sauf s'ils ont des réponses (« Avis supprimé ») ; les plus récents d'abord."""
    return list(db.scalars(select(AvisClient).where(
        AvisClient.client_id == client_id, AvisClient.cache_le.is_(None), _pas_supprime()
    ).order_by(AvisClient.cree_le.desc())))


def note_de(db: Session, client_id: int) -> tuple[float | None, int]:
    """(moyenne arrondie au dixième, nombre d'avis visibles). Ex. (4.8, 6) ; sans avis : (None, 0)."""
    somme, nombre = db.execute(select(func.coalesce(func.sum(AvisClient.note), 0), func.count()).where(
        AvisClient.client_id == client_id, AvisClient.retire_le.is_(None), AvisClient.cache_le.is_(None))).one()
    return (round(int(somme) / int(nombre), 1) if nombre else None), int(nombre)


def client_public_ou_404(db: Session, client_id: int) -> Compte:
    """La page publique d'un client existe tant que son compte n'est pas fermé."""
    client = db.get(Compte, client_id)
    if client is None or client.ferme_le is not None:
        raise ErreurRegle("Cette personne n'est pas (ou plus) sur rafals.", 404)
    return client


def auteur(db: Session, avis: AvisClient) -> str:
    """« Karim Benali » ; compte du prestataire fermé : « Prestataire ayant quitté rafals »."""
    prestataire = db.get_one(Prestataire, avis.prestataire_id)
    if db.get_one(Compte, prestataire.compte_id).ferme_le is not None:
        return "Prestataire ayant quitté rafals"
    return prestataire.nom_affiche


def nom_public(client: Compte) -> str:
    """« Marie D. » : jamais le nom complet."""
    return nom_du_client(client)
