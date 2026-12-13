"""Adresses des comptes et de la connexion (appelées par les écrans du lot 1.2)."""

from datetime import date, datetime

from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app import config, reglages

from app.modeles.comptes import Compte
from app.routes.dependances import Base, CompteConnecte, CookieAppareil, CookieSession, maintenant
from app.services import comptes as service
from app.services import droits, fuseaux, suspensions
from app.services.prestataires import profil_de

routeur = APIRouter(prefix="/api")


class Inscription(BaseModel):
    email: str
    mot_de_passe: str
    prenom: str
    nom: str
    telephone: str
    date_naissance: date


class Connexion(BaseModel):
    email: str
    mot_de_passe: str


class AdresseMail(BaseModel):
    email: str


class Jeton(BaseModel):
    jeton: str


class NouveauMotDePasse(BaseModel):
    jeton: str
    mot_de_passe: str


class CompteVisible(BaseModel):
    id: int
    email: str
    prenom: str
    nom: str
    telephone: str | None
    date_naissance: date | None
    email_verifie: bool
    est_administrateur: bool
    accord_parental_necessaire: bool
    peut_reserver_ou_publier: bool
    # Mineur dont l'accord des parents n'est pas encore donné : bandeau en haut de chaque page (11/12/2026)
    accord_parental_attendu: bool
    # Moins de 15 ans sans cet accord : le compte peut seulement regarder
    en_attente_des_parents: bool
    # Moins de 16 ans : le jour de ses 16 ans, avant lequel « Proposer mes services » est refusé (11/12/2026) ; sinon null
    proposer_possible_le: date | None
    prestataire_id: int | None  # rempli quand la personne propose ses services (lot 2.3)
    double_authentification: bool  # code par e-mail sur un appareil nouveau (lot 19.8, « Paramètres »)
    email_secours: str | None  # adresse de secours confirmée (lot 19.9)
    photo_id: int | None  # photo de profil d'un prestataire, montrée dans l'en-tête à la place de l'initiale (08/12/2026)
    # Compte suspendu (lot 19.13) : le message à afficher en haut de chaque page ; vide = compte normal
    suspension: str | None
    # Lot 18.5 : mon heure (ex. {"code": "Indian/Reunion", "nom": "La Réunion"}) ; les écrans affichent tout à cette heure
    fuseau: dict

    @classmethod
    def depuis(cls, db: Session, compte: Compte, moment: datetime) -> "CompteVisible":
        prestataire = profil_de(db, compte)  # l'agence qu'il gère en ce moment (lot 19.18)
        return cls(
            id=compte.id,
            email=compte.email,
            prenom=compte.prenom,
            nom=compte.nom,
            telephone=compte.telephone,
            date_naissance=compte.date_naissance,
            email_verifie=compte.email_verifie_le is not None,
            est_administrateur=bool(compte.est_administrateur),
            accord_parental_necessaire=droits.accord_parental_necessaire(compte, moment),
            peut_reserver_ou_publier=droits.peut_reserver_ou_publier(db, compte, moment),
            accord_parental_attendu=droits.accord_parental_necessaire(compte, moment)
            and not droits.accord_parental_accepte(db, compte),
            en_attente_des_parents=droits.en_attente_des_parents(db, compte, moment),
            proposer_possible_le=droits.proposer_possible_le(compte, moment),
            prestataire_id=prestataire.id if prestataire else None,
            double_authentification=compte.double_authentification,
            email_secours=compte.email_secours,
            photo_id=prestataire.photo_id if prestataire else None,
            suspension=suspensions.message_si_suspendu(compte),
            fuseau=fuseaux.visible(fuseaux.du_compte(db, compte)),
        )


class Message(BaseModel):
    message: str


def _poser_cookies(reponse: Response, resultat: service.ResultatConnexion) -> None:
    """Cookie de session (6 mois) et cookie « appareil reconnu » (1 an), tous deux illisibles par les scripts."""
    for nom, valeur, duree in ((reglages.NOM_COOKIE_SESSION, resultat.jeton_session, reglages.SESSION_DUREE),
                               (reglages.NOM_COOKIE_APPAREIL, resultat.jeton_appareil, reglages.APPAREIL_RECONNU_DUREE)):
        if valeur:
            reponse.set_cookie(nom, valeur, max_age=int(duree.total_seconds()), httponly=True, samesite="lax",
                               secure=config.COOKIE_SECURISE)


