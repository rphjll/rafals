"""Adresses des rendez-vous, côté client et côté prestataire (écrans au lot 4.4). Règles : RM-RENDEZ-VOUS.md."""

from collections.abc import Sequence
from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import select

from app import reglages
from app.modeles.avis import Avis, AvisClient
from app.modeles.comptes import Compte
from app.modeles.factures import Facture
from app.modeles.metiers import Metier
from app.modeles.paiements import Paiement
from app.modeles.prestataires import Commune, Prestataire
from app.modeles.rendez_vous import RendezVous
from app.routes.dependances import Administrateur, Base, CompteConnecte, maintenant
from app.routes.prestataires import mon_profil_ou_404
from app.services import absences, fuseaux, pastilles
from app.services import avis as service_avis
from app.services import avis_clients as service_avis_clients
from app.services import rendez_vous as service

routeur = APIRouter(prefix="/api")


class Motif(BaseModel):
    motif: str | None = None


class Explication(BaseModel):
    explication: str


class Decision(BaseModel):
    compte: bool


class Absence(BaseModel):
    """Absence sur un rendez-vous (RM-RENDEZ-VOUS) : qui, quand, contestation, décision."""

    absent: str  # « client » ou « prestataire »
    signalee_le: datetime
    contestable_jusqu_au: datetime
    contestation: str | None
    contestee_le: datetime | None
    decision: str | None
    compte: bool  # compte déjà dans le compteur


class ContestationAdministree(BaseModel):
    rendez_vous_id: int
    titre: str
    debut: datetime
    absent: str
    client: str
    prestataire: str
    contestation: str
    contestee_le: datetime


class AnnulationsTardives(BaseModel):
    prestataire_id: int
    nom: str
    nombre: int


class ReglagesRendezVous(BaseModel):
    annulation_delai_heures: int
    # Réservation directe (26/11/2026) : vrai = « ⚡ Immédiat », faux = « Sur demande » ; absent = inchangé
    confirmation_automatique: bool | None = None


class Communs:
    """Ce que les rendez-vous d'une liste ont en commun, lu en une seule fois (12/12/2026). Avant : une quinzaine de
    petites lectures par rendez-vous, donc 890 pour les 52 rendez-vous de Karim et 5 à 8 secondes d'attente."""

    def __init__(self, db: Base, liste: Sequence[RendezVous]):
        numeros = {r.id for r in liste}
        # Gardés ici : la base ne les relit pas à chaque rendez-vous
        self.metiers = {m.id: m for m in self._lire(db, Metier, Metier.id, {r.metier_id for r in liste})}
        self.prestataires = {p.id: p for p in self._lire(db, Prestataire, Prestataire.id, {r.prestataire_id for r in liste})}
        comptes = {r.client_id for r in liste} | {p.compte_id for p in self.prestataires.values()}
        self.comptes = {c.id: c for c in self._lire(db, Compte, Compte.id, comptes)}
        communes = {r.commune_id for r in liste if r.commune_id} | {p.commune_id for p in self.prestataires.values()}
        self.communes = {c.id: c for c in self._lire(db, Commune, Commune.id, communes)}
        # Par rendez-vous
        self.avis = {a.rendez_vous_id: a for a in self._lire(db, Avis, Avis.rendez_vous_id, numeros)}
        self.avis_clients = {a.rendez_vous_id: a for a in self._lire(db, AvisClient, AvisClient.rendez_vous_id, numeros)}
        self.paiements = {p.rendez_vous_id: p for p in self._lire(db, Paiement, Paiement.rendez_vous_id, numeros)}
        ventes = [f for f in self._lire(db, Facture, Facture.rendez_vous_id, numeros) if f.sorte == "vente"]
        self.factures = {f.rendez_vous_id: f for f in sorted(ventes, key=lambda f: f.id)}  # la plus récente gagne
        # Par client (un client fidèle a souvent plusieurs rendez-vous) : calculés à la première demande
        self._visibles: dict[int, bool] = {}
        self._clients: dict[int, dict] = {}

    @staticmethod
    def _lire(db: Base, modele, colonne, valeurs: set) -> list:
        return list(db.scalars(select(modele).where(colonne.in_(valeurs)))) if valeurs else []

    def coordonnees_visibles(self, db: Base, prestataire: Prestataire, client_id: int) -> bool:
        if client_id not in self._visibles:
            self._visibles[client_id] = service.coordonnees_client_visibles(db, prestataire, client_id, maintenant())
        return self._visibles[client_id]

    def signes_du_client(self, db: Base, client: Compte) -> dict:
        """Ses pastilles positives (lot 19.11) et son heure (lot 18.5)."""
        if client.id not in self._clients:
            self._clients[client.id] = {"pastilles": pastilles.du_client(db, client.id, maintenant()),
                                        "fuseau": fuseaux.visible(fuseaux.du_compte(db, client))}
        return self._clients[client.id]


