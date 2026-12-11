"""La commission des paiements en direct (espèces, chèque, virement), prise tout de suite sur la carte du prestataire.
Règles : RM-PAIEMENTS.md « Lot 19.5 » (Raphael, 11/12/2026 : « il doit payer la commission de rafale sur le moment »,
puis « A, automatiquement »).

Ex. Léa a enregistré sa carte une fois, sur la page de Stripe. Paul lui donne 50 € en espèces, elle clique [Payé…] :
2,50 € partent aussitôt de sa carte vers rafals. Sans clic, 7 jours après le rendez-vous (services/commission_directe.py).

Un prélèvement se fait en deux temps, pour ne jamais prendre l'argent deux fois : il est d'abord enregistré « en
cours », puis demandé à Stripe avec une clé unique. Si le serveur ou Stripe tombe entre les deux, la tâche de fond
(toutes les 5 minutes) redemande le même prélèvement, et Stripe ne le refait pas.

Pas de carte, ou carte refusée : la commission reste due ; elle est reprise sur un paiement par carte d'un client, ou
redemandée 3 jours plus tard."""

import logging
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config, reglages
from app.modeles.comptes import Compte
from app.modeles.paiements import CarteCommission, PrelevementCommission
from app.modeles.prestataires import Prestataire
from app.services import commission_directe, journal, mails, stripe_api
from app.services.erreurs import ErreurRegle
from app.services.stripe_api import StripeIndisponible, StripeRefus

journal_serveur = logging.getLogger("rafals")

PAGE = "/parametres?onglet=formule&carte="
MARQUES = {"visa": "Visa", "mastercard": "Mastercard", "amex": "American Express", "cartes_bancaires": "Carte bancaire"}


def euros(centimes: int) -> str:
    return f"{centimes // 100},{centimes % 100:02d} €"


# ---------- Enregistrer sa carte (une seule fois) ----------


def carte_du_compte(db: Session, compte_id: int) -> CarteCommission | None:
    return db.scalar(select(CarteCommission).where(CarteCommission.compte_id == compte_id))


def page_d_enregistrement(db: Session, compte: Compte) -> str:
    """L'adresse de la page de Stripe où le prestataire donne sa carte (rien n'est pris à ce moment-là)."""
    if not stripe_api.disponible():
        raise ErreurRegle("Le paiement par carte n'est pas encore ouvert sur rafals.")
    try:
        carte = carte_du_compte(db, compte.id)
        if carte is None:
            client = stripe_api.appeler("POST", "/v1/customers", {"email": compte.email, "metadata": {"compte_id": compte.id}},
                                        cle_unique=f"client-commission-{compte.id}")
            carte = CarteCommission(compte_id=compte.id, stripe_client=client["id"])
            db.add(carte)
            db.flush()
        session = stripe_api.appeler("POST", "/v1/checkout/sessions", {
            "mode": "setup", "customer": carte.stripe_client, "payment_method_types": ["card"],
            "metadata": {"carte_commission": compte.id},
            "success_url": f"{config.ADRESSE_SITE}{PAGE}retour&session={{CHECKOUT_SESSION_ID}}",
            "cancel_url": f"{config.ADRESSE_SITE}{PAGE}annule"})
    except StripeIndisponible as erreur:
        journal_serveur.warning("Stripe : %s", erreur)
        raise ErreurRegle("Le service de paiement ne répond pas : réessayez dans quelques minutes.", 503) from erreur
    return session["url"]


