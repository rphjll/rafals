"""« Mon entreprise » › « À faire » (lot 20.3) : les tâches du prestataire. Règles : RM-ENTREPRISE-TACHES.md.

Une tâche a un jour (échéance) et parfois une heure ; elle se range d'elle-même, à l'heure de Paris :
« En retard », « Aujourd'hui », « Cette semaine » (jusqu'au dimanche), « Plus tard », « Faites ».
Ex. le mercredi 09/12/2026 à 15 h : « Rappeler Mme Dupont » du 09/12 à 9 h 00 → en retard ;
« Acheter les parpaings » du 11/12 → cette semaine ; « Relancer le devis D-2026-0004 » du 16/12 → plus tard.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.comptes import Compte
from app.modeles.devis import DemandeDevis, Devis
from app.modeles.entreprise_taches import Tache
from app.modeles.prestataires import Prestataire
from app.services import activite, messagerie
from app.services.erreurs import ErreurRegle
from app.services.paiements import numero_devis

PARIS = reglages.FUSEAU_AFFICHAGE
PRIORITES = ("normale", "urgente")
TITRE_MAX = 120
DETAIL_MAX = 2000
NON_FAITES_MAX = 1000  # garde-fou : au-delà, il faut d'abord en cocher ou en retirer
ECHEANCE_MAX_JOURS = 5 * 366  # un jour au plus dans 5 ans (une faute de frappe « 2206 » est refusée)
FAITES_VISIBLES_JOURS = 30  # « Faites » montre les 30 derniers jours ; les plus anciennes sur demande
GROUPES = ("en_retard", "aujourd_hui", "cette_semaine", "plus_tard", "faites")


@dataclass
class Saisie:
    """Ce que le prestataire remplit (ajout ou modification). Un seul lien au plus."""

    titre: str
    echeance: date
    detail: str | None = None
    heure: time | None = None
    priorite: str = "normale"
    client_compte_id: int | None = None
    prospect_id: int | None = None
    devis_id: int | None = None


@dataclass
class TacheVue:
    id: int
    titre: str
    detail: str | None
    echeance: date
    heure: time | None
    priorite: str
    faite_le: datetime | None
    groupe: str  # une valeur de GROUPES
    lien_sorte: str | None  # 'client', 'prospect', 'devis' ou None
    lien_id: int | None
    lien_texte: str | None  # « Julie M. », « Boulangerie Martin », « Devis D-2026-0004 · Julie M. »
    cree_le: datetime


@dataclass
class Choix:
    id: int
    texte: str


@dataclass
class ChoixDeLiens:
    clients: list[Choix]
    prospects: list[Choix]
    prospects_disponibles: bool  # faux tant que la table des prospects (lot 20.2) n'existe pas
    devis: list[Choix]


# ---------- Le temps, à l'heure de Paris ----------


def _maintenant_paris(maintenant: datetime) -> datetime:
    return maintenant.astimezone(PARIS)


def _dimanche(jour: date) -> date:
    """Le dimanche de la semaine du jour (lundi → dimanche). Ex. mercredi 09/12/2026 → dimanche 13/12/2026."""
    return jour + timedelta(days=6 - jour.weekday())


def groupe_de(tache: Tache, maintenant: datetime) -> str:
    """Où ranger la tâche. Une tâche d'aujourd'hui dont l'heure est passée est en retard."""
    if tache.faite_le is not None:
        return "faites"
    ici = _maintenant_paris(maintenant)
    aujourd_hui = ici.date()
    if tache.echeance < aujourd_hui:
        return "en_retard"
    if tache.echeance == aujourd_hui:
        if tache.heure is not None and tache.heure < ici.time().replace(tzinfo=None):
            return "en_retard"
        return "aujourd_hui"
    if tache.echeance <= _dimanche(aujourd_hui):
        return "cette_semaine"
    return "plus_tard"


# ---------- Les liens (client, prospect, devis) ----------


def _noms_des_clients(db: Session, prestataire: Prestataire, maintenant: datetime) -> dict[int, str]:
    """Les clients de « Mes clients » (un rendez-vous confirmé ou un devis avec lui), avec le nom qu'il a le droit de voir."""
    return {c.client_id: c.nom for c in activite.clients_de(db, prestataire, maintenant)}