class RendezVousVisible(BaseModel):
    """Ce que voit le client ou le prestataire. Les coordonnées de l'autre seulement quand elles sont permises."""

    id: int
    metier: dict  # {id, nom} : le calendrier où tombe le rendez-vous
    remplace_id: int | None
    debut: datetime
    fin: datetime
    titre: str
    prix_centimes: int | None
    heures: int | None
    lieu: str
    adresse: str | None  # « 3 rue du Moulin, 33600 Pessac »
    mode_paiement: str
    statut: str
    motif: str | None
    reponse_avant: datetime | None
    annulable_jusqu_au: datetime | None
    absence: Absence | None
    avis: dict | None  # l'avis laissé sur ce rendez-vous (voir routes/avis.py, AvisDetaille)
    peut_noter: bool  # client : rendez-vous tenu, dans les 30 jours, pas encore d'avis
    avis_client: dict | None = None  # prestataire : l'avis qu'il a laissé sur le client (routes/avis_clients.py)
    peut_noter_client: bool = False  # prestataire : rendez-vous tenu, dans les 30 jours, client pas encore noté
    autre: dict  # le prestataire (vu par le client) ou le client (vu par le prestataire)
    prix_avant_reduction_centimes: int | None = None  # lot 18.4 : prix barré quand une réduction a été appliquée
    paiement: dict | None = None  # payé par carte (voir routes/paiements.py, PaiementVisible)
    paye_direct_le: datetime | None = None  # [Payé] : argent reçu hors de rafals (lot 5.5)
    paye_direct_moyen: str | None = None
    facture_id: int | None = None  # la facture de ce rendez-vous, s'il en a une (PDF : /api/factures/…/pdf)
    facture_numero: str | None = None


def _avis(db: Base, a: Avis | None) -> dict | None:
    from app.routes.avis import detaille  # (import ici : routes/avis importe ce module indirectement)

    return None if a is None else detaille(db, a).model_dump(mode="json")


def absence_visible(rdv: RendezVous) -> Absence | None:
    if rdv.absent is None or rdv.absence_signalee_le is None:
        return None
    return Absence(
        absent=rdv.absent, signalee_le=rdv.absence_signalee_le,
        contestable_jusqu_au=rdv.absence_signalee_le + reglages.ABSENCE_CONTESTATION_DELAI, contestation=rdv.contestation,
        contestee_le=rdv.contestee_le, decision=rdv.absence_decision, compte=absences.compte_deja(rdv, maintenant()),
    )


def _paiement(db: Base, p: Paiement | None, *, prestataire: bool) -> dict | None:
    from app.routes.paiements import visible  # (import ici : routes/paiements importe routes/prestataires)

    return None if p is None else visible(db, p, prestataire=prestataire).model_dump(mode="json")


def _facture(f: Facture | None) -> dict:
    from app.services import factures  # (import ici : factures dépend des devis et des paiements)

    return {"facture_id": f.id, "facture_numero": factures.numero(f)} if f else {}


