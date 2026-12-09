"""Avis : laisser, modifier, supprimer (« retirer ») ; filtre des injures ; note du prestataire ; rappel le lendemain.
Règles : .doc/regles-metier/RM-AVIS.md. Les réponses en fils sont dans services/reponses_avis.py (lot 19.10) ;
plus de signalement des avis depuis le lot 19.10 (décision de Raphael du 03/12/2026).
Un avis n'est jamais effacé ; la note n'est jamais enregistrée : elle se calcule à partir des avis visibles."""

import re
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import and_, exists, func, select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.avis import Avis, MotInterdit, ReponseAvis
from app.modeles.comptes import Compte
from app.modeles.journal import JournalAction
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import journal, moderation, suspensions
from app.services import rendez_vous_communs as communs
from app.services.erreurs import ErreurRegle
from app.services.metiers import sans_accents

PARIS = reglages.FUSEAU_AFFICHAGE
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")


def _noter(db: Session, auteur_id: int | None, action: str, avis: Avis, maintenant: datetime, **apres) -> None:
    journal.noter(db, auteur_id=auteur_id, action=action, table_cible="avis", ligne_id=avis.id, apres=apres or None,
                  maintenant=maintenant)


# ---------- Mots interdits ----------


def mot_interdit_dans(db: Session, texte: str) -> str | None:
    """Le 1er mot interdit trouvé (mot entier, sans tenir compte des accents ni des majuscules), sinon None.
    Ex. « Karim est un Connard » → « connard » ; « une conserve » → None (« con » n'est pas un mot entier ici)."""
    mots = set(re.findall(r"[a-z0-9]+", sans_accents(texte)))
    return next((m for m in db.scalars(select(MotInterdit.mot)) if m in mots), None)


def verifier_texte(db: Session, texte: str, mini: int, quoi: str, maxi: int = reglages.AVIS_TEXTE_MAX,
                   auteur_id: int | None = None) -> str:
    """Le filtre commun à tout texte écrit par un utilisateur et lu par un autre (avis, réponses, messages, demandes) :
    longueur, mots interdits, IA de modération. Rend le texte nettoyé de ses espaces autour.
    Avec l'auteur (lot 19.13) : refus si son compte est suspendu ; un texte refusé est gardé et peut le suspendre."""
    if auteur_id is not None:
        suspensions.exiger_libre(db, auteur_id)
    texte = (texte or "").strip()
    if not mini <= len(texte) <= maxi:
        raise ErreurRegle(f"{quoi} doit faire entre {mini} et {maxi} caractères.")
    # Un seul message, que l'injure soit dans la liste ou repérée par l'IA (décision de Raphael du 03/12/2026, lot 19.10).
    # L'IA lit aussi le texte : une injure sans gros mot est refusée (ex. « un gros nul qui arnaque les vieux »)
    if mot_interdit_dans(db, texte) or _toxique(texte) or suspensions.menace_dans(texte):
        if auteur_id is not None:
            suspensions.refuser(db, auteur_id, quoi, texte, datetime.now(UTC))
        raise ErreurRegle(f"{quoi} contient des mots injurieux. Veuillez modifier votre texte avant de le publier.")
    return texte


def _toxique(texte: str) -> bool:
    note = moderation.toxicite(texte)
    return note is not None and note >= reglages.AVIS_SEUIL_TOXICITE


_verifier_texte = verifier_texte  # ancien nom, gardé pour les appels de ce fichier


def mots_interdits(db: Session) -> list[MotInterdit]:
    return list(db.scalars(select(MotInterdit).order_by(MotInterdit.mot)))


def ajouter_mot(db: Session, administrateur: Compte, mot: str, maintenant: datetime) -> MotInterdit:
    mot = sans_accents(mot).strip()
    if len(mot) < 2 or not re.fullmatch(r"[a-z0-9]+", mot):
        raise ErreurRegle("Un seul mot, d'au moins 2 lettres (sans espace).")
    if db.scalar(select(MotInterdit).where(MotInterdit.mot == mot)):
        raise ErreurRegle(f"« {mot} » est déjà dans la liste.")
    ligne = MotInterdit(mot=mot, ajoute_par_id=administrateur.id, ajoute_le=maintenant)
    db.add(ligne)
    db.flush()
    journal.noter(db, auteur_id=administrateur.id, action="ajouter_mot_interdit", table_cible="mot_interdit",
                  ligne_id=ligne.id, apres={"mot": mot}, maintenant=maintenant)
    return ligne


