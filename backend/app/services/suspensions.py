"""Suspension d'un compte par l'IA de modération (lot 19.13, RM-IA.md § 2.1 ; cas « graves » choisis par Claude
le 08/12/2026, Raphael ayant demandé de tout faire sans question).

Un texte refusé (mots interdits ou IA) est gardé dans refus_texte. Le compte passe « En attente de vérification » :
- tout de suite si le texte contient une MENACE (liste ci-dessous : Detoxify ne repère pas une menace polie) ;
- au 3e texte refusé en 24 h (récidive).
Pendant l'attente, la personne se connecte et lit, mais ne peut plus écrire, réserver ni publier. Un prestataire est
retiré de la recherche et ses rendez-vous à venir sont annulés tout de suite (décision de Raphael du 03/12/2026,
RM-NOTIFICATIONS.md § 3). Un administrateur lit les textes refusés, puis lève ou confirme la suspension.

Ex. 1 : Marc écrit « je sais où tu habites » à Karim → message refusé, compte de Marc en attente, e-mail à Marc.
Ex. 2 : Léa voit 2 avis refusés pour injure lundi : rien ; un 3e le même soir → compte en attente."""

import re
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.comptes import Compte, RefusTexte
from app.modeles.prestataires import Prestataire
from app.services import boite_notifications, journal, mails
from app.services import rendez_vous_communs as communs
from app.services.erreurs import ErreurRegle
from app.services.metiers import sans_accents

ATTENTE, CONFIRMEE = "verification", "confirmee"
MOTIF_MENACE = "Menace"
MOTIF_RECIDIVE = f"{reglages.SUSPENSION_REFUS_MAX} textes refusés pour injure en 24 h"

# Menaces repérées sans IA, sur le texte en minuscules, sans accents ni apostrophes. Volontairement étroites : une
# suspension annule les rendez-vous d'un prestataire, une fausse alerte coûte cher. Ex. « pneu crevé » et « je vais vous retrouver à 10 h » ne comptent pas.
_MENACES = [re.compile(motif) for motif in (
    r"\bje (vais|va|v) (te|vous|t) ?(tuer|buter|egorger|massacrer|defoncer|planter|crever|bruler)\b",
    r"\bje (vais|va) tuer\b",
    r"\b(tu es|t es|tes|vous etes) un homme mort\b",
    r"\bje sais ou (tu habites|tu vis|vous habitez|vous vivez)\b",
    # « je vais vous retrouver à 10 h » est banal : seulement suivi d'un « regretter »
    r"\bje (vais|va) (te|vous) retrouver\b.*\bregrett",
    r"\b(va|vas|allez) (crever|mourir)\b",
    r"\b(bruler|cramer|incendier) (ta|votre) (maison|voiture|boutique|camion)\b",
)]


def _simplifie(texte: str) -> str:
    """« Je sais où tu habites ! » → « je sais ou tu habites »."""
    return re.sub(r"[^a-z0-9]+", " ", sans_accents(texte)).strip()


def menace_dans(texte: str) -> bool:
    """Ex. « Je vais te retrouver, tu vas le regretter » → vrai ; « Mon pneu est crevé, je vais être en retard » → faux."""
    simple = _simplifie(texte)
    return any(motif.search(simple) for motif in _MENACES)


def message_si_suspendu(compte: Compte) -> str | None:
    if compte.suspension == ATTENTE:
        return ("Votre compte est en attente de vérification : vous ne pouvez ni écrire, ni réserver, ni publier pour "
                "le moment. Un administrateur regarde votre situation.")
    if compte.suspension == CONFIRMEE:
        return "Votre compte est suspendu : vous ne pouvez plus écrire, réserver ni publier sur rafals."
    return None


def exiger_libre(db: Session, compte_id: int) -> None:
    """Appelé avant d'écrire, de réserver ou de publier. Refus (403) si le compte est suspendu."""
    compte = db.get(Compte, compte_id)
    message = message_si_suspendu(compte) if compte else None
    if message:
        raise ErreurRegle(message, 403)


