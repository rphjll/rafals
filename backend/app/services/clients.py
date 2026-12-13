"""Données du client : adresse, informations, export, fermeture du compte, comptes inactifs.
Règles : .doc/regles-metier/RM-CLIENTS.md (RGPD)."""

import secrets
from datetime import datetime
from typing import Any

from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.agenda import Blocage, Ouverture, PlageHoraire
from app.modeles.locaux import Local
from app.modeles.avis import Avis, ReponseAvis
from app.modeles.clients import Adresse
from app.modeles.comptes import Compte, RefusTexte, SessionConnexion
from app.modeles.notifications import Notification
from app.modeles.fichiers import AccordParental, Fichier
from app.modeles.journal import JournalAction
from app.modeles.metiers import Metier, PropositionMetier
from app.modeles.prestataires import Commune, MetierSecondaire, Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import abonnements, communes, journal, locaux, mails, notifications
from app.services.erreurs import ErreurRegle
from app.services.securite import hacher_mot_de_passe, mot_de_passe_correct

# ---------- Adresse ----------
# Pour un prestataire, « Mon adresse » est aussi l'adresse de son local (décision de Raphael du 07/10/2026 :
# « mon local et mon adress c la meme chose ») : l'enregistrer ou l'effacer fait la même chose sur le local.


def _prestataire_modifiable(db: Session, compte: Compte) -> Prestataire | None:
    """Son profil de prestataire, sauf s'il est arrêté ou bloqué (son local ne se modifie plus)."""
    from app.services.prestataires import profil_de  # (import ici : prestataires importe ce module indirectement)

    prestataire = profil_de(db, compte)  # l'agence qu'il gère (lot 19.18)
    return prestataire if prestataire is not None and prestataire.statut not in ("arrete", "bloque") else None



def adresse_de(db: Session, compte: Compte) -> Adresse | None:
    return db.scalar(select(Adresse).where(Adresse.compte_id == compte.id))


def position_acceptee(commune: Commune, latitude: float | None, longitude: float | None) -> tuple[float | None, float | None]:
    """Position de l'adresse (schema_v36), trouvée par le service d'adresses de l'État depuis le navigateur.
    Gardée seulement si elle est complète et à moins de 20 km du centre de la ville choisie ; sinon (None, None) :
    le repère du plan reste au centre de la ville de départ. Ex. Pessac + (44.7953, -0.6567) → gardée ;
    Pessac + (50.63, 3.06) (Lille) → (None, None). Jamais de refus : l'adresse est enregistrée dans tous les cas."""
    if latitude is None or longitude is None or not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return None, None
    if communes.distance_entre(latitude, longitude, commune.latitude, commune.longitude) > reglages.POSITION_ADRESSE_ECART_MAX_KM:
        return None, None
    return latitude, longitude


def enregistrer_adresse(
    db: Session, compte: Compte, *, ligne: str, complement: str | None, commune_id: int, code_postal: str, maintenant: datetime,
    latitude: float | None = None, longitude: float | None = None,
) -> Adresse:
    """Ex. « 8 allée des Pins », Talence, 33400 → accepté ; Talence avec 33600 (code de Pessac) → refusé."""
    controle = communes.controler_adresse(db, ligne=ligne, complement=complement, commune_id=commune_id, code_postal=code_postal)
    ligne, complement, commune, code_postal = controle.ligne, controle.complement, controle.commune, controle.code_postal

    adresse = adresse_de(db, compte)
    avant = None if adresse is None else {"ligne": adresse.ligne, "commune_id": adresse.commune_id}
    if adresse is None:
        adresse = Adresse(compte_id=compte.id, commune_id=commune.id, ligne=ligne, complement=complement, code_postal=code_postal)
        db.add(adresse)
    else:
        adresse.commune_id, adresse.ligne, adresse.complement, adresse.code_postal = commune.id, ligne, complement, code_postal
    # Nouvelle adresse sans position trouvée : l'ancienne position est effacée (elle montrerait l'ancienne maison)
    adresse.latitude, adresse.longitude = position_acceptee(commune, latitude, longitude)
    adresse.modifiee_le = maintenant
    db.flush()
    journal.noter(
        db, auteur_id=compte.id, action="enregistrer_adresse", table_cible="adresse", ligne_id=adresse.id,
        avant=avant, apres={"ligne": ligne, "commune_id": commune.id}, maintenant=maintenant,
    )
    prestataire = _prestataire_modifiable(db, compte)
    if prestataire is not None:
        locaux.enregistrer_local(db, prestataire, ligne=ligne, complement=complement, commune_id=commune.id,
                                 code_postal=code_postal, maintenant=maintenant)
    return adresse


