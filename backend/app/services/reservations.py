"""Réservation directe d'un prestataire (règles et MLD validés par Raphael le 26/11/2026, schema_v37 ;
.doc/regles-metier/RM-RENDEZ-VOUS.md § « Réservation directe » ; maquette .doc/ihm/maquette-reservation-directe.html).

Sur la fiche d'un prestataire, [Réserver] : le client choisit le métier, la durée (1 h à 4 h), un créneau libre de
l'agenda du prestataire, le lieu et le paiement. Prix = prix de l'heure du métier × durée (ex. 2 h × 55 € = 110 €).
- « ⚡ Immédiat » (prestataire.confirmation_automatique) : le rendez-vous est confirmé aussitôt.
- « Sur demande » : il est « en attente », l'horaire est gardé ; le prestataire a 24 h pour [Accepter] / [Refuser]
  (expiration et rappel : services/rendez_vous.py, traiter ; remboursement par carte : services/paiements.py).
Le rendez-vous n'a pas de proposition (proposition_id vide)."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.comptes import Compte
from app.modeles.metiers import Metier
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import agenda, clients, droits, formules, fuseaux, promotions, locaux, particuliers, recherche, suspensions
from app.services import rendez_vous as service_rendez_vous
from app.services import rendez_vous_communs as communs
from app.services.erreurs import ErreurRegle
from app.services.prestataires import aujourd_hui, prix_du_metier

PARIS = reglages.FUSEAU_AFFICHAGE


def metier_reservable(db: Session, prestataire: Prestataire, metier_id: int, jour: date) -> bool:
    """Réservable directement : prestataire actif, métier montré (permis sans SIRET s'il n'en a pas), un prix de
    l'heure, et au moins une plage dans la semaine type de ce métier. Ex. Karim, Électricien à 55 €/h, ouvert du
    lundi au vendredi → oui ; Julien, Chauffagiste sans prix de l'heure → non (seulement [Écrire])."""
    return (
        prestataire.statut == "actif"
        and metier_id in recherche.metiers_montres(db, prestataire, jour)
        and prix_du_metier(db, prestataire, metier_id) is not None
        and bool(agenda.plages_de(db, prestataire, metier_id))
    )


def prix(prix_heure_centimes: int, duree_minutes: int) -> int:
    """Ex. 5 500 (55 €/h) × 90 min → 8 250 (82,50 €)."""
    return round(prix_heure_centimes * duree_minutes / 60)


@dataclass
class Jour:
    jour: date
    debuts: list[datetime]


def creneaux(db: Session, prestataire: Prestataire, metier_id: int, duree_minutes: int, maintenant: datetime) -> list[Jour]:
    """Les créneaux libres des 14 prochains jours pour cette durée (le calcul de l'agenda, en lecture seule)."""
    _verifier_duree(duree_minutes)
    jour = aujourd_hui(maintenant)
    if not metier_reservable(db, prestataire, metier_id, jour):
        raise ErreurRegle("Ce prestataire ne prend pas de réservation directe pour ce métier : écrivez-lui.", 404)
    duree = timedelta(minutes=duree_minutes)
    return [
        Jour(j, agenda.horaires_libres(db, prestataire, metier_id, duree, j, maintenant))
        for j in (jour + timedelta(days=n) for n in range(reglages.RESERVATION_JOURS_MONTRES))
    ]


def _verifier_duree(duree_minutes: int) -> None:
    if duree_minutes not in reglages.RESERVATION_DUREES_MINUTES:
        raise ErreurRegle("Choisissez une durée : 1 h, 1 h 30, 2 h, 3 h ou 4 h.")


