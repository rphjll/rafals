"""« Mon entreprise › Tableau de bord » (lot 20.1, règles : .doc/regles-metier/RM-ENTREPRISE-TABLEAU.md).

Lecture seule : rien n'est enregistré, tout se calcule à la demande à partir des vraies données du prestataire connecté
(factures, devis, paiements par carte, rendez-vous, avis, demandes près de chez lui). Aucune table nouvelle.
Montants en centimes ; jours et mois à l'heure de Paris. Seuls les prestataires au SIRET vérifié et en rafals prémium
y entrent (routes/entreprise_acces.py) : toutes les fonctions prémium (encaissé ailleurs, barre de TVA) sont donc comptées.
"""

import calendar
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.avis import Avis
from app.modeles.comptes import Compte
from app.modeles.devis import DemandeDevis, Devis
from app.modeles.factures import Facture
from app.modeles.paiements import Paiement
from app.modeles.prestataires import EncaisseAilleurs, Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import demarches, messagerie, paiements, propositions
from app.services import devis as service_devis
from app.services import factures as service_factures
from app.services.activite import fin_de_semaine
from app.services.heures import texte_heure

PARIS = reglages.FUSEAU_AFFICHAGE
MOIS_COURTS = ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.")
MOIS_LONGS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
              "décembre")
DERNIERES_LIGNES = 8  # lignes de « Activité récente »

# Les familles de devis du graphique « Mes devis » (statuts de RM-DEVIS.md)
EN_ATTENTE = service_devis.EN_COURS  # « envoye », « autre_date » : le client n'a pas encore répondu
ACCEPTES = ("accepte", "termine", "paye")
REFUSES = ("refuse",)
SANS_SUITE = ("expire", "annule_client", "annule_prestataire")


@dataclass
class Somme:
    """Un nombre de choses et leur montant. Ex. 3 devis en attente pour 560,00 € → Somme(3, 56000)."""

    nombre: int = 0
    montant_centimes: int = 0

    def ajouter(self, montant: int) -> None:
        self.nombre += 1
        self.montant_centimes += montant


@dataclass
class Mois:
    """Une barre du graphique. Ex. « nov. » 2026 : 1 240,00 € sur rafals, 200,00 € ailleurs, 9 rendez-vous."""

    cle: str  # « 2026-11 »
    libelle: str  # « nov. »
    libelle_long: str  # « novembre 2026 »
    encaisse_centimes: int = 0
    ailleurs_centimes: int = 0  # encaissé hors de rafals (« Mon activité »), à sa date
    rendez_vous: int = 0


@dataclass
class ProchainRendezVous:
    id: int
    debut: datetime
    titre: str
    client: str  # « Marie D. »


@dataclass
class RepartitionDevis:
    """Les devis envoyés ces 12 derniers mois, par réponse du client."""

    en_attente: int = 0
    acceptes: int = 0
    refuses: int = 0
    sans_suite: int = 0  # expirés ou annulés


@dataclass
class Avertissement:
    """Une information importante, à traiter. Ex. « 2 rendez-vous attendent votre réponse » → /mon-agenda."""

    niveau: str  # « att » (à faire), « ok » (bonne nouvelle), « neutre » (pour information)
    texte: str
    lien: str


@dataclass
class Evenement:
    """Une ligne de « Activité récente ». Ex. « Facture F-2026-0012 · Julie Martin », +85,00 €, le 07/12 à 18 h 40."""

    quand: datetime
    sorte: str  # « facture », « avoir », « devis », « rendez_vous », « avis »
    texte: str
    montant_centimes: int | None
    lien: str