def effacer_adresse(db: Session, compte: Compte, maintenant: datetime) -> None:
    """Prestataire : refusé tant que ses clients viennent chez lui (il n'aurait plus d'adresse à leur donner)."""
    prestataire = _prestataire_modifiable(db, compte)
    if prestataire is not None:
        if prestataire.lieu != "chez_client":
            raise ErreurRegle("Vos clients viennent chez vous : changez d'abord le lieu de vos services dans votre profil.")
        locaux.effacer_local(db, prestataire, maintenant)
    adresse = adresse_de(db, compte)
    if adresse is None:
        return
    journal.noter(
        db, auteur_id=compte.id, action="effacer_adresse", table_cible="adresse", ligne_id=adresse.id,
        avant={"commune_id": adresse.commune_id}, maintenant=maintenant,
    )
    db.delete(adresse)


# ---------- Informations ----------


def modifier_informations(db: Session, compte: Compte, *, prenom: str, nom: str, telephone: str, maintenant: datetime) -> Compte:
    """Prénom, nom, téléphone. (Changer d'adresse e-mail demandera une nouvelle vérification : plus tard.)"""
    valeurs = {"prénom": prenom.strip(), "nom": nom.strip(), "téléphone": telephone.strip()}
    for libelle, valeur in valeurs.items():
        if not valeur:
            raise ErreurRegle(f"Le {libelle} est obligatoire.")
    from app.services import comptes  # mêmes contrôles qu'à l'inscription (audit du 14/11/2026)

    comptes.verifier_identite(valeurs["prénom"], valeurs["nom"], valeurs["téléphone"])
    avant = {"prenom": compte.prenom, "nom": compte.nom, "telephone": compte.telephone}
    compte.prenom, compte.nom, compte.telephone = valeurs["prénom"], valeurs["nom"], valeurs["téléphone"]
    journal.noter(
        db, auteur_id=compte.id, action="modifier_informations", table_cible="compte", ligne_id=compte.id,
        avant=avant, apres={"prenom": compte.prenom, "nom": compte.nom, "telephone": compte.telephone}, maintenant=maintenant,
    )
    return compte


# ---------- Télécharger mes données (droit d'accès) ----------


def _date(valeur: datetime | Any) -> str | None:
    return None if valeur is None else valeur.isoformat()


def _conversations(db: Session, compte: Compte) -> list[dict[str, Any]]:
    """Mes conversations pour « Télécharger mes données » : l'autre personne et tous les messages, en clair."""
    from app.services import messagerie  # (import ici : messagerie importe les avis, qui importent ce module indirectement)

    return [
        {"avec": messagerie.nom_de_l_autre(db, compte, conversation),
         # Un message supprimé : son auteur le retrouve, marqué « supprimé » ; l'autre ne lit que « Message supprimé »
         "messages": [{"de_moi": (mien := m.auteur_id == compte.id and m.genre in ("texte", "tout_fait")),
                       "texte": m.texte if mien or m.supprime_le is None else messagerie.SUPPRIME,
                       "le": _date(m.cree_le), **({"coordonnee_donnee": m.coordonnee} if m.coordonnee and mien else {}),
                       **({"supprime_le": _date(m.supprime_le)} if m.supprime_le else {})}
                      for m in messagerie.messages_de(db, conversation)]}
        for conversation in messagerie.mes_conversations(db, compte)
    ]


