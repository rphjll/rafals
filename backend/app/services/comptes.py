"""Calculs des comptes et de la connexion. Règles : .doc/regles-metier/RM-COMPTES.md.

Chaque fonction reçoit « maintenant » (UTC) pour que les tests puissent jouer avec le temps.
Les routes valident (commit) ; seul un échec de connexion valide lui-même son compteur d'erreurs.
"""

import re
import secrets
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app import config, reglages
from app.modeles.comptes import AppareilReconnu, CodeConnexion, Compte, JetonMail, SessionConnexion
from app.services import journal, mails
from app.services.navigateur import appareil_et_navigateur, type_appareil
from app.services.erreurs import ErreurRegle
from app.services.securite import hacher_jeton, hacher_mot_de_passe, mot_de_passe_correct, nouveau_jeton

MESSAGE_IDENTIFIANTS = "Adresse mail ou mot de passe incorrect."


def normaliser_email(email: str) -> str:
    return email.strip().lower()


def heure_affichee(moment: datetime) -> str:
    """Ex. 14 h 15, à l'heure de Paris."""
    local = moment.astimezone(reglages.FUSEAU_AFFICHAGE)
    return f"{local.hour} h {local.minute:02d}"


def age_le(date_naissance: date, jour: date) -> int:
    anniversaire_passe = (jour.month, jour.day) >= (date_naissance.month, date_naissance.day)
    return jour.year - date_naissance.year - (0 if anniversaire_passe else 1)


MAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s.]+$")
TELEPHONE = re.compile(r"^\+?[0-9][0-9 .\-]{5,19}$")


def verifier_identite(prenom: str, nom: str, telephone: str) -> None:
    """Prénom et nom de 60 caractères au plus ; un vrai numéro de téléphone (audit du 14/11/2026).
    Ex. « 06 12 34 56 78 » ou « +33612345678 » → acceptés ; « abc » ou « 1 » → refusés."""
    for valeur, libelle in ((prenom, "prénom"), (nom, "nom")):
        if len(valeur.strip()) > reglages.NOM_LONGUEUR_MAX or "<" in valeur or ">" in valeur:
            raise ErreurRegle(f"Le {libelle} doit faire au plus {reglages.NOM_LONGUEUR_MAX} caractères, sans « < » ni « > ».")
    numero = telephone.strip()
    if not TELEPHONE.match(numero) or sum(c.isdigit() for c in numero) < 9:
        raise ErreurRegle("Ce numéro de téléphone n'est pas valide (ex. 06 12 34 56 78).")


def verifier_mot_de_passe_acceptable(mot_de_passe: str) -> None:
    if len(mot_de_passe) > reglages.MOT_DE_PASSE_LONGUEUR_MAX:
        raise ErreurRegle(f"Le mot de passe doit contenir au plus {reglages.MOT_DE_PASSE_LONGUEUR_MAX} caractères.")
    if len(mot_de_passe) < reglages.MOT_DE_PASSE_LONGUEUR_MIN:
        raise ErreurRegle(
            f"Le mot de passe doit contenir au moins {reglages.MOT_DE_PASSE_LONGUEUR_MIN} caractères (ex. soleil)."
        )
    # Aucune autre règle de complexité (décision de Raphael du 03/12/2026, lot 19.7 : remplace le refus des
    # mots de passe « trop simples » de l'audit du 14/11/2026)


# ---------- Inscription et vérification de l'adresse ----------


def inscrire(
    db: Session,
    *,
    email: str,
    mot_de_passe: str,
    prenom: str,
    nom: str,
    telephone: str,
    date_naissance: date,
    maintenant: datetime,
) -> Compte:
    email = normaliser_email(email)
    if not MAIL.match(email) or len(email) > 254:
        raise ErreurRegle("Cette adresse mail n'est pas valide (ex. marie.dupont@gmail.com).")
    for valeur, libelle in ((prenom, "prénom"), (nom, "nom"), (telephone, "téléphone")):
        if not valeur.strip():
            raise ErreurRegle(f"Le {libelle} est obligatoire.")
    verifier_identite(prenom, nom, telephone)
    if age_le(date_naissance, maintenant.date()) > reglages.AGE_MAXIMUM:
        raise ErreurRegle("Vérifiez votre date de naissance.")
    if age_le(date_naissance, maintenant.date()) < reglages.AGE_MINIMUM:
        raise ErreurRegle(f"Il faut avoir au moins {reglages.AGE_MINIMUM} ans pour créer un compte sur rafals.")
    verifier_mot_de_passe_acceptable(mot_de_passe)
    if db.scalar(select(Compte.id).where(Compte.email == email)) is not None:
        raise ErreurRegle("Un compte existe déjà avec cette adresse mail.", 409)

    compte = Compte(
        cree_le=maintenant,
        email=email,
        mot_de_passe_hache=hacher_mot_de_passe(mot_de_passe),
        prenom=prenom.strip(),
        nom=nom.strip(),
        telephone=telephone.strip(),
        date_naissance=date_naissance,
        double_authentification=reglages.DOUBLE_AUTHENTIFICATION_PAR_DEFAUT,
    )
    db.add(compte)
    db.flush()
    envoyer_lien_verification(db, compte, maintenant)
    return compte