def _table_prospect_existe(db: Session) -> bool:
    return db.scalar(text("SELECT to_regclass('public.prospect') IS NOT NULL")) is True


def _noms_des_prospects(db: Session, prestataire: Prestataire) -> dict[int, str] | None:
    """Les prospects du prestataire (table du lot 20.2) ; None si cette table n'existe pas encore.
    Lus par une requête écrite : le modèle de la table prospect appartient au lot 20.2."""
    if not _table_prospect_existe(db):
        return None
    lignes = db.execute(text("SELECT id, nom FROM prospect WHERE prestataire_id = :p ORDER BY nom, id"),
                        {"p": prestataire.id}).all()
    return {identifiant: nom for identifiant, nom in lignes}


def _devis_du_prestataire(db: Session, prestataire: Prestataire) -> list[tuple[Devis, Compte]]:
    return [(devis, client) for devis, client in db.execute(
        select(Devis, Compte).join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
        .join(Compte, Compte.id == DemandeDevis.client_id)
        .where(DemandeDevis.prestataire_id == prestataire.id)
        .order_by(Devis.annee.desc(), Devis.numero.desc())
    )]


def _texte_devis(devis: Devis, client: Compte) -> str:
    """Ex. « Devis D-2026-0004 · Julie M. »"""
    return f"Devis {numero_devis(devis)} · {messagerie.nom_du_client(client)}"


def choix_de_liens(db: Session, prestataire: Prestataire, maintenant: datetime) -> ChoixDeLiens:
    """Les listes de la fenêtre d'une tâche : ses clients, ses prospects, ses devis (le plus récent d'abord)."""
    clients = sorted(_noms_des_clients(db, prestataire, maintenant).items(), key=lambda paire: paire[1].lower())
    prospects = _noms_des_prospects(db, prestataire)
    return ChoixDeLiens(
        clients=[Choix(identifiant, nom) for identifiant, nom in clients],
        prospects=[Choix(identifiant, nom) for identifiant, nom in (prospects or {}).items()],
        prospects_disponibles=prospects is not None,
        devis=[Choix(devis.id, _texte_devis(devis, client)) for devis, client in _devis_du_prestataire(db, prestataire)],
    )


@dataclass
class _Noms:
    """Les noms des liens, lus une seule fois pour toute une liste de tâches."""

    clients: dict[int, str]
    prospects: dict[int, str]
    devis: dict[int, str]


def _noms(db: Session, prestataire: Prestataire, taches: list[Tache], maintenant: datetime) -> _Noms:
    clients: dict[int, str] = {}
    if any(t.client_compte_id for t in taches):
        clients = _noms_des_clients(db, prestataire, maintenant)
        for tache in taches:  # un ancien client qui n'est plus dans « Mes clients » : « Julie M. »
            if tache.client_compte_id and tache.client_compte_id not in clients:
                compte = db.get(Compte, tache.client_compte_id)
                if compte is not None:
                    clients[compte.id] = messagerie.nom_du_client(compte)
    prospects = (_noms_des_prospects(db, prestataire) or {}) if any(t.prospect_id for t in taches) else {}
    devis = {}
    if any(t.devis_id for t in taches):
        devis = {d.id: _texte_devis(d, c) for d, c in _devis_du_prestataire(db, prestataire)}
    return _Noms(clients, prospects, devis)


def _lien(tache: Tache, noms: _Noms) -> tuple[str | None, int | None, str | None]:
    if tache.client_compte_id:
        return "client", tache.client_compte_id, noms.clients.get(tache.client_compte_id, "Client")
    if tache.prospect_id:
        return "prospect", tache.prospect_id, noms.prospects.get(tache.prospect_id, "Prospect")
    if tache.devis_id:
        return "devis", tache.devis_id, noms.devis.get(tache.devis_id, "Devis")
    return None, None, None


def _vue(tache: Tache, noms: _Noms, maintenant: datetime) -> TacheVue:
    sorte, identifiant, texte_lien = _lien(tache, noms)
    return TacheVue(
        id=tache.id, titre=tache.titre, detail=tache.detail, echeance=tache.echeance, heure=tache.heure,
        priorite=tache.priorite, faite_le=tache.faite_le, groupe=groupe_de(tache, maintenant),
        lien_sorte=sorte, lien_id=identifiant, lien_texte=texte_lien, cree_le=tache.cree_le,
    )