def exporter(db: Session, compte: Compte, maintenant: datetime) -> dict[str, Any]:
    """Tout ce que rafals sait sur la personne, lisible (pas de mot de passe ni de jeton secret)."""
    adresse = adresse_de(db, compte)
    commune = db.get(Commune, adresse.commune_id) if adresse else None
    prestataire = db.scalar(select(Prestataire).where(Prestataire.compte_id == compte.id).order_by(Prestataire.id))  # 1re agence
    donnees: dict[str, Any] = {
        "exporte_le": _date(maintenant),
        "compte": {
            "email": compte.email, "email_secours": compte.email_secours, "prenom": compte.prenom, "nom": compte.nom, "telephone": compte.telephone,
            "date_naissance": _date(compte.date_naissance), "adresse_verifiee_le": _date(compte.email_verifie_le),
            "cree_le": _date(compte.cree_le), "derniere_connexion_le": _date(compte.derniere_connexion_le),
            "est_administrateur": compte.est_administrateur,
        },
        "adresse": None if adresse is None else {
            "ligne": adresse.ligne, "complement": adresse.complement, "code_postal": adresse.code_postal,
            "commune": commune.nom if commune else None,
        },
        "appareils_connectes": [
            {"appareil": s.appareil, "depuis": _date(s.cree_le), "jusqu_au": _date(s.expire_le), "fermee_le": _date(s.fermee_le)}
            for s in db.scalars(select(SessionConnexion).where(SessionConnexion.compte_id == compte.id))
        ],
        "profil_prestataire": None,
        "accords_parentaux": [
            {"statut": a.statut, "depose_le": _date(a.depose_le), "decide_le": _date(a.decide_le), "motif_refus": a.motif_refus}
            for a in db.scalars(select(AccordParental).where(AccordParental.compte_id == compte.id))
        ],
        "fichiers_deposes": [
            {"nom": f.nom_origine, "type": f.type_mime, "taille_octets": f.taille_octets, "depose_le": _date(f.depose_le)}
            for f in db.scalars(select(Fichier).where(Fichier.depose_par_id == compte.id))
        ],
        "propositions_de_metier": [
            {"nom": p.nom_propose, "statut": p.statut, "propose_le": _date(p.propose_le)}
            for p in db.scalars(select(PropositionMetier).where(PropositionMetier.propose_par_id == compte.id))
        ],
        "mes_rendez_vous": [
            {"titre": r.titre, "debut": _date(r.debut), "fin": _date(r.fin), "prix_centimes": r.prix_centimes,
             "statut": r.statut, "adresse": r.adresse_ligne}
            for r in db.scalars(select(RendezVous).where(RendezVous.client_id == compte.id).order_by(RendezVous.debut))
        ],
        "mes_avis": [
            {"note": a.note, "texte": a.texte, "le": _date(a.cree_le), "supprime": a.retire_le is not None,
             "cache": a.cache_le is not None}
            for a in db.scalars(select(Avis).where(Avis.client_id == compte.id).order_by(Avis.cree_le))
        ],
        # Lot 19.10 : les réponses écrites sous des avis (les siennes seulement, même supprimées)
        "mes_reponses_aux_avis": [
            {"texte": r.texte, "le": _date(r.cree_le), "supprimee": r.supprime_le is not None}
            for r in db.scalars(select(ReponseAvis).where(ReponseAvis.auteur_id == compte.id).order_by(ReponseAvis.cree_le))
        ],
        # Lot 19.13 : la suspension éventuelle et les textes refusés encore gardés
        "suspension": {"etat": compte.suspension, "depuis": _date(compte.suspension_le), "motif": compte.suspension_motif}
        if compte.suspension else None,
        # Lot 19.3 : l'onglet « Notifications »
        "mes_notifications": [
            {"titre": n.titre, "texte": n.texte, "le": _date(n.cree_le), "lue": n.lue_le is not None}
            for n in db.scalars(select(Notification).where(Notification.compte_id == compte.id).order_by(Notification.cree_le))
        ],
        "mes_textes_refuses": [
            {"quoi": t.quoi, "texte": t.texte, "le": _date(t.cree_le)}
            for t in db.scalars(select(RefusTexte).where(RefusTexte.compte_id == compte.id).order_by(RefusTexte.cree_le))
        ],
        "journal_de_mes_actions": [
            {"action": j.action, "le": _date(j.fait_le), "avant": j.avant, "apres": j.apres}
            for j in db.scalars(
                select(JournalAction).where(JournalAction.auteur_id == compte.id).order_by(JournalAction.fait_le)
            )
        ],
    }
    if prestataire is not None:
        secondaires = db.scalars(
            select(Metier.nom).join(MetierSecondaire, MetierSecondaire.metier_id == Metier.id)
            .where(MetierSecondaire.prestataire_id == prestataire.id)
        ).all()
        donnees["profil_prestataire"] = {
            "nom_affiche": prestataire.nom_affiche, "presentation": prestataire.presentation,
            "metier_principal": db.get_one(Metier, prestataire.metier_principal_id).nom,
            "metiers_secondaires": list(secondaires),
            "ville": db.get_one(Commune, prestataire.commune_id).nom, "distance_km": prestataire.distance_km,
            "siret": prestataire.siret, "siret_statut": prestataire.siret_statut, "statut": prestataire.statut,
            "cree_le": _date(prestataire.cree_le),
            "local": [
                {"ligne": local.ligne, "complement": local.complement, "code_postal": local.code_postal,
                 "commune": db.get_one(Commune, local.commune_id).nom}
                for local in db.scalars(select(Local).where(Local.prestataire_id == prestataire.id))
            ],
            "agenda": {
                "semaine_type": [
                    {"metier": db.get_one(Metier, p.metier_id).nom, "jour": p.jour_semaine, "debut": p.debut.isoformat(),
                     "fin": p.fin.isoformat()}
                    for p in db.scalars(select(PlageHoraire).where(PlageHoraire.prestataire_id == prestataire.id))
                ],
                "periodes_bloquees": [
                    {"metier": db.get_one(Metier, b.metier_id).nom, "debut": _date(b.debut), "fin": _date(b.fin), "motif": b.motif}
                    for b in db.scalars(select(Blocage).where(Blocage.prestataire_id == prestataire.id))
                ],
                "ouvertures_exceptionnelles": [
                    {"metier": db.get_one(Metier, o.metier_id).nom, "debut": _date(o.debut), "fin": _date(o.fin), "motif": o.motif}
                    for o in db.scalars(select(Ouverture).where(Ouverture.prestataire_id == prestataire.id))
                ],
                "pas_minutes": prestataire.agenda_pas_minutes, "pause_minutes": prestataire.agenda_pause_minutes,
                "delai_min_minutes": prestataire.reservation_delai_min_minutes,
                "delai_max_mois": prestataire.reservation_delai_max_mois,
                "rendez_vous_bloque_autres_metiers": prestataire.rendez_vous_bloque_autres_metiers,
            },
        }
        from app.services import entreprise  # « Mon entreprise » (RM-ENTREPRISE § E3) ; ici pour éviter un import en boucle
        donnees["profil_prestataire"]["mon_entreprise"] = entreprise.exporter_espace_du_prestataire(db, prestataire.id)
    donnees["conversations"] = _conversations(db, compte)
    journal.noter(
        db, auteur_id=compte.id, action="telecharger_mes_donnees", table_cible="compte", ligne_id=compte.id, maintenant=maintenant
    )
    return donnees


