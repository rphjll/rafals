"""Adresses de la messagerie (lot 8.1 ; écrans au lot 8.2). Règles : RM-MESSAGERIE.md."""

from datetime import datetime
from fastapi import APIRouter, Response
from pydantic import BaseModel

from app.modeles.comptes import Compte
from app.modeles.fichiers import Fichier
from app.modeles.messagerie import Conversation, Message
from app.modeles.prestataires import Prestataire
from app.routes.dependances import Administrateur, Base, CompteConnecte, maintenant
from app.routes.prestataires import mon_profil_ou_404
from app.services import avis as service_avis
from app.services import avis_clients
from app.services import messagerie as service
from app.services import messages_tout_faits as tout_faits
from app.services import fuseaux, stockage
from app.services.erreurs import ErreurRegle

routeur = APIRouter(prefix="/api")


class Debut(BaseModel):
    """Le client envoie prestataire_id ([Écrire à Karim]) ; le prestataire envoie client_id."""

    prestataire_id: int | None = None
    client_id: int | None = None


class Motif(BaseModel):
    motif: str


class Choix(BaseModel):
    """Un message tout fait proposé : ex. {« contact », « Pouvez-vous me donner votre contact… ? »}."""
    code: str
    texte: str


class EnvoiToutFait(BaseModel):
    code: str
    repond_a_id: int | None = None  # une réponse : la question à laquelle elle répond


class MessageVisible(BaseModel):
    id: int
    de_moi: bool
    genre: str  # « texte » ou « information » (ligne écrite par rafals)
    texte: str  # coordonnées masquées tant qu'il n'y a pas de rendez-vous entre les deux
    cree_le: datetime
    lu: bool  # mes messages : l'autre les a-t-il lus ?
    nombre_photos: int
    supprime: bool = False  # supprimé par son auteur : texte « Message supprimé », aucune photo
    code: str | None = None  # message tout fait (lot 19.2)
    coordonnee: str | None = None  # téléphone ou e-mail donné en réponse, affiché 3 mois
    reponses: list[Choix] = []  # une question de l'autre, encore sans réponse : les boutons pour répondre
    repondu: bool = False  # une question qui a déjà sa réponse


class ConversationResumee(BaseModel):
    id: int
    cote: str  # « client » ou « prestataire » : mon côté dans cette conversation
    avec: str  # « Karim Benali » pour le client, « Marie D. » pour le prestataire
    prestataire_id: int
    client_id: int
    dernier_message_le: datetime
    apercu: str
    non_lus: int
    bloquee: bool
    avec_note: float | None = None  # la moyenne de l'autre : avis sur le client, ou avis sur le prestataire
    avec_avis: int = 0


class ConversationVisible(ConversationResumee):
    bloquee_par_moi: bool
    coordonnees_masquees: bool
    messages: list[MessageVisible]
    # Lot 18.5 : l'heure de la personne en face, pour montrer « 4 h 00 pour Karim (heure de La Réunion) »
    fuseau_autre: dict


def _texte(message: Message, masque: bool) -> str:
    if message.supprime_le is not None:
        return service.SUPPRIME
    return service.masquer(message.texte) if masque and message.genre == "texte" else message.texte


def _note_de_l_autre(db: Base, compte: Compte, conversation: Conversation) -> dict:
    """« Marie D. · 4,8 ★ · 6 avis » pour le prestataire ; « Karim B. · 4,7 ★ · 3 avis » pour le client."""
    if service.cote(db, compte, conversation) == "prestataire":
        note, nombre = avis_clients.note_de(db, conversation.client_id)
    else:
        somme, nombre = service_avis.notes(db, [conversation.prestataire_id]).get(conversation.prestataire_id, (0, 0))
        note = service_avis.moyenne(somme, nombre)
    return {"avec_note": note, "avec_avis": nombre}


def _resumee(db: Base, compte: Compte, conversation: Conversation) -> ConversationResumee:
    messages = service.messages_de(db, conversation)
    dernier = messages[-1] if messages else None
    masque = not service.rendez_vous_ensemble(db, conversation)
    apercu = "" if dernier is None else (_texte(dernier, masque) or "Photo")
    return ConversationResumee(
        id=conversation.id, cote=service.cote(db, compte, conversation), avec=service.nom_de_l_autre(db, compte, conversation),
        prestataire_id=conversation.prestataire_id, client_id=conversation.client_id,
        dernier_message_le=conversation.dernier_message_le, apercu=apercu[:120],
        non_lus=service.non_lus(db, compte, conversation), bloquee=conversation.bloquee_le is not None,
        **_note_de_l_autre(db, compte, conversation),
    )


