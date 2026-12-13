"""Profil prestataire. Règles : .doc/regles-metier/RM-PRESTATAIRES.md, RM-COMPTES.md (qui peut devenir prestataire),
date de fin d'un métier au lieu d'un bouton « supprimer »."""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.clients import Adresse
from app.modeles.comptes import Compte
from app.modeles.metiers import Metier
from app.modeles.prestataires import Commune, MetierSecondaire, PhotoPrestataire, Prestataire
from app.services import abonnements, avis, boite_notifications, droits, fichiers, journal, suspensions
from app.services import reglages_metier
from app.services import rendez_vous_communs as communs
from app.services import siret as service_siret
from app.services.erreurs import ErreurRegle
from app.services.messagerie import COORDONNEES


@dataclass
class Profil:
    """Ce que le prestataire remplit (création ou modification)."""

    nom_affiche: str
    metier_principal_id: int
    commune_id: int
    distance_km: int
    presentation: str | None = None
    siret: str | None = None
    metiers_secondaires: list[int] = field(default_factory=list)
    lieu: str = "chez_client"  # chez_client, chez_moi ou les_deux (RM-PRESTATAIRES § « Sans annonces »)


# ---------- SIRET ----------


LIEUX = ("chez_client", "chez_moi", "les_deux")

SIRET_NON_VALIDE = ("Ce SIRET n'est pas valide : il fait 14 chiffres, et le dernier sert de contrôle. "
                    "Recopiez-le depuis votre avis de situation INSEE ou vos factures.")


def normaliser_siret(texte: str | None) -> str | None:
    """« 912 345 678 00014 » → « 91234567800014 » ; vide → None."""
    chiffres = "".join(c for c in (texte or "") if not c.isspace())
    return chiffres or None


def siret_valide(siret: str) -> bool:
    """14 chiffres et la clé de contrôle (formule de Luhn), sauf La Poste (SIREN 356000000) dont la règle diffère."""
    if len(siret) != 14 or not siret.isdigit():
        return False
    if siret.startswith("356000000"):
        return sum(int(c) for c in siret) % 5 == 0
    total = 0
    for rang, chiffre in enumerate(reversed(siret)):
        valeur = int(chiffre) * (2 if rang % 2 else 1)
        total += valeur - 9 if valeur > 9 else valeur
    return total % 10 == 0


def _verifier_siret_libre(db: Session, siret: str | None, compte: Compte, sauf_id: int | None = None) -> None:
    """Un SIRET ne sert qu'à un seul profil en activité (audit du 14/11/2026), donc aussi qu'à une seule agence
    (lot 19.18 : un SIRET par établissement). Ex. refusé : le frère de Karim donne le SIRET de Karim ; Léa redonne le
    SIRET de Pessac pour son agence de Talence."""
    if siret is None:
        return
    autre = db.scalar(select(Prestataire.id).where(Prestataire.siret == siret, Prestataire.statut != "arrete",
                                                   *([Prestataire.id != sauf_id] if sauf_id is not None else [])).limit(1))
    if autre is not None:
        mien = db.get_one(Prestataire, autre).compte_id == compte.id
        raise ErreurRegle("Ce SIRET est déjà celui d'une autre de vos agences : chaque agence a son propre SIRET."
                          if mien else "Ce SIRET est déjà utilisé par un autre profil sur rafals. Si c'est une erreur, "
                          "contactez l'administrateur de rafals.")


def _controler_siret(siret: str | None, compte: Compte, maintenant: datetime) -> tuple[str, datetime | None, str | None]:
    """Renvoie (état du SIRET, date de vérification, société ou auto-entreprise). Un SIRET refusé par l'État n'est pas
    enregistré : la personne voit tout de suite la raison. Service de l'État en panne : « à vérifier » (nouvel essai plus tard)."""
    if siret is None:
        return "absent", None, None
    resultat = service_siret.verifier(siret, compte)
    if resultat.statut == "refuse":
        raise ErreurRegle(resultat.message)
    return resultat.statut, (maintenant if resultat.statut == "verifie" else None), resultat.forme


def noter_forme(db: Session, prestataire: Prestataire, forme: str | None, maintenant: datetime) -> None:
    """Enregistre « société » ou « auto-entreprise ». Une société qui n'a pas encore dit si elle facture la TVA reçoit
    une notification qui l'envoie à la question (« Mon activité »). Ex. « Plomberie Martin SARL » vérifiée → notification."""
    from app.services import notifications  # ici : évite une boucle d'imports
    avant = prestataire.forme_entreprise
    prestataire.forme_entreprise = forme
    if forme == "societe" and avant != "societe" and prestataire.tva_choisie_le is None:
        notifications.prevenir(db, prestataire.compte_id, "Votre société facture-t-elle la TVA ?",
                               "rafals a reconnu une société avec votre SIRET. Dites-nous si vous facturez la TVA : "
                               "vos devis et factures l'indiqueront.", "/mon-activite", maintenant)


