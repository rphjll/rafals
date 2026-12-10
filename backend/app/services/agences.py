"""Entreprises à plusieurs agences et leurs employés (lot 19.18, RM-PRESTATAIRES.md « Lot 19.18 »).

Décidé par Raphael (30/11 et 03/12/2026) : un compte principal (le responsable) gère plusieurs agences ; une fiche
publique par agence (ses avis, horaires, disponibilités, statistiques) ; chaque agence a son propre SIRET et ses
factures ; Stripe commun ou séparé, au choix ; chaque employé gère son agence au quotidien.
Le reste choisi par Claude (08/12/2026, « bah fait tout ») :
- une agence = une fiche de prestataire du même compte ; « Je gère : Talence » choisit celle que montrent « Mon agenda »,
  « Mon activité », les devis… (compte.agence_active_id) ;
- une nouvelle agence reprend les métiers, la présentation, les réglages de l'agenda et la formule de l'agence
  qu'on gère, avec son nom, sa ville et son SIRET (obligatoire) ;
- Stripe « commun » : la même connexion Stripe que l'agence qu'on gère ; « séparé » : à connecter dans l'agence ;
- un employé a son propre compte rafals ; le responsable l'invite par son adresse e-mail, il accepte ;
- droits d'un employé : voir les rendez-vous à venir de son agence et fermer ou rouvrir un créneau de son agenda.
  Rien sur l'argent (paiements, Stripe, factures, devis), le profil public, le SIRET, la formule ni les employés ;
  il n'annule jamais le rendez-vous d'un client.

Ex. 1 : « Coiffure Léa » : Pessac (SIRET …00014) et Talence (SIRET …00022) ; Léa voit tout ; Sarah, employée à Talence,
ferme le samedi 12/12 de 14 h à 16 h dans l'agenda de Talence.
Ex. 2 : un plombier avec 3 agences et un seul compte Stripe : les 3 encaissent sur le même compte."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeles.agences import EmployeAgence
from app.modeles.comptes import Compte
from app.modeles.prestataires import Commune, Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import agenda, boite_notifications, journal, mails, suspensions
from app.services import prestataires as service_prestataires
from app.services import rendez_vous_communs as communs
from app.services.erreurs import ErreurRegle


@dataclass
class NouvelleAgence:
    nom_affiche: str
    commune_id: int
    siret: str
    stripe_commun: bool = True


def _mienne(db: Session, compte: Compte, prestataire_id: int) -> Prestataire:
    """Une de MES agences (responsable) ; sinon 404 (on ne dit pas qu'elle existe)."""
    prestataire = db.get(Prestataire, prestataire_id)
    if prestataire is None or prestataire.compte_id != compte.id:
        raise ErreurRegle("Cette agence n'existe pas.", 404)
    return prestataire


def ajouter(db: Session, compte: Compte, saisie: NouvelleAgence, maintenant: datetime) -> Prestataire:
    """[Ajouter une agence] : une nouvelle fiche, copiée de l'agence qu'il gère, avec son nom, sa ville, son SIRET."""
    suspensions.exiger_libre(db, compte.id)
    source = service_prestataires.profil_de(db, compte)
    if source is None:
        raise ErreurRegle("Proposez d'abord vos services : votre première fiche sera votre première agence.", 404)
    if source.statut in ("arrete", "bloque"):
        raise ErreurRegle("Cette agence est arrêtée ou bloquée : choisissez-en une autre avant d'ajouter une agence.")
    siret = service_prestataires.normaliser_siret(saisie.siret)
    if siret is None:
        raise ErreurRegle("Chaque agence a son propre SIRET : écrivez celui de cet établissement (14 chiffres).")
    if not service_prestataires.siret_valide(siret):
        raise ErreurRegle(service_prestataires.SIRET_NON_VALIDE)
    jour = service_prestataires.aujourd_hui(maintenant)
    profil = service_prestataires._verifier(db, service_prestataires.Profil(
        nom_affiche=saisie.nom_affiche, metier_principal_id=source.metier_principal_id, commune_id=saisie.commune_id,
        distance_km=source.distance_km, presentation=source.presentation, siret=siret,
        metiers_secondaires=service_prestataires.metiers_secondaires(db, source, jour), lieu=source.lieu,
    ), compte, {source.metier_principal_id, *service_prestataires.metiers_secondaires(db, source, jour)})
    if any(a.nom_affiche.casefold() == profil.nom_affiche.casefold() for a in service_prestataires.agences_de(db, compte)):
        raise ErreurRegle("Une de vos agences porte déjà ce nom : ajoutez la ville, ex. « Coiffure Léa Talence ».")
    service_prestataires._verifier_siret_libre(db, siret, compte)
    siret_statut, siret_verifie_le, forme = service_prestataires._controler_siret(siret, compte, maintenant)
    agence = Prestataire(
        compte_id=compte.id, metier_principal_id=source.metier_principal_id, commune_id=profil.commune_id,
        nom_affiche=profil.nom_affiche, presentation=source.presentation, distance_km=source.distance_km,
        lieu=source.lieu, siret=siret, siret_statut=siret_statut, siret_verifie_le=siret_verifie_le, forme_entreprise=forme,
        tva_choisie_le=source.tva_choisie_le if forme == source.forme_entreprise else None,
        statut="actif", statut_change_le=maintenant, cree_le=maintenant,
        # Réglages de l'agenda et formule : ceux de l'agence d'où l'on part
        agenda_pas_minutes=source.agenda_pas_minutes, agenda_pause_minutes=source.agenda_pause_minutes,
        reservation_delai_min_minutes=source.reservation_delai_min_minutes,
        reservation_delai_max_mois=source.reservation_delai_max_mois,
        confirmation_automatique=source.confirmation_automatique, annulation_delai_heures=source.annulation_delai_heures,
        rendez_vous_bloque_autres_metiers=source.rendez_vous_bloque_autres_metiers,
        facture_tva=source.facture_tva, declaration_periodicite=source.declaration_periodicite,
        metier_principal_prix_centimes=source.metier_principal_prix_centimes, carte_couleur=source.carte_couleur,
        formule=source.formule, retour_gratuit_le=source.retour_gratuit_le,
        # Stripe commun : même connexion (et même mandat de facturation, signé par la même personne)
        stripe_compte=source.stripe_compte if saisie.stripe_commun else None,
        stripe_pret=source.stripe_pret if saisie.stripe_commun else False,
        mandat_facturation_le=source.mandat_facturation_le if saisie.stripe_commun else None,
    )
    db.add(agence)
    db.flush()
    service_prestataires._mettre_a_jour_metiers(db, agence, None, profil.metiers_secondaires, jour)
    compte.agence_active_id = agence.id  # on arrive dans la nouvelle agence
    journal.noter(db, auteur_id=compte.id, action="ajouter_agence", table_cible="prestataire", ligne_id=agence.id,
                  apres={"nom_affiche": agence.nom_affiche, "siret": siret, "copiee_de": source.id,
                         "stripe_commun": saisie.stripe_commun}, maintenant=maintenant)
    db.flush()
    return agence


def choisir(db: Session, compte: Compte, prestataire_id: int, maintenant: datetime) -> Prestataire:
    """« Je gère : Talence » : l'agence que montrent ensuite « Mon agenda », « Mon activité », les devis…"""
    agence = _mienne(db, compte, prestataire_id)
    compte.agence_active_id = agence.id
    journal.noter(db, auteur_id=compte.id, action="choisir_agence", table_cible="compte", ligne_id=compte.id,
                  apres={"agence_active_id": agence.id}, maintenant=maintenant)
    return agence


# ---------- Employés ----------


def employes_de(db: Session, prestataire: Prestataire) -> list[EmployeAgence]:
    return list(db.scalars(select(EmployeAgence).where(EmployeAgence.prestataire_id == prestataire.id)
                           .order_by(EmployeAgence.invite_le, EmployeAgence.id)))


def inviter(db: Session, compte: Compte, prestataire_id: int, email: str, maintenant: datetime) -> EmployeAgence:
    """Le responsable invite un employé par l'adresse e-mail de son compte rafals. Ex. sarah.martin@gmail.com."""
    agence = _mienne(db, compte, prestataire_id)
    adresse = (email or "").strip().lower()
    invite = db.scalar(select(Compte).where(func.lower(Compte.email) == adresse, Compte.ferme_le.is_(None)))
    if invite is None:
        raise ErreurRegle("Aucun compte rafals avec cette adresse : la personne doit d'abord créer son compte (gratuit).")
    if invite.id == compte.id:
        raise ErreurRegle("Vous gérez déjà toutes vos agences : inutile de vous inviter.")
    if db.scalar(select(EmployeAgence.id).where(EmployeAgence.prestataire_id == agence.id,
                                                EmployeAgence.compte_id == invite.id)) is not None:
        raise ErreurRegle("Cette personne est déjà invitée ou employée dans cette agence.")
    employe = EmployeAgence(prestataire_id=agence.id, compte_id=invite.id, invite_par_id=compte.id, statut="invite",
                            invite_le=maintenant)
    db.add(employe)
    db.flush()
    journal.noter(db, auteur_id=compte.id, action="inviter_employe", table_cible="employe_agence", ligne_id=employe.id,
                  apres={"agence": agence.id, "compte": invite.id}, maintenant=maintenant)
    boite_notifications.ajouter(db, invite.id, "Invitation d'une agence",
                                f"{agence.nom_affiche} vous invite à gérer son agenda. Répondez dans « Paramètres › Mes agences ».",
                                "/parametres?onglet=agences", maintenant)
    mails.envoyer_mail(invite.email, f"rafals : {agence.nom_affiche} vous invite",
                       f"Bonjour {invite.prenom},\n\n{agence.nom_affiche} vous invite à gérer l'agenda de son agence "
                       "sur rafals.\nPour accepter ou refuser : « Paramètres › Mes agences ».\n\nL'équipe rafals")
    return employe


def _ligne(db: Session, employe_id: int) -> EmployeAgence:
    employe = db.get(EmployeAgence, employe_id)
    if employe is None:
        raise ErreurRegle("Cette invitation n'existe pas.", 404)
    return employe


def retirer(db: Session, compte: Compte, employe_id: int, maintenant: datetime) -> None:
    """Le responsable retire un employé (ou annule l'invitation) ; l'employé peut aussi quitter l'agence."""
    employe = _ligne(db, employe_id)
    agence = db.get_one(Prestataire, employe.prestataire_id)
    if compte.id not in (agence.compte_id, employe.compte_id):
        raise ErreurRegle("Cette invitation n'existe pas.", 404)
    journal.noter(db, auteur_id=compte.id, action="retirer_employe", table_cible="employe_agence", ligne_id=employe.id,
                  avant={"agence": agence.id, "compte": employe.compte_id, "statut": employe.statut}, maintenant=maintenant)
    db.delete(employe)


def repondre(db: Session, compte: Compte, employe_id: int, accepter: bool, maintenant: datetime) -> None:
    """L'invité accepte (il devient employé) ou refuse (l'invitation disparaît)."""
    employe = _ligne(db, employe_id)
    if employe.compte_id != compte.id or employe.statut != "invite":
        raise ErreurRegle("Cette invitation n'existe pas.", 404)
    agence = db.get_one(Prestataire, employe.prestataire_id)
    if not accepter:
        retirer(db, compte, employe_id, maintenant)
        reponse = "a refusé"
    else:
        suspensions.exiger_libre(db, compte.id)
        employe.statut, employe.accepte_le = "actif", maintenant
        journal.noter(db, auteur_id=compte.id, action="accepter_invitation", table_cible="employe_agence",
                      ligne_id=employe.id, apres={"statut": "actif"}, maintenant=maintenant)
        reponse = "a accepté"
    boite_notifications.ajouter(db, agence.compte_id, "Réponse à votre invitation",
                                f"{compte.prenom} {compte.nom[:1]}. {reponse} de gérer l'agenda de {agence.nom_affiche}.",
                                "/parametres?onglet=agences", maintenant)


def invitations_recues(db: Session, compte: Compte) -> list[EmployeAgence]:
    return list(db.scalars(select(EmployeAgence).where(EmployeAgence.compte_id == compte.id).order_by(EmployeAgence.id)))


def agence_de_travail(db: Session, compte: Compte, prestataire_id: int) -> Prestataire:
    """L'agence dont ce compte gère l'agenda : la sienne (responsable) ou celle où il est employé (invitation
    acceptée). Sinon 404. Ex. Sarah, employée à Talence : oui pour Talence, non pour Pessac."""
    agence = db.get(Prestataire, prestataire_id)
    if agence is None:
        raise ErreurRegle("Cette agence n'existe pas.", 404)
    if agence.compte_id == compte.id:
        return agence
    if db.scalar(select(EmployeAgence.id).where(EmployeAgence.prestataire_id == agence.id, EmployeAgence.compte_id == compte.id,
                                                EmployeAgence.statut == "actif")) is None:
        raise ErreurRegle("Cette agence n'existe pas.", 404)
    suspensions.exiger_libre(db, compte.id)
    return agence


def rendez_vous_a_venir(db: Session, agence: Prestataire, maintenant: datetime) -> list[RendezVous]:
    return communs.actifs_a_venir(db, agence, maintenant)


def fermer_creneau(db: Session, compte: Compte, agence: Prestataire, debut: datetime, fin: datetime, motif: str | None,
                   metier_id: int | None, maintenant: datetime):
    """Un employé (ou le responsable) ferme un créneau de l'agenda de l'agence. Les rendez-vous déjà pris pendant ce
    créneau sont gardés : un employé n'annule jamais un client (choix « garder »)."""
    blocage = agenda.bloquer(db, agence, debut=debut, fin=fin, motif=motif, maintenant=maintenant, rendez_vous="garder",
                             metier_id=metier_id)
    journal.noter(db, auteur_id=compte.id, action="fermer_creneau_agence", table_cible="blocage", ligne_id=blocage.id,
                  apres={"agence": agence.id, "debut": debut.isoformat(), "fin": fin.isoformat()}, maintenant=maintenant)
    return blocage


def rouvrir_creneau(db: Session, compte: Compte, agence: Prestataire, blocage_id: int, maintenant: datetime) -> None:
    agenda.debloquer(db, agence, blocage_id, maintenant)
    journal.noter(db, auteur_id=compte.id, action="rouvrir_creneau_agence", table_cible="blocage", ligne_id=blocage_id,
                  apres={"agence": agence.id}, maintenant=maintenant)


def villes_des_agences(db: Session, ids: list[int]) -> dict[int, str]:
    """Le nom de la ville de chaque agence, pour la liste « Mes agences ». Ex. {12: « Pessac », 57: « Talence »}."""
    if not ids:
        return {}
    return dict(db.execute(select(Prestataire.id, Commune.nom).join(Commune, Commune.id == Prestataire.commune_id)
                           .where(Prestataire.id.in_(ids))).all())
