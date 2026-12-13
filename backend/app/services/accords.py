"""Accord des parents pour les comptes de moins de 18 ans : fichier vérifié par un administrateur, ou signé en ligne
par le parent (11/12/2026). Règles : RM-COMPTES.md (âge minimum)."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config, reglages
from app.modeles.comptes import Compte
from app.modeles.fichiers import AccordParental
from app.services import fichiers, journal, mails
from app.services.comptes import MAIL, age_le, normaliser_email
from app.services.droits import accord_parental_necessaire
from app.services.erreurs import ErreurRegle
from app.services.securite import hacher_jeton, nouveau_jeton


def dernier_accord(db: Session, compte: Compte) -> AccordParental | None:
    return db.scalar(
        select(AccordParental).where(AccordParental.compte_id == compte.id).order_by(AccordParental.id.desc()).limit(1)
    )


def deposer_accord(
    db: Session, compte: Compte, *, nom_fichier: str, type_mime: str, contenu: bytes, maintenant: datetime
) -> AccordParental:
    if not accord_parental_necessaire(compte, maintenant):
        raise ErreurRegle(f"Vous avez {reglages.AGE_MAJORITE} ans ou plus : aucun accord des parents n'est nécessaire.")
    precedent = dernier_accord(db, compte)
    if precedent is not None and precedent.statut == "accepte":
        raise ErreurRegle("L'accord de vos parents est déjà accepté.")
    if precedent is not None and precedent.statut == "en_attente":
        raise ErreurRegle("Un accord attend déjà la décision de l'administrateur.")

    fichiers.verifier(
        contenu, type_mime,
        types_acceptes=set(reglages.ACCORD_TYPES_ACCEPTES), taille_max_octets=reglages.ACCORD_TAILLE_MAX_OCTETS,
    )
    fichier = fichiers.enregistrer(db, compte, nom_fichier=nom_fichier, type_mime=type_mime, contenu=contenu, maintenant=maintenant)
    accord = AccordParental(compte_id=compte.id, fichier_id=fichier.id, statut="en_attente", depose_le=maintenant)
    db.add(accord)
    db.flush()
    journal.noter(
        db,
        auteur_id=compte.id,
        action="deposer_accord_parental",
        table_cible="accord_parental",
        ligne_id=accord.id,
        apres={"statut": "en_attente", "fichier": fichier.nom_origine},
        maintenant=maintenant,
    )
    return accord


def decider_accord(
    db: Session, administrateur: Compte, accord_id: int, *, accepte: bool, motif_refus: str | None, maintenant: datetime
) -> AccordParental:
    accord = db.get(AccordParental, accord_id)
    if accord is None:
        raise ErreurRegle("Cet accord n'existe pas.", 404)
    if accord.statut != "en_attente":
        raise ErreurRegle("Cet accord a déjà été décidé.")
    motif = (motif_refus or "").strip()
    if not accepte and not motif:
        raise ErreurRegle("Indiquez le motif du refus (ex. « Signature illisible »).")

    accord.statut = "accepte" if accepte else "refuse"
    accord.decide_par_id = administrateur.id
    accord.decide_le = maintenant
    accord.motif_refus = None if accepte else motif
    journal.noter(
        db,
        auteur_id=administrateur.id,
        action="decider_accord_parental",
        table_cible="accord_parental",
        ligne_id=accord.id,
        avant={"statut": "en_attente"},
        apres={"statut": accord.statut, "motif_refus": accord.motif_refus},
        maintenant=maintenant,
    )
    return accord


# ---------- Accord signé en ligne par le parent (décision de Raphael du 11/12/2026, schema_v57) ----------
# Noé, 14 ans, donne l'adresse de sa mère ; elle reçoit un lien, lit l'autorisation, écrit « Sophie Martin », choisit
# « Mère », coche la case et clique [Je donne mon accord] : accepté tout de suite, sans administrateur.

LIENS_PARENT = {"pere": "Père", "mere": "Mère", "tuteur": "Tuteur légal"}


def demander_au_parent(db: Session, compte: Compte, email_parent: str, maintenant: datetime) -> AccordParental:
    """Envoie (ou renvoie) le lien de signature au parent. Un nouvel envoi remplace le lien d'avant."""
    if not accord_parental_necessaire(compte, maintenant):
        raise ErreurRegle(f"Vous avez {reglages.AGE_MAJORITE} ans ou plus : aucun accord des parents n'est nécessaire.")
    if compte.email_verifie_le is None:
        raise ErreurRegle("Vérifie d'abord ta propre adresse e-mail (lien reçu à l'inscription).", 403)
    adresse = normaliser_email(email_parent)
    if not MAIL.match(adresse):
        raise ErreurRegle("Écris l'adresse e-mail complète de ton parent, ex. sophie.martin@gmail.com.")
    if adresse == normaliser_email(compte.email):
        raise ErreurRegle("C'est ta propre adresse : écris celle de ton père, de ta mère ou de ton tuteur.")
    precedent = dernier_accord(db, compte)
    if precedent is not None and precedent.statut == "accepte":
        raise ErreurRegle("L'accord de tes parents est déjà donné.")
    if precedent is not None and precedent.statut == "en_attente" and precedent.fichier_id is not None:
        raise ErreurRegle("Un accord attend déjà la décision de l'administrateur.")
    clair, hache = nouveau_jeton()
    if precedent is not None and precedent.statut == "en_attente":
        accord = precedent  # renvoi, ou autre adresse : l'ancien lien ne marche plus
        accord.email_parent, accord.jeton_hache = adresse, hache
        accord.jeton_expire_le, accord.depose_le = maintenant + reglages.ACCORD_LIEN_DUREE, maintenant
    else:
        accord = AccordParental(compte_id=compte.id, statut="en_attente", depose_le=maintenant, email_parent=adresse,
                                jeton_hache=hache, jeton_expire_le=maintenant + reglages.ACCORD_LIEN_DUREE)
        db.add(accord)
    db.flush()
    age = age_le(compte.date_naissance, maintenant.date()) if compte.date_naissance else None
    mails.envoyer_mail(
        adresse,
        f"rafals : {compte.prenom} vous demande votre accord",
        f"Bonjour,\n\n"
        f"{compte.prenom} {compte.nom}{f' ({age} ans)' if age is not None else ''} a créé un compte sur rafals, un site pour "
        "trouver des prestataires près de chez soi (ménage, cours, jardinage…) et prendre rendez-vous avec eux.\n\n"
        f"Comme {compte.prenom} est mineur, rafals a besoin de votre accord. Pour le lire et le donner (ou le refuser), "
        "cliquez sur ce lien :\n"
        f"{config.ADRESSE_SITE}/autorisation-parentale?jeton={clair}\n\n"
        f"Ce lien est valable {reglages.ACCORD_LIEN_DUREE.days} jours. Si vous ne connaissez pas {compte.prenom}, "
        "ignorez cet e-mail : rien ne sera autorisé.",
    )
    journal.noter(db, auteur_id=compte.id, action="demander_accord_parent", table_cible="accord_parental",
                  ligne_id=accord.id, apres={"statut": "en_attente", "email_parent": adresse}, maintenant=maintenant)
    return accord