def ajouter_siret(db: Session, compte: Compte, prestataire: Prestataire, siret: str, maintenant: datetime) -> Prestataire:
    """« J'ai déjà une entreprise » (demande de Raphael du 04/10/2026) : le SIRET est ajouté au profil, sans rien créer.
    Même contrôle que dans « Mon activité » : 14 chiffres, clé, puis vérification auprès de l'État."""
    if prestataire.statut == "arrete":
        raise ErreurRegle("Votre activité est arrêtée : ce profil ne peut plus être modifié.")
    if prestataire.siret:
        raise ErreurRegle(f"Votre profil a déjà un SIRET ({prestataire.siret}) : changez-le dans « Mon activité ».")
    propre = normaliser_siret(siret)
    if propre is None or not siret_valide(propre):
        raise ErreurRegle(SIRET_NON_VALIDE)
    _verifier_siret_libre(db, propre, compte, prestataire.id)
    prestataire.siret_statut, prestataire.siret_verifie_le, forme = _controler_siret(propre, compte, maintenant)
    prestataire.siret = propre
    noter_forme(db, prestataire, forme, maintenant)
    journal.noter(
        db, auteur_id=compte.id, action="ajouter_siret", table_cible="prestataire", ligne_id=prestataire.id,
        avant={"siret": None}, apres={"siret": propre, "siret_statut": prestataire.siret_statut}, maintenant=maintenant,
    )
    return prestataire


def reverifier_sirets_en_attente(db: Session, maintenant: datetime) -> int:
    """Nouvel essai pour les SIRET restés « à vérifier » (service de l'État en panne au moment de l'envoi).
    Lancé toutes les 30 minutes par le serveur. S'arrête au premier « toujours en panne ». Renvoie le nombre traité."""
    traites = 0
    for prestataire in db.scalars(select(Prestataire).where(Prestataire.siret_statut == "a_verifier")).all():
        compte = db.get_one(Compte, prestataire.compte_id)
        resultat = service_siret.verifier(prestataire.siret or "", compte)
        if resultat.statut == "a_verifier":
            break
        prestataire.siret_statut = resultat.statut
        prestataire.siret_verifie_le = maintenant if resultat.statut == "verifie" else None
        noter_forme(db, prestataire, resultat.forme, maintenant)
        journal.noter(
            db, auteur_id=None, action="reverifier_siret", table_cible="prestataire", ligne_id=prestataire.id,
            avant={"siret_statut": "a_verifier"}, apres={"siret_statut": resultat.statut, "message": resultat.message},
            maintenant=maintenant,
        )
        traites += 1
    return traites + completer_formes(db, maintenant)


def completer_formes(db: Session, maintenant: datetime, combien: int = 20) -> int:
    """Les SIRET vérifiés avant le 10/12/2026 n'ont pas leur forme (société ou auto-entreprise) : on la demande à
    l'État, 20 par passage (toutes les 30 minutes), sans charger le service. S'arrête si l'État ne répond pas."""
    traites = 0
    for prestataire in db.scalars(select(Prestataire).where(
            Prestataire.siret_statut == "verifie", Prestataire.siret.is_not(None),
            Prestataire.forme_entreprise.is_(None)).order_by(Prestataire.id).limit(combien)).all():
        forme = service_siret.forme_du_siret(prestataire.siret or "")
        if forme is None:
            break
        noter_forme(db, prestataire, forme, maintenant)
        traites += 1
    return traites


def valider_siret_a_la_main(db: Session, administrateur: Compte, prestataire_id: int, maintenant: datetime) -> Prestataire:
    """Par un administrateur, pour un cas particulier (ex. salarié qui n'est pas dirigeant, après avoir vu un justificatif)."""
    prestataire = db.get(Prestataire, prestataire_id)
    if prestataire is None:
        raise ErreurRegle("Ce prestataire n'existe pas.", 404)
    if prestataire.siret is None:
        raise ErreurRegle("Ce prestataire n'a pas indiqué de SIRET.")
    avant = prestataire.siret_statut
    prestataire.siret_statut = "verifie"
    prestataire.siret_verifie_le = maintenant
    noter_forme(db, prestataire, service_siret.forme_du_siret(prestataire.siret), maintenant)
    journal.noter(
        db, auteur_id=administrateur.id, action="valider_siret_a_la_main", table_cible="prestataire", ligne_id=prestataire.id,
        avant={"siret_statut": avant}, apres={"siret_statut": "verifie"}, maintenant=maintenant,
    )
    return prestataire


# ---------- Création et modification ----------


def agences_de(db: Session, compte: Compte) -> list[Prestataire]:
    """Toutes ses fiches de prestataire, une par agence (lot 19.18), la première créée d'abord."""
    return list(db.scalars(select(Prestataire).where(Prestataire.compte_id == compte.id).order_by(Prestataire.id)))


def profil_de(db: Session, compte: Compte) -> Prestataire | None:
    """Sa fiche de prestataire : l'agence qu'il gère en ce moment (« Je gère : Talence », lot 19.18), sinon la
    première. Un prestataire à une seule agence (presque tous) : sa fiche, comme avant."""
    agences = agences_de(db, compte)
    return next((p for p in agences if p.id == compte.agence_active_id), agences[0] if agences else None)


def aujourd_hui(maintenant: datetime) -> date:
    """Le jour en France (une date de fin « 15/11 » se lit à l'heure de Paris)."""
    return maintenant.astimezone(reglages.FUSEAU_AFFICHAGE).date()