@dataclass
class Tableau:
    mois_en_cours: str  # « décembre »
    mois_precedent: str  # « novembre »
    encaisse_mois_centimes: int
    encaisse_mois_precedent_centimes: int  # du 1er au même jour du mois précédent (comparaison juste)
    evolution_pour_cent: int | None  # None : rien le mois d'avant à la même date
    encaisse_annee_centimes: int
    annee: int
    ailleurs_annee_centimes: int  # encaissé hors de rafals cette année
    devis_en_attente: Somme
    a_encaisser: Somme
    versements_a_venir: Somme
    prochain_rendez_vous: ProchainRendezVous | None
    rendez_vous_semaine: int
    rendez_vous_a_confirmer: int
    note_moyenne_dixiemes: int | None  # 46 = 4,6 / 5 ; None sans avis
    nombre_avis: int
    demandes_pres: int
    mois: list[Mois]
    devis: RepartitionDevis
    a_savoir: list[Avertissement] = field(default_factory=list)
    recent: list[Evenement] = field(default_factory=list)


# ---------- Outils de dates ----------


def _jour(moment: datetime) -> date:
    return moment.astimezone(PARIS).date()


def _debut_jour(jour: date) -> datetime:
    return datetime.combine(jour, time(0), tzinfo=PARIS)