def enregistrer(db: Session, session_id: str, maintenant: datetime, compte_id: int | None = None) -> CarteCommission | None:
    """Stripe a la carte : rafals garde sa référence et « Visa •••• 4242 ». Appelé au retour de la page (avec le compte
    connecté) et par le message de Stripe ; le second ne change rien. None : page pas terminée, ou celle d'un autre."""
    if not session_id.startswith("cs_") or not session_id.replace("_", "").isalnum():
        return None
    session = stripe_api.appeler("GET", f"/v1/checkout/sessions/{session_id}", {"expand": ["setup_intent.payment_method"]})
    carte = db.scalar(select(CarteCommission).where(CarteCommission.stripe_client == (session.get("customer") or "")))
    if carte is None or session.get("mode") != "setup" or (compte_id is not None and carte.compte_id != compte_id):
        return None
    intention = session.get("setup_intent") or {}
    moyen = intention.get("payment_method") or {}
    if intention.get("status") != "succeeded" or not moyen.get("id"):
        return None
    if carte.stripe_carte != moyen["id"]:
        infos = moyen.get("card") or {}
        carte.stripe_carte, carte.enregistree_le, carte.refusee_le = moyen["id"], maintenant, None
        carte.libelle = f"{MARQUES.get(infos.get('brand', ''), 'Carte')} •••• {infos.get('last4', '')}".strip()
        journal.noter(db, auteur_id=carte.compte_id, action="enregistrer_carte_commission", table_cible="compte",
                      ligne_id=carte.compte_id, apres={"carte": carte.libelle}, maintenant=maintenant)
        db.flush()
    return carte


# ---------- Prendre la commission ----------


def preparer(db: Session, prestataire: Prestataire, maintenant: datetime) -> PrelevementCommission | None:
    """Tout ce que le prestataire doit, en un seul prélèvement « en cours ». None s'il n'y a rien à faire : pas de
    carte, moins de 0,50 € (le minimum de Stripe : attend la commission suivante), déjà un en cours, carte refusée
    il y a moins de 3 jours. Ex. 2,50 € dus → 2,50 € ; 0,40 € dus → rien pour l'instant."""
    carte = carte_du_compte(db, prestataire.compte_id)
    if carte is None or carte.stripe_carte is None or not stripe_api.disponible():
        return None
    if carte.refusee_le is not None and maintenant < carte.refusee_le + reglages.PRELEVEMENT_REESSAI:
        return None
    db.scalar(select(Prestataire.id).where(Prestataire.id == prestataire.id).with_for_update())  # deux clics au même moment
    if db.scalar(select(PrelevementCommission.id).where(PrelevementCommission.prestataire_id == prestataire.id,
                                                        PrelevementCommission.statut == "en_cours")) is not None:
        return None
    du = commission_directe.reste_du(db, prestataire.id)
    if du < reglages.PRELEVEMENT_MINIMUM_CENTIMES:
        return None
    prelevement = PrelevementCommission(prestataire_id=prestataire.id, montant_centimes=du, stripe_carte=carte.stripe_carte,
                                        statut="en_cours", cree_le=maintenant)
    db.add(prelevement)
    db.flush()
    return prelevement


def _deja_chez_stripe(carte: CarteCommission, prelevement: PrelevementCommission) -> dict[str, Any] | None:
    """Stripe oublie la clé unique après 24 h : passé ce délai, on cherche le paiement chez lui avant d'en refaire un."""
    liste = stripe_api.appeler("GET", "/v1/payment_intents", {"customer": carte.stripe_client, "limit": 100})
    return next((p for p in liste.get("data", [])
                 if str((p.get("metadata") or {}).get("prelevement_id")) == str(prelevement.id)), None)