def accord_du_lien(db: Session, jeton: str, maintenant: datetime) -> tuple[AccordParental, Compte]:
    accord = db.scalar(select(AccordParental).where(AccordParental.jeton_hache == hacher_jeton(jeton)))
    if accord is None:
        raise ErreurRegle("Ce lien n'est pas valide. Vérifiez que vous avez copié toute l'adresse.", 404)
    if accord.statut != "en_attente":
        deja = "donné" if accord.statut == "accepte" else "refusé"
        raise ErreurRegle(f"Vous avez déjà {deja} votre accord avec ce lien. Merci !")
    if accord.jeton_expire_le is None or accord.jeton_expire_le <= maintenant:
        raise ErreurRegle("Ce lien a expiré : demandez à votre enfant de vous en renvoyer un depuis rafals.")
    return accord, db.get_one(Compte, accord.compte_id)


def signer(db: Session, jeton: str, *, accepte: bool, nom_parent: str | None, lien_parent: str | None,
           certifie: bool, maintenant: datetime) -> AccordParental:
    """Le parent accepte (nom, lien, case cochée) ou refuse. Ex. « Sophie Martin », mère → accepté."""
    accord, compte = accord_du_lien(db, jeton, maintenant)
    if accepte:
        nom = " ".join((nom_parent or "").split())
        if len(nom) < 3 or " " not in nom:
            raise ErreurRegle("Écrivez votre prénom et votre nom, ex. Sophie Martin.")
        if lien_parent not in LIENS_PARENT:
            raise ErreurRegle("Dites si vous êtes le père, la mère ou le tuteur légal.")
        if not certifie:
            raise ErreurRegle(f"Cochez la case pour confirmer que vous êtes le parent ou le tuteur légal de {compte.prenom}.")
        accord.statut, accord.nom_parent, accord.lien_parent, accord.signe_le = "accepte", nom[:120], lien_parent, maintenant
        accord.motif_refus = None
    else:
        accord.statut, accord.motif_refus = "refuse", "Ton parent a refusé."
    accord.decide_le = maintenant
    accord.jeton_expire_le = maintenant  # le lien ne sert qu'une fois
    journal.noter(db, auteur_id=compte.id, action="signer_accord_parent", table_cible="accord_parental",
                  ligne_id=accord.id, avant={"statut": "en_attente"},
                  apres={"statut": accord.statut, "nom_parent": accord.nom_parent, "lien_parent": accord.lien_parent},
                  maintenant=maintenant)
    mails.envoyer_mail(
        compte.email,
        "rafals : réponse de ton parent",
        f"Bonjour {compte.prenom},\n\n"
        + ("Ton parent a donné son accord : tu peux maintenant utiliser rafals.\n" if accepte else
           "Ton parent a refusé de donner son accord. Tu peux lui en reparler et renvoyer une demande depuis "
           "Mon profil › Mon compte › Accord de tes parents.\n"),
    )
    return accord