def en_cours(fin_le: date | None, jour: date) -> bool:
    """Un métier est encore exercé le jour donné si sa date de fin n'est pas dépassée (fin le 15/11 → exercé le 15/11)."""
    return fin_le is None or fin_le >= jour


def lignes_secondaires(db: Session, prestataire: Prestataire) -> list[MetierSecondaire]:
    """Dans l'ordre où ils ont été ajoutés au profil."""
    return list(db.scalars(
        select(MetierSecondaire).where(MetierSecondaire.prestataire_id == prestataire.id).order_by(MetierSecondaire.id)
    ))


def metiers_secondaires(db: Session, prestataire: Prestataire, jour: date) -> list[int]:
    """Métiers secondaires encore exercés ce jour-là."""
    return [ligne.metier_id for ligne in lignes_secondaires(db, prestataire) if en_cours(ligne.fin_le, jour)]


def prix_du_metier(db: Session, prestataire: Prestataire, metier_id: int) -> int | None:
    """Le prix de l'heure d'un métier du prestataire, en centimes (ex. 4500 = 45,00 €) ; None s'il ne l'a pas donné."""
    if metier_id == prestataire.metier_principal_id:
        return prestataire.metier_principal_prix_centimes
    ligne = db.scalar(select(MetierSecondaire).where(
        MetierSecondaire.prestataire_id == prestataire.id, MetierSecondaire.metier_id == metier_id))
    return ligne.prix_centimes if ligne else None


def fixer_prix(db: Session, prestataire: Prestataire, metier_id: int, prix_centimes: int | None, maintenant: datetime) -> Prestataire:
    """« Mon profil › Mes métiers › [Changer le prix] » : le prix de l'heure d'un métier exercé, ou None pour l'effacer.
    Ex. Karim, Électricien : 4500 (45,00 € de l'heure)."""
    mini, maxi = reglages.PRIX_HEURE_CENTIMES
    if prix_centimes is not None and not mini <= prix_centimes <= maxi:
        raise ErreurRegle(f"Le prix de l'heure doit être entre {mini // 100:_} € et {maxi // 100:_} €.".replace("_", " "))
    from app.services import particuliers  # ici : particuliers dépend déjà de modules qui chargent celui-ci
    plafond = reglages.PARTICULIER_PRIX_MAX_CENTIMES
    if prix_centimes is not None and prix_centimes > plafond and particuliers.est_particulier(prestataire):
        # audit du 14/11/2026 (D5) : sans SIRET, une proposition est limitée à 100 €, le prix affiché aussi
        raise ErreurRegle(f"Sans SIRET, le prix de l'heure ne peut pas dépasser {plafond // 100} € : {particuliers.CREER}.")
    if metier_id == prestataire.metier_principal_id:
        avant = prestataire.metier_principal_prix_centimes
        prestataire.metier_principal_prix_centimes = prix_centimes
    else:
        jour = aujourd_hui(maintenant)
        ligne = next((l for l in lignes_secondaires(db, prestataire) if l.metier_id == metier_id and en_cours(l.fin_le, jour)), None)
        if ligne is None:
            raise ErreurRegle("Ce métier n'est pas dans votre profil.", 404)
        avant = ligne.prix_centimes
        ligne.prix_centimes = prix_centimes
    journal.noter(
        db, auteur_id=prestataire.compte_id, action="fixer_prix_heure", table_cible="prestataire", ligne_id=prestataire.id,
        avant={"metier_id": metier_id, "prix_centimes": avant}, apres={"metier_id": metier_id, "prix_centimes": prix_centimes},
        maintenant=maintenant,
    )
    db.flush()
    return prestataire


def metiers_exerces(db: Session, prestataire: Prestataire, jour: date) -> list[int]:
    """Métier principal (s'il n'est pas arrêté) puis métiers secondaires exercés ce jour-là : ceux où il peut publier."""
    principal = [prestataire.metier_principal_id] if en_cours(prestataire.metier_principal_fin_le, jour) else []
    return principal + metiers_secondaires(db, prestataire, jour)