def _adresse(db: Base, rdv: RendezVous) -> str | None:
    if not rdv.adresse_ligne:
        return None
    complement = f", {rdv.adresse_complement}" if rdv.adresse_complement else ""
    return f"{rdv.adresse_ligne}{complement}, {rdv.code_postal} {service.commune_nom(db, rdv)}"


def vu_par_le_client(db: Base, rdv: RendezVous, communs: Communs | None = None) -> RendezVousVisible:
    """Après réservation confirmée, le client voit le téléphone du prestataire et la rue du local (RM-PRESTATAIRES).
    « communs » : pour une liste, ce qui a déjà été lu pour tous ses rendez-vous."""
    communs = communs or Communs(db, [rdv])
    prestataire = communs.prestataires[rdv.prestataire_id]
    avis = communs.avis.get(rdv.id)
    confirme = rdv.statut == "confirme"
    telephone = communs.comptes[prestataire.compte_id].telephone if confirme else None
    return RendezVousVisible(
        id=rdv.id, metier={"id": rdv.metier_id, "nom": communs.metiers[rdv.metier_id].nom}, remplace_id=rdv.remplace_id, debut=rdv.debut, fin=rdv.fin, titre=rdv.titre,
        prix_centimes=rdv.prix_centimes, heures=rdv.heures, lieu=rdv.lieu, prix_avant_reduction_centimes=rdv.prix_avant_reduction_centimes,
        adresse=_adresse(db, rdv) if (rdv.lieu == "chez_client" or confirme) else None,
        mode_paiement=rdv.mode_paiement, statut=rdv.statut, motif=rdv.motif, reponse_avant=rdv.reponse_avant,
        annulable_jusqu_au=service.limite_annulation(prestataire, rdv) if rdv.statut == "confirme" else None,
        absence=absence_visible(rdv), avis=_avis(db, avis),
        peut_noter=service_avis.peut_noter(rdv, maintenant()) and avis is None,
        autre={"prestataire_id": prestataire.id, "nom": prestataire.nom_affiche, "telephone": telephone,
               "fuseau": fuseaux.visible(fuseaux.du_prestataire(db, prestataire))},  # lot 18.5
        paiement=_paiement(db, communs.paiements.get(rdv.id), prestataire=False),
        paye_direct_le=rdv.paye_direct_le, paye_direct_moyen=rdv.paye_direct_moyen, **_facture(communs.factures.get(rdv.id)),
    )


def _avis_client(db: Base, rdv: RendezVous, avis: AvisClient | None) -> dict | None:
    """L'avis du prestataire sur le client pour ce rendez-vous (note, texte, fil des réponses…), s'il en a laissé un."""
    from app.routes.avis import reponses  # (import ici : routes/avis importe ce module indirectement)

    if avis is None:
        return None
    return {"id": avis.id, "note": avis.note, "texte": avis.texte, "retire": avis.retire_le is not None,
            "reponses": [r.model_dump(mode="json") for r in reponses(db, avis)],
            "cache_motif": avis.cache_motif, "modifiable_jusqu_au": service_avis_clients.service_avis.limite(rdv).isoformat()}