def envoyer_lien_verification(db: Session, compte: Compte, maintenant: datetime) -> None:
    clair = _creer_jeton_mail(db, compte, "verification", maintenant, reglages.LIEN_VERIFICATION_DUREE)
    mails.envoyer_mail(
        compte.email,
        "rafals : vérifiez votre adresse mail",
        f"Bonjour {compte.prenom},\n\n"
        "Pour finir votre inscription sur rafals, cliquez sur ce lien :\n"
        f"{config.ADRESSE_SITE}/verifier-adresse?jeton={clair}\n\n"
        f"Ce lien est valable {_duree_lisible(reglages.LIEN_VERIFICATION_DUREE)} et ne sert qu'une fois.\n"
        "Si vous n'êtes pas à l'origine de cette inscription, ignorez ce mail.",
    )


def renvoyer_lien_verification(db: Session, email: str, maintenant: datetime) -> None:
    """Toujours silencieux : ne dit jamais si l'adresse existe (un inconnu ne doit pas pouvoir le tester)."""
    compte = db.scalar(select(Compte).where(Compte.email == normaliser_email(email)))
    if compte is not None and compte.email_verifie_le is None and not _lien_trop_recent(db, compte, "verification", maintenant):
        envoyer_lien_verification(db, compte, maintenant)


def verifier_adresse(db: Session, jeton: str, maintenant: datetime) -> Compte:
    lien = _utiliser_jeton_mail(db, jeton, "verification", maintenant)
    compte = db.get_one(Compte, lien.compte_id)
    if compte.email_verifie_le is None:
        compte.email_verifie_le = maintenant
    return compte


# ---------- Connexion, sessions, déconnexion ----------


@dataclass
class ResultatConnexion:
    """Ce que la route met dans les cookies. Ex. appareil nouveau avec double authentification : session et appareil
    vides, « attente » rempli (l'écran demande le code) ; appareil connu : session et appareil remplis."""

    compte: Compte
    jeton_session: str | None = None
    jeton_appareil: str | None = None  # cookie « appareil reconnu », prolongé d'1 an à chaque connexion
    attente: str | None = None  # ticket gardé par l'écran entre le mot de passe et le code


def connecter(
    db: Session, *, email: str, mot_de_passe: str, appareil: str | None, maintenant: datetime,
    jeton_appareil: str | None = None,
) -> ResultatConnexion:
    """Bon mot de passe → session ouverte, ou code par e-mail si l'appareil est nouveau et la double authentification
    activée (lot 19.8). Ex. Julie sur son téléphone habituel → connectée ; sur l'ordinateur d'un ami → code 482913."""
    compte = db.scalar(select(Compte).where(Compte.email == normaliser_email(email)))
    if compte is None:
        raise ErreurRegle(MESSAGE_IDENTIFIANTS, 401)

    if compte.bloque_jusqu_au is not None and compte.bloque_jusqu_au > maintenant:
        raise ErreurRegle(
            f"Trop d'erreurs de mot de passe : réessayez après {heure_affichee(compte.bloque_jusqu_au)}.", 423
        )

    if not mot_de_passe_correct(mot_de_passe, compte.mot_de_passe_hache):
        compte.echecs_connexion += 1
        duree = duree_du_blocage(compte.echecs_connexion)
        if duree is not None:
            compte.bloque_jusqu_au = maintenant + duree
            # Personne n'est connecté : auteur vide. Ex. 10e erreur → « bloque_connexion », 10 erreurs, 1 minute.
            journal.noter(
                db, auteur_id=None, action="bloque_connexion", table_cible="compte", ligne_id=compte.id,
                avant=None, apres={"erreurs": compte.echecs_connexion, "duree": _duree_lisible(duree)},
                maintenant=maintenant,
            )
            db.commit()  # le blocage doit être gardé même si la demande échoue
            _prevenir_du_blocage(compte, duree)
            raise ErreurRegle(
                f"Trop d'erreurs de mot de passe : connexion bloquée jusqu'à {heure_affichee(compte.bloque_jusqu_au)}.",
                423,
            )
        db.commit()  # le compteur d'erreurs doit être gardé même si la demande échoue
        raise ErreurRegle(MESSAGE_IDENTIFIANTS, 401)

    compte.echecs_connexion = 0
    compte.bloque_jusqu_au = None
    reconnu = _appareil_reconnu(db, compte, jeton_appareil, maintenant)
    if compte.double_authentification and reconnu is None:
        return ResultatConnexion(compte, attente=_envoyer_code(db, compte, appareil, maintenant))
    if reconnu is not None:
        reconnu.vu_le = maintenant
        return _ouvrir_session(db, compte, appareil, maintenant, jeton_appareil=jeton_appareil)
    resultat = _ouvrir_session(db, compte, appareil, maintenant, jeton_appareil=_reconnaitre(db, compte, appareil, maintenant))
    _prevenir_nouvel_appareil(compte, appareil, maintenant)  # double authentification désactivée : un e-mail seulement
    return resultat