def _verifier(db: Session, profil: Profil, compte: Compte, deja: set[int] | None = None) -> Profil:
    """deja : les métiers déjà dans son profil. Un métier désactivé depuis par l'administrateur y reste permis
    (sinon il ne pourrait plus rien modifier, audit du 14/11/2026)."""
    deja = deja or set()
    nom = " ".join(profil.nom_affiche.split())
    mini, maxi = reglages.PRESTATAIRE_NOM_LONGUEUR
    if not mini <= len(nom) <= maxi:
        raise ErreurRegle(f"Le nom affiché doit faire entre {mini} et {maxi} caractères (ex. « Julie Martin — Ménage »).")
    presentation = (profil.presentation or "").strip() or None
    if presentation and len(presentation) > reglages.PRESTATAIRE_PRESENTATION_MAX:
        raise ErreurRegle(f"La présentation doit faire au plus {reglages.PRESTATAIRE_PRESENTATION_MAX} caractères.")
    # Même filtre que les demandes : ni téléphone, ni mail, ni mot interdit dans ce que tout le monde lit (audit du 14/11/2026)
    public = f"{nom} {presentation or ''}"
    if COORDONNEES.search(public):
        raise ErreurRegle("Ne mettez ni téléphone ni adresse e-mail dans votre nom ou votre présentation : "
                          "vos clients les reçoivent après la réservation.")
    if avis.mot_interdit_dans(db, public):
        raise ErreurRegle("Votre nom ou votre présentation contient un mot interdit : reformulez, s'il vous plaît.")
    principal = db.get(Metier, profil.metier_principal_id)
    if principal is None or not (principal.est_active or principal.id in deja):
        raise ErreurRegle("Choisissez votre métier principal dans la liste.")
    if db.get(Commune, profil.commune_id) is None:
        raise ErreurRegle("Choisissez votre ville dans la liste.")
    if not 1 <= profil.distance_km <= reglages.PRESTATAIRE_DISTANCE_MAX_KM:
        raise ErreurRegle(f"La distance doit être comprise entre 1 et {reglages.PRESTATAIRE_DISTANCE_MAX_KM} km.")

    secondaires = list(dict.fromkeys(profil.metiers_secondaires))  # sans doublon, dans l'ordre choisi
    if profil.metier_principal_id in secondaires:
        raise ErreurRegle("Votre métier principal ne peut pas être aussi un métier secondaire.")
    if len(secondaires) > reglages.PRESTATAIRE_METIERS_SECONDAIRES_MAX:
        raise ErreurRegle(f"Au plus {reglages.PRESTATAIRE_METIERS_SECONDAIRES_MAX} métiers secondaires.")
    for metier_id in secondaires:
        metier = db.get(Metier, metier_id)
        if metier is None or not (metier.est_active or metier.id in deja):
            raise ErreurRegle("Un des métiers secondaires n'existe plus : choisissez-le à nouveau.")

    siret = normaliser_siret(profil.siret)
    if siret is not None and not siret_valide(siret):
        raise ErreurRegle(SIRET_NON_VALIDE)
    if profil.lieu not in LIEUX:
        raise ErreurRegle("Dites où ont lieu vos services : chez le client, chez vous, ou les deux.")
    if profil.lieu != "chez_client" and db.scalar(select(exists().where(Adresse.compte_id == compte.id))) is not True:
        raise ErreurRegle("Vos clients viennent chez vous : indiquez d'abord votre adresse dans « Mon adresse ».")
    return Profil(nom, profil.metier_principal_id, profil.commune_id, profil.distance_km, presentation, siret, secondaires, profil.lieu)


def _nom_metier(db: Session, metier_id: int) -> str:
    return db.get_one(Metier, metier_id).nom


def _mettre_a_jour_metiers(
    db: Session, prestataire: Prestataire, ancien_principal: int | None, voulus: list[int], jour: date
) -> None:
    """Applique les métiers choisis dans le formulaire du profil :
    - un métier arrêté (date de fin passée) remis dans la liste reprend (ex. Karim remet Chauffagiste en mars) ;
    - un métier arrêté absent de la liste reste arrêté ;
    - un métier exercé retiré de la liste quitte le profil (ses rendez-vous déjà pris restent).
    À appeler AVANT de changer prestataire.metier_principal_id."""
    nouveau_principal = prestataire.metier_principal_id
    lignes = {ligne.metier_id: ligne for ligne in lignes_secondaires(db, prestataire)} if prestataire.id else {}
    principal_change = ancien_principal is not None and ancien_principal != nouveau_principal
    # Le prix de l'heure suit son métier (schema_v35) : ex. Plombier devient principal avec ses 50 €
    prix_lignes = {metier_id: ligne.prix_centimes for metier_id, ligne in lignes.items()}
    ancien_prix = prestataire.metier_principal_prix_centimes

    if (principal_change and ancien_principal not in voulus
            and not en_cours(prestataire.metier_principal_fin_le, jour)):
        # Métier principal déjà arrêté (ex. Léa) : il reste dans le profil comme métier arrêté
        db.add(MetierSecondaire(prestataire_id=prestataire.id, metier_id=ancien_principal, fin_le=prestataire.metier_principal_fin_le,
                                prix_centimes=ancien_prix))
    if principal_change:
        prestataire.metier_principal_prix_centimes = prix_lignes.get(nouveau_principal)
        prestataire.metier_principal_fin_le = None
        prestataire.metier_principal_suivant_id = None

    for metier_id, ligne in lignes.items():
        if metier_id == nouveau_principal:
            db.delete(ligne)  # devient le métier principal
        elif metier_id in voulus:
            if not en_cours(ligne.fin_le, jour):
                ligne.fin_le = None  # reprise d'un métier arrêté
        elif en_cours(ligne.fin_le, jour):
            db.delete(ligne)  # métier retiré du profil
    db.flush()
    for metier_id in voulus:
        if metier_id not in lignes:
            prix = ancien_prix if principal_change and metier_id == ancien_principal else None
            db.add(MetierSecondaire(prestataire_id=prestataire.id, metier_id=metier_id, prix_centimes=prix))
    if prestataire.metier_principal_suivant_id is not None and prestataire.metier_principal_suivant_id not in voulus:
        prestataire.metier_principal_suivant_id = None
    db.flush()


def _etat(prestataire: Prestataire, secondaires: list[int]) -> dict:
    return {
        "nom_affiche": prestataire.nom_affiche,
        "metier_principal_id": prestataire.metier_principal_id,
        "metiers_secondaires": secondaires,
        "commune_id": prestataire.commune_id,
        "distance_km": prestataire.distance_km,
        "lieu": prestataire.lieu,
        "siret": prestataire.siret,
        "statut": prestataire.statut,
    }