def vu_par_le_prestataire(db: Base, prestataire: Prestataire, rdv: RendezVous, communs: Communs | None = None) -> RendezVousVisible:
    """Le prestataire voit le nom, le téléphone et l'adresse du client seulement selon RM-CLIENTS (3 mois après)."""
    communs = communs or Communs(db, [rdv])
    visibles = communs.coordonnees_visibles(db, prestataire, rdv.client_id)
    client = communs.comptes[rdv.client_id]
    avis_client = communs.avis_clients.get(rdv.id)
    return RendezVousVisible(
        id=rdv.id, metier={"id": rdv.metier_id, "nom": communs.metiers[rdv.metier_id].nom}, remplace_id=rdv.remplace_id, debut=rdv.debut, fin=rdv.fin, titre=rdv.titre,
        prix_centimes=rdv.prix_centimes, heures=rdv.heures, lieu=rdv.lieu, prix_avant_reduction_centimes=rdv.prix_avant_reduction_centimes, adresse=_adresse(db, rdv) if visibles else None,
        mode_paiement=rdv.mode_paiement, statut=rdv.statut, motif=rdv.motif, reponse_avant=rdv.reponse_avant,
        annulable_jusqu_au=None, absence=absence_visible(rdv), avis=_avis(db, communs.avis.get(rdv.id)), peut_noter=False,
        avis_client=_avis_client(db, rdv, avis_client),
        peut_noter_client=avis_client is None and service_avis_clients.peut_noter(db, rdv, maintenant()),
        # Lot 19.11 : le prestataire voit les pastilles positives du client (plus son nombre d'absences, 03/12/2026)
        autre={"client_id": client.id, "nom": f"{client.prenom} {client.nom}" if visibles else "Client",
               "telephone": client.telephone if visibles else None, **communs.signes_du_client(db, client)},
        paiement=_paiement(db, communs.paiements.get(rdv.id), prestataire=True),
        paye_direct_le=rdv.paye_direct_le, paye_direct_moyen=rdv.paye_direct_moyen, **_facture(communs.factures.get(rdv.id)),
    )


# ---------- Côté client ----------


@routeur.get("/moi/rendez-vous")
def mes_rendez_vous(db: Base, compte: CompteConnecte) -> list[RendezVousVisible]:
    """Les plus proches d'abord (à venir), puis les passés."""
    liste = db.scalars(select(RendezVous).where(RendezVous.client_id == compte.id).order_by(RendezVous.debut.desc())).all()
    communs = Communs(db, liste)
    return [vu_par_le_client(db, r, communs) for r in liste]