def _ouvrir_session(
    db: Session, compte: Compte, appareil: str | None, maintenant: datetime, *, jeton_appareil: str | None
) -> ResultatConnexion:
    compte.derniere_connexion_le = maintenant
    compte.inactivite_prevenue_le = None  # se reconnecter annule la fermeture prévue pour inactivité (RM-CLIENTS)
    clair, hache = nouveau_jeton()
    db.add(
        SessionConnexion(
            compte_id=compte.id,
            jeton_hache=hache,
            appareil=(appareil or "")[:200] or None,
            cree_le=maintenant,
            expire_le=maintenant + reglages.SESSION_DUREE,
        )
    )
    return ResultatConnexion(compte, jeton_session=clair, jeton_appareil=jeton_appareil)


# ---------- Double authentification : appareil reconnu ou code par e-mail (lot 19.8) ----------


def _appareil_reconnu(db: Session, compte: Compte, jeton_appareil: str | None, maintenant: datetime) -> AppareilReconnu | None:
    """Le cookie « rafals_appareil » de ce navigateur, s'il a déjà servi à ce compte depuis moins d'1 an."""
    if not jeton_appareil:
        return None
    return db.scalar(select(AppareilReconnu).where(
        AppareilReconnu.compte_id == compte.id, AppareilReconnu.jeton_hache == hacher_jeton(jeton_appareil),
        AppareilReconnu.vu_le > maintenant - reglages.APPAREIL_RECONNU_DUREE))


def _reconnaitre(db: Session, compte: Compte, appareil: str | None, maintenant: datetime) -> str:
    """Note ce navigateur comme connu de ce compte ; renvoie le jeton en clair à mettre dans son cookie."""
    clair, hache = nouveau_jeton()
    db.add(AppareilReconnu(compte_id=compte.id, jeton_hache=hache, appareil=(appareil or "")[:200] or None,
                           cree_le=maintenant, vu_le=maintenant))
    return clair


def reconnaitre_apres_inscription(db: Session, compte: Compte, appareil: str | None, maintenant: datetime) -> str:
    """Le navigateur où l'on vient de s'inscrire est reconnu : pas de code à la première connexion qui suit."""
    return _reconnaitre(db, compte, appareil, maintenant)


def email_masque(email: str) -> str:
    """Ex. julie.martin@gmail.com → j•••@gmail.com (montré à l'écran du code, sans tout dévoiler)."""
    nom, _, domaine = email.partition("@")
    return f"{nom[:1]}•••@{domaine}"


def _moment_lisible(moment: datetime) -> str:
    """Ex. le 05/12/2026 à 13 h 10, à l'heure de Paris."""
    return f"le {moment.astimezone(reglages.FUSEAU_AFFICHAGE):%d/%m/%Y} à {heure_affichee(moment)}"