def _message_visible(db: Base, compte: Compte, conversation: Conversation, m: Message, masque: bool,
                     repondues: set[int], quand: datetime) -> MessageVisible:
    question = tout_faits.est_question(m.code) and m.supprime_le is None
    a_moi_de_repondre = (question and m.id not in repondues and m.auteur_id != compte.id
                         and conversation.bloquee_le is None)
    mon_cote = service.cote(db, compte, conversation)
    return MessageVisible(
        id=m.id, de_moi=m.auteur_id == compte.id and m.genre in ("texte", "tout_fait"), genre=m.genre,
        texte=_texte(m, masque), cree_le=m.cree_le, lu=service.lu_par_l_autre(db, compte, conversation, m),
        nombre_photos=0 if m.supprime_le else len(service.photos_de(db, m.id)), supprime=m.supprime_le is not None,
        code=m.code, coordonnee=None if m.supprime_le else service.coordonnee_visible(m, quand),
        reponses=[Choix(code=c, texte=tout_faits.TOUT_FAITS[c].texte) for c in tout_faits.TOUT_FAITS[m.code].reponses
                  if mon_cote in tout_faits.TOUT_FAITS[c].qui] if a_moi_de_repondre else [],
        repondu=question and m.id in repondues,
    )


def _visible(db: Base, compte: Compte, conversation: Conversation) -> ConversationVisible:
    masque = not service.rendez_vous_ensemble(db, conversation)
    messages = service.messages_de(db, conversation)
    repondues = {m.repond_a_id for m in messages if m.repond_a_id is not None}
    quand = maintenant()
    return ConversationVisible(
        **_resumee(db, compte, conversation).model_dump(),
        bloquee_par_moi=conversation.bloquee_par_id == compte.id, coordonnees_masquees=masque,
        messages=[_message_visible(db, compte, conversation, m, masque, repondues, quand) for m in messages],
        fuseau_autre=fuseaux.visible(_fuseau_de_l_autre(db, compte, conversation)),
    )


def _fuseau_de_l_autre(db: Base, compte: Compte, conversation: Conversation):
    if service.cote(db, compte, conversation) == "prestataire":
        return fuseaux.du_compte(db, db.get_one(Compte, conversation.client_id))
    return fuseaux.du_prestataire(db, db.get_one(Prestataire, conversation.prestataire_id))


# ---------- Mes conversations ----------


@routeur.get("/moi/conversations")
def mes_conversations(db: Base, compte: CompteConnecte) -> list[ConversationResumee]:
    return [_resumee(db, compte, c) for c in service.mes_conversations(db, compte)]


@routeur.get("/moi/conversations/non-lues")
def non_lues(db: Base, compte: CompteConnecte) -> dict[str, int]:
    """Le compteur rouge de l'onglet « Messages »."""
    return {"nombre": service.conversations_non_lues(db, compte)}


@routeur.post("/conversations", status_code=201)
def commencer(donnees: Debut, db: Base, compte: CompteConnecte) -> ConversationVisible:
    """Le client : avec un prestataire visible. Le prestataire : seulement avec un client qui a un rendez-vous ou un
    devis avec lui (répondre à une demande : lot 8.3)."""
    if donnees.prestataire_id is not None:
        conversation = service.commencer_par_le_client(db, compte, donnees.prestataire_id, maintenant())
    elif donnees.client_id is not None:
        conversation = service.commencer_par_le_prestataire(db, mon_profil_ou_404(db, compte), donnees.client_id, maintenant())
    else:
        raise ErreurRegle("Indiquez à qui vous écrivez.")
    db.commit()
    return _visible(db, compte, conversation)


@routeur.get("/conversations/{conversation_id}")
def lire(conversation_id: int, db: Base, compte: CompteConnecte) -> ConversationVisible:
    """Ouvrir la conversation = tout lire (le compteur retombe, l'autre voit « lu »)."""
    conversation = service.conversation_ou_404(db, compte, conversation_id)
    service.marquer_lu(db, compte, conversation, maintenant())
    db.commit()
    return _visible(db, compte, conversation)


@routeur.post("/conversations/{conversation_id}/messages", status_code=201)
def ecrire(conversation_id: int) -> None:
    """Plus de texte libre ni de photo depuis le lot 19.2 (décision de Raphael) : adresse fermée."""
    raise ErreurRegle("Les messages libres n'existent plus : choisissez un message dans la liste.", 410)


@routeur.get("/conversations/{conversation_id}/tout-faits")
def tout_faits_proposes(conversation_id: int, db: Base, compte: CompteConnecte) -> list[Choix]:
    """Les questions et mots simples que je peux envoyer ici (les réponses se donnent sous la question)."""
    conversation = service.conversation_ou_404(db, compte, conversation_id)
    rendez_vous = service.rendez_vous_ensemble(db, conversation)
    return [Choix(code=code, texte=t.texte) for code, t in tout_faits.proposables(service.cote(db, compte, conversation), rendez_vous)]