@routeur.post("/comptes", status_code=201)
def inscription(donnees: Inscription, requete: Request, reponse: Response, db: Base) -> CompteVisible:
    moment = maintenant()
    compte = service.inscrire(db, **donnees.model_dump(), maintenant=moment)
    # Le navigateur où l'on s'inscrit est reconnu : pas de code à la connexion qui suit (lot 19.8)
    appareil = service.reconnaitre_apres_inscription(db, compte, requete.headers.get("user-agent"), moment)
    db.commit()
    _poser_cookies(reponse, service.ResultatConnexion(compte, jeton_appareil=appareil))
    return CompteVisible.depuis(db, compte, moment)


@routeur.post("/comptes/verification")
def verification(donnees: Jeton, db: Base) -> Message:
    service.verifier_adresse(db, donnees.jeton, maintenant())
    db.commit()
    return Message(message="Votre adresse e-mail est vérifiée.")


@routeur.post("/comptes/verification/renvoi")
def renvoi_verification(donnees: AdresseMail, db: Base) -> Message:
    service.renvoyer_lien_verification(db, donnees.email, maintenant())
    db.commit()
    return Message(message="Si un compte non vérifié existe avec cette adresse, un nouveau lien vient d'être envoyé.")


class CodeDemande(BaseModel):
    """Réponse 202 : le mot de passe est bon, l'écran demande maintenant le code reçu par e-mail (lot 19.8)."""

    code_demande: bool = True
    attente: str
    email_masque: str  # ex. j•••@gmail.com


class CodeConnexion(BaseModel):
    attente: str
    code: str


@routeur.post("/connexion", responses={202: {"model": CodeDemande}})
def connexion(donnees: Connexion, requete: Request, reponse: Response, db: Base,
              appareil: CookieAppareil = None) -> CompteVisible:
    moment = maintenant()
    resultat = service.connecter(
        db,
        email=donnees.email,
        mot_de_passe=donnees.mot_de_passe,
        appareil=requete.headers.get("user-agent"),
        maintenant=moment,
        jeton_appareil=appareil,
    )
    db.commit()
    if resultat.attente:
        demande = CodeDemande(attente=resultat.attente, email_masque=service.email_masque(resultat.compte.email))
        return JSONResponse(demande.model_dump(), status_code=202)  # type: ignore[return-value]
    _poser_cookies(reponse, resultat)
    return CompteVisible.depuis(db, resultat.compte, moment)


@routeur.post("/connexion/code")
def connexion_code(donnees: CodeConnexion, reponse: Response, db: Base) -> CompteVisible:
    moment = maintenant()
    resultat = service.confirmer_code(db, attente=donnees.attente, code=donnees.code, maintenant=moment)
    db.commit()
    _poser_cookies(reponse, resultat)
    return CompteVisible.depuis(db, resultat.compte, moment)


@routeur.post("/deconnexion")
def deconnexion(reponse: Response, db: Base, jeton: CookieSession = None) -> Message:
    service.deconnecter(db, jeton, maintenant())
    db.commit()
    reponse.delete_cookie(reglages.NOM_COOKIE_SESSION)
    return Message(message="Vous êtes déconnecté.")


@routeur.get("/moi")
def moi(db: Base, compte: CompteConnecte) -> CompteVisible:
    return CompteVisible.depuis(db, compte, maintenant())


@routeur.post("/mot-de-passe/oubli")
def oubli(donnees: AdresseMail, db: Base) -> Message:
    service.demander_nouveau_mot_de_passe(db, donnees.email, maintenant())
    db.commit()
    return Message(message="Si un compte existe avec cette adresse, un lien vient d'être envoyé (valable 1 heure).")


@routeur.post("/mot-de-passe/nouveau")
def nouveau_mot_de_passe(donnees: NouveauMotDePasse, db: Base) -> Message:
    service.changer_mot_de_passe_oublie(db, donnees.jeton, donnees.mot_de_passe, maintenant())
    db.commit()
    return Message(message="Votre mot de passe est changé. Vous pouvez vous connecter.")