def retirer_mot(db: Session, administrateur: Compte, mot_id: int, maintenant: datetime) -> None:
    ligne = db.get(MotInterdit, mot_id)
    if ligne is None:
        raise ErreurRegle("Ce mot n'est pas dans la liste.", 404)
    journal.noter(db, auteur_id=administrateur.id, action="retirer_mot_interdit", table_cible="mot_interdit",
                  ligne_id=ligne.id, avant={"mot": ligne.mot}, maintenant=maintenant)
    db.delete(ligne)


# ---------- Laisser, modifier, retirer (le client) ----------


def limite(rdv: RendezVous) -> datetime:
    """30 jours après le rendez-vous. Ex. rendez-vous le 14/10 → avis possible jusqu'au 13/11."""
    return rdv.fin + reglages.AVIS_DELAI


def peut_noter(rdv: RendezVous, maintenant: datetime) -> bool:
    """Un rendez-vous tenu (confirmé, terminé, sans absence), dans les 30 jours."""
    return rdv.statut == "confirme" and rdv.absent is None and rdv.fin <= maintenant <= limite(rdv)


def avis_du_rendez_vous(db: Session, rdv_id: int) -> Avis | None:
    return db.scalar(select(Avis).where(Avis.rendez_vous_id == rdv_id))


def laisser(db: Session, client: Compte, rdv: RendezVous, note: int, texte: str, maintenant: datetime) -> Avis:
    if rdv.client_id != client.id:
        raise ErreurRegle("Ce rendez-vous n'existe pas.", 404)
    if avis_du_rendez_vous(db, rdv.id):
        raise ErreurRegle("Vous avez déjà laissé un avis pour ce rendez-vous : modifiez-le.")
    if not peut_noter(rdv, maintenant):
        raise ErreurRegle("Un avis se laisse après un rendez-vous tenu, dans les 30 jours.")
    if note not in range(1, 6):
        raise ErreurRegle("Choisissez une note de 1 à 5 étoiles.")
    avis = Avis(rendez_vous_id=rdv.id, client_id=client.id, prestataire_id=rdv.prestataire_id, note=note,
                texte=_verifier_texte(db, texte, reglages.AVIS_TEXTE_MIN, "Votre avis", auteur_id=client.id), cree_le=maintenant, modifie_le=maintenant)
    db.add(avis)
    db.flush()
    _noter(db, client.id, "laisser_avis", avis, maintenant, note=note)
    return avis


def _mon_avis(db: Session, client: Compte, avis_id: int) -> Avis:
    avis = db.get(Avis, avis_id)
    if avis is None or avis.client_id != client.id:
        raise ErreurRegle("Cet avis n'existe pas.", 404)
    return avis


def modifier(db: Session, client: Compte, avis_id: int, note: int, texte: str, maintenant: datetime) -> Avis:
    """Possible pendant les 30 jours ; ensuite il est figé. Un avis retiré ou caché ne se modifie plus."""
    avis = _mon_avis(db, client, avis_id)
    if avis.retire_le or avis.cache_le:
        raise ErreurRegle("Cet avis n'est plus affiché : il ne peut plus être modifié.")
    if maintenant > limite(db.get_one(RendezVous, avis.rendez_vous_id)):
        raise ErreurRegle("Les 30 jours sont passés : votre avis ne peut plus être modifié.")
    if note not in range(1, 6):
        raise ErreurRegle("Choisissez une note de 1 à 5 étoiles.")
    avis.note, avis.texte = note, _verifier_texte(db, texte, reglages.AVIS_TEXTE_MIN, "Votre avis", auteur_id=client.id)
    avis.modifie_le = maintenant
    _noter(db, client.id, "modifier_avis", avis, maintenant, note=note)
    return avis


def retirer(db: Session, client: Compte, avis_id: int, maintenant: datetime) -> Avis:
    """Supprimer son avis, à tout moment (même après 30 jours) : il n'est pas effacé mais sa note ne compte plus ;
    s'il a des réponses, « Avis supprimé » s'affiche à sa place et les réponses restent."""
    avis = _mon_avis(db, client, avis_id)
    if avis.retire_le is None:
        avis.retire_le = maintenant
        _noter(db, client.id, "retirer_avis", avis, maintenant)
    return avis


# ---------- Ce que voient les clients ----------


def visibles(db: Session, prestataire_id: int) -> list[Avis]:
    """Pas cachés, et pas supprimés, sauf s'ils ont encore une réponse (« Avis supprimé ») ; les plus récents d'abord."""
    return list(db.scalars(select(Avis).where(
        Avis.prestataire_id == prestataire_id, Avis.cache_le.is_(None),
        Avis.retire_le.is_(None) | avec_reponse(ReponseAvis.avis_id == Avis.id),
    ).order_by(Avis.cree_le.desc())))