# ---------- Lire ----------


def _ordre(vue: TacheVue) -> tuple:
    """Dans un groupe : les urgentes d'abord, puis par jour et heure (sans heure : en fin de journée)."""
    if vue.groupe == "faites":
        return (-(vue.faite_le.timestamp() if vue.faite_le else 0), -vue.id)
    return (vue.priorite != "urgente", vue.echeance, vue.heure is None, vue.heure or time(0), vue.id)


def tache_du_prestataire(db: Session, prestataire: Prestataire, tache_id: int) -> Tache:
    """La tâche, seulement si elle est à lui (sinon 404, sans dire qu'elle existe ailleurs)."""
    tache = db.get(Tache, tache_id)
    if tache is None or tache.prestataire_id != prestataire.id:
        raise ErreurRegle("Cette tâche n'existe pas.", 404)
    return tache


def une_tache(db: Session, prestataire: Prestataire, tache_id: int, maintenant: datetime) -> TacheVue:
    tache = tache_du_prestataire(db, prestataire, tache_id)
    return _vue(tache, _noms(db, prestataire, [tache], maintenant), maintenant)


def liste(db: Session, prestataire: Prestataire, maintenant: datetime, toutes_faites: bool = False) -> tuple[list[TacheVue], int]:
    """Les tâches à faire, et les faites depuis 30 jours (toutes si `toutes_faites`). Renvoie aussi le nombre de
    tâches faites plus anciennes, cachées. Ex. ([…12 tâches…], 4) : 4 tâches faites il y a plus de 30 jours."""
    limite = maintenant - timedelta(days=FAITES_VISIBLES_JOURS)
    requete = select(Tache).where(Tache.prestataire_id == prestataire.id)
    if not toutes_faites:
        requete = requete.where((Tache.faite_le.is_(None)) | (Tache.faite_le >= limite))
    taches = list(db.scalars(requete))
    cachees = 0 if toutes_faites else db.scalar(select(func.count()).select_from(Tache).where(
        Tache.prestataire_id == prestataire.id, Tache.faite_le < limite)) or 0
    noms = _noms(db, prestataire, taches, maintenant)
    vues = sorted((_vue(t, noms, maintenant) for t in taches), key=lambda v: (GROUPES.index(v.groupe), _ordre(v)))
    return vues, cachees


def compter_taches(db: Session, prestataire_id: int, maintenant: datetime | None = None) -> dict[str, int]:
    """Pour le tableau de bord (lot 20.1) : les tâches pas encore faites, en retard, d'aujourd'hui, à venir.
    Ex. {"en_retard": 1, "aujourd_hui": 2, "a_venir": 5} (« à venir » = cette semaine et plus tard)."""
    quand = maintenant or datetime.now(UTC)
    compte = {"en_retard": 0, "aujourd_hui": 0, "a_venir": 0}
    for tache in db.scalars(select(Tache).where(Tache.prestataire_id == prestataire_id, Tache.faite_le.is_(None))):
        groupe = groupe_de(tache, quand)
        compte["a_venir" if groupe in ("cette_semaine", "plus_tard") else groupe] += 1
    return compte


# ---------- Écrire ----------