def devenir_prestataire(db: Session, compte: Compte, profil: Profil, maintenant: datetime) -> Prestataire:
    """« Proposer mes services ». Conditions (RM-COMPTES) : adresse vérifiée ; 16 ans ou plus ; accord des parents accepté avant 18 ans."""
    if compte.email_verifie_le is None:
        raise ErreurRegle("Vérifiez d'abord votre adresse e-mail (lien reçu par e-mail), puis revenez proposer vos services.", 403)
    suspensions.exiger_libre(db, compte.id)  # compte suspendu (lot 19.13)
    droits.exiger_age_prestataire(compte, maintenant)  # moins de 16 ans : refusé, même avec l'accord des parents (11/12/2026)
    if not droits.peut_reserver_ou_publier(db, compte, maintenant):
        raise ErreurRegle("Il faut d'abord que l'accord de tes parents soit accepté (voir « Mon profil › Mon compte »).", 403)
    if profil_de(db, compte) is not None:
        raise ErreurRegle("Vous proposez déjà vos services : modifiez votre profil de prestataire.", 409)

    p = _verifier(db, profil, compte)
    _verifier_siret_libre(db, p.siret, compte)
    siret_statut, siret_verifie_le, forme = _controler_siret(p.siret, compte, maintenant)
    prestataire = Prestataire(
        compte_id=compte.id,
        metier_principal_id=p.metier_principal_id,
        commune_id=p.commune_id,
        nom_affiche=p.nom_affiche,
        presentation=p.presentation,
        distance_km=p.distance_km,
        lieu=p.lieu,
        siret=p.siret,
        siret_statut=siret_statut,
        # Réservation directe : « Sur demande » au départ, comme les prestataires d'avant le 26/11/2026 (schema_v37) ;
        # il passe en « ⚡ Immédiat » s'il le choisit dans « Mon agenda › Réglages »
        confirmation_automatique=False,
        siret_verifie_le=siret_verifie_le,
        statut="actif",
        statut_change_le=maintenant,
        cree_le=maintenant,
    )
    # Réglages de l'agenda conseillés pour son métier principal (ex. coiffeur : toutes les 15 min, sans pause)
    reglages_metier.appliquer(prestataire, reglages_metier.conseil_du_metier(db, p.metier_principal_id)[1])
    db.add(prestataire)
    db.flush()
    noter_forme(db, prestataire, forme, maintenant)
    _mettre_a_jour_metiers(db, prestataire, None, p.metiers_secondaires, aujourd_hui(maintenant))
    journal.noter(
        db, auteur_id=compte.id, action="devenir_prestataire", table_cible="prestataire", ligne_id=prestataire.id,
        apres=_etat(prestataire, p.metiers_secondaires), maintenant=maintenant,
    )
    return prestataire


def modifier_profil(db: Session, prestataire: Prestataire, profil: Profil, maintenant: datetime) -> Prestataire:
    if prestataire.statut == "arrete":
        raise ErreurRegle("Votre activité est arrêtée : ce profil ne peut plus être modifié.")
    jour = aujourd_hui(maintenant)
    avant = _etat(prestataire, metiers_secondaires(db, prestataire, jour))
    exerces_avant = metiers_exerces(db, prestataire, jour)
    compte = db.get_one(Compte, prestataire.compte_id)
    deja = {prestataire.metier_principal_id, *(ligne.metier_id for ligne in lignes_secondaires(db, prestataire))}
    p = _verifier(db, profil, compte, deja)
    if p.siret != prestataire.siret:
        _verifier_siret_libre(db, p.siret, compte, prestataire.id)
        # Un SIRET nouveau ou changé est vérifié tout de suite auprès de l'État ; le retirer = « absent »
        prestataire.siret_statut, prestataire.siret_verifie_le, forme = _controler_siret(p.siret, compte, maintenant)
        prestataire.siret = p.siret
        noter_forme(db, prestataire, forme, maintenant)
    prestataire.nom_affiche = p.nom_affiche
    prestataire.presentation = p.presentation
    ancien_principal = prestataire.metier_principal_id
    prestataire.metier_principal_id = p.metier_principal_id
    _mettre_a_jour_metiers(db, prestataire, ancien_principal, p.metiers_secondaires, jour)
    prestataire.commune_id = p.commune_id
    prestataire.distance_km = p.distance_km
    prestataire.lieu = p.lieu
    journal.noter(
        db, auteur_id=prestataire.compte_id, action="modifier_profil_prestataire", table_cible="prestataire",
        ligne_id=prestataire.id, avant=avant, apres=_etat(prestataire, p.metiers_secondaires), maintenant=maintenant,
    )
    # Ex. Karim ajoute Chauffagiste : ses abonnés qui l'ont choisi sont prévenus
    abonnements.nouveaux_metiers(db, prestataire, [m for m in metiers_exerces(db, prestataire, jour) if m not in exerces_avant],
                                 maintenant)
    return prestataire