def reserver(
    db: Session, client: Compte, prestataire_id: int, *, metier_id: int, debut: datetime, duree_minutes: int,
    lieu: str, mode_paiement: str, maintenant: datetime, risques_acceptes: bool = False,
    prix_propose_centimes: int | None = None,
) -> RendezVous:
    """[Réserver] / [Envoyer la demande]. Ex. Marion réserve Karim (⚡ Immédiat) mardi 01/12 à 14 h, 2 h, chez elle,
    espèces → rendez-vous confirmé, 110 €. Sophie « Sur demande » → en attente jusqu'à demain même heure.
    Avec `prix_propose_centimes` (décision de Raphael du 11/12/2026, [Proposer un rendez-vous] dans « Messages ») : le
    client choisit librement le jour, l'heure et son prix, pour un prestataire sans prix de l'heure ou sans horaires.
    Toujours « Sur demande » : le prestataire accepte, refuse ou propose un autre prix. Ex. Marion propose à Julien,
    chauffagiste sans prix, jeudi à 15 h, 2 h, 80 € → en attente."""
    suspensions.exiger_libre(db, client.id)  # compte suspendu (lot 19.13)
    if not droits.peut_reserver_ou_publier(db, client, maintenant):
        raise ErreurRegle("Vérifiez d'abord votre adresse e-mail (ou l'accord de vos parents) pour réserver.", 403)
    # Plus de mois sans réserver après 3 absences (lot 19.12, décision de Raphael du 03/12/2026)
    # Verrou sur le prestataire : deux clients ne peuvent pas prendre la même heure en même temps
    prestataire = db.scalar(select(Prestataire).where(Prestataire.id == prestataire_id).with_for_update())
    if prestataire is None or prestataire.statut != "actif":
        raise ErreurRegle("Ce prestataire n'est pas disponible en ce moment.", 404)
    if prestataire.compte_id == client.id:
        raise ErreurRegle("Vous ne pouvez pas vous réserver vous-même.")
    fz = fuseaux.du_prestataire(db, prestataire)  # lot 18.5 : son agenda est à son heure (Paris, ou outre-mer)
    if debut.tzinfo is None:  # heure sans fuseau : celle du prestataire (l'écran envoie d'habitude l'heure avec son fuseau)
        debut = debut.replace(tzinfo=fz)
    _verifier_duree(duree_minutes)
    jour_de = debut.astimezone(fz).date()
    fin = debut + timedelta(minutes=duree_minutes)
    libre_choix = prix_propose_centimes is not None
    if libre_choix:
        if metier_id not in recherche.metiers_montres(db, prestataire, aujourd_hui(maintenant)):
            raise ErreurRegle("Ce prestataire ne propose pas ce métier : choisissez-en un autre.")
        prix_mini, prix_maxi = reglages.PROPOSITION_PRIX_CENTIMES
        if not prix_mini <= prix_propose_centimes <= prix_maxi:
            raise ErreurRegle(f"Proposez un prix entre {prix_mini // 100} € et {prix_maxi // 100:,} €.".replace(",", " "))
        if debut < maintenant + reglages.PROPOSITION_CLIENT_DELAI_MIN:
            raise ErreurRegle("Choisissez une heure au moins 1 h après maintenant.")
        if db.scalar(select(RendezVous.id).where(
                RendezVous.prestataire_id == prestataire.id, RendezVous.statut.in_(communs.ACTIFS),
                RendezVous.debut < fin, RendezVous.fin > debut).limit(1)) is not None:
            raise ErreurRegle(f"{prestataire.nom_affiche} a déjà un rendez-vous à cette heure-là : choisissez-en une autre.", 409)
    else:
        if not metier_reservable(db, prestataire, metier_id, aujourd_hui(maintenant)):
            raise ErreurRegle("Ce prestataire ne prend pas de réservation directe pour ce métier : écrivez-lui.")
        # L'heure doit être un créneau libre de son agenda pour cette durée (même calcul que la fenêtre)
        libres = agenda.horaires_libres(db, prestataire, metier_id, timedelta(minutes=duree_minutes), jour_de, maintenant)
        if debut not in libres:
            raise ErreurRegle("Ce créneau n'est plus libre : choisissez-en un autre.", 409)
    if db.scalar(select(RendezVous.id).where(
            RendezVous.client_id == client.id, RendezVous.statut.in_(communs.ACTIFS),
            RendezVous.debut < fin, RendezVous.fin > debut).limit(1)) is not None:
        raise ErreurRegle("Vous avez déjà un rendez-vous à cette heure-là : choisissez une autre heure.", 409)

    montant = prix_propose_centimes if prix_propose_centimes is not None else prix(prix_du_metier(db, prestataire, metier_id) or 0, duree_minutes)
    # Lot 18.4 : sa réduction en cours sur ce métier (pas sur un prix proposé par le client), comptée au moment de réserver
    promotion = None if libre_choix else promotions.en_cours(db, prestataire.id, metier_id, aujourd_hui(maintenant))
    prix_avant = montant if promotion else None
    if promotion:
        montant = promotions.prix_reduit(montant, promotion)
    # Particulier sans SIRET : les mêmes limites qu'une proposition (métier permis, 100 € au plus, 2 000 € par an)
    particuliers.verifier_proposition(db, prestataire, metier_id, montant, maintenant)
    if particuliers.est_particulier(prestataire) and \
            particuliers.total_des_12_mois(db, prestataire, maintenant) >= reglages.PARTICULIER_TOTAL_CENTIMES:
        raise ErreurRegle(f"{prestataire.nom_affiche} a atteint la limite des particuliers : il ne peut plus être réservé.")
    particuliers.exiger_case_du_client(prestataire, risques_acceptes)  # non pro : la case du client (10/12/2026)

    # Lieu : ce que le prestataire propose (« chez le client », « chez moi » ou les deux)
    if lieu not in lieux_possibles(prestataire):
        raise ErreurRegle("Choisissez où a lieu le service parmi ce que propose le prestataire.")
    if lieu == "chez_client":
        adresse = clients.adresse_de(db, client)
        if adresse is None:
            raise ErreurRegle("Indiquez d'abord votre adresse dans « Mon profil › Mon compte » : le prestataire vient chez vous.")
        ligne, complement, commune_id, code_postal = adresse.ligne, adresse.complement, adresse.commune_id, adresse.code_postal
    else:
        local = locaux.local_de(db, prestataire)
        if local is None:
            raise ErreurRegle("Ce prestataire n'a pas encore indiqué l'adresse de son local.")
        ligne, complement, commune_id, code_postal = local.ligne, local.complement, local.commune_id, local.code_postal
    if mode_paiement not in modes_possibles(prestataire):
        raise ErreurRegle("Ce mode de paiement n'est pas accepté par ce prestataire.")

    immediat = est_immediat(prestataire) and not libre_choix  # un prix ou une heure choisis par le client : à accepter
    rdv = RendezVous(
        client_id=client.id, prestataire_id=prestataire.id, proposition_id=None, metier_id=metier_id,
        commune_id=commune_id, debut=debut, fin=fin, titre=db.get_one(Metier, metier_id).nom, prix_centimes=montant,
        promotion_id=promotion.id if promotion else None, prix_avant_reduction_centimes=prix_avant,
        heures=None, lieu=lieu, adresse_ligne=ligne, adresse_complement=complement, code_postal=code_postal,
        mode_paiement=mode_paiement, statut="confirme" if immediat else "en_attente",
        # 24 h pour répondre, ou jusqu'à l'heure du rendez-vous si elle arrive avant
        reponse_avant=None if immediat else min(maintenant + reglages.RESERVATION_REPONSE_DELAI, debut),
        cree_le=maintenant, statut_change_le=maintenant,
        risques_acceptes_le=maintenant if particuliers.est_particulier(prestataire) else None,
    )
    db.add(rdv)
    db.flush()
    communs.noter(db, client.id, "reserver_directement", rdv, maintenant, immediat=immediat)
    from app.services import factures  # (import ici : factures dépend des rendez-vous)

    factures.document_du_rendez_vous(db, rdv, maintenant)  # lot 19.6 : « ⚡ Immédiat » → document dès la réservation
    if mode_paiement != "carte":  # par carte : les mails partent quand Stripe confirme le paiement
        service_rendez_vous.annoncer_reservation(db, rdv, maintenant)
    return rdv