def avec_reponse(lien):
    """« L'avis a encore au moins une réponse non supprimée » (une réponse vivante garde tout son fil visible)."""
    return exists().where(lien, ReponseAvis.supprime_le.is_(None))


def moyenne_dixiemes(somme: int, nombre: int) -> int | None:
    """La moyenne des avis en dixièmes, arrondie au plus proche (0,05 vers le haut) : le seul calcul de rafals
    (décision de Claude du 09/12/2026, point 7 « ok »). Calcul en nombres entiers pour éviter les arrondis de virgule.
    Ex. 5 + 4 = 9 sur 2 avis → 45 (4,5) ; 5 + 5 + 4 = 14 sur 3 → 47 (4,666… → 4,7) ; 97 sur 20 → 49 (4,85 → 4,9).
    Sans avis : None."""
    return (somme * 20 + nombre) // (2 * nombre) if nombre else None


def moyenne(somme: int, nombre: int) -> float | None:
    """La moyenne telle qu'elle s'affiche et sert au classement : 4.7 (« 4,7 ★ »). Voir `moyenne_dixiemes`."""
    dixiemes = moyenne_dixiemes(somme, nombre)
    return dixiemes / 10 if dixiemes is not None else None


def notes(db: Session, prestataire_ids: list[int]) -> dict[int, tuple[int, int]]:
    """Par prestataire : (somme des notes, nombre d'avis visibles) — pour la note pondérée de la recherche."""
    if not prestataire_ids:
        return {}
    lignes = db.execute(
        select(Avis.prestataire_id, func.sum(Avis.note), func.count())
        .where(Avis.prestataire_id.in_(prestataire_ids), Avis.retire_le.is_(None), Avis.cache_le.is_(None))
        .group_by(Avis.prestataire_id)
    ).all()
    return {p: (int(s), int(n)) for p, s, n in lignes}


def auteur(db: Session, avis: Avis) -> str:
    """« Marie D. » ; compte fermé : « Client ayant quitté rafals »."""
    client = db.get_one(Compte, avis.client_id)
    if client.ferme_le is not None:
        return "Client ayant quitté rafals"
    initiale = client.nom.strip()[:1].upper()
    return f"{client.prenom} {initiale}." if initiale else client.prenom


def mois(moment: datetime) -> str:
    """« octobre 2026 »"""
    local = moment.astimezone(PARIS)
    return f"{MOIS[local.month - 1]} {local.year}"


# ---------- Rappel le lendemain du rendez-vous ----------


def envoyer_rappels(db: Session, maintenant: datetime) -> int:
    """Le lendemain d'un rendez-vous tenu, à partir de 10 h : « Comment s'est passé votre rendez-vous avec Karim ? ».
    Une seule fois par rendez-vous (le journal garde la trace de l'envoi)."""
    aujourd_hui: date = maintenant.astimezone(PARIS).date()
    if maintenant.astimezone(PARIS).time() < time(reglages.AVIS_RAPPEL_HEURE):
        return 0
    hier_debut = datetime.combine(aujourd_hui - timedelta(days=1), time(0), tzinfo=PARIS)
    hier_fin = datetime.combine(aujourd_hui, time(0), tzinfo=PARIS)
    deja = exists().where(and_(JournalAction.table_cible == "rendez_vous", JournalAction.ligne_id == RendezVous.id,
                               JournalAction.action == "rappel_avis"))
    sans_avis = ~exists().where(Avis.rendez_vous_id == RendezVous.id)
    candidats = db.scalars(select(RendezVous).where(
        RendezVous.statut == "confirme", RendezVous.absent.is_(None), RendezVous.fin >= hier_debut,
        RendezVous.fin < hier_fin, sans_avis, ~deja,
    )).all()
    for rdv in candidats:
        nom = db.get_one(Prestataire, rdv.prestataire_id).nom_affiche
        communs.prevenir(db, rdv, sujet=f"rafals : comment s'est passé votre rendez-vous avec {nom} ?",
                         client=f"Donnez votre avis sur « {rdv.titre} » avec {nom} (page « Mes rendez-vous »), "
                                f"jusqu'au {limite(rdv).astimezone(PARIS):%d/%m/%Y}.")
        communs.noter(db, None, "rappel_avis", rdv, maintenant)
    return len(candidats)