# ---------- Fermer le compte ----------


def _effacer_donnees_personnelles(db: Session, compte: Compte, maintenant: datetime) -> None:
    """Efface tout ce qui est personnel ; la ligne reste (sans rien de personnel) pour l'historique."""
    adresse = adresse_de(db, compte)
    if adresse is not None:
        db.delete(adresse)
    # L'adresse du local d'un ancien prestataire peut être son domicile : effacée aussi
    for prestataire in db.scalars(select(Prestataire).where(Prestataire.compte_id == compte.id)):  # toutes ses agences
        for local in db.scalars(select(Local).where(Local.prestataire_id == prestataire.id)):
            db.delete(local)
        from app.services import entreprise  # « Mon entreprise » (RM-ENTREPRISE § E3) ; ici pour éviter un import en boucle

        entreprise.effacer_espace_du_prestataire(db, prestataire.id)  # prospects, notes, tâches, documents
    # Un compte d'essai garde sa marque @example.com : le nettoyage des données d'essai le retrouvera
    domaine = "example.com" if compte.email.endswith("@example.com") else "rafals.invalid"
    compte.email = f"compte-ferme-{compte.id}@{domaine}"
    compte.prenom, compte.nom = "Compte", "fermé"
    compte.telephone = None
    compte.email_secours = None  # lot 19.9 : donnée personnelle, effacée aussi
    compte.date_naissance = None
    compte.mot_de_passe_hache = hacher_mot_de_passe(secrets.token_urlsafe(32))  # plus personne ne peut s'y connecter
    compte.est_administrateur = False
    compte.ferme_le = maintenant
    from app.modeles.paiements import CarteCommission

    if (carte := db.scalar(select(CarteCommission).where(CarteCommission.compte_id == compte.id))) is not None:
        carte.stripe_carte = carte.libelle = carte.enregistree_le = None  # sa carte pour les commissions (lot 19.5)
    notifications.couper_tout(db, compte.id)
    abonnements.fermer_compte(db, compte.id)
    from app.modeles.demandes import Demande  # ses demandes encore ouvertes sont fermées (audit du 14/11/2026)

    db.execute(update(Demande).where(Demande.client_id == compte.id, Demande.statut == "ouverte")
               .values(statut="fermee", statut_change_le=maintenant))
    db.execute(
        update(SessionConnexion)
        .where(SessionConnexion.compte_id == compte.id, SessionConnexion.fermee_le.is_(None))
        .values(fermee_le=maintenant)
    )