def executer(db: Session, prelevement: PrelevementCommission, maintenant: datetime) -> None:
    """Demande l'argent à Stripe. À appeler seulement une fois le prélèvement enregistré pour de bon (commit).
    Stripe injoignable : StripeIndisponible, rien ne change, on redemandera."""
    db.refresh(prelevement, with_for_update=True)
    if prelevement.statut != "en_cours":
        return
    prestataire = db.get_one(Prestataire, prelevement.prestataire_id)
    carte = carte_du_compte(db, prestataire.compte_id)
    assert carte is not None
    try:
        if prelevement.stripe_paiement:  # la banque n'avait pas encore répondu
            paiement = stripe_api.appeler("GET", f"/v1/payment_intents/{prelevement.stripe_paiement}")
        else:
            paiement = None
            if maintenant - prelevement.cree_le > timedelta(hours=20):
                paiement = _deja_chez_stripe(carte, prelevement)
            if paiement is None:
                paiement = stripe_api.appeler("POST", "/v1/payment_intents", {
                    "amount": prelevement.montant_centimes, "currency": "eur", "customer": carte.stripe_client,
                    "payment_method": prelevement.stripe_carte, "payment_method_types": ["card"],
                    "off_session": True, "confirm": True, "description": "Commission rafals (paiements en direct)",
                    "metadata": {"prelevement_id": prelevement.id},
                }, cle_unique=f"prelevement-commission-{prelevement.id}")
        etat = paiement.get("status")
        prelevement.stripe_paiement = paiement["id"]
    except StripeRefus as refus:
        journal_serveur.warning("Commission n° %s refusée : %s", prelevement.id, refus)
        etat = "refuse"
    if etat == "processing":
        return
    if etat == "succeeded":
        prelevement.statut, prelevement.regle_le = "reussi", maintenant
        if carte.stripe_carte == prelevement.stripe_carte:
            carte.refusee_le = None
    else:
        prelevement.statut = "refuse"
        if carte.stripe_carte == prelevement.stripe_carte:  # (pas la nouvelle carte, s'il vient d'en changer)
            carte.refusee_le = maintenant
            mails.envoyer_mail(
                db.get_one(Compte, prestataire.compte_id).email, "rafals : votre carte a été refusée",
                f"La commission de rafals ({euros(prelevement.montant_centimes)}) n'a pas pu être prise sur votre carte "
                f"{carte.libelle}. rafals réessaiera dans 3 jours. Pour changer de carte : « Paramètres › Ma formule » "
                f"({config.ADRESSE_SITE}/parametres?onglet=formule).")
    journal.noter(db, auteur_id=None, action="prelever_commission", table_cible="prestataire", ligne_id=prestataire.id,
                  apres={"montant_centimes": prelevement.montant_centimes, "statut": prelevement.statut}, maintenant=maintenant)
    db.flush()


def tout_de_suite(db: Session, prestataires: list[Prestataire], maintenant: datetime) -> None:
    """Juste après [Payé…], ou dès que la carte est enregistrée. Ce que le prestataire vient de faire doit déjà être
    enregistré : un problème ici ne l'annule jamais, la tâche de fond reprend 5 minutes plus tard."""
    try:
        prets = []
        for prestataire in prestataires:
            commission_directe.noter(db, maintenant, prestataire.id)
            if (prelevement := preparer(db, prestataire, maintenant)) is not None:
                prets.append(prelevement)
        db.commit()
        for prelevement in prets:
            executer(db, prelevement, maintenant)
            db.commit()
    except StripeIndisponible as erreur:
        db.rollback()
        journal_serveur.warning("Stripe, commission en direct : %s", erreur)
    except Exception:
        db.rollback()
        journal_serveur.exception("Commission en direct : erreur inattendue")


def traiter(db: Session, maintenant: datetime) -> int:
    """Toutes les 5 minutes (paiements.traiter) : finit les prélèvements enregistrés au passage d'avant, puis en
    prépare de nouveaux, demandés à Stripe au passage suivant. Renvoie le nombre d'erreurs."""
    erreurs = 0
    for prelevement in db.scalars(select(PrelevementCommission).where(PrelevementCommission.statut == "en_cours")
                                  .order_by(PrelevementCommission.id)).all():
        try:
            with db.begin_nested():
                executer(db, prelevement, maintenant)
        except StripeIndisponible as erreur:
            journal_serveur.warning("Stripe, commission n° %s : %s", prelevement.id, erreur)
        except Exception:
            journal_serveur.exception("Commission n° %s : erreur inattendue", prelevement.id)
            erreurs += 1
    avec_carte = select(Prestataire).join(CarteCommission, CarteCommission.compte_id == Prestataire.compte_id).where(
        CarteCommission.stripe_carte.is_not(None), Prestataire.id.in_(commission_directe.prestataires_concernes()))
    for prestataire in db.scalars(avec_carte.order_by(Prestataire.id)).all():
        preparer(db, prestataire, maintenant)
    return erreurs