def deposer_photo(
    db: Session, compte: Compte, prestataire: Prestataire, *, nom_fichier: str, type_mime: str, contenu: bytes, maintenant: datetime
) -> Prestataire:
    if prestataire.statut == "arrete":
        raise ErreurRegle("Votre activité est arrêtée : ce profil ne peut plus être modifié.")
    fichiers.verifier(
        contenu, type_mime, types_acceptes=reglages.PHOTO_TYPES_ACCEPTES, taille_max_octets=reglages.PHOTO_TAILLE_MAX_OCTETS
    )
    fichier = fichiers.enregistrer(db, compte, nom_fichier=nom_fichier, type_mime=type_mime, contenu=contenu, maintenant=maintenant, photo=True)
    ancienne = prestataire.photo_id
    prestataire.photo_id = fichier.id
    journal.noter(
        db, auteur_id=compte.id, action="changer_photo_prestataire", table_cible="prestataire", ligne_id=prestataire.id,
        avant={"photo_id": ancienne}, apres={"photo_id": fichier.id}, maintenant=maintenant,
    )
    return prestataire


# ---------- Photos de son travail (10 au plus, la n° 1 montrée en premier ; RM-PRESTATAIRES § « Sans annonces ») ----------


def photos_de(db: Session, prestataire_id: int) -> list[PhotoPrestataire]:
    return list(db.scalars(
        select(PhotoPrestataire).where(PhotoPrestataire.prestataire_id == prestataire_id).order_by(PhotoPrestataire.ordre)
    ))


def ajouter_photo_travail(
    db: Session, compte: Compte, prestataire: Prestataire, *, nom_fichier: str, type_mime: str, contenu: bytes, maintenant: datetime
) -> PhotoPrestataire:
    """Ex. Karim ajoute la photo d'une salle de bain refaite : elle prend le rang suivant (la 3e photo = n° 3)."""
    if prestataire.statut == "arrete":
        raise ErreurRegle("Votre activité est arrêtée : ce profil ne peut plus être modifié.")
    deja = photos_de(db, prestataire.id)
    if len(deja) >= reglages.PRESTATAIRE_PHOTOS_MAX:
        raise ErreurRegle(f"Au plus {reglages.PRESTATAIRE_PHOTOS_MAX} photos sur votre profil : retirez-en une d'abord.")
    fichiers.verifier(
        contenu, type_mime, types_acceptes=reglages.PHOTO_TYPES_ACCEPTES, taille_max_octets=reglages.PHOTO_TAILLE_MAX_OCTETS
    )
    fichier = fichiers.enregistrer(db, compte, nom_fichier=nom_fichier, type_mime=type_mime, contenu=contenu, maintenant=maintenant, photo=True)
    photo = PhotoPrestataire(prestataire_id=prestataire.id, fichier_id=fichier.id, ordre=len(deja) + 1)
    db.add(photo)
    db.flush()
    journal.noter(
        db, auteur_id=compte.id, action="ajouter_photo_travail", table_cible="prestataire", ligne_id=prestataire.id,
        apres={"fichier_id": fichier.id, "ordre": photo.ordre}, maintenant=maintenant,
    )
    return photo


def retirer_photo_travail(db: Session, prestataire: Prestataire, ordre: int, maintenant: datetime) -> None:
    """Les photos suivantes remontent d'un rang (ex. on retire la n° 2 : la n° 3 devient la n° 2).
    Le fichier reste rangé (comme l'ancienne photo d'un profil)."""
    if prestataire.statut == "arrete":
        raise ErreurRegle("Votre activité est arrêtée : ce profil ne peut plus être modifié.")
    photos = photos_de(db, prestataire.id)
    photo = next((p for p in photos if p.ordre == ordre), None)
    if photo is None:
        raise ErreurRegle("Cette photo n'existe pas.", 404)
    db.delete(photo)
    db.flush()
    for suivante in photos:
        if suivante.ordre > ordre:
            suivante.ordre -= 1
            db.flush()  # un rang à la fois : deux photos n'ont jamais le même numéro
    journal.noter(
        db, auteur_id=prestataire.compte_id, action="retirer_photo_travail", table_cible="prestataire", ligne_id=prestataire.id,
        avant={"fichier_id": photo.fichier_id, "ordre": ordre}, maintenant=maintenant,
    )


# ---------- Date de fin d'un métier (RM-PRESTATAIRES § « Arrêter un métier ») ----------


def _texte(etat: dict) -> dict:
    return {cle: str(valeur) if isinstance(valeur, date) else valeur for cle, valeur in etat.items()}