def de_la_conversation(db: Session, client_id: int, prestataire_id: int) -> list[RendezVous]:
    """Les réservations directes entre ce client et ce prestataire, la plus ancienne d'abord : les cartes du fil de
    « Messages » (11/12/2026). Une réservation par carte pas encore payée n'y est pas (le prestataire ne la voit pas)."""
    rdvs = db.scalars(select(RendezVous).where(
        RendezVous.client_id == client_id, RendezVous.prestataire_id == prestataire_id, RendezVous.proposition_id.is_(None),
    ).order_by(RendezVous.cree_le)).all()
    return [r for r in rdvs if not service_rendez_vous.pas_encore_paye(db, r.id)]


def est_immediat(prestataire: Prestataire) -> bool:
    """« ⚡ Immédiat » : réglage choisi ET rafals prémium (RM-PAIEMENTS N15). En gratuit : toujours « Sur demande ».
    Ex. Karim, ⚡ choisi, revenu au gratuit le 01/05 : ses réservations du 02/05 attendent son accord."""
    return prestataire.confirmation_automatique and formules.a_le_premium_aujourdhui(prestataire)


def lieux_possibles(prestataire: Prestataire) -> list[str]:
    """Ex. « les deux » → chez le client ou chez lui ; « chez le client » → seulement chez le client."""
    return {"chez_client": ["chez_client"], "chez_moi": ["chez_moi"]}.get(prestataire.lieu, ["chez_client", "chez_moi"])