def _mois_avant(jour: date, combien: int) -> date:
    """Le 1er du mois, « combien » mois avant. Ex. 08/12/2026, 11 → 01/01/2026 ; 15/03/2026, 3 → 01/12/2025."""
    rang = jour.year * 12 + jour.month - 1 - combien
    return date(rang // 12, rang % 12 + 1, 1)


def douze_mois(aujourd_hui: date) -> list[Mois]:
    """Les 12 derniers mois, le plus ancien d'abord, le mois en cours en dernier. Ex. le 08/12/2026 : janv. → déc. 2026."""
    les_mois = []
    for recul in range(11, -1, -1):
        premier = _mois_avant(aujourd_hui, recul)
        les_mois.append(Mois(f"{premier:%Y-%m}", MOIS_COURTS[premier.month - 1], f"{MOIS_LONGS[premier.month - 1]} {premier.year}"))
    return les_mois


def evolution(maintenant_centimes: int, avant_centimes: int) -> int | None:
    """En pour cent, arrondi. Ex. 1 240 € contre 1 050 € → +18 ; 500 € contre 1 000 € → -50 ; rien avant → None."""
    if avant_centimes <= 0:
        return None
    return round((maintenant_centimes - avant_centimes) * 100 / avant_centimes)


# ---------- Le calcul ----------


def _devis_du_prestataire(db: Session, prestataire: Prestataire) -> list[tuple[Devis, DemandeDevis]]:
    return [(d, dm) for d, dm in db.execute(select(Devis, DemandeDevis).join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
                                             .where(DemandeDevis.prestataire_id == prestataire.id))]


def _nom_client(db: Session, client_id: int, noms: dict[int, str]) -> str:
    """« Marie D. », gardé en mémoire pour ne pas relire le même compte."""
    if client_id not in noms:
        noms[client_id] = messagerie.nom_du_client(db.get_one(Compte, client_id))
    return noms[client_id]


def _heure(moment: datetime) -> str:
    """« 14/12 à 10 h »"""
    local = moment.astimezone(PARIS)
    return f"{local:%d/%m} à {texte_heure(local.hour, local.minute)}"


def calculer(db: Session, prestataire: Prestataire, maintenant: datetime) -> Tableau:
    """Ex. Karim, le 08/12/2026 : 1 240,00 € encaissés en décembre (+18 % par rapport au 1er–8 novembre), 3 devis en
    attente (560,00 €), 1 devis terminé à encaisser (840,00 €), prochain rendez-vous demain à 9 h avec Marie D."""
    aujourd_hui = _jour(maintenant)
    les_mois = douze_mois(aujourd_hui)
    par_cle = {m.cle: m for m in les_mois}
    debut_fenetre = _debut_jour(_mois_avant(aujourd_hui, 11))
    noms: dict[int, str] = {}

    # Encaissé : les factures de vente moins les avoirs, à leur date (le même calcul que « Mon activité » et l'URSSAF)
    mois_precedent = _mois_avant(aujourd_hui, 1)
    jour_limite = min(aujourd_hui.day, calendar.monthrange(mois_precedent.year, mois_precedent.month)[1])
    precedent_meme_date = 0
    # Lot 19.6 : au jour de l'encaissement ; une facture « À régler » ne compte pas encore (demarches.encaisse_le)
    les_factures = [f for f in db.scalars(select(Facture).where(
        Facture.prestataire_id == prestataire.id, Facture.sorte.in_(("vente", "avoir")),
        Facture.emise_le >= debut_fenetre - timedelta(days=366))) if (q := demarches.encaisse_le(db, f)) and q >= debut_fenetre]
    montants: dict[int, int] = {}
    for facture in les_factures:
        montant = montants[facture.id] = demarches.encaisse(db, facture)
        jour = _jour(demarches.encaisse_le(db, facture) or facture.emise_le)
        if (m := par_cle.get(f"{jour:%Y-%m}")) is not None:
            m.encaisse_centimes += montant
        if (jour.year, jour.month) == (mois_precedent.year, mois_precedent.month) and jour.day <= jour_limite:
            precedent_meme_date += montant
    # Encaissé hors de rafals (ajouté dans « Mon activité ») : une 2e couleur dans les barres
    for ligne in db.scalars(select(EncaisseAilleurs).where(EncaisseAilleurs.prestataire_id == prestataire.id,
                                                           EncaisseAilleurs.encaisse_le >= debut_fenetre.date())):
        if (m := par_cle.get(f"{ligne.encaisse_le:%Y-%m}")) is not None:
            m.ailleurs_centimes += ligne.montant_centimes
    ailleurs_annee = sum(e.montant_centimes for e in demarches.encaisse_ailleurs(db, prestataire, aujourd_hui.year))
    encaisse_mois = les_mois[-1].encaisse_centimes
    annee = sum(m.encaisse_centimes for m in les_mois if m.cle.startswith(f"{aujourd_hui.year}-"))

    # Rendez-vous
    # (une réservation par carte pas encore payée reste invisible du prestataire, comme dans « Mon agenda »)
    caches = select(Paiement.rendez_vous_id).where(Paiement.rendez_vous_id.is_not(None),
                                                    Paiement.statut.in_(paiements.CACHES_AU_PRESTATAIRE))
    les_rendez_vous = list(db.scalars(select(RendezVous).where(RendezVous.prestataire_id == prestataire.id,
                                                               RendezVous.id.not_in(caches))))
    a_venir = sorted((r for r in les_rendez_vous if r.statut == "confirme" and r.debut >= maintenant), key=lambda r: r.debut)
    a_encaisser = Somme()
    for rdv in les_rendez_vous:
        if rdv.statut == "confirme" and (m := par_cle.get(f"{_jour(rdv.debut):%Y-%m}")) is not None:
            m.rendez_vous += 1
        # Payé en direct (espèces, chèque, virement) mais pas encore noté « Payé » dans « Mon agenda »
        if (rdv.statut == "confirme" and rdv.mode_paiement == "especes" and rdv.debut < maintenant and rdv.paye_direct_le is None
                and rdv.absent is None and rdv.prix_centimes):
            a_encaisser.ajouter(rdv.prix_centimes)
    a_confirmer = sum(1 for r in les_rendez_vous if r.statut == "en_attente" and r.debut >= maintenant)
    semaine = sum(1 for r in a_venir if r.debut < fin_de_semaine(maintenant))
    prochain = None
    if a_venir:
        r = a_venir[0]
        prochain = ProchainRendezVous(r.id, r.debut, r.titre, _nom_client(db, r.client_id, noms))

    # Devis
    les_devis = _devis_du_prestataire(db, prestataire)
    totaux = {d.id: service_devis.totaux_du_devis(db, d) for d, _ in les_devis}
    en_attente, repartition = Somme(), RepartitionDevis()
    rdv_a_encaisser = a_encaisser.nombre
    for devis, _demande in les_devis:
        if devis.statut in EN_ATTENTE:
            en_attente.ajouter(totaux[devis.id].ttc)
        if devis.statut == "termine":  # travaux finis, le client n'a pas encore réglé
            a_encaisser.ajouter(totaux[devis.id].solde if devis.mode_paiement == "carte" else totaux[devis.id].ttc)
        if devis.envoye_le >= debut_fenetre:
            if devis.statut in EN_ATTENTE:
                repartition.en_attente += 1
            elif devis.statut in ACCEPTES:
                repartition.acceptes += 1
            elif devis.statut in REFUSES:
                repartition.refuses += 1
            elif devis.statut in SANS_SUITE:
                repartition.sans_suite += 1

    # Paiements par carte reçus, pas encore versés sur son compte (versement 48 h après la prestation)
    versements = Somme()
    for paiement in paiements.du_prestataire(db, prestataire.id, ("paye",)):
        versements.ajouter(paiements.net(paiement))

    # Avis visibles (ni retirés, ni cachés)
    les_avis = list(db.scalars(select(Avis).where(Avis.prestataire_id == prestataire.id, Avis.retire_le.is_(None),
                                                  Avis.cache_le.is_(None)).order_by(Avis.cree_le.desc())))
    from app.services import avis as service_avis  # (import ici : même calcul que partout, lot « moyenne exacte »)

    moyenne = service_avis.moyenne_dixiemes(sum(a.note for a in les_avis), len(les_avis))

    tableau = Tableau(
        mois_en_cours=MOIS_LONGS[aujourd_hui.month - 1],
        mois_precedent=MOIS_LONGS[mois_precedent.month - 1],
        encaisse_mois_centimes=encaisse_mois,
        encaisse_mois_precedent_centimes=precedent_meme_date,
        evolution_pour_cent=evolution(encaisse_mois, precedent_meme_date),
        encaisse_annee_centimes=annee,
        annee=aujourd_hui.year,
        ailleurs_annee_centimes=ailleurs_annee,
        devis_en_attente=en_attente,
        a_encaisser=a_encaisser,
        versements_a_venir=versements,
        prochain_rendez_vous=prochain,
        rendez_vous_semaine=semaine,
        rendez_vous_a_confirmer=a_confirmer,
        note_moyenne_dixiemes=moyenne,
        nombre_avis=len(les_avis),
        demandes_pres=len(propositions.demandes_pour(db, prestataire, maintenant)),
        mois=les_mois,
        devis=repartition,
    )
    tableau.a_savoir = _a_savoir(tableau, rdv_a_encaisser, les_devis, prestataire, aujourd_hui, ailleurs_annee)
    tableau.recent = _recent(db, les_factures, montants, les_devis, totaux, les_rendez_vous, les_avis, noms)
    return tableau


def _a_savoir(t: Tableau, rdv_a_encaisser: int, les_devis: list[tuple[Devis, DemandeDevis]], prestataire: Prestataire,
              aujourd_hui: date, ailleurs: int) -> list[Avertissement]:
    """Les informations importantes, la plus urgente d'abord ; vide quand tout est à jour."""
    infos = []
    if t.rendez_vous_a_confirmer:
        n = t.rendez_vous_a_confirmer
        infos.append(Avertissement("att", f"{n} demande{'s' if n > 1 else ''} de rendez-vous attend{'ent' if n > 1 else ''} votre réponse",
                                   "/mon-agenda"))
    if rdv_a_encaisser:
        infos.append(Avertissement("att", f"{rdv_a_encaisser} rendez-vous passé{'s' if rdv_a_encaisser > 1 else ''} à noter comme payé"
                                          f"{'s' if rdv_a_encaisser > 1 else ''} (espèces, chèque ou virement)", "/mon-agenda"))
    termines = sum(1 for d, _ in les_devis if d.statut == "termine")
    if termines:
        infos.append(Avertissement("att", f"{termines} devis terminé{'s' if termines > 1 else ''} : le client n'a pas encore réglé le solde",
                                   "/devis?onglet=recus"))
    bientot = sum(1 for d, _ in les_devis if d.statut in EN_ATTENTE and aujourd_hui <= d.valable_jusqu_au <= aujourd_hui + timedelta(days=3))
    if bientot:
        infos.append(Avertissement("neutre", f"{bientot} devis arrive{'nt' if bientot > 1 else ''} à la fin de sa validité d'ici 3 jours",
                                   "/devis?onglet=recus"))
    if not prestataire.facture_tva:  # la barre de TVA de « Mon activité » : prévenir dès 80 %
        seuil = reglages.SEUIL_TVA_SERVICES_CENTIMES
        total = t.encaisse_annee_centimes + ailleurs
        if total >= seuil * reglages.SEUIL_TVA_PREVENIR_POUR_CENT // 100:
            infos.append(Avertissement("att", f"Vous approchez du seuil de TVA : {paiements.euros(total)} sur {paiements.euros(seuil)} en {t.annee}",
                                       "/mon-activite"))
    if t.versements_a_venir.nombre:
        infos.append(Avertissement("ok", f"{paiements.euros(t.versements_a_venir.montant_centimes)} payés par carte arrivent bientôt sur votre compte",
                                   "/devis?onglet=paiements"))
    if t.demandes_pres:
        n = t.demandes_pres
        infos.append(Avertissement("ok", f"{n} demande{'s' if n > 1 else ''} de clients près de chez vous", "/demandes"))
    return infos


def _recent(db: Session, les_factures: list[Facture], montants: dict[int, int], les_devis: list[tuple[Devis, DemandeDevis]],
            totaux: dict[int, service_devis.Totaux], les_rendez_vous: list[RendezVous], les_avis: list[Avis],
            noms: dict[int, str]) -> list[Evenement]:
    """Les 8 derniers faits datés, toutes sortes mêlées, le plus récent d'abord. Chaque ligne est préparée sous forme
    de petite fonction : seuls les noms des 8 lignes gardées sont lus dans la base."""
    def nom(client_id: int) -> str:
        return _nom_client(db, client_id, noms)

    a_faire: list[tuple[datetime, Callable[[], Evenement]]] = []

    def ajouter(quand: datetime, sorte: str, texte: Callable[[], str], montant: int | None, lien: str) -> None:
        a_faire.append((quand, lambda: Evenement(quand, sorte, texte(), montant, lien)))

    for f in les_factures:
        numero = service_factures.numero(f)
        if f.sorte == "vente":
            ajouter(demarches.encaisse_le(db, f) or f.emise_le, "facture", lambda n=numero, f=f: f"Facture {n} · {f.acheteur_nom}",
                    montants[f.id], "/devis?onglet=factures")
        else:
            ajouter(f.emise_le, "avoir", lambda n=numero: f"Remboursement · avoir {n}", montants[f.id], "/devis?onglet=factures")
    for d, demande in les_devis:
        numero, total, c = service_devis.numero(d), totaux[d.id].ttc, demande.client_id
        ajouter(d.envoye_le, "devis", lambda n=numero, c=c: f"Devis {n} envoyé à {nom(c)}", total, "/devis?onglet=recus")
        if d.accepte_le is not None:
            ajouter(d.accepte_le, "devis", lambda n=numero, c=c: f"{nom(c)} a accepté le devis {n}", total, "/devis?onglet=recus")
        if d.statut == "refuse":
            ajouter(d.statut_change_le, "devis", lambda n=numero, c=c: f"{nom(c)} a refusé le devis {n}", None, "/devis?onglet=recus")
    for r in les_rendez_vous:
        if r.statut in ("en_attente", "confirme"):
            ajouter(r.cree_le, "rendez_vous", lambda r=r: f"Rendez-vous « {r.titre} » avec {nom(r.client_id)}, le {_heure(r.debut)}",
                    r.prix_centimes, "/mon-agenda")
        elif r.statut == "annule_client":
            ajouter(r.statut_change_le, "rendez_vous", lambda r=r: f"{nom(r.client_id)} a annulé le rendez-vous du {_heure(r.debut)}",
                    None, "/mon-agenda")
    for a in les_avis[:DERNIERES_LIGNES]:
        ajouter(a.cree_le, "avis", lambda a=a: f"Nouvel avis de {nom(a.client_id)} : {a.note}/5", None, "/mes-avis-recus")
    a_faire.sort(key=lambda x: x[0], reverse=True)
    return [fabriquer() for _quand, fabriquer in a_faire[:DERNIERES_LIGNES]]