@routeur.post("/conversations/{conversation_id}/tout-faits", status_code=201)
def envoyer_tout_fait(conversation_id: int, donnees: EnvoiToutFait, db: Base, compte: CompteConnecte) -> ConversationVisible:
    conversation = service.conversation_ou_404(db, compte, conversation_id)
    service.envoyer_tout_fait(db, compte, conversation, donnees.code, donnees.repond_a_id, maintenant())
    db.commit()
    return _visible(db, compte, conversation)


@routeur.get("/messages/{message_id}/photos/{ordre}")
def voir_photo(message_id: int, ordre: int, db: Base, compte: CompteConnecte) -> Response:
    """Seulement pour les deux personnes de la conversation."""
    message = db.get(Message, message_id)
    if message is None or message.supprime_le is not None:  # message supprimé : ses photos ne se montrent plus
        raise ErreurRegle("Cette photo n'existe pas.", 404)
    service.conversation_ou_404(db, compte, message.conversation_id)
    photo = next((p for p in service.photos_de(db, message.id) if p.ordre == ordre), None)
    if photo is None:
        raise ErreurRegle("Cette photo n'existe pas.", 404)
    fichier = db.get_one(Fichier, photo.fichier_id)
    return Response(content=stockage.lire(fichier.cle_stockage), media_type=fichier.type_mime)


@routeur.post("/messages/{message_id}/supprimer")
def supprimer(message_id: int, db: Base, compte: CompteConnecte) -> ConversationVisible:
    """Supprimer un de mes messages, chez les deux. Rend la conversation à jour (« Message supprimé » à sa place)."""
    message = service.supprimer(db, compte, message_id, maintenant())
    db.commit()
    return _visible(db, compte, db.get_one(Conversation, message.conversation_id))


@routeur.post("/conversations/{conversation_id}/bloquer")
def bloquer(conversation_id: int, db: Base, compte: CompteConnecte) -> ConversationVisible:
    conversation = service.conversation_ou_404(db, compte, conversation_id)
    service.bloquer(db, compte, conversation, maintenant())
    db.commit()
    return _visible(db, compte, conversation)


@routeur.post("/conversations/{conversation_id}/debloquer")
def debloquer(conversation_id: int, db: Base, compte: CompteConnecte) -> ConversationVisible:
    conversation = service.conversation_ou_404(db, compte, conversation_id)
    service.debloquer(db, compte, conversation, maintenant())
    db.commit()
    return _visible(db, compte, conversation)


@routeur.post("/conversations/{conversation_id}/signaler", status_code=201)
def signaler(conversation_id: int, donnees: Motif, db: Base, compte: CompteConnecte) -> dict[str, int]:
    conversation = service.conversation_ou_404(db, compte, conversation_id)
    signalement = service.signaler(db, compte, conversation, donnees.motif, maintenant())
    db.commit()
    return {"id": signalement.id}


# ---------- Administrateur : seulement une conversation signalée ----------


class MessageAdministre(BaseModel):
    auteur: str
    genre: str
    texte: str  # en clair, même supprimé par son auteur (preuve pour le signalement)
    cree_le: datetime
    supprime_le: datetime | None = None  # « supprimé par son auteur le 26/11/2026 à 14 h 05 »


class ConversationAdministree(BaseModel):
    id: int
    client: str
    prestataire: str
    messages: list[MessageAdministre]


@routeur.get("/admin/conversations/{conversation_id}")
def lire_signalee(conversation_id: int, db: Base, _admin: Administrateur) -> ConversationAdministree:
    """Le fil entier, en clair, pour juger un signalement. Refusé (404) si la conversation n'a pas été signalée."""
    conversation = service.conversation_signalee(db, conversation_id)
    client, prestataire = db.get_one(Compte, conversation.client_id), db.get_one(Prestataire, conversation.prestataire_id)
    noms = {client.id: f"{client.prenom} {client.nom}", prestataire.compte_id: prestataire.nom_affiche}
    return ConversationAdministree(
        id=conversation.id, client=noms[client.id], prestataire=prestataire.nom_affiche,
        messages=[MessageAdministre(auteur="rafals" if m.genre == "information" else noms.get(m.auteur_id, "?"),
                                    genre=m.genre, texte=f"{m.texte} ({m.coordonnee})" if m.coordonnee else m.texte, cree_le=m.cree_le, supprime_le=m.supprime_le)
                  for m in service.messages_de(db, conversation)],
    )