# ---------- Paramètres de sécurité une fois connecté (lot 19.8) ----------


class ReglageDoubleAuthentification(BaseModel):
    active: bool
    mot_de_passe: str | None = None  # demandé seulement pour la désactiver


class ChangementMotDePasse(BaseModel):
    actuel: str
    nouveau: str


class ChangementEmail(BaseModel):
    mot_de_passe: str
    nouvel_email: str


@routeur.post("/moi/double-authentification")
def double_authentification(donnees: ReglageDoubleAuthentification, db: Base, compte: CompteConnecte) -> CompteVisible:
    service.regler_double_authentification(db, compte, active=donnees.active, mot_de_passe=donnees.mot_de_passe,
                                           maintenant=maintenant())
    db.commit()
    return CompteVisible.depuis(db, compte, maintenant())


@routeur.post("/moi/mot-de-passe")
def changer_mot_de_passe(donnees: ChangementMotDePasse, db: Base, compte: CompteConnecte,
                         jeton: CookieSession = None) -> Message:
    service.changer_mot_de_passe(db, compte, actuel=donnees.actuel, nouveau=donnees.nouveau, jeton_session=jeton,
                                 maintenant=maintenant())
    db.commit()
    return Message(message="Votre mot de passe est changé. Vos autres appareils devront se reconnecter.")


@routeur.post("/moi/email")
def changer_email(donnees: ChangementEmail, db: Base, compte: CompteConnecte) -> Message:
    service.demander_changement_email(db, compte, mot_de_passe=donnees.mot_de_passe, nouvel_email=donnees.nouvel_email,
                                      maintenant=maintenant())
    db.commit()
    return Message(message="Un lien vient d'être envoyé à la nouvelle adresse : cliquez-le pour finir (valable 24 heures).")


class AjoutEmailSecours(BaseModel):
    mot_de_passe: str
    adresse: str


class MotDePasseSeul(BaseModel):
    mot_de_passe: str


@routeur.post("/moi/email-secours")
def ajouter_email_secours(donnees: AjoutEmailSecours, db: Base, compte: CompteConnecte) -> Message:
    service.ajouter_email_secours(db, compte, mot_de_passe=donnees.mot_de_passe, adresse=donnees.adresse,
                                  maintenant=maintenant())
    db.commit()
    return Message(message="Un lien vient d'être envoyé à l'adresse de secours : cliquez-le pour finir (valable 24 heures).")


@routeur.post("/moi/email-secours/retirer")
def retirer_email_secours(donnees: MotDePasseSeul, db: Base, compte: CompteConnecte) -> CompteVisible:
    service.retirer_email_secours(db, compte, mot_de_passe=donnees.mot_de_passe, maintenant=maintenant())
    db.commit()
    return CompteVisible.depuis(db, compte, maintenant())


@routeur.post("/comptes/email-secours")
def confirmer_email_secours(donnees: Jeton, db: Base) -> Message:
    compte = service.confirmer_email_secours(db, donnees.jeton, maintenant())
    db.commit()
    return Message(message=f"C'est fait : {compte.email_secours} est votre adresse de secours.")


@routeur.post("/comptes/changer-email")
def confirmer_email(donnees: Jeton, db: Base) -> Message:
    compte = service.confirmer_changement_email(db, donnees.jeton, maintenant())
    db.commit()
    return Message(message=f"C'est fait : votre adresse est maintenant {compte.email}.")


# ---------- Appareils connectés (lot 19.7) ----------


class AppareilVisible(BaseModel):
    id: int
    appareil: str
    navigateur: str
    connecte_le: datetime
    actuel: bool


@routeur.get("/appareils-connectes")
def appareils_connectes(db: Base, compte: CompteConnecte, jeton: CookieSession = None) -> list[AppareilVisible]:
    return [AppareilVisible(**vars(a)) for a in service.appareils_connectes(db, compte, jeton, maintenant())]


@routeur.post("/appareils-connectes/{session_id}/deconnecter")
def deconnecter_appareil(session_id: int, db: Base, compte: CompteConnecte) -> Message:
    service.deconnecter_appareil(db, compte, session_id, maintenant())
    db.commit()
    return Message(message="Cet appareil est déconnecté.")