def _verifier_fermeture_possible(db: Session, compte: Compte, maintenant: datetime) -> None:
    if db.scalar(select(Prestataire.id).where(Prestataire.compte_id == compte.id, Prestataire.statut != "arrete").limit(1)):
        raise ErreurRegle("Arrêtez d'abord votre activité de prestataire (page « Mon activité »), puis fermez votre compte.")
    if compte.est_administrateur:
        autres = db.scalar(select(Compte.id).where(Compte.est_administrateur, Compte.id != compte.id).limit(1))
        if autres is None:
            raise ErreurRegle("Vous êtes le seul administrateur : nommez-en un autre avant de fermer votre compte.")
    # Un rendez-vous à venir (RM-CLIENTS) : ex. « Annulez d'abord votre rendez-vous du 05/11/2026. »
    prochain = db.scalar(select(RendezVous).where(
        RendezVous.client_id == compte.id, RendezVous.statut.in_(("en_attente", "confirme")), RendezVous.fin > maintenant
    ).order_by(RendezVous.debut).limit(1))
    if prochain is not None:
        jour = prochain.debut.astimezone(reglages.FUSEAU_AFFICHAGE)
        raise ErreurRegle(f"Annulez d'abord votre rendez-vous du {jour:%d/%m/%Y} (page « Mes rendez-vous »).")
    from app.services import devis as service_devis  # (import ici : devis importe ce module)

    en_cours = service_devis.en_cours_du_client(db, compte.id)
    if en_cours is not None:  # audit du 14/11/2026
        raise ErreurRegle(f"Le devis {service_devis.numero(en_cours)} est accepté et pas encore payé : annulez-le ou "
                          "attendez la fin des travaux (page « Devis »), puis fermez votre compte.")
    # Lot 19.16 (RM-CLIENTS, « bloquée tant que quelque chose reste à régler ») : un paiement par carte encore en cours,
    # payé par ce compte ou pour ce prestataire, ni versé ni remboursé. Ex. 50 € payés lundi, versés mercredi.
    agences = list(db.scalars(select(Prestataire.id).where(Prestataire.compte_id == compte.id)))  # toutes ses agences
    if _paiement_en_cours(db, compte, agences) is not None:
        raise ErreurRegle("Un paiement par carte n'est pas encore terminé (versement au prestataire ou remboursement en "
                          "cours, 48 h environ) : réessayez dans quelques jours.")