def refuser(db: Session, auteur_id: int, quoi: str, texte: str, maintenant: datetime) -> None:
    """Garde le texte refusé et suspend le compte si c'est grave. ENREGISTRE dans la base (commit) : la demande en
    cours va échouer, son travail inachevé est d'abord annulé (rollback). Ex. quoi = « Votre message »."""
    db.rollback()
    compte = db.get(Compte, auteur_id)
    if compte is None or compte.suspension is not None:
        return
    grave = menace_dans(texte)
    debut = maintenant - reglages.SUSPENSION_REFUS_FENETRE
    # Les refus de plus de 24 h n'ont mené à rien : ils sont effacés (rien n'est gardé sans raison)
    db.execute(delete(RefusTexte).where(RefusTexte.compte_id == auteur_id, RefusTexte.cree_le < debut))
    db.add(RefusTexte(compte_id=auteur_id, quoi=quoi, texte=texte[:2000], grave=grave, cree_le=maintenant))
    db.flush()
    recents = db.scalar(select(func.count()).select_from(RefusTexte).where(
        RefusTexte.compte_id == auteur_id, RefusTexte.cree_le >= debut))
    if grave or recents >= reglages.SUSPENSION_REFUS_MAX:
        suspendre(db, compte, MOTIF_MENACE if grave else MOTIF_RECIDIVE, maintenant)
    db.commit()


def suspendre(db: Session, compte: Compte, motif: str, maintenant: datetime, par: Compte | None = None) -> None:
    """Par l'IA (par = None) : « En attente de vérification », ex. motif « Menace ». Par un administrateur (lot 19.17) :
    suspension confirmée tout de suite, avec son motif, ex. « Insultes répétées signalées par 5 prestataires »."""
    etat = ATTENTE if par is None else CONFIRMEE
    compte.suspension, compte.suspension_le, compte.suspension_motif = etat, maintenant, motif
    journal.noter(db, auteur_id=par.id if par else None, action="suspendre_compte_ia" if par is None else "suspendre_compte",
                  table_cible="compte", ligne_id=compte.id, apres={"suspension": etat, "motif": motif}, maintenant=maintenant)
    agences = list(db.scalars(select(Prestataire).where(Prestataire.compte_id == compte.id)))  # toutes ses agences
    prestataire = agences[0] if agences else None  # (pour l’e-mail : « vos rendez-vous à venir ont été annulés »)
    for agence in agences:
        if agence.statut not in ("actif", "pause"):
            continue
        # Même effet qu'un blocage : hors de la recherche ; même instant que la suspension, pour la lever proprement
        ancien = agence.statut
        agence.statut, agence.statut_change_le = "bloque", maintenant
        journal.noter(db, auteur_id=par.id if par else None, action="suspendre_prestataire", table_cible="prestataire",
                      ligne_id=agence.id, avant={"statut": ancien}, apres={"statut": "bloque"}, maintenant=maintenant)
        for rdv in communs.actifs_a_venir(db, agence, maintenant):
            communs.annuler_par_rafals(db, rdv, "Ce prestataire n'est plus disponible sur rafals pour le moment.",
                                       None, maintenant)
            boite_notifications.rendez_vous_annule(db, rdv, maintenant)
    # Onglet « Notifications » (lot 19.3) + téléphone si activé, en plus de l'e-mail
    boite_notifications.ajouter(db, compte.id, "Compte en attente de vérification" if par is None else "Compte suspendu",
                                message_si_suspendu(compte) or "", None, maintenant)
    if par is not None:
        mails.envoyer_mail(
            compte.email, "rafals : votre compte est suspendu",
            f"Bonjour {compte.prenom},\n\nL'administrateur de rafals a suspendu votre compte. Motif : « {motif} ».\n"
            "Vous pouvez toujours vous connecter, télécharger vos données ou fermer votre compte, mais plus écrire, "
            "réserver ni publier.\n"
            + ("Vos rendez-vous à venir ont été annulés et vos clients prévenus.\n" if prestataire is not None else "")
            + "\nL'équipe rafals")
        return
    mails.envoyer_mail(
        compte.email, "rafals : votre compte est en attente de vérification",
        f"Bonjour {compte.prenom},\n\n"
        "Un texte que vous avez écrit sur rafals a été refusé par notre outil de modération "
        f"({'menace' if motif == MOTIF_MENACE else 'plusieurs textes injurieux'}).\n"
        "Votre compte est en attente de vérification : vous pouvez vous connecter et lire vos informations, mais pas "
        "écrire, réserver ni publier. Un administrateur va regarder votre situation et vous prévenir de sa décision.\n"
        + ("Vos rendez-vous à venir ont été annulés et vos clients prévenus.\n" if prestataire is not None else "")
        + "\nL'équipe rafals",
    )


@dataclass
class EnAttente:
    compte: Compte
    textes: list[RefusTexte]


