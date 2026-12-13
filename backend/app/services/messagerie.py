"""Messagerie : une conversation par couple client / prestataire, messages tout faits (lot 19.2 : plus de texte libre
ni de photo ; les anciens messages libres restent lisibles, coordonnées masquées avant le premier rendez-vous), lu / non lu, mail après 15 minutes, supprimer un message, bloquer, signaler, effacement après 3 ans.
Règles : .doc/regles-metier/RM-MESSAGERIE.md (validé par Raphael le 04/10/2026).
Les messages ne sont lus que par les deux personnes ; l'administrateur ne lit qu'une conversation signalée."""

import re
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import delete, exists, func, or_, select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.comptes import Compte
from app.modeles.demandes import Proposition, ReponseDemande
from app.modeles.devis import DemandeDevis
from app.modeles.messagerie import Conversation, Message, PhotoMessage
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.modeles.signalements import Signalement
from app.services import journal, mails, notifications, suspensions
from app.services import messages_tout_faits as tout_faits
from app.services.erreurs import ErreurRegle

# Un numéro de téléphone français (« 06 12 34 56 78 », « +33 6 12 34 56 78 », « 0612345678 ») ou une adresse mail
COORDONNEES = re.compile(r"(?:\+33|0033|0)[\s.\-]?[1-9](?:[\s.\-]?\d{2}){4}|[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
MASQUE = "(coordonnées masquées jusqu'à la réservation)"
PARTI = "Personne ayant quitté rafals"


@dataclass
class Photo:
    """Une photo envoyée par formulaire (servait aux anciens messages ; sert encore aux demandes)."""
    nom_fichier: str
    type_mime: str
    contenu: bytes


# ---------- Qui est qui ----------


def cote(db: Session, compte: Compte, conversation: Conversation) -> str:
    """« client » ou « prestataire » : de quel côté de la conversation est cette personne. 404 si elle n'y est pas."""
    if conversation.client_id == compte.id:
        return "client"
    if db.get_one(Prestataire, conversation.prestataire_id).compte_id == compte.id:
        return "prestataire"
    raise ErreurRegle("Cette conversation n'existe pas.", 404)


def conversation_ou_404(db: Session, compte: Compte, conversation_id: int) -> Conversation:
    conversation = db.get(Conversation, conversation_id)
    if conversation is None:
        raise ErreurRegle("Cette conversation n'existe pas.", 404)
    cote(db, compte, conversation)
    return conversation


def nom_du_client(client: Compte) -> str:
    """« Marie D. » : jamais le nom complet avant un rendez-vous ; compte fermé : « Personne ayant quitté rafals »."""
    if client.ferme_le is not None:
        return PARTI
    initiale = client.nom.strip()[:1].upper()
    return f"{client.prenom} {initiale}." if initiale else client.prenom


def nom_de_l_autre(db: Session, compte: Compte, conversation: Conversation) -> str:
    """Le client voit le nom affiché du prestataire ; le prestataire voit « Marie D. »."""
    prestataire = db.get_one(Prestataire, conversation.prestataire_id)
    if cote(db, compte, conversation) == "prestataire":
        return nom_du_client(db.get_one(Compte, conversation.client_id))
    return PARTI if db.get_one(Compte, prestataire.compte_id).ferme_le is not None else prestataire.nom_affiche


def rendez_vous_ensemble(db: Session, conversation: Conversation) -> bool:
    """Ont-ils (eu) un rendez-vous confirmé ensemble ? Tant que non, les coordonnées sont masquées dans les messages."""
    return bool(db.scalar(select(exists().where(
        RendezVous.client_id == conversation.client_id, RendezVous.prestataire_id == conversation.prestataire_id,
        RendezVous.statut == "confirme",
    ))))


def masquer(texte: str) -> str:
    """« appelez-moi au 06 12 34 56 78 » → « appelez-moi au (coordonnées masquées jusqu'à la réservation) »."""
    return COORDONNEES.sub(MASQUE, texte)


# ---------- Commencer une conversation ----------


def _conversation(db: Session, client_id: int, prestataire_id: int) -> Conversation | None:
    return db.scalar(select(Conversation).where(
        Conversation.client_id == client_id, Conversation.prestataire_id == prestataire_id))


def creer(db: Session, client_id: int, prestataire: Prestataire, maintenant: datetime) -> Conversation:
    """La conversation de ce couple (créée si elle n'existe pas). Sans contrôle de droit : c'est à l'appelant de vérifier
    qui a le droit de commencer (voir commencer_par_le_client, commencer_par_le_prestataire ; lot 8.3 : répondre à une
    demande)."""
    if prestataire.compte_id == client_id:
        raise ErreurRegle("Vous ne pouvez pas vous écrire à vous-même.")
    conversation = _conversation(db, client_id, prestataire.id)
    if conversation is None:
        conversation = Conversation(client_id=client_id, prestataire_id=prestataire.id, cree_le=maintenant,
                                    dernier_message_le=maintenant)
        db.add(conversation)
        db.flush()
    return conversation


def commencer_par_le_client(db: Session, client: Compte, prestataire_id: int, maintenant: datetime) -> Conversation:
    """[Écrire à Karim] sur sa page publique : avec n'importe quel prestataire visible."""
    prestataire = db.get(Prestataire, prestataire_id)
    if prestataire is None:
        raise ErreurRegle("Ce prestataire n'existe pas.", 404)
    from app.services import droits  # ici : droits charge comptes, qui charge ce fichier
    droits.exiger_accord_avant_15_ans(db, client, maintenant)  # 11/12/2026
    existante = _conversation(db, client.id, prestataire.id)
    if existante is None and client.email_verifie_le is None:  # audit du 14/11/2026
        raise ErreurRegle("Vérifiez d'abord votre adresse e-mail (lien reçu par e-mail) pour écrire à un prestataire.", 403)
    if existante is None:  # audit du 14/11/2026 (D3) : 16 ou 17 ans, il faut l'accord des parents, comme pour réserver
        if droits.accord_parental_necessaire(client, maintenant) and not droits.accord_parental_accepte(db, client):
            raise ErreurRegle("Avant d'écrire à un prestataire, l'accord de vos parents doit être accepté "
                              "(« Mon profil › Mon compte › Accord de tes parents »).", 403)
    if existante is None and prestataire.statut != "actif":
        raise ErreurRegle("Ce prestataire n'est pas joignable en ce moment.")
    return existante or creer(db, client.id, prestataire, maintenant)


def commencer_par_le_prestataire(db: Session, prestataire: Prestataire, client_id: int, maintenant: datetime) -> Conversation:
    """Un prestataire n'écrit en premier qu'à un client qui a déjà un rendez-vous ou une demande de devis avec lui
    (répondre à une demande publiée : lot 8.3). Ex. refusé : Karim écrit à tous les clients de Pessac."""
    existante = _conversation(db, client_id, prestataire.id)
    if existante is not None:
        return existante
    client = db.get(Compte, client_id)
    lie = client is not None and client.ferme_le is None and (
        db.scalar(select(exists().where(RendezVous.client_id == client_id, RendezVous.prestataire_id == prestataire.id)))
        or db.scalar(select(exists().where(DemandeDevis.client_id == client_id, DemandeDevis.prestataire_id == prestataire.id)))
    )
    if not lie:
        raise ErreurRegle("Vous pouvez écrire à un client seulement s'il a un rendez-vous ou un devis avec vous, "
                          "ou pour répondre à sa demande.", 403)
    return creer(db, client_id, prestataire, maintenant)


# ---------- Écrire ----------


def _verifier_ouverte(db: Session, conversation: Conversation) -> None:
    if conversation.bloquee_le is not None:
        raise ErreurRegle("Cette conversation est bloquée : plus aucun message ne passe.")
    prestataire = db.get_one(Prestataire, conversation.prestataire_id)
    if any(db.get_one(Compte, c).ferme_le is not None for c in (conversation.client_id, prestataire.compte_id)):
        raise ErreurRegle("Cette personne a quitté rafals : on ne peut plus lui écrire.")


def envoyer_tout_fait(db: Session, compte: Compte, conversation: Conversation, code: str, repond_a_id: int | None,
                      maintenant: datetime) -> Message:
    """Un message tout fait (lot 19.2 : plus de texte libre). Une question, un mot simple, ou la réponse en un clic à
    une question de l'autre. Ex. Léa répond « donner_telephone » à « Pouvez-vous me donner votre contact… ? » :
    son numéro est joint à la réponse et Mme Dupont le voit pendant 3 mois."""
    from app.services import droits  # ici : droits charge comptes, qui charge ce fichier
    droits.exiger_accord_avant_15_ans(db, compte, maintenant)  # moins de 15 ans sans l'accord des parents (11/12/2026)
    mon_cote = cote(db, compte, conversation)
    _verifier_ouverte(db, conversation)
    suspensions.exiger_libre(db, compte.id)
    modele = tout_faits.TOUT_FAITS.get(code)
    if modele is None or mon_cote not in modele.qui:
        raise ErreurRegle("Choisissez un message dans la liste.")
    coordonnee = None
    if modele.reponse:
        question = db.get(Message, repond_a_id) if repond_a_id is not None else None
        if (question is None or question.conversation_id != conversation.id or question.supprime_le is not None
                or not tout_faits.est_question(question.code) or code not in tout_faits.TOUT_FAITS[question.code].reponses):
            raise ErreurRegle("Cette réponse ne correspond à aucune question.")
        if question.auteur_id == compte.id:
            raise ErreurRegle("Vous ne pouvez pas répondre à votre propre question.")
        if reponse_a(db, question.id) is not None:
            raise ErreurRegle("Vous avez déjà répondu à cette question.")
        if modele.donne == "telephone":
            coordonnee = compte.telephone
            if not coordonnee:
                raise ErreurRegle("Ajoutez d'abord votre numéro dans « Mon profil › Mon compte › Mes informations », ou donnez votre e-mail.")
        elif modele.donne == "email":
            coordonnee = compte.email
    else:
        if repond_a_id is not None:
            raise ErreurRegle("Ce message n'est pas une réponse.")
        if modele.apres_rendez_vous and not rendez_vous_ensemble(db, conversation):
            raise ErreurRegle("Ce message sert seulement quand vous avez un rendez-vous ensemble.")
        if modele.reponses and question_en_attente(db, conversation, compte.id, code):
            raise ErreurRegle("Vous avez déjà posé cette question : attendez la réponse.")
    message = Message(conversation_id=conversation.id, auteur_id=compte.id, texte=modele.texte, genre="tout_fait",
                      code=code, repond_a_id=repond_a_id if modele.reponse else None, coordonnee=coordonnee,
                      cree_le=maintenant)
    db.add(message)
    conversation.dernier_message_le = maintenant
    _marquer_lu(db, compte, conversation, maintenant)  # celui qui écrit a forcément lu ce qui précède
    # Notification tout de suite à l'autre (lot 8.7), sans recopier le message : « Karim vous a écrit »
    prestataire = db.get_one(Prestataire, conversation.prestataire_id)
    destinataire = db.get_one(Compte, prestataire.compte_id if compte.id == conversation.client_id else conversation.client_id)
    notifications.prevenir(db, destinataire.id, "rafals", f"{nom_de_l_autre(db, destinataire, conversation)} vous a écrit",
                           f"/messages/{conversation.id}", maintenant)
    db.flush()
    return message


def reponse_a(db: Session, question_id: int) -> Message | None:
    return db.scalar(select(Message).where(Message.repond_a_id == question_id))


def question_en_attente(db: Session, conversation: Conversation, auteur_id: int, code: str) -> bool:
    """La même question, déjà posée par la même personne et encore sans réponse ?"""
    reponses = select(Message.repond_a_id).where(Message.repond_a_id.is_not(None))
    return bool(db.scalar(select(exists().where(
        Message.conversation_id == conversation.id, Message.auteur_id == auteur_id, Message.code == code,
        Message.supprime_le.is_(None), Message.id.not_in(reponses)))))


def coordonnee_visible(message: Message, maintenant: datetime) -> str | None:
    """Le téléphone ou l'e-mail donné en réponse : affiché 3 mois, puis caché (comme après un rendez-vous)."""
    if message.coordonnee and maintenant - message.cree_le <= reglages.COORDONNEE_DONNEE_VISIBLE:
        return message.coordonnee
    return None


SUPPRIME = "Message supprimé"


def supprimer(db: Session, compte: Compte, message_id: int, maintenant: datetime) -> Message:
    """Clic droit (ordinateur) ou appui long (téléphone) → Supprimer (demande de Raphael du 26/11/2026).
    Disparaît chez les deux (« Message supprimé »), à tout moment, seulement par son auteur, jamais une ligne écrite
    par rafals. Le texte et les photos restent cachés dans la base : l'administrateur les lit si la conversation est
    signalée. Ex. Karim écrit « Je passe demain à 9h » puis le supprime : Mme Dupont voit « Message supprimé »."""
    message = db.get(Message, message_id)
    if message is None:
        raise ErreurRegle("Ce message n'existe pas.", 404)
    conversation_ou_404(db, compte, message.conversation_id)
    if message.auteur_id != compte.id or message.genre not in ("texte", "tout_fait"):
        raise ErreurRegle("Vous ne pouvez supprimer que vos propres messages.", 403)
    if message.supprime_le is not None:
        raise ErreurRegle("Ce message est déjà supprimé.")
    message.supprime_le = maintenant
    journal.noter(db, auteur_id=compte.id, action="supprimer_message", table_cible="message", ligne_id=message.id,
                  maintenant=maintenant)
    db.flush()
    return message


def informer(db: Session, conversation: Conversation, auteur_id: int, texte: str, maintenant: datetime) -> Message:
    """Une ligne écrite par rafals dans le fil (ex. « Marie D. a refusé la proposition de 35 € »), sans filtre."""
    message = Message(conversation_id=conversation.id, auteur_id=auteur_id, texte=texte[:reglages.MESSAGE_TEXTE_MAX],
                      genre="information", cree_le=maintenant)
    db.add(message)
    conversation.dernier_message_le = maintenant
    db.flush()
    return message


# ---------- Lire ----------


def _lu_le(conversation: Conversation, de_quel_cote: str) -> datetime | None:
    return conversation.client_lu_le if de_quel_cote == "client" else conversation.prestataire_lu_le


def _marquer_lu(db: Session, compte: Compte, conversation: Conversation, maintenant: datetime) -> None:
    if cote(db, compte, conversation) == "client":
        conversation.client_lu_le = maintenant
    else:
        conversation.prestataire_lu_le = maintenant


def marquer_lu(db: Session, compte: Compte, conversation: Conversation, maintenant: datetime) -> None:
    """Ouvrir la conversation = tout lire : le compteur rouge retombe, l'autre voit « lu »."""
    _marquer_lu(db, compte, conversation, maintenant)


def messages_de(db: Session, conversation: Conversation) -> list[Message]:
    return list(db.scalars(select(Message).where(Message.conversation_id == conversation.id).order_by(Message.cree_le, Message.id)))


def photos_de(db: Session, message_id: int) -> list[PhotoMessage]:
    return list(db.scalars(select(PhotoMessage).where(PhotoMessage.message_id == message_id).order_by(PhotoMessage.ordre)))


def non_lus(db: Session, compte: Compte, conversation: Conversation) -> int:
    """Messages de l'autre arrivés depuis ma dernière lecture."""
    lu_le = _lu_le(conversation, cote(db, compte, conversation))
    return db.scalar(select(func.count()).select_from(Message).where(
        Message.conversation_id == conversation.id, Message.auteur_id != compte.id, Message.supprime_le.is_(None),
        *([Message.cree_le > lu_le] if lu_le else []),
    )) or 0


def lu_par_l_autre(db: Session, compte: Compte, conversation: Conversation, message: Message) -> bool:
    autre = "prestataire" if cote(db, compte, conversation) == "client" else "client"
    lu_le = _lu_le(conversation, autre)
    return lu_le is not None and lu_le >= message.cree_le


def mes_conversations(db: Session, compte: Compte) -> list[Conversation]:
    """Toutes mes conversations (comme client et comme prestataire), la plus récente d'abord."""
    miens = select(Prestataire.id).where(Prestataire.compte_id == compte.id)
    return list(db.scalars(select(Conversation).where(
        or_(Conversation.client_id == compte.id, Conversation.prestataire_id.in_(miens))
    ).order_by(Conversation.dernier_message_le.desc())))


def conversations_non_lues(db: Session, compte: Compte) -> int:
    """Le compteur rouge de l'onglet « Messages » : nombre de conversations avec du nouveau."""
    return sum(1 for c in mes_conversations(db, compte) if non_lus(db, compte, c))


# ---------- Bloquer, signaler ----------


def bloquer(db: Session, compte: Compte, conversation: Conversation, maintenant: datetime) -> None:
    """Plus aucun message ne passe, dans les deux sens ; les rendez-vous déjà pris restent."""
    cote(db, compte, conversation)
    if conversation.bloquee_le is not None:
        raise ErreurRegle("Cette conversation est déjà bloquée.")
    conversation.bloquee_le, conversation.bloquee_par_id = maintenant, compte.id
    journal.noter(db, auteur_id=compte.id, action="bloquer_conversation", table_cible="conversation",
                  ligne_id=conversation.id, maintenant=maintenant)


def debloquer(db: Session, compte: Compte, conversation: Conversation, maintenant: datetime) -> None:
    """Seul celui qui a bloqué peut débloquer."""
    cote(db, compte, conversation)
    if conversation.bloquee_par_id != compte.id:
        raise ErreurRegle("Seule la personne qui a bloqué la conversation peut la débloquer.", 403)
    conversation.bloquee_le, conversation.bloquee_par_id = None, None
    journal.noter(db, auteur_id=compte.id, action="debloquer_conversation", table_cible="conversation",
                  ligne_id=conversation.id, maintenant=maintenant)


def signaler(db: Session, compte: Compte, conversation: Conversation, motif: str, maintenant: datetime) -> Signalement:
    """Ex. Mme Dupont : « Il insiste pour être payé avant de venir ». L'administrateur a alors le droit de lire le fil.
    Le client qui signale vise le prestataire ; le prestataire qui signale vise le client (pas de prestataire visé)."""
    de_quel_cote = cote(db, compte, conversation)
    motif = (motif or "").strip()
    mini, maxi = reglages.SIGNALEMENT_MOTIF
    if not mini <= len(motif) <= maxi:
        raise ErreurRegle(f"Expliquez le problème en {mini} à {maxi} caractères (ex. « Il insiste pour être payé avant de venir »).")
    if db.scalar(select(Signalement.id).where(Signalement.auteur_id == compte.id, Signalement.conversation_id == conversation.id,
                                              Signalement.statut == "a_traiter")) is not None:
        raise ErreurRegle("Vous l'avez déjà signalée : l'administrateur va regarder.")
    signalement = Signalement(
        auteur_id=compte.id, conversation_id=conversation.id, motif=motif, cree_le=maintenant, statut="a_traiter",
        prestataire_id=conversation.prestataire_id if de_quel_cote == "client" else None,
    )
    db.add(signalement)
    db.flush()
    journal.noter(db, auteur_id=compte.id, action="signaler", table_cible="signalement", ligne_id=signalement.id,
                  apres={"conversation_id": conversation.id}, maintenant=maintenant)
    from app.services import signalements  # ici : signalements charge prestataires, qui charge ce fichier
    signalements.alerter_si_seuil(db, signalement, maintenant)  # lot 18.2
    return signalement


def conversation_signalee(db: Session, conversation_id: int) -> Conversation:
    """Pour l'administrateur : seulement une conversation qui a été signalée (404 sinon)."""
    conversation = db.get(Conversation, conversation_id)
    signalee = conversation is not None and db.scalar(
        select(exists().where(Signalement.conversation_id == conversation_id)))
    if not signalee:
        raise ErreurRegle("Cette conversation n'a pas été signalée : elle ne peut pas être lue.", 404)
    return conversation


# ---------- Tâches de fond ----------


def prevenir_par_mail(db: Session, maintenant: datetime) -> int:
    """Message pas lu au bout de 15 minutes → un e-mail « Karim vous a écrit sur rafals » (sans recopier le message),
    au plus un e-mail par conversation et par heure. Rend le nombre de mails envoyés."""
    en_attente = db.scalars(select(Message).where(
        Message.genre.in_(("texte", "tout_fait")), Message.mail_envoye_le.is_(None), Message.supprime_le.is_(None),  # supprimé : pas de mail
        Message.cree_le <= maintenant - reglages.MESSAGE_MAIL_APRES,
        Message.cree_le > maintenant - reglages.MESSAGE_MAIL_AU_PLUS_TARD,
    ).order_by(Message.cree_le)).all()
    groupes: dict[tuple[int, int], list[Message]] = {}
    for message in en_attente:
        groupes.setdefault((message.conversation_id, message.auteur_id), []).append(message)
    envoyes = 0
    for (conversation_id, auteur_id), messages in groupes.items():
        conversation = db.get_one(Conversation, conversation_id)
        prestataire = db.get_one(Prestataire, conversation.prestataire_id)
        ecrit_par_le_client = auteur_id == conversation.client_id
        destinataire = db.get_one(Compte, prestataire.compte_id if ecrit_par_le_client else conversation.client_id)
        lu_le = conversation.prestataire_lu_le if ecrit_par_le_client else conversation.client_lu_le
        pas_lus = [m for m in messages if lu_le is None or lu_le < m.cree_le]
        if not pas_lus or conversation.bloquee_le is not None or destinataire.ferme_le is not None:
            continue
        mail_recent = db.scalar(select(exists().where(
            Message.conversation_id == conversation_id, Message.auteur_id == auteur_id,
            Message.mail_envoye_le > maintenant - reglages.MESSAGE_MAIL_ECART,
        )))
        if mail_recent:
            continue  # déjà un e-mail il y a moins d'une heure : on réessaiera plus tard si c'est toujours pas lu
        auteur = nom_du_client(db.get_one(Compte, conversation.client_id)) if ecrit_par_le_client else prestataire.nom_affiche
        mails.envoyer_mail(destinataire.email, f"rafals : {auteur} vous a écrit",
                           f"{auteur} vous a écrit sur rafals. Pour lire son message et répondre : rubrique « Messages ».")
        for message in pas_lus:  # un seul mail pour tous les messages en attente de cette conversation
            message.mail_envoye_le = maintenant
        envoyes += 1
    return envoyes


def effacer_les_anciennes(db: Session, maintenant: datetime) -> int:
    """Une conversation sans message depuis 3 ans est effacée (données personnelles) ; une conversation signalée
    reste (le signalement n'est jamais effacé). Si elle porte une proposition ou une réponse à une demande (jamais
    effacées : un rendez-vous peut en venir), seuls ses messages et leurs photos sont effacés, la conversation reste
    vide. Rend le nombre de conversations effacées ou vidées."""
    anciennes = db.scalars(select(Conversation).where(
        Conversation.dernier_message_le < maintenant - reglages.MESSAGE_CONSERVATION,
        ~exists().where(Signalement.conversation_id == Conversation.id),
    )).all()
    traitees = 0
    for conversation in anciennes:
        a_garder = db.scalar(select(exists().where(Proposition.conversation_id == conversation.id))) or db.scalar(
            select(exists().where(ReponseDemande.conversation_id == conversation.id)))
        ids = select(Message.id).where(Message.conversation_id == conversation.id)
        if a_garder and db.scalar(select(func.count()).select_from(Message).where(Message.conversation_id == conversation.id)) == 0:
            continue  # déjà vidée lors d'un passage précédent
        db.execute(delete(PhotoMessage).where(PhotoMessage.message_id.in_(ids)))
        db.execute(delete(Message).where(Message.conversation_id == conversation.id))
        if not a_garder:
            db.delete(conversation)
        traitees += 1
    db.flush()
    return traitees


def traiter(db: Session, maintenant: datetime) -> tuple[int, int]:
    """La tâche de fond : (mails envoyés, conversations effacées)."""
    return prevenir_par_mail(db, maintenant), effacer_les_anciennes(db, maintenant)