def _paiement_en_cours(db: Session, compte: Compte, agences: list[int]) -> int | None:
    """Un paiement au statut « payé » (ni versé ni remboursé) d'un rendez-vous ou d'un devis où ce compte est client
    ou prestataire. Renvoie son numéro, ou None."""
    from app.modeles.devis import DemandeDevis, Devis
    from app.modeles.paiements import Paiement

    pro = agences or [-1]
    par_rdv = select(Paiement.id).join(RendezVous, RendezVous.id == Paiement.rendez_vous_id).where(
        Paiement.statut == "paye", or_(RendezVous.client_id == compte.id, RendezVous.prestataire_id.in_(pro)))
    par_devis = (select(Paiement.id).join(Devis, Devis.id == Paiement.devis_id)
                 .join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
                 .where(Paiement.statut == "paye", or_(DemandeDevis.client_id == compte.id, DemandeDevis.prestataire_id.in_(pro))))
    return db.scalar(par_rdv.limit(1)) or db.scalar(par_devis.limit(1))


def fermer(db: Session, compte: Compte, mot_de_passe: str, maintenant: datetime) -> None:
    if not mot_de_passe_correct(mot_de_passe, compte.mot_de_passe_hache):
        raise ErreurRegle("Mot de passe incorrect : votre compte n'a pas été fermé.", 403)
    _verifier_fermeture_possible(db, compte, maintenant)
    identifiant = compte.id
    _effacer_donnees_personnelles(db, compte, maintenant)
    journal.noter(db, auteur_id=identifiant, action="fermer_compte", table_cible="compte", ligne_id=identifiant, maintenant=maintenant)


# ---------- Comptes inactifs (tâche de fond, une fois par jour) ----------


def traiter_inactifs(db: Session, maintenant: datetime) -> tuple[int, int]:
    """1) Prévient par e-mail les comptes sans connexion depuis 3 ans ; 2) ferme ceux prévenus il y a 30 jours ou plus
    et toujours absents. Ex. dernière connexion le 10/01/2027 → mail le 10/01/2030 → fermé le 09/02/2030.
    Renvoie (prévenus, fermés)."""
    limite = maintenant - reglages.INACTIVITE_DUREE
    derniere = select(Compte).where(
        Compte.ferme_le.is_(None),
        # jamais connecté : on compte depuis l'inscription
        or_(Compte.derniere_connexion_le < limite, (Compte.derniere_connexion_le.is_(None)) & (Compte.cree_le < limite)),
    )
    # Lot 19.16 (décision de Raphael du 03/12/2026) : un compte qui a un profil prestataire, même en pause ou arrêté,
    # n'est jamais fermé automatiquement ; il n'est donc pas prévenu non plus. Seuls les comptes seulement clients le sont.
    derniere = derniere.where(~select(Prestataire.id).where(Prestataire.compte_id == Compte.id).exists())
    prevenus = fermes = 0
    for compte in db.scalars(derniere.where(Compte.inactivite_prevenue_le.is_(None))).all():
        date_fermeture = (maintenant + reglages.INACTIVITE_PREAVIS).astimezone(reglages.FUSEAU_AFFICHAGE)
        mails.envoyer_mail(
            compte.email,
            "rafals : votre compte sera fermé dans 30 jours",
            f"Bonjour {compte.prenom},\n\n"
            "Vous ne vous êtes pas connecté à rafals depuis 3 ans. Pour protéger vos données, votre compte sera fermé "
            f"le {date_fermeture:%d/%m/%Y} et vos informations personnelles effacées.\n\n"
            "Pour le garder, il suffit de vous connecter avant cette date.",
        )
        compte.inactivite_prevenue_le = maintenant
        journal.noter(db, auteur_id=None, action="prevenir_inactivite", table_cible="compte", ligne_id=compte.id, maintenant=maintenant)
        prevenus += 1
    for compte in db.scalars(derniere.where(Compte.inactivite_prevenue_le <= maintenant - reglages.INACTIVITE_PREAVIS)).all():
        try:
            _verifier_fermeture_possible(db, compte, maintenant)
        except ErreurRegle:
            continue  # ex. prestataire encore en activité, seul administrateur : on ne ferme pas automatiquement
        identifiant = compte.id
        _effacer_donnees_personnelles(db, compte, maintenant)
        journal.noter(db, auteur_id=None, action="fermer_compte_inactif", table_cible="compte", ligne_id=identifiant, maintenant=maintenant)
        fermes += 1
    return prevenus, fermes