def _envoyer_code(db: Session, compte: Compte, appareil: str | None, maintenant: datetime) -> str:
    """Code à 6 chiffres par e-mail (10 min, 5 essais) ; un nouveau code rend l'ancien inutilisable.
    Renvoie le ticket d'attente en clair pour l'écran."""
    db.execute(
        update(CodeConnexion)
        .where(CodeConnexion.compte_id == compte.id, CodeConnexion.utilise_le.is_(None), CodeConnexion.expire_le > maintenant)
        .values(expire_le=maintenant)
    )
    code = f"{secrets.randbelow(1_000_000):06d}"
    clair, hache = nouveau_jeton()
    db.add(CodeConnexion(compte_id=compte.id, jeton_hache=hache, code_hache=hacher_mot_de_passe(code),
                         appareil=(appareil or "")[:200] or None, cree_le=maintenant,
                         expire_le=maintenant + reglages.CODE_CONNEXION_DUREE))
    minutes = int(reglages.CODE_CONNEXION_DUREE.total_seconds() // 60)
    _envoyer_aux_adresses(  # aussi à l'adresse de secours : sinon, sans l'adresse principale, pas de code (lot 19.9)
        compte,
        f"rafals : votre code de connexion {code}",
        f"Bonjour {compte.prenom},\n\n"
        f"Quelqu'un se connecte à votre compte depuis un appareil nouveau ({appareil_et_navigateur(appareil)[1]}), "
        f"{_moment_lisible(maintenant)}.\n\n"
        f"Votre code : {code}\n"
        f"Il est valable {minutes} minutes et ne sert qu'une fois.\n\n"
        "Si ce n'est pas vous, ne donnez ce code à personne et choisissez un nouveau mot de passe :\n"
        f"{config.ADRESSE_SITE}/mot-de-passe-oublie\n\n"
        "Vous pouvez désactiver ce code dans « Paramètres » (déconseillé).",
    )
    return clair


def confirmer_code(db: Session, *, attente: str, code: str, maintenant: datetime) -> ResultatConnexion:
    """Le bon code ouvre la session et rend l'appareil reconnu pendant 1 an. 5 erreurs → il faut un nouveau code.
    Ex. 1re erreur → « Ce code n'est pas le bon. Il vous reste 4 essais. »"""
    demande = db.scalar(select(CodeConnexion).where(CodeConnexion.jeton_hache == hacher_jeton(attente or "")))
    if (demande is None or demande.utilise_le is not None or demande.expire_le <= maintenant
            or demande.essais >= reglages.CODE_CONNEXION_ESSAIS_MAX):
        raise ErreurRegle("Ce code n'est plus valable. Reconnectez-vous pour en recevoir un nouveau.")
    compte = db.get_one(Compte, demande.compte_id)
    if compte.ferme_le is not None:
        raise ErreurRegle(MESSAGE_IDENTIFIANTS, 401)
    if not mot_de_passe_correct(re.sub(r"\s", "", code or ""), demande.code_hache):
        demande.essais += 1
        db.commit()  # l'essai raté doit être compté même si la demande échoue
        reste = reglages.CODE_CONNEXION_ESSAIS_MAX - demande.essais
        if reste <= 0:
            raise ErreurRegle("Trop d'essais : reconnectez-vous pour recevoir un nouveau code.")
        raise ErreurRegle(f"Ce code n'est pas le bon. Il vous reste {reste} essai{'s' if reste > 1 else ''}.")
    demande.utilise_le = maintenant
    return _ouvrir_session(db, compte, demande.appareil, maintenant,
                           jeton_appareil=_reconnaitre(db, compte, demande.appareil, maintenant))


def _prevenir_nouvel_appareil(compte: Compte, appareil: str | None, maintenant: datetime) -> None:
    """Un e-mail à chaque connexion depuis un appareil nouveau, quand il n'y a pas eu de code (décision du 03/12/2026)."""
    mails.envoyer_mail(
        compte.email,
        "rafals : nouvelle connexion à votre compte",
        f"Bonjour {compte.prenom},\n\n"
        f"Votre compte vient d'être ouvert sur un appareil nouveau ({appareil_et_navigateur(appareil)[1]}), "
        f"{_moment_lisible(maintenant)}.\n\n"
        "Si c'est vous, il n'y a rien à faire.\n"
        "Sinon, choisissez tout de suite un nouveau mot de passe :\n"
        f"{config.ADRESSE_SITE}/mot-de-passe-oublie",
    )


def regler_double_authentification(db: Session, compte: Compte, *, active: bool, mot_de_passe: str | None,
                                   maintenant: datetime) -> None:
    """La désactiver demande le mot de passe (un voleur de session ne doit pas pouvoir l'enlever) ; la réactiver, non."""
    if active == compte.double_authentification:
        return
    if not active and not mot_de_passe_correct(mot_de_passe or "", compte.mot_de_passe_hache):
        raise ErreurRegle("Le mot de passe n'est pas le bon.")
    compte.double_authentification = active
    journal.noter(db, auteur_id=compte.id, action="double_authentification", table_cible="compte", ligne_id=compte.id,
                  avant={"active": not active}, apres={"active": active}, maintenant=maintenant)
    if not active:
        mails.envoyer_mail(
            compte.email,
            "rafals : code de connexion désactivé",
            f"Bonjour {compte.prenom},\n\n"
            f"Le code envoyé par e-mail sur un appareil nouveau a été désactivé {_moment_lisible(maintenant)}.\n"
            "Si ce n'est pas vous, choisissez tout de suite un nouveau mot de passe :\n"
            f"{config.ADRESSE_SITE}/mot-de-passe-oublie",
        )


# ---------- Changer son mot de passe ou son e-mail une fois connecté (lot 19.8) ----------


def changer_mot_de_passe(db: Session, compte: Compte, *, actuel: str, nouveau: str, jeton_session: str | None,
                         maintenant: datetime) -> None:
    """Les autres appareils sont déconnectés, celui-ci reste connecté ; e-mail de confirmation (décision du 03/12/2026).
    Ex. Julie change « soleil » pour « marmotte » sur son ordinateur → son téléphone doit se reconnecter."""
    if not mot_de_passe_correct(actuel or "", compte.mot_de_passe_hache):
        raise ErreurRegle("Le mot de passe actuel n'est pas le bon.")
    verifier_mot_de_passe_acceptable(nouveau)
    compte.mot_de_passe_hache = hacher_mot_de_passe(nouveau)
    garder = hacher_jeton(jeton_session) if jeton_session else ""
    db.execute(
        update(SessionConnexion)
        .where(SessionConnexion.compte_id == compte.id, SessionConnexion.fermee_le.is_(None),
               SessionConnexion.jeton_hache != garder)
        .values(fermee_le=maintenant)
    )
    journal.noter(db, auteur_id=compte.id, action="changer_mot_de_passe", table_cible="compte", ligne_id=compte.id,
                  avant=None, apres=None, maintenant=maintenant)
    mails.envoyer_mail(
        compte.email,
        "rafals : votre mot de passe a changé",
        f"Bonjour {compte.prenom},\n\n"
        f"Le mot de passe de votre compte a été changé {_moment_lisible(maintenant)}. "
        "Vos autres appareils devront se reconnecter.\n\n"
        "Si ce n'est pas vous, choisissez tout de suite un nouveau mot de passe :\n"
        f"{config.ADRESSE_SITE}/mot-de-passe-oublie",
    )


def _adresse_libre(db: Session, email: str, compte: Compte) -> str:
    email = normaliser_email(email)
    if not MAIL.match(email) or len(email) > 254:
        raise ErreurRegle("Cette adresse mail n'est pas valide (ex. marie.dupont@gmail.com).")
    if email == compte.email:
        raise ErreurRegle("C'est déjà votre adresse.")
    if db.scalar(select(Compte.id).where(
            (Compte.email == email) | ((Compte.email_secours == email) & (Compte.id != compte.id)))) is not None:
        raise ErreurRegle("Un compte existe déjà avec cette adresse mail.", 409)
    return email


def demander_changement_email(db: Session, compte: Compte, *, mot_de_passe: str, nouvel_email: str,
                              maintenant: datetime) -> None:
    """Mot de passe demandé ; lien de confirmation à la nouvelle adresse (24 h) ; l'ancienne adresse est prévenue.
    Ex. julie@gmail.com → julie@orange.fr : rien ne change tant que Julie n'a pas cliqué le lien reçu chez Orange."""
    if not mot_de_passe_correct(mot_de_passe or "", compte.mot_de_passe_hache):
        raise ErreurRegle("Le mot de passe n'est pas le bon.")
    email = _adresse_libre(db, nouvel_email, compte)
    if _lien_trop_recent(db, compte, "changer_email", maintenant):
        raise ErreurRegle("Patientez quelques secondes avant de demander un nouveau lien.")
    clair = _creer_jeton_mail(db, compte, "changer_email", maintenant, reglages.LIEN_CHANGER_EMAIL_DUREE,
                              nouvel_email=email)
    mails.envoyer_mail(
        email,
        "rafals : confirmez votre nouvelle adresse",
        f"Bonjour {compte.prenom},\n\n"
        "Pour utiliser cette adresse avec votre compte rafals, cliquez sur ce lien :\n"
        f"{config.ADRESSE_SITE}/confirmer-email?jeton={clair}\n\n"
        f"Ce lien est valable {_duree_lisible(reglages.LIEN_CHANGER_EMAIL_DUREE)} et ne sert qu'une fois.\n"
        "Si vous n'avez rien demandé, ignorez ce mail.",
    )
    mails.envoyer_mail(
        compte.email,
        "rafals : changement d'adresse demandé",
        f"Bonjour {compte.prenom},\n\n"
        f"Un changement d'adresse vers {email_masque(email)} a été demandé {_moment_lisible(maintenant)}. "
        "Il ne se fera que si le lien envoyé à la nouvelle adresse est utilisé.\n\n"
        "Si ce n'est pas vous, choisissez tout de suite un nouveau mot de passe :\n"
        f"{config.ADRESSE_SITE}/mot-de-passe-oublie",
    )


def confirmer_changement_email(db: Session, jeton: str, maintenant: datetime) -> Compte:
    lien = _utiliser_jeton_mail(db, jeton, "changer_email", maintenant)
    compte = db.get_one(Compte, lien.compte_id)
    ancien = compte.email
    compte.email = _adresse_libre(db, lien.nouvel_email or "", compte)  # encore libre au moment du clic ?
    compte.email_verifie_le = maintenant  # le clic prouve que la nouvelle adresse est bien la sienne
    if compte.email_secours == compte.email:
        compte.email_secours = None  # l'adresse de secours devient la principale : plus de secours
    journal.noter(db, auteur_id=compte.id, action="changer_email", table_cible="compte", ligne_id=compte.id,
                  avant={"email": ancien}, apres={"email": compte.email}, maintenant=maintenant)
    return compte


def duree_du_blocage(echecs: int) -> timedelta | None:
    """Rien avant la 10e erreur de suite ; puis 1 min, 5 min, 15 min, et 1 h pour chaque erreur suivante (03/12/2026).
    Ex. 9 erreurs → None ; 10 → 1 min ; 11 → 5 min ; 12 → 15 min ; 13, 14… → 1 h."""
    rang = echecs - reglages.ECHECS_AVANT_BLOCAGE
    if rang < 0:
        return None
    return reglages.BLOCAGE_DUREES[min(rang, len(reglages.BLOCAGE_DUREES) - 1)]


def _duree_lisible(duree: timedelta) -> str:
    """Ex. 1 minute, 15 minutes, 1 heure, 24 heures."""
    minutes = int(duree.total_seconds() // 60)
    if minutes % 60:
        return f"{minutes} minute{'s' if minutes > 1 else ''}"
    heures = minutes // 60
    return f"{heures} heure{'s' if heures > 1 else ''}"


def _prevenir_du_blocage(compte: Compte, duree: timedelta) -> None:
    """Un mail à chaque blocage (décision du 03/12/2026) : si ce n'était pas la personne, elle sait quoi faire."""
    mails.envoyer_mail(
        compte.email,
        "rafals : connexion à votre compte bloquée",
        f"Bonjour {compte.prenom},\n\n"
        f"Après {compte.echecs_connexion} erreurs de mot de passe de suite, la connexion à votre compte est bloquée "
        f"pendant {_duree_lisible(duree)} (jusqu'à {heure_affichee(compte.bloque_jusqu_au)}).\n\n"
        "Si c'était vous, attendez la fin du blocage, ou choisissez un nouveau mot de passe :\n"
        f"{config.ADRESSE_SITE}/mot-de-passe-oublie\n\n"
        "Si ce n'était pas vous, quelqu'un essaie peut-être d'entrer dans votre compte : choisissez un nouveau "
        "mot de passe avec le même lien.",
    )


def compte_connecte(db: Session, jeton: str | None, maintenant: datetime) -> Compte | None:
    if not jeton:
        return None
    session = db.scalar(
        select(SessionConnexion).where(
            SessionConnexion.jeton_hache == hacher_jeton(jeton),
            SessionConnexion.fermee_le.is_(None),
            SessionConnexion.expire_le > maintenant,
        )
    )
    compte = None if session is None else db.get(Compte, session.compte_id)
    return None if compte is None or compte.ferme_le is not None else compte


def deconnecter(db: Session, jeton: str | None, maintenant: datetime) -> None:
    if jeton:
        db.execute(
            update(SessionConnexion)
            .where(SessionConnexion.jeton_hache == hacher_jeton(jeton), SessionConnexion.fermee_le.is_(None))
            .values(fermee_le=maintenant)
        )


# ---------- Mot de passe oublié ----------


def demander_nouveau_mot_de_passe(db: Session, email: str, maintenant: datetime) -> None:
    """Toujours silencieux : ne dit jamais si l'adresse existe. On peut taper son adresse principale ou de secours ;
    le lien part aux deux (lot 19.9). Ex. Julie n'a plus accès à julie@orange.fr → le lien arrive aussi sur julie.m@gmail.com."""
    adresse = normaliser_email(email)
    compte = db.scalar(select(Compte).where(Compte.email == adresse)) or db.scalar(
        select(Compte).where(Compte.email_secours == adresse))
    if compte is None or _lien_trop_recent(db, compte, "mot_de_passe", maintenant):
        return
    clair = _creer_jeton_mail(db, compte, "mot_de_passe", maintenant, reglages.LIEN_MOT_DE_PASSE_DUREE)
    minutes = int(reglages.LIEN_MOT_DE_PASSE_DUREE.total_seconds() // 60)
    _envoyer_aux_adresses(
        compte,
        "rafals : choisir un nouveau mot de passe",
        f"Bonjour {compte.prenom},\n\n"
        "Pour choisir un nouveau mot de passe, cliquez sur ce lien :\n"
        f"{config.ADRESSE_SITE}/nouveau-mot-de-passe?jeton={clair}\n\n"
        f"Ce lien est valable {minutes} minutes et ne sert qu'une fois.\n"
        "Si vous n'avez rien demandé, ignorez ce mail : votre mot de passe ne change pas.",
    )


def changer_mot_de_passe_oublie(db: Session, jeton: str, nouveau_mot_de_passe: str, maintenant: datetime) -> None:
    verifier_mot_de_passe_acceptable(nouveau_mot_de_passe)
    lien = _utiliser_jeton_mail(db, jeton, "mot_de_passe", maintenant)
    compte = db.get_one(Compte, lien.compte_id)
    compte.mot_de_passe_hache = hacher_mot_de_passe(nouveau_mot_de_passe)
    compte.echecs_connexion = 0
    compte.bloque_jusqu_au = None
    # Par sécurité, tous les appareils connectés doivent se reconnecter avec le nouveau mot de passe
    db.execute(
        update(SessionConnexion)
        .where(SessionConnexion.compte_id == compte.id, SessionConnexion.fermee_le.is_(None))
        .values(fermee_le=maintenant)
    )


# ---------- Adresse de secours (lot 19.9, décision de Raphael du 08/12/2026) ----------


def _envoyer_aux_adresses(compte: Compte, sujet: str, texte: str) -> None:
    """Adresse principale, et adresse de secours si elle est confirmée. Ex. julie@orange.fr et julie.m@gmail.com."""
    for adresse in (compte.email, compte.email_secours):
        if adresse:
            mails.envoyer_mail(adresse, sujet, texte)


def ajouter_email_secours(db: Session, compte: Compte, *, mot_de_passe: str, adresse: str, maintenant: datetime) -> None:
    """Mot de passe demandé ; lien de confirmation à l'adresse de secours (24 h) ; l'adresse principale est prévenue.
    L'adresse ne sert qu'après le clic. Ex. julie@orange.fr ajoute julie.m@gmail.com."""
    if not mot_de_passe_correct(mot_de_passe or "", compte.mot_de_passe_hache):
        raise ErreurRegle("Le mot de passe n'est pas le bon.")
    email = _adresse_libre(db, adresse, compte)
    if email == compte.email_secours:
        raise ErreurRegle("C'est déjà votre adresse de secours.")
    if _lien_trop_recent(db, compte, "email_secours", maintenant):
        raise ErreurRegle("Patientez quelques secondes avant de demander un nouveau lien.")
    clair = _creer_jeton_mail(db, compte, "email_secours", maintenant, reglages.LIEN_EMAIL_SECOURS_DUREE,
                              nouvel_email=email)
    mails.envoyer_mail(
        email,
        "rafals : confirmez votre adresse de secours",
        f"Bonjour {compte.prenom},\n\n"
        "Pour que cette adresse serve de secours à votre compte rafals (si un jour vous perdez l'accès à votre adresse "
        "principale), cliquez sur ce lien :\n"
        f"{config.ADRESSE_SITE}/confirmer-email?secours=1&jeton={clair}\n\n"
        f"Ce lien est valable {_duree_lisible(reglages.LIEN_EMAIL_SECOURS_DUREE)} et ne sert qu'une fois.\n"
        "Si vous n'avez rien demandé, ignorez ce mail.",
    )
    mails.envoyer_mail(
        compte.email,
        "rafals : adresse de secours demandée",
        f"Bonjour {compte.prenom},\n\n"
        f"L'adresse {email_masque(email)} a été proposée comme adresse de secours de votre compte "
        f"{_moment_lisible(maintenant)}. Elle ne servira que si le lien qu'elle a reçu est utilisé.\n\n"
        "Si ce n'est pas vous, choisissez tout de suite un nouveau mot de passe :\n"
        f"{config.ADRESSE_SITE}/mot-de-passe-oublie",
    )


def confirmer_email_secours(db: Session, jeton: str, maintenant: datetime) -> Compte:
    lien = _utiliser_jeton_mail(db, jeton, "email_secours", maintenant)
    compte = db.get_one(Compte, lien.compte_id)
    avant = compte.email_secours
    compte.email_secours = _adresse_libre(db, lien.nouvel_email or "", compte)  # encore libre au moment du clic ?
    journal.noter(db, auteur_id=compte.id, action="email_secours", table_cible="compte", ligne_id=compte.id,
                  avant={"email_secours": avant}, apres={"email_secours": compte.email_secours}, maintenant=maintenant)
    return compte


def retirer_email_secours(db: Session, compte: Compte, *, mot_de_passe: str, maintenant: datetime) -> None:
    """Mot de passe demandé ; l'adresse principale est prévenue (un voleur ne doit pas l'enlever en silence)."""
    if compte.email_secours is None:
        return
    if not mot_de_passe_correct(mot_de_passe or "", compte.mot_de_passe_hache):
        raise ErreurRegle("Le mot de passe n'est pas le bon.")
    avant = compte.email_secours
    compte.email_secours = None
    journal.noter(db, auteur_id=compte.id, action="email_secours", table_cible="compte", ligne_id=compte.id,
                  avant={"email_secours": avant}, apres={"email_secours": None}, maintenant=maintenant)
    mails.envoyer_mail(
        compte.email,
        "rafals : adresse de secours retirée",
        f"Bonjour {compte.prenom},\n\n"
        f"L'adresse de secours {email_masque(avant)} a été retirée de votre compte {_moment_lisible(maintenant)}.\n"
        "Si ce n'est pas vous, choisissez tout de suite un nouveau mot de passe :\n"
        f"{config.ADRESSE_SITE}/mot-de-passe-oublie",
    )


# ---------- Liens envoyés par mail ----------


def _lien_trop_recent(db: Session, compte: Compte, usage: str, maintenant: datetime) -> bool:
    """30 secondes au moins entre deux liens du même genre (03/12/2026). La demande en trop est ignorée sans rien dire :
    le lien envoyé juste avant reste valable. Ex. clic à 14 h 00 min 00 s puis à 14 h 00 min 10 s → un seul mail."""
    dernier = db.scalar(select(func.max(JetonMail.cree_le)).where(JetonMail.compte_id == compte.id, JetonMail.usage == usage))
    return dernier is not None and maintenant - dernier < reglages.LIEN_ATTENTE


def _creer_jeton_mail(db: Session, compte: Compte, usage: str, cree_le: datetime, duree: timedelta, *,
                      nouvel_email: str | None = None) -> str:
    """Un nouveau lien rend aussitôt inutilisables les anciens liens du même genre encore valables (03/12/2026)."""
    db.execute(
        update(JetonMail)
        .where(JetonMail.compte_id == compte.id, JetonMail.usage == usage, JetonMail.utilise_le.is_(None),
               JetonMail.expire_le > cree_le)
        .values(expire_le=cree_le)
    )
    clair, hache = nouveau_jeton()
    db.add(JetonMail(compte_id=compte.id, usage=usage, jeton_hache=hache, cree_le=cree_le, expire_le=cree_le + duree,
                     nouvel_email=nouvel_email))
    db.flush()
    return clair


def _utiliser_jeton_mail(db: Session, jeton: str, usage: str, maintenant: datetime) -> JetonMail:
    lien = db.scalar(
        select(JetonMail).where(JetonMail.jeton_hache == hacher_jeton(jeton), JetonMail.usage == usage)
    )
    if lien is None:
        raise ErreurRegle("Ce lien n'est pas valide. Vérifiez que vous avez copié toute l'adresse.")
    if lien.utilise_le is not None:
        raise ErreurRegle("Ce lien a déjà été utilisé. Demandez-en un nouveau.")
    if lien.expire_le <= maintenant:
        raise ErreurRegle("Ce lien a expiré. Demandez-en un nouveau.")
    lien.utilise_le = maintenant
    return lien


# ---------- Appareils connectés (lot 19.7, décision de Raphael du 03/12/2026) ----------


@dataclass
class AppareilConnecte:
    id: int
    appareil: str  # « telephone », « tablette » ou « ordinateur » (icône de la liste)
    navigateur: str  # ex. « Chrome sur Android »
    connecte_le: datetime
    actuel: bool  # l'appareil qui fait la demande


def appareils_connectes(db: Session, compte: Compte, jeton: str | None, maintenant: datetime) -> list[AppareilConnecte]:
    """Les sessions encore ouvertes du compte, la plus récente en haut. Ex. « Chrome sur Windows, depuis le 01/12 (cet appareil) »."""
    jeton_hache = hacher_jeton(jeton) if jeton else None
    sessions = db.scalars(
        select(SessionConnexion)
        .where(SessionConnexion.compte_id == compte.id, SessionConnexion.fermee_le.is_(None),
               SessionConnexion.expire_le > maintenant)
        .order_by(SessionConnexion.cree_le.desc(), SessionConnexion.id.desc())
    )
    resultat = []
    for s in sessions:
        navigateur = appareil_et_navigateur(s.appareil)[1]
        resultat.append(AppareilConnecte(s.id, type_appareil(s.appareil), navigateur, s.cree_le, s.jeton_hache == jeton_hache))
    return resultat


def deconnecter_appareil(db: Session, compte: Compte, session_id: int, maintenant: datetime) -> None:
    """Ferme une session de son propre compte. Celle d'un autre compte répond « n'existe pas » (comme partout)."""
    session = db.scalar(
        select(SessionConnexion).where(SessionConnexion.id == session_id, SessionConnexion.compte_id == compte.id,
                                       SessionConnexion.fermee_le.is_(None), SessionConnexion.expire_le > maintenant)
    )
    if session is None:
        raise ErreurRegle("Cet appareil n'est plus connecté.", 404)
    session.fermee_le = maintenant
    journal.noter(
        db, auteur_id=compte.id, action="deconnecter_appareil", table_cible="session", ligne_id=session.id,
        avant=None, apres={"appareil": " ".join(appareil_et_navigateur(session.appareil))}, maintenant=maintenant,
    )