@routeur.post("/moi/rendez-vous/{rdv_id}/annuler")
def annuler(rdv_id: int, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    rdv = service.annuler_par_client(db, compte, service.rendez_vous_du_client(db, compte, rdv_id), maintenant())
    db.commit()
    return vu_par_le_client(db, rdv)


# ---------- Côté prestataire ----------


@routeur.get("/moi/prestataire/rendez-vous")
def rendez_vous_recus(db: Base, compte: CompteConnecte) -> list[RendezVousVisible]:
    prestataire = mon_profil_ou_404(db, compte)
    liste = db.scalars(
        select(RendezVous).where(RendezVous.prestataire_id == prestataire.id).order_by(RendezVous.debut.desc())
    ).all()
    communs = Communs(db, liste)
    # Réservation par carte pas encore payée : le prestataire ne la voit pas (service.pas_encore_paye)
    payes = [r for r in liste if not ((p := communs.paiements.get(r.id)) and p.statut in ("a_payer", "abandonne"))]
    return [vu_par_le_prestataire(db, prestataire, r, communs) for r in payes]


def _repondre(db: Base, compte: Compte, rdv_id: int, motif: str | None) -> RendezVousVisible:
    prestataire = mon_profil_ou_404(db, compte)
    rdv = service.rendez_vous_du_prestataire(db, prestataire, rdv_id)
    service.annuler_par_prestataire(db, prestataire, rdv, motif or "", maintenant())
    db.commit()
    return vu_par_le_prestataire(db, prestataire, rdv)


@routeur.post("/moi/prestataire/rendez-vous/{rdv_id}/annuler")
def annuler_prestataire(rdv_id: int, donnees: Motif, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    return _repondre(db, compte, rdv_id, donnees.motif)


@routeur.get("/moi/prestataire/rendez-vous/reglages")
def reglages_rdv(db: Base, compte: CompteConnecte) -> ReglagesRendezVous:
    p = mon_profil_ou_404(db, compte)
    return ReglagesRendezVous(annulation_delai_heures=p.annulation_delai_heures, confirmation_automatique=p.confirmation_automatique)


@routeur.post("/moi/prestataire/rendez-vous/reglages")
def modifier_reglages_rdv(donnees: ReglagesRendezVous, db: Base, compte: CompteConnecte) -> ReglagesRendezVous:
    p = service.modifier_reglages(db, mon_profil_ou_404(db, compte), **donnees.model_dump(), maintenant=maintenant())
    db.commit()
    return ReglagesRendezVous(annulation_delai_heures=p.annulation_delai_heures, confirmation_automatique=p.confirmation_automatique)


# ---------- Absences (lot 4.5) ----------


@routeur.post("/moi/rendez-vous/{rdv_id}/absent")
def prestataire_absent(rdv_id: int, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    """[Karim n'est pas venu], par le client, après l'heure du rendez-vous."""
    rdv = absences.signaler_prestataire_absent(db, compte, service.rendez_vous_du_client(db, compte, rdv_id), maintenant())
    db.commit()
    return vu_par_le_client(db, rdv)


@routeur.post("/moi/prestataire/rendez-vous/{rdv_id}/absent")
def client_absent(rdv_id: int, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    """[Client absent], par le prestataire, après l'heure du rendez-vous."""
    prestataire = mon_profil_ou_404(db, compte)
    rdv = absences.signaler_client_absent(db, prestataire, service.rendez_vous_du_prestataire(db, prestataire, rdv_id), maintenant())
    db.commit()
    return vu_par_le_prestataire(db, prestataire, rdv)


@routeur.post("/moi/rendez-vous/{rdv_id}/contester")
def contester_client(rdv_id: int, donnees: Explication, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    """[Je suis venu], par le client marqué absent, dans les 7 jours."""
    rdv = absences.contester(db, compte, service.rendez_vous_du_client(db, compte, rdv_id), donnees.explication, maintenant())
    db.commit()
    return vu_par_le_client(db, rdv)


@routeur.post("/moi/prestataire/rendez-vous/{rdv_id}/contester")
def contester_prestataire(rdv_id: int, donnees: Explication, db: Base, compte: CompteConnecte) -> RendezVousVisible:
    """[Je suis venu], par le prestataire marqué absent, dans les 7 jours."""
    prestataire = mon_profil_ou_404(db, compte)
    rdv = absences.contester(db, compte, service.rendez_vous_du_prestataire(db, prestataire, rdv_id), donnees.explication,
                             maintenant())
    db.commit()
    return vu_par_le_prestataire(db, prestataire, rdv)


# ---------- Administration : contestations à trancher ----------


@routeur.get("/admin/contestations")
def contestations(db: Base, _admin: Administrateur) -> list[ContestationAdministree]:
    lignes = []
    for rdv in absences.contestations_a_trancher(db):
        client = db.get_one(Compte, rdv.client_id)
        lignes.append(ContestationAdministree(
            rendez_vous_id=rdv.id, titre=rdv.titre, debut=rdv.debut, absent=rdv.absent or "",
            client=f"{client.prenom} {client.nom}", prestataire=db.get_one(Prestataire, rdv.prestataire_id).nom_affiche,
            contestation=rdv.contestation or "", contestee_le=rdv.contestee_le or rdv.debut,
        ))
    return lignes


@routeur.post("/admin/contestations/{rdv_id}")
def trancher(rdv_id: int, donnees: Decision, db: Base, admin: Administrateur) -> dict[str, str]:
    rdv = absences.trancher(db, admin, rdv_id, donnees.compte, maintenant())
    db.commit()
    return {"decision": rdv.absence_decision or ""}


@routeur.get("/admin/annulations-tardives")
def annulations_tardives(db: Base, _admin: Administrateur) -> list[AnnulationsTardives]:
    """Annulations par les prestataires moins de 24 h avant, sur 6 mois (RM-RENDEZ-VOUS)."""
    return [AnnulationsTardives(prestataire_id=p.id, nom=p.nom_affiche, nombre=n)
            for p, n in absences.annulations_tardives(db, maintenant())]