def fixer_fin_metier(
    db: Session, prestataire: Prestataire, metier_id: int, fin_le: date | None, suivant_id: int | None, maintenant: datetime
) -> Prestataire:
    """Met (ou enlève, fin_le vide) la date de fin d'un métier du profil.
    Métier principal : après sa date de fin, un métier secondaire devient principal tout seul ; s'il y en a plusieurs,
    celui choisi (suivant_id), sinon le 1er ajouté. Sans métier secondaire : le profil reste affiché.
    Enlever la date de fin d'un métier arrêté = le reprendre. (Annulation des rendez-vous après la date : niveau 4.)"""
    if prestataire.statut == "arrete":
        raise ErreurRegle("Votre activité est arrêtée : ce profil ne peut plus être modifié.")
    jour = aujourd_hui(maintenant)
    if fin_le is not None and fin_le < jour:
        raise ErreurRegle("La date de fin ne peut pas être déjà passée.")
    lignes = lignes_secondaires(db, prestataire)

    if metier_id == prestataire.metier_principal_id:
        avant = {"fin_le": prestataire.metier_principal_fin_le, "suivant_id": prestataire.metier_principal_suivant_id}
        suivant = None
        if fin_le is not None:
            # Candidats : métiers secondaires encore exercés le lendemain de la date de fin
            candidats = [ligne.metier_id for ligne in lignes if en_cours(ligne.fin_le, fin_le + timedelta(days=1))]
            if suivant_id is not None and suivant_id not in candidats:
                raise ErreurRegle("Choisissez, parmi vos métiers secondaires, celui qui deviendra principal.")
            suivant = suivant_id if suivant_id is not None else (candidats[0] if candidats else None)
        prestataire.metier_principal_fin_le = fin_le
        prestataire.metier_principal_suivant_id = suivant
        apres = {"fin_le": fin_le, "suivant_id": suivant}
    else:
        ligne = next((ligne for ligne in lignes if ligne.metier_id == metier_id), None)
        if ligne is None:
            raise ErreurRegle("Ce métier n'est pas dans votre profil.", 404)
        reprise = fin_le is None and not en_cours(ligne.fin_le, jour)
        if reprise and len(metiers_secondaires(db, prestataire, jour)) >= reglages.PRESTATAIRE_METIERS_SECONDAIRES_MAX:
            raise ErreurRegle(f"Au plus {reglages.PRESTATAIRE_METIERS_SECONDAIRES_MAX} métiers secondaires.")
        avant = {"fin_le": ligne.fin_le}
        ligne.fin_le = fin_le
        if fin_le is not None and prestataire.metier_principal_suivant_id == metier_id:
            prestataire.metier_principal_suivant_id = None
        apres = {"fin_le": fin_le}
    if fin_le is not None:
        # Les rendez-vous de ce métier après la date de fin sont annulés
        lendemain = datetime.combine(fin_le + timedelta(days=1), datetime.min.time(), tzinfo=reglages.FUSEAU_AFFICHAGE)
        for rdv in communs.actifs_a_venir(db, prestataire, maintenant):
            if rdv.debut >= lendemain and rdv.metier_id == metier_id:
                communs.annuler_par_rafals(db, rdv, "Le prestataire n'exerce plus ce métier à cette date.",
                                           prestataire.compte_id, maintenant)
    journal.noter(
        db, auteur_id=prestataire.compte_id, action="fixer_fin_metier", table_cible="prestataire", ligne_id=prestataire.id,
        avant={"metier_id": metier_id, **_texte(avant)}, apres={"metier_id": metier_id, **_texte(apres)},
        maintenant=maintenant,
    )
    return prestataire


def appliquer_fins_de_metier(db: Session, maintenant: datetime) -> int:
    """Lancé toutes les heures. Métier principal dont la date de fin est passée : un métier secondaire encore exercé
    devient principal (celui choisi, sinon le 1er ajouté) ; l'ancien reste dans le profil comme métier arrêté.
    Renvoie le nombre de métiers principaux remplacés."""
    jour = aujourd_hui(maintenant)
    traites = 0
    requete = select(Prestataire).where(Prestataire.metier_principal_fin_le < jour, Prestataire.statut != "arrete")
    for prestataire in db.scalars(requete).all():
        actives = [ligne for ligne in lignes_secondaires(db, prestataire) if en_cours(ligne.fin_le, jour)]
        choix = next((ligne for ligne in actives if ligne.metier_id == prestataire.metier_principal_suivant_id), None)
        choix = choix or (actives[0] if actives else None)
        if choix is None:
            continue  # seul métier arrêté (ex. Léa) : le profil reste affiché
        ancien, fin, nouveau = prestataire.metier_principal_id, prestataire.metier_principal_fin_le, choix.metier_id
        ancien_prix, nouveau_prix = prestataire.metier_principal_prix_centimes, choix.prix_centimes
        db.delete(choix)
        db.flush()
        db.add(MetierSecondaire(prestataire_id=prestataire.id, metier_id=ancien, fin_le=fin, prix_centimes=ancien_prix))
        prestataire.metier_principal_prix_centimes = nouveau_prix
        prestataire.metier_principal_id = nouveau
        prestataire.metier_principal_fin_le = None
        prestataire.metier_principal_suivant_id = None
        journal.noter(
            db, auteur_id=None, action="changer_metier_principal_apres_fin", table_cible="prestataire",
            ligne_id=prestataire.id, avant={"metier_principal_id": ancien}, apres={"metier_principal_id": nouveau},
            maintenant=maintenant,
        )
        traites += 1
    return traites


# ---------- Statut : pause, arrêt (par le prestataire), blocage (par l'administrateur) ----------

_TRANSITIONS_PRESTATAIRE = {
    # action : (statuts de départ permis, statut d'arrivée)
    "pause": ({"actif"}, "en_pause"),
    "reprendre": ({"en_pause"}, "actif"),
    "arreter": ({"actif", "en_pause"}, "arrete"),
}


