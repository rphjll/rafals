"""Messages tout faits de la messagerie (lot 19.2, RM-MESSAGERIE.md « Lot 19.2 »).

Décision de Raphael (03/12/2026, redite le 08/12/2026 : « je ne veux plus de messagerie a text libre ») : personne
n'écrit de texte libre. On choisit un message dans cette liste :
- une **question**, qui attend une réponse en un clic (ex. « Pouvez-vous me donner votre contact… ? » →
  [Donner mon téléphone] [Donner mon e-mail] [Refuser]) ;
- une **réponse**, seulement à une question de l'autre ;
- un **mot simple**, sans réponse (« Merci ! », « Je suis en route. »).
Liste écrite par Claude (08/12/2026, « fait tout ») ; pour en ajouter une, il suffit d'une ligne ici.

Ex. 1 : Mme Dupont demande « Vous déplacez-vous jusqu'à chez moi ? » ; Léa répond [Oui, je me déplace chez vous.].
Ex. 2 : Karim demande le contact de Marie D. ; elle clique [Donner mon téléphone] : Karim voit « 06 12 34 56 78 »
pendant 3 mois."""

from dataclasses import dataclass

CLIENT, PRESTATAIRE = "client", "prestataire"
LES_DEUX = (CLIENT, PRESTATAIRE)


@dataclass(frozen=True)
class ToutFait:
    texte: str
    qui: tuple[str, ...] = LES_DEUX  # le côté qui peut l'envoyer (pour une réponse : celui qui répond)
    reponses: tuple[str, ...] = ()  # une question : les réponses possibles, en un clic
    reponse: bool = False  # ne s'envoie qu'en réponse à une question
    apres_rendez_vous: bool = False  # seulement s'il y a un rendez-vous confirmé entre eux
    donne: str | None = None  # « telephone » ou « email » : la coordonnée est jointe à la réponse


TOUT_FAITS: dict[str, ToutFait] = {
    # ---------- Questions ----------
    "contact": ToutFait("Pouvez-vous me donner votre contact pour que l'on puisse communiquer ?",
                        reponses=("donner_telephone", "donner_email", "refuser_contact")),
    "disponible": ToutFait("Êtes-vous disponible dans les prochains jours ?", (CLIENT,),
                           reponses=("oui_disponible", "non_disponible")),
    "deplacement": ToutFait("Vous déplacez-vous jusqu'à chez moi ?", (CLIENT,),
                            reponses=("oui_deplacement", "non_deplacement")),
    "devis": ToutFait("Pouvez-vous me faire un devis ?", (CLIENT,), reponses=("oui_devis", "non_devis")),
    "photos": ToutFait("Pouvez-vous ajouter des photos à votre demande ?", (PRESTATAIRE,),
                       reponses=("photos_ajoutees", "pas_de_photos")),
    "details": ToutFait("Pouvez-vous ajouter des détails à votre demande ?", (PRESTATAIRE,),
                        reponses=("details_ajoutes", "pas_de_details")),
    "autre_creneau": ToutFait("Ce créneau ne me convient pas : pouvez-vous en proposer un autre ?",
                              reponses=("oui_creneau", "non_creneau")),
    # ---------- Réponses ----------
    "donner_telephone": ToutFait("Voici mon téléphone.", reponse=True, donne="telephone"),
    "donner_email": ToutFait("Voici mon e-mail.", reponse=True, donne="email"),
    "refuser_contact": ToutFait("Je préfère ne pas donner mes coordonnées pour l'instant.", reponse=True),
    "oui_disponible": ToutFait("Oui : choisissez un créneau dans mon agenda.", (PRESTATAIRE,), reponse=True),
    "non_disponible": ToutFait("Pas dans les prochains jours, désolé.", (PRESTATAIRE,), reponse=True),
    "oui_deplacement": ToutFait("Oui, je me déplace chez vous.", (PRESTATAIRE,), reponse=True),
    "non_deplacement": ToutFait("Non, je reçois seulement à mon adresse.", (PRESTATAIRE,), reponse=True),
    "oui_devis": ToutFait("Oui, je vous prépare un devis.", (PRESTATAIRE,), reponse=True),
    "non_devis": ToutFait("Non, désolé, pas de devis pour cela.", (PRESTATAIRE,), reponse=True),
    "photos_ajoutees": ToutFait("C'est fait : j'ai ajouté des photos à ma demande.", (CLIENT,), reponse=True),
    "pas_de_photos": ToutFait("Je n'ai pas de photo à ajouter.", (CLIENT,), reponse=True),
    "details_ajoutes": ToutFait("C'est fait : j'ai complété ma demande.", (CLIENT,), reponse=True),
    "pas_de_details": ToutFait("Je n'ai rien à ajouter.", (CLIENT,), reponse=True),
    "oui_creneau": ToutFait("D'accord, je vous propose un autre créneau.", reponse=True),
    "non_creneau": ToutFait("Désolé, je n'ai pas d'autre créneau pour l'instant.", reponse=True),
    # ---------- Mots simples ----------
    "merci": ToutFait("Merci !"),
    "bien_recu": ToutFait("Bien reçu, merci."),
    "en_route": ToutFait("Je suis en route.", apres_rendez_vous=True),
    "retard": ToutFait("J'aurai un peu de retard, j'arrive dès que possible.", apres_rendez_vous=True),
}


def proposables(cote: str, rendez_vous: bool) -> list[tuple[str, ToutFait]]:
    """Ce que je peux envoyer de moi-même (questions et mots simples), selon mon côté et s'il y a un rendez-vous."""
    return [(code, t) for code, t in TOUT_FAITS.items()
            if not t.reponse and cote in t.qui and (rendez_vous or not t.apres_rendez_vous)]


def est_question(code: str | None) -> bool:
    return code in TOUT_FAITS and bool(TOUT_FAITS[code].reponses)