def en_attente(db: Session) -> list[EnAttente]:
    """Pour l'administrateur : les comptes à vérifier, du plus ancien au plus récent, avec les textes refusés."""
    comptes = db.scalars(select(Compte).where(Compte.suspension == ATTENTE).order_by(Compte.suspension_le))
    return [EnAttente(c, list(db.scalars(select(RefusTexte).where(RefusTexte.compte_id == c.id)
                                          .order_by(RefusTexte.cree_le)))) for c in comptes]


def _a_verifier(db: Session, compte_id: int) -> Compte:
    compte = db.get(Compte, compte_id)
    if compte is None or compte.suspension != ATTENTE:
        raise ErreurRegle("Ce compte n'est pas en attente de vérification.", 404)
    return compte


def suspendre_par_administrateur(db: Session, administrateur: Compte, compte_id: int, motif: str,
                                 maintenant: datetime) -> Compte:
    """Fiche d'un compte › [Suspendre…] (lot 19.17). Ex. un client insultant signalé par 5 prestataires différents."""
    compte = db.get(Compte, compte_id)
    if compte is None or compte.ferme_le is not None:
        raise ErreurRegle("Ce compte n'existe pas ou est fermé.", 404)
    if compte.id == administrateur.id:
        raise ErreurRegle("Vous ne pouvez pas suspendre votre propre compte.")
    if compte.suspension is not None:
        raise ErreurRegle("Ce compte est déjà suspendu.")
    motif = (motif or "").strip()
    if len(motif) < 5:
        raise ErreurRegle("Le motif doit faire au moins 5 caractères : il est envoyé à la personne.")
    suspendre(db, compte, motif, maintenant, par=administrateur)
    return compte


def lever(db: Session, administrateur: Compte, compte_id: int, maintenant: datetime) -> None:
    """L'administrateur donne raison à la personne : tout redevient normal, sauf les rendez-vous annulés (ils ne
    reviennent pas, RM-NOTIFICATIONS.md § 3). Ex. « je vais te tuer… de rire » mal compris → levée."""
    compte = db.get(Compte, compte_id)  # en attente ou confirmée : l'administrateur peut toujours revenir en arrière
    if compte is None or compte.suspension is None:
        raise ErreurRegle("Ce compte n'est pas suspendu.", 404)
    depuis = compte.suspension_le
    compte.suspension = compte.suspension_le = compte.suspension_motif = None
    for prestataire in db.scalars(select(Prestataire).where(Prestataire.compte_id == compte.id)):  # toutes ses agences
        if prestataire.statut == "bloque" and prestataire.statut_change_le == depuis:
            prestataire.statut, prestataire.statut_change_le = "actif", maintenant
    db.execute(delete(RefusTexte).where(RefusTexte.compte_id == compte.id))
    journal.noter(db, auteur_id=administrateur.id, action="lever_suspension", table_cible="compte", ligne_id=compte.id,
                  apres={"suspension": None}, maintenant=maintenant)
    boite_notifications.ajouter(db, compte.id, "Compte de nouveau actif",
                                "Après vérification, vous pouvez de nouveau écrire, réserver et publier.", None, maintenant)
    mails.envoyer_mail(compte.email, "rafals : votre compte est de nouveau actif",
                       f"Bonjour {compte.prenom},\n\nAprès vérification, votre compte rafals est de nouveau actif. "
                       "Vous pouvez à nouveau écrire, réserver et publier.\n\nL'équipe rafals")


def confirmer(db: Session, administrateur: Compte, compte_id: int, maintenant: datetime) -> None:
    """L'administrateur confirme : le compte reste suspendu (un prestataire reste hors de la recherche)."""
    compte = _a_verifier(db, compte_id)
    compte.suspension = CONFIRMEE
    db.execute(delete(RefusTexte).where(RefusTexte.compte_id == compte.id))
    journal.noter(db, auteur_id=administrateur.id, action="confirmer_suspension", table_cible="compte",
                  ligne_id=compte.id, apres={"suspension": CONFIRMEE}, maintenant=maintenant)
    boite_notifications.ajouter(db, compte.id, "Compte suspendu", message_si_suspendu(compte) or "", None, maintenant)
    mails.envoyer_mail(compte.email, "rafals : votre compte est suspendu",
                       f"Bonjour {compte.prenom},\n\nAprès vérification, votre compte rafals reste suspendu : vous ne "
                       "pouvez plus écrire, réserver ni publier. Vous pouvez toujours vous connecter, télécharger vos "
                       "données ou fermer votre compte.\n\nL'équipe rafals")
