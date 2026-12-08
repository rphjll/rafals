"""Pastilles de comportement (lot 19.11) : de petits signes POSITIFS, automatiques, comme sur Vinted. Règles : RM-AVIS.md
§ « Pastilles de comportement » (décisions de Raphael du 03/12/2026 ; seuils choisis par Claude, réglages dans
reglages.py). Jamais de pastille négative : quand la condition n'est plus remplie, la pastille disparaît sans bruit.
Rien n'est enregistré : tout se calcule à partir des messages et des rendez-vous récents.

Ex. 1 : Karim a répondu à 12 messages en 40 min (moitié des cas) ces 90 jours → « Répond rapidement ».
Ex. 2 : Marie a eu 6 rendez-vous en 6 mois, aucune absence, aucune annulation de dernière minute →
« Respecte ses rendez-vous » et « Annule rarement »."""

from datetime import datetime, timedelta
from statistics import median

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.messagerie import Conversation, Message
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import absences

REPOND = "Répond rapidement"
RESPECTE = "Respecte ses rendez-vous"
ANNULE_PEU = "Annule rarement"


def delais_de_reponse(db: Session, compte_id: int, conversations: list[int], maintenant: datetime) -> list[timedelta]:
    """Pour chaque message reçu (le premier d'une suite écrite par l'autre personne), le temps mis à répondre.
    Ex. Marie écrit à 9 h et 9 h 05, Karim répond à 9 h 40 → une occasion, 40 min (à partir de 9 h)."""
    if not conversations:
        return []
    depuis = maintenant - reglages.PASTILLE_REPONSE_PERIODE
    messages = db.execute(select(Message.conversation_id, Message.auteur_id, Message.cree_le).where(
        Message.conversation_id.in_(conversations), Message.cree_le >= depuis
    ).order_by(Message.conversation_id, Message.cree_le, Message.id)).all()
    delais: list[timedelta] = []
    attente: dict[int, datetime] = {}  # conversation → le 1er message reçu encore sans réponse
    for conversation_id, auteur_id, cree_le in messages:
        if auteur_id != compte_id:
            attente.setdefault(conversation_id, cree_le)
        elif conversation_id in attente:
            delais.append(cree_le - attente.pop(conversation_id))
    return delais


def _repond_rapidement(delais: list[timedelta]) -> bool:
    return len(delais) >= reglages.PASTILLE_REPONSE_OCCASIONS_MIN and median(delais) <= reglages.PASTILLE_REPONSE_MAX


def _annulation_tardive(rdv: RendezVous) -> bool:
    return rdv.debut - rdv.statut_change_le < reglages.ANNULATION_TARDIVE


def _rendez_vous(db: Session, condition, maintenant: datetime) -> list[RendezVous]:
    """Ses rendez-vous des 6 derniers mois déjà passés (ou annulés), sans les demandes refusées ou expirées."""
    return list(db.scalars(select(RendezVous).where(
        condition, RendezVous.debut >= absences._il_y_a_6_mois(maintenant), RendezVous.debut <= maintenant,
        RendezVous.statut.in_(("confirme", "annule_client", "annule_prestataire")),
    )))


def _sur_les_rendez_vous(liste: list[RendezVous], mon_annulation: str, nb_absences: int) -> list[str]:
    pastilles = []
    tenus = [r for r in liste if r.statut == "confirme" and r.absent is None]
    if len(tenus) >= reglages.PASTILLE_RDV_TENUS_MIN and nb_absences == 0:
        pastilles.append(RESPECTE)
    tardives = [r for r in liste if r.statut == mon_annulation and _annulation_tardive(r)]
    if len(liste) >= reglages.PASTILLE_ANNULATION_RDV_MIN and len(tardives) < reglages.PASTILLE_ANNULATION_TAUX_MAX * len(liste):
        pastilles.append(ANNULE_PEU)
    return pastilles


def du_prestataire(db: Session, prestataire: Prestataire, maintenant: datetime) -> list[str]:
    """Ex. ["Répond rapidement", "Respecte ses rendez-vous"]. Montrées sur sa page publique."""
    conversations = list(db.scalars(select(Conversation.id).where(Conversation.prestataire_id == prestataire.id)))
    pastilles = [REPOND] if _repond_rapidement(delais_de_reponse(db, prestataire.compte_id, conversations, maintenant)) else []
    liste = _rendez_vous(db, RendezVous.prestataire_id == prestataire.id, maintenant)
    nb_absences = len(absences.absences_du_prestataire(db, prestataire.id, maintenant))
    return pastilles + _sur_les_rendez_vous(liste, "annule_prestataire", nb_absences)


def du_client(db: Session, client_id: int, maintenant: datetime) -> list[str]:
    """Ex. ["Annule rarement"]. Montrées sur sa page publique et aux prestataires qui reçoivent sa réservation."""
    conversations = list(db.scalars(select(Conversation.id).where(Conversation.client_id == client_id)))
    pastilles = [REPOND] if _repond_rapidement(delais_de_reponse(db, client_id, conversations, maintenant)) else []
    liste = _rendez_vous(db, RendezVous.client_id == client_id, maintenant)
    nb_absences = len(absences.absences_du_client(db, client_id, maintenant))
    return pastilles + _sur_les_rendez_vous(liste, "annule_client", nb_absences)