def _verifier(db: Session, prestataire: Prestataire, saisie: Saisie, maintenant: datetime, lien_a_verifier: bool = True) -> Saisie:
    """Contrôle et nettoie la saisie ; le message d'erreur est montré tel quel. `lien_a_verifier` faux : le lien est
    celui déjà posé, gardé même si le client n'est plus dans « Mes clients » (ex. son devis a été effacé)."""
    titre = " ".join(saisie.titre.split())
    if not titre:
        raise ErreurRegle("Écrivez ce qu'il y a à faire.")
    if len(titre) > TITRE_MAX:
        raise ErreurRegle(f"Le titre est trop long : {TITRE_MAX} caractères au plus.")
    detail = (saisie.detail or "").strip() or None
    if detail and len(detail) > DETAIL_MAX:
        raise ErreurRegle(f"Le détail est trop long : {DETAIL_MAX} caractères au plus.")
    if saisie.echeance > _maintenant_paris(maintenant).date() + timedelta(days=ECHEANCE_MAX_JOURS):
        raise ErreurRegle("Choisissez un jour dans les 5 ans qui viennent.")
    if saisie.priorite not in PRIORITES:
        raise ErreurRegle("Priorité inconnue : « normale » ou « urgente ».")
    liens = [x for x in (saisie.client_compte_id, saisie.prospect_id, saisie.devis_id) if x is not None]
    if len(liens) > 1:
        raise ErreurRegle("Une tâche se lie à un seul client, prospect ou devis.")
    if lien_a_verifier:
        _verifier_lien(db, prestataire, saisie, maintenant)
    return Saisie(titre=titre, echeance=saisie.echeance, detail=detail, heure=saisie.heure, priorite=saisie.priorite,
                  client_compte_id=saisie.client_compte_id, prospect_id=saisie.prospect_id, devis_id=saisie.devis_id)


def _verifier_lien(db: Session, prestataire: Prestataire, saisie: Saisie, maintenant: datetime) -> None:
    """Le client, le prospect ou le devis choisi doit être à lui."""
    if saisie.client_compte_id is not None and saisie.client_compte_id not in _noms_des_clients(db, prestataire, maintenant):
        raise ErreurRegle("Ce client n'est pas dans vos clients.")
    if saisie.prospect_id is not None and saisie.prospect_id not in (_noms_des_prospects(db, prestataire) or {}):
        raise ErreurRegle("Ce prospect n'est pas dans vos prospects.")
    if saisie.devis_id is not None and saisie.devis_id not in {d.id for d, _ in _devis_du_prestataire(db, prestataire)}:
        raise ErreurRegle("Ce devis n'est pas un de vos devis.")


def ajouter(db: Session, prestataire: Prestataire, saisie: Saisie, maintenant: datetime) -> Tache:
    non_faites = db.scalar(select(func.count()).select_from(Tache).where(
        Tache.prestataire_id == prestataire.id, Tache.faite_le.is_(None))) or 0
    if non_faites >= NON_FAITES_MAX:
        raise ErreurRegle(f"Vous avez déjà {NON_FAITES_MAX} tâches à faire : cochez ou retirez-en avant d'en ajouter.")
    propre = _verifier(db, prestataire, saisie, maintenant)
    tache = Tache(prestataire_id=prestataire.id, titre=propre.titre, detail=propre.detail, echeance=propre.echeance,
                  heure=propre.heure, priorite=propre.priorite, client_compte_id=propre.client_compte_id,
                  prospect_id=propre.prospect_id, devis_id=propre.devis_id)
    db.add(tache)
    db.flush()
    return tache


def modifier(db: Session, prestataire: Prestataire, tache: Tache, saisie: Saisie, maintenant: datetime) -> Tache:
    meme_lien = (tache.client_compte_id, tache.prospect_id, tache.devis_id) == (
        saisie.client_compte_id, saisie.prospect_id, saisie.devis_id)
    propre = _verifier(db, prestataire, saisie, maintenant, lien_a_verifier=not meme_lien)
    for rubrique, valeur in propre.__dict__.items():
        setattr(tache, rubrique, valeur)
    db.flush()
    return tache


def cocher(tache: Tache, faite: bool, maintenant: datetime) -> Tache:
    """Cocher : faite maintenant ; décocher : de nouveau à faire. Recocher une tâche déjà faite garde sa date."""
    if faite and tache.faite_le is None:
        tache.faite_le = maintenant
    elif not faite:
        tache.faite_le = None
    return tache


def retirer(db: Session, tache: Tache) -> None:
    """[Retirer la tâche] : effacée pour de bon (c'est le prestataire qui le demande, sur sa propre tâche)."""
    db.delete(tache)
    db.flush()


def effacer_taches_du_prestataire(db: Session, prestataire_id: int) -> int:
    """À la fermeture du compte : ses tâches sont des notes personnelles, effacées (renvoie leur nombre).
    À appeler depuis services/clients.py (_effacer_donnees_personnelles)."""
    taches = list(db.scalars(select(Tache).where(Tache.prestataire_id == prestataire_id)))
    for tache in taches:
        db.delete(tache)
    db.flush()
    return len(taches)