def modes_possibles(prestataire: Prestataire) -> list[str]:
    """Espèces toujours (sur place) ; carte si son paiement par carte est prêt (RM-PAIEMENTS)."""
    return ["especes", "carte"] if recherche.carte_acceptee(prestataire) else ["especes"]


# ---------- Le prestataire répond (« Sur demande ») ----------


def _en_attente(db: Session, prestataire: Prestataire, rdv_id: int, maintenant: datetime) -> RendezVous:
    rdv = service_rendez_vous.rendez_vous_du_prestataire(db, prestataire, rdv_id)
    if rdv.statut != "en_attente":
        raise ErreurRegle("Cette demande n'attend plus de réponse.")
    if rdv.reponse_avant is not None and rdv.reponse_avant <= maintenant:
        raise ErreurRegle("Le délai de 24 h est passé : cette demande est expirée.")
    return rdv


def accepter(db: Session, prestataire: Prestataire, rdv_id: int, maintenant: datetime) -> RendezVous:
    """Ex. Sophie accepte la demande d'Olivier (jeudi 9 h, 3 h de ménage) : confirmé, mail aux deux."""
    rdv = _en_attente(db, prestataire, rdv_id, maintenant)
    communs.changer(rdv, "confirme", maintenant)
    rdv.reponse_avant = None
    communs.noter(db, prestataire.compte_id, "accepter_reservation", rdv, maintenant)
    from app.services import factures  # (import ici : factures dépend des rendez-vous)

    factures.document_du_rendez_vous(db, rdv, maintenant)  # lot 19.6 : les deux ont accepté → le document
    quand = communs.texte_moment(rdv.debut)
    communs.prevenir(db, rdv, sujet=f"rafals : réservation acceptée, {quand}",
                     client=f"{prestataire.nom_affiche} a accepté votre réservation « {rdv.titre} » : {quand}.",
                     prestataire=f"Vous avez accepté « {rdv.titre} », {quand}.")
    service_rendez_vous.ecrire_dans_la_conversation(db, rdv, prestataire.compte_id,
                                                    f"Réservation acceptée : {rdv.titre}, {quand}.", maintenant)
    return rdv


def refuser(db: Session, prestataire: Prestataire, rdv_id: int, motif: str | None, maintenant: datetime) -> RendezVous:
    """L'horaire redevient libre ; payé par carte : remboursé en entier (services/paiements.py, état « refuse »)."""
    rdv = _en_attente(db, prestataire, rdv_id, maintenant)
    motif = (motif or "").strip() or None
    communs.changer(rdv, "refuse", maintenant, motif)
    communs.noter(db, prestataire.compte_id, "refuser_reservation", rdv, maintenant)
    communs.prevenir(db, rdv, sujet="rafals : réservation refusée",
                     client=f"{prestataire.nom_affiche} ne peut pas « {rdv.titre} », {communs.texte_moment(rdv.debut)}"
                            f"{f' (« {motif} »)' if motif else ''}. Choisissez un autre horaire ou un autre prestataire.")
    service_rendez_vous.ecrire_dans_la_conversation(
        db, rdv, prestataire.compte_id,
        f"Réservation refusée : {rdv.titre}, {communs.texte_moment(rdv.debut)}{f' (« {motif} »)' if motif else ''}.", maintenant)
    return rdv