def _changer_statut(db: Session, prestataire: Prestataire, nouveau: str, auteur_id: int, action: str, maintenant: datetime) -> None:
    ancien = prestataire.statut
    prestataire.statut = nouveau
    prestataire.statut_change_le = maintenant
    journal.noter(
        db, auteur_id=auteur_id, action=action, table_cible="prestataire", ligne_id=prestataire.id,
        avant={"statut": ancien}, apres={"statut": nouveau}, maintenant=maintenant,
    )


def changer_statut(db: Session, prestataire: Prestataire, action: str, maintenant: datetime) -> Prestataire:
    """Par le prestataire lui-même : « pause », « reprendre » ou « arreter » (définitif)."""
    if action not in _TRANSITIONS_PRESTATAIRE:
        raise ErreurRegle("Action inconnue.")
    if prestataire.statut == "bloque":
        raise ErreurRegle("Votre profil est bloqué par l'administrateur de rafals : contactez-le.", 403)
    if prestataire.statut == "arrete":
        raise ErreurRegle("Votre activité est arrêtée : ce profil ne peut plus être modifié.")
    if action == "arreter" and communs.actifs_a_venir(db, prestataire, maintenant):
        raise ErreurRegle("Vous avez des rendez-vous à venir : annulez-les d'abord (« Mon agenda › Rendez-vous »), "
                          "puis arrêtez votre activité.")
    if action == "arreter":
        from app.services import devis as service_devis  # (import ici : devis importe ce module)

        en_cours = service_devis.en_cours_du_prestataire(db, prestataire.id)
        if en_cours is not None:
            raise ErreurRegle(f"Le devis {service_devis.numero(en_cours)} est accepté et pas encore terminé ou payé : "
                              "terminez-le ou annulez-le (« Devis »), puis arrêtez votre activité.")
    departs, arrivee = _TRANSITIONS_PRESTATAIRE[action]
    if prestataire.statut not in departs:
        messages = {"pause": "Votre profil est déjà en pause.", "reprendre": "Votre profil est déjà actif."}
        raise ErreurRegle(messages.get(action, "Ce changement n'est pas possible."))
    _changer_statut(db, prestataire, arrivee, prestataire.compte_id, f"prestataire_{action}", maintenant)
    if action == "reprendre":  # fin d'une pause : les abonnés qui l'ont choisi sont prévenus
        abonnements.retour(db, prestataire, maintenant, maintenant)
    return prestataire


def bloquer(db: Session, administrateur: Compte, prestataire_id: int, *, bloque: bool, maintenant: datetime) -> Prestataire:
    """Par un administrateur. Bloquer annule ses rendez-vous à venir (clients prévenus) ; débloquer remet le profil actif."""
    prestataire = db.get(Prestataire, prestataire_id)
    if prestataire is None:
        raise ErreurRegle("Ce prestataire n'existe pas.", 404)
    if prestataire.statut == "arrete":
        raise ErreurRegle("Ce prestataire a arrêté son activité : il ne peut être ni bloqué ni débloqué.")
    if bloque and prestataire.statut != "bloque":
        _changer_statut(db, prestataire, "bloque", administrateur.id, "bloquer_prestataire", maintenant)
        # RM-PRESTATAIRES : ses rendez-vous à venir sont annulés et les clients prévenus
        for rdv in communs.actifs_a_venir(db, prestataire, maintenant):
            communs.annuler_par_rafals(db, rdv, "Ce prestataire n'est plus disponible sur rafals.", administrateur.id, maintenant)
            boite_notifications.rendez_vous_annule(db, rdv, maintenant)  # onglet « Notifications » (lot 19.3)
    elif not bloque and prestataire.statut == "bloque":
        _changer_statut(db, prestataire, "actif", administrateur.id, "debloquer_prestataire", maintenant)
    return prestataire


# ---------- Coordonnées publiques (lot 19.15, RM-PRESTATAIRES.md § « Coordonnées publiques du prestataire ») ----------


def coordonnees_publiques(db: Session, prestataire: Prestataire) -> tuple[str | None, str | None]:
    """(téléphone, e-mail) montrés sur sa page publique : seulement ce qu'il a choisi d'afficher, rien sinon.
    Ex. Karim a coché le téléphone seulement → (« 0612345678 », None)."""
    compte = db.get_one(Compte, prestataire.compte_id)
    return (compte.telephone if prestataire.montrer_telephone and compte.telephone else None,
            compte.email if prestataire.montrer_email and compte.ferme_le is None else None)


def regler_coordonnees(db: Session, prestataire: Prestataire, *, telephone: bool, email: bool, maintenant: datetime) -> None:
    """Les deux cases de « Paramètres › Mes coordonnées ». Sans numéro dans « Mes informations », pas de téléphone."""
    if telephone and not db.get_one(Compte, prestataire.compte_id).telephone:
        raise ErreurRegle("Ajoutez d'abord votre numéro de téléphone dans « Mon profil › Mon compte › Mes informations ».")
    avant = {"montrer_telephone": prestataire.montrer_telephone, "montrer_email": prestataire.montrer_email}
    prestataire.montrer_telephone, prestataire.montrer_email = telephone, email
    journal.noter(db, auteur_id=prestataire.compte_id, action="regler_coordonnees_publiques", table_cible="prestataire",
                  ligne_id=prestataire.id, avant=avant,
                  apres={"montrer_telephone": telephone, "montrer_email": email}, maintenant=maintenant)
