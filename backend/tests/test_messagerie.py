"""Messagerie (RM-MESSAGERIE.md ; lot 8.1, puis lot 19.2 : messages tout faits, plus de texte libre) : une conversation
par couple, qui peut commencer, questions et réponses en un clic, coordonnées données 3 mois, anciens messages libres
(toujours lisibles, coordonnées masquées avant le premier rendez-vous), lu / non lu, mail après 15 minutes, bloquer,
signaler."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import text
from sqlalchemy.orm import Session

from app import reglages
from app.db import moteur
from app.modeles.comptes import Compte
from app.modeles.messagerie import Conversation, Message, PhotoMessage
from app.services import fichiers, messagerie
from tests.conftest import MOT_DE_PASSE_TEST
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_prestataires import JPG
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)


def id_prestataire(compte) -> int:
    return compte.client.get("/api/moi/prestataire").json()["id"]


def commencer(client_compte, prestataire_compte) -> dict:
    """[Écrire à Léa] : la cliente ouvre la conversation."""
    reponse = client_compte.client.post("/api/conversations", json={"prestataire_id": id_prestataire(prestataire_compte)})
    assert reponse.status_code == 201, reponse.text
    return reponse.json()


def envoyer(compte, conversation_id: int, code: str, repond_a_id: int | None = None):
    """Un message tout fait (lot 19.2) : ex. « merci », « contact », ou une réponse à une question."""
    return compte.client.post(f"/api/conversations/{conversation_id}/tout-faits", json={"code": code, "repond_a_id": repond_a_id})


def ancien(compte, conversation_id: int, texte: str = "", photos: list[tuple] | None = None) -> dict:
    """Un message libre écrit AVANT le lot 19.2 : on ne peut plus en écrire, mais ceux de la base restent lisibles.
    Inséré directement dans la base ; rend la conversation vue par son auteur."""
    quand = datetime.now(UTC)
    with Session(moteur) as db:
        message = Message(conversation_id=conversation_id, auteur_id=compte.id, texte=texte, genre="texte", cree_le=quand)
        db.add(message)
        db.flush()
        for ordre, (nom, contenu, type_mime) in enumerate(photos or [], start=1):
            fichier = fichiers.enregistrer(db, db.get_one(Compte, compte.id), nom_fichier=nom, type_mime=type_mime,
                                           contenu=contenu, maintenant=quand, photo=True)
            db.add(PhotoMessage(message_id=message.id, fichier_id=fichier.id, ordre=ordre))
        db.get_one(Conversation, conversation_id).dernier_message_le = quand
        db.commit()
    return lire(compte, conversation_id)


def lire(compte, conversation_id: int) -> dict:
    return compte.client.get(f"/api/conversations/{conversation_id}").json()


def vieillir(base: Session, conversation_id: int, minutes: int) -> None:
    """Fait comme si tout s'était passé quelques minutes plus tôt : les messages écrits, et les lectures."""
    base.execute(text("UPDATE message SET cree_le = cree_le - make_interval(mins => :m) WHERE conversation_id = :id"),
                 {"m": minutes, "id": conversation_id})
    base.execute(text("UPDATE conversation SET client_lu_le = client_lu_le - make_interval(mins => :m),"
                      " prestataire_lu_le = prestataire_lu_le - make_interval(mins => :m) WHERE id = :id"),
                 {"m": minutes, "id": conversation_id})
    base.commit()


# ---------- Commencer une conversation ----------


def test_une_seule_conversation_par_couple(lea, dupont) -> None:
    premiere = commencer(dupont, lea)
    seconde = commencer(dupont, lea)

    assert premiere["id"] == seconde["id"] and premiere["cote"] == "client" and premiere["avec"] == "Karim Benali"
    assert len(dupont.client.get("/api/moi/conversations").json()) == 1


def test_le_prestataire_voit_le_client_sans_son_nom_complet(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    ancien(dupont, conversation["id"], "Faites-vous les chignons de mariage ?")

    vue = lea.client.get("/api/moi/conversations").json()[0]

    assert vue["cote"] == "prestataire" and vue["avec"] == "Essai Z." and "ZZTEST" not in str(vue)
    assert vue["apercu"] == "Faites-vous les chignons de mariage ?" and vue["non_lus"] == 1


def test_un_prestataire_n_ecrit_pas_en_premier_a_un_inconnu(lea, dupont) -> None:
    inconnu = lea.client.post("/api/conversations", json={"client_id": dupont.id})
    reserver(dupont, lea, a(MARDI, 10))
    apres_un_rendez_vous = lea.client.post("/api/conversations", json={"client_id": dupont.id})

    assert inconnu.status_code == 403 and "rendez-vous ou un devis" in inconnu.json()["detail"]
    assert apres_un_rendez_vous.status_code == 201 and apres_un_rendez_vous.json()["cote"] == "prestataire"


def test_on_ne_s_ecrit_pas_a_soi_meme_ni_a_un_prestataire_en_pause(lea, dupont) -> None:
    soi_meme = lea.client.post("/api/conversations", json={"prestataire_id": id_prestataire(lea)})
    lea.client.post("/api/moi/prestataire/statut", json={"action": "pause"})
    en_pause = dupont.client.post("/api/conversations", json={"prestataire_id": id_prestataire(lea)})

    assert soi_meme.status_code == 400 and "vous-même" in soi_meme.json()["detail"]
    assert en_pause.status_code == 400 and "pas joignable" in en_pause.json()["detail"]


def test_un_autre_ne_lit_pas_ma_conversation(lea, dupont, fabrique_compte) -> None:
    conversation = commencer(dupont, lea)
    curieux = fabrique_compte()

    assert curieux.client.get(f"/api/conversations/{conversation['id']}").status_code == 404
    assert envoyer(curieux, conversation["id"], "merci").status_code == 404
    assert curieux.client.get("/api/moi/conversations").json() == []
    assert fabrique_compte().client.get("/api/conversations/999999").status_code == 404


# ---------- Messages tout faits (lot 19.2 : plus de texte libre) ----------


def test_plus_de_texte_libre_ni_de_photo(lea, dupont) -> None:
    conversation = commencer(dupont, lea)

    libre = dupont.client.post(f"/api/conversations/{conversation['id']}/messages", data={"texte": "Bonjour"})
    inconnu = envoyer(dupont, conversation["id"], "bonjour_libre")
    pas_pour_lui = envoyer(dupont, conversation["id"], "photos")  # une question réservée au prestataire

    assert libre.status_code == 410 and "n'existent plus" in libre.json()["detail"]
    assert inconnu.status_code == 400 and pas_pour_lui.status_code == 400 and "dans la liste" in inconnu.json()["detail"]
    assert lire(dupont, conversation["id"])["messages"] == []


def test_la_liste_depend_du_cote_et_du_rendez_vous(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    codes = lambda compte: [c["code"] for c in compte.client.get(f"/api/conversations/{conversation['id']}/tout-faits").json()]  # noqa: E731

    client_avant, prestataire_avant = codes(dupont), codes(lea)
    en_route_trop_tot = envoyer(lea, conversation["id"], "en_route")
    reserver(dupont, lea, a(MARDI, 10))

    assert {"contact", "disponible", "deplacement", "devis", "merci"} <= set(client_avant)
    assert "photos" not in client_avant and "donner_telephone" not in client_avant  # une réponse ne s'envoie pas seule
    assert {"contact", "photos", "details", "merci"} <= set(prestataire_avant) and "devis" not in prestataire_avant
    assert "en_route" not in prestataire_avant and "en_route" in codes(lea)
    assert en_route_trop_tot.status_code == 400 and "rendez-vous ensemble" in en_route_trop_tot.json()["detail"]


def test_question_puis_reponse_en_un_clic_et_compteur_rouge(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    envoi = envoyer(dupont, conversation["id"], "deplacement")
    question = envoi.json()["messages"][0]
    avant = lea.client.get("/api/moi/conversations/non-lues").json()["nombre"]
    vue_par_lea = lire(lea, conversation["id"])["messages"][0]  # ouvrir = lire
    apres = lea.client.get("/api/moi/conversations/non-lues").json()["nombre"]
    deux_fois = envoyer(dupont, conversation["id"], "deplacement")
    soi_meme = envoyer(dupont, conversation["id"], "oui_deplacement", question["id"])
    mauvaise = envoyer(lea, conversation["id"], "oui_devis", question["id"])

    reponse = envoyer(lea, conversation["id"], "oui_deplacement", question["id"])
    encore = envoyer(lea, conversation["id"], "non_deplacement", question["id"])
    fil = lire(dupont, conversation["id"])["messages"]

    assert envoi.status_code == 201 and question["texte"] == "Vous déplacez-vous jusqu'à chez moi ?" and question["de_moi"]
    assert question["reponses"] == []  # pas de boutons chez celui qui demande
    assert [r["code"] for r in vue_par_lea["reponses"]] == ["oui_deplacement", "non_deplacement"]
    assert (avant, apres) == (1, 0)
    assert deux_fois.status_code == 400 and "attendez la réponse" in deux_fois.json()["detail"]
    assert soi_meme.status_code == 400 and mauvaise.status_code == 400
    assert reponse.status_code == 201 and encore.status_code == 400 and "déjà répondu" in encore.json()["detail"]
    assert [(m["de_moi"], m["texte"]) for m in fil] == [(True, "Vous déplacez-vous jusqu'à chez moi ?"),
                                                        (False, "Oui, je me déplace chez vous.")]
    assert fil[0]["repondu"] is True and fil[0]["lu"] is True
    assert envoyer(dupont, conversation["id"], "deplacement").status_code == 201  # répondue : on peut redemander


def test_donner_son_contact_visible_3_mois(lea, dupont, base: Session) -> None:
    conversation = commencer(dupont, lea)
    question = envoyer(dupont, conversation["id"], "contact").json()["messages"][0]
    base.execute(text("UPDATE compte SET telephone = NULL WHERE id = :id"), {"id": lea.id})
    base.commit()
    sans_numero = envoyer(lea, conversation["id"], "donner_telephone", question["id"])
    base.execute(text("UPDATE compte SET telephone = '0612345678' WHERE id = :id"), {"id": lea.id})
    base.commit()

    donne = envoyer(lea, conversation["id"], "donner_telephone", question["id"])
    chez_dupont = lire(dupont, conversation["id"])["messages"][1]
    base.execute(text("UPDATE message SET cree_le = cree_le - interval '91 days' WHERE repond_a_id = :q"), {"q": question["id"]})
    base.commit()
    plus_tard = lire(dupont, conversation["id"])["messages"][1]

    assert sans_numero.status_code == 400 and "Mes informations" in sans_numero.json()["detail"]
    assert donne.status_code == 201 and chez_dupont["texte"] == "Voici mon téléphone." and chez_dupont["coordonnee"] == "0612345678"
    assert plus_tard["coordonnee"] is None


def test_refuser_de_donner_son_contact(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    question = envoyer(lea, conversation["id"], "contact").json()["messages"][0]  # le prestataire demande aussi

    refus = envoyer(dupont, conversation["id"], "refuser_contact", question["id"])

    assert refus.status_code == 201
    assert lire(lea, conversation["id"])["messages"][1]["texte"] == "Je préfère ne pas donner mes coordonnées pour l'instant."
    assert lire(lea, conversation["id"])["messages"][1]["coordonnee"] is None


# ---------- Anciens messages libres (écrits avant le lot 19.2 : toujours lisibles) ----------


def test_anciennes_photos_vues_par_les_deux_seulement(lea, dupont, fabrique_compte) -> None:
    conversation = commencer(dupont, lea)
    photo = lambda n: (f"fuite{n}.jpg", JPG + bytes([n]), "image/jpeg")  # noqa: E731

    seule = ancien(dupont, conversation["id"], "", [photo(1), photo(2)])  # des photos sans texte
    message = seule["messages"][0]

    assert message["nombre_photos"] == 2 and seule["apercu"] == "Photo"
    assert lea.client.get(f"/api/messages/{message['id']}/photos/2").content == JPG + bytes([2])
    assert fabrique_compte().client.get(f"/api/messages/{message['id']}/photos/1").status_code == 404
    assert dupont.client.get(f"/api/messages/{message['id']}/photos/3").status_code == 404


# ---------- Coordonnées masquées avant le premier rendez-vous ----------


def test_coordonnees_masquees_puis_visibles_apres_la_reservation(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    ancien(lea, conversation["id"], "Appelez-moi au 06 12 34 56 78 ou écrivez à lea@exemple.fr, merci")

    avant = lire(dupont, conversation["id"])
    apercu_avant = dupont.client.get("/api/moi/conversations").json()[0]["apercu"]
    reserver(dupont, lea, a(MARDI, 10))
    apres = lire(dupont, conversation["id"])

    assert avant["coordonnees_masquees"] is True
    assert "06 12" not in avant["messages"][0]["texte"] and "lea@" not in avant["messages"][0]["texte"]
    assert avant["messages"][0]["texte"].count("(coordonnées masquées jusqu'à la réservation)") == 2
    assert "06 12" not in apercu_avant
    assert apres["coordonnees_masquees"] is False and "06 12 34 56 78" in apres["messages"][0]["texte"]


def test_masquer_les_formes_courantes() -> None:
    masque = messagerie.MASQUE

    assert messagerie.masquer("au 0612345678.") == f"au {masque}."
    assert messagerie.masquer("mon +33 6 12 34 56 78") == f"mon {masque}"
    assert messagerie.masquer("tom.l+pro@mail.example.com !") == f"{masque} !"
    assert messagerie.masquer("Rendez-vous à 10 h, 200 m², 35 €, le 12/10/2026") == "Rendez-vous à 10 h, 200 m², 35 €, le 12/10/2026"


# ---------- Mail après 15 minutes sans lecture ----------


def test_mail_seulement_si_pas_lu_au_bout_de_15_minutes(lea, dupont, base: Session, mails_envoyes) -> None:
    recus = lambda: [m for m in mails_envoyes if m["a"] == lea.email and "vous a écrit" in m["sujet"]]  # noqa: E731
    conversation = commencer(dupont, lea)
    ancien(dupont, conversation["id"], "Bonjour, êtes-vous libre samedi ?")
    maintenant = datetime.now(UTC)

    messagerie.prevenir_par_mail(base, maintenant)
    trop_tot = len(recus())
    vieillir(base, conversation["id"], 20)
    messagerie.prevenir_par_mail(base, maintenant)
    base.commit()
    envoye = len(recus())
    messagerie.prevenir_par_mail(base, maintenant)
    deux_fois = len(recus())

    assert (trop_tot, envoye, deux_fois) == (0, 1, 1)
    assert "Essai Z." in recus()[0]["sujet"] and "samedi" not in recus()[0]["texte"]  # le message n'est pas recopié


def test_pas_de_mail_si_le_message_est_lu_ni_deux_dans_l_heure(lea, dupont, base: Session, mails_envoyes) -> None:
    # (la base de test contient aussi les conversations des autres tests : on compte les mails reçus par Léa)
    recus = lambda: len([m for m in mails_envoyes if m["a"] == lea.email and "vous a écrit" in m["sujet"]])  # noqa: E731
    conversation = commencer(dupont, lea)
    envoyer(dupont, conversation["id"], "merci")
    lire(lea, conversation["id"])  # Léa lit tout de suite
    vieillir(base, conversation["id"], 20)
    messagerie.prevenir_par_mail(base, datetime.now(UTC))
    lu = recus()

    envoyer(dupont, conversation["id"], "bien_recu")
    vieillir(base, conversation["id"], 20)
    messagerie.prevenir_par_mail(base, datetime.now(UTC))
    base.commit()
    premier = recus()
    envoyer(dupont, conversation["id"], "merci")
    vieillir(base, conversation["id"], 20)
    messagerie.prevenir_par_mail(base, datetime.now(UTC))
    dans_l_heure = recus()
    messagerie.prevenir_par_mail(base, datetime.now(UTC) + reglages.MESSAGE_MAIL_ECART)
    plus_tard = recus()

    assert (lu, premier, dans_l_heure, plus_tard) == (0, 1, 1, 2)


# ---------- Supprimer un message (demande de Raphael du 26/11/2026) ----------


def supprimer(compte, message_id: int):
    return compte.client.post(f"/api/messages/{message_id}/supprimer", json={})


def test_supprimer_mon_message_chez_les_deux(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    photo = ("evier.jpg", JPG + bytes([7]), "image/jpeg")
    message = ancien(dupont, conversation["id"], "Je passe demain à 9h", [photo])["messages"][0]

    reponse = supprimer(dupont, message["id"])
    chez_lea = lire(lea, conversation["id"])["messages"][0]
    apercu_lea = lea.client.get("/api/moi/conversations").json()[0]["apercu"]

    assert reponse.status_code == 200, reponse.text
    moi = reponse.json()["messages"][0]
    assert moi["supprime"] is True and moi["texte"] == "Message supprimé" and moi["nombre_photos"] == 0
    assert chez_lea["supprime"] is True and chez_lea["texte"] == "Message supprimé" and "9h" not in str(chez_lea)
    assert apercu_lea == "Message supprimé"
    assert lea.client.get(f"/api/messages/{message['id']}/photos/1").status_code == 404  # photo cachée aussi
    assert supprimer(dupont, message["id"]).status_code == 400  # déjà supprimé


def test_on_ne_supprime_que_ses_propres_messages(lea, dupont, fabrique_compte, base: Session) -> None:
    conversation = commencer(dupont, lea)
    message = ancien(dupont, conversation["id"], "Bonjour Léa")["messages"][0]
    information = messagerie.informer(base, base.get_one(messagerie.Conversation, conversation["id"]), lea.id,
                                      "Essai Z. a refusé la proposition", datetime.now(UTC))
    base.commit()

    par_l_autre = supprimer(lea, message["id"])
    par_un_inconnu = supprimer(fabrique_compte(), message["id"])
    ligne_de_rafals = supprimer(lea, information.id)

    assert par_l_autre.status_code == 403 and "vos propres messages" in par_l_autre.json()["detail"]
    assert par_un_inconnu.status_code == 404 and ligne_de_rafals.status_code == 403
    assert lire(lea, conversation["id"])["messages"][0]["texte"] == "Bonjour Léa"


def test_un_vieux_message_se_supprime_aussi(lea, dupont, base: Session) -> None:
    """À tout moment (choix de Raphael) : même 6 mois après."""
    conversation = commencer(dupont, lea)
    message = ancien(dupont, conversation["id"], "Vous êtes une radine")["messages"][0]
    vieillir(base, conversation["id"], 60 * 24 * 180)

    assert supprimer(dupont, message["id"]).status_code == 200


def test_message_supprime_ni_compte_rouge_ni_mail(lea, dupont, base: Session, mails_envoyes) -> None:
    recus = lambda: len([m for m in mails_envoyes if m["a"] == lea.email and "vous a écrit" in m["sujet"]])  # noqa: E731
    conversation = commencer(dupont, lea)
    message = ancien(dupont, conversation["id"], "Oups, pas pour vous")["messages"][0]
    supprimer(dupont, message["id"])
    vieillir(base, conversation["id"], 20)

    messagerie.prevenir_par_mail(base, datetime.now(UTC))
    vue = lea.client.get("/api/moi/conversations").json()[0]

    assert recus() == 0 and vue["non_lus"] == 0


def test_l_administrateur_lit_encore_un_message_supprime_si_signale(lea, dupont, fabrique_compte) -> None:
    conversation = commencer(dupont, lea)
    message = ancien(lea, conversation["id"], "Vous êtes une radine")["messages"][0]
    supprimer(lea, message["id"])
    dupont.client.post(f"/api/conversations/{conversation['id']}/signaler", json={"motif": "Il m'a insultée puis effacé"})

    fil = fabrique_compte(administrateur=True).client.get(f"/api/admin/conversations/{conversation['id']}").json()

    assert fil["messages"][0]["texte"] == "Vous êtes une radine" and fil["messages"][0]["supprime_le"] is not None


def test_message_supprime_dans_telecharger_mes_donnees(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    message = ancien(lea, conversation["id"], "Je passe à 9h")["messages"][0]
    supprimer(lea, message["id"])

    chez_lea = lea.client.get("/api/moi/donnees").json()["conversations"][0]["messages"][0]
    chez_dupont = dupont.client.get("/api/moi/donnees").json()["conversations"][0]["messages"][0]

    assert chez_lea["texte"] == "Je passe à 9h" and chez_lea["supprime_le"]  # son auteur le retrouve, marqué
    assert chez_dupont["texte"] == "Message supprimé" and "supprime_le" in chez_dupont


# ---------- Bloquer, signaler ----------


def test_bloquer_arrete_les_messages_dans_les_deux_sens(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    bloquee = dupont.client.post(f"/api/conversations/{conversation['id']}/bloquer").json()
    de_lea = envoyer(lea, conversation["id"], "merci")
    de_dupont = envoyer(dupont, conversation["id"], "merci")
    par_l_autre = lea.client.post(f"/api/conversations/{conversation['id']}/debloquer")
    debloquee = dupont.client.post(f"/api/conversations/{conversation['id']}/debloquer").json()

    assert bloquee["bloquee"] is True and bloquee["bloquee_par_moi"] is True
    assert de_lea.status_code == 400 and de_dupont.status_code == 400 and "bloquée" in de_lea.json()["detail"]
    assert par_l_autre.status_code == 403 and debloquee["bloquee"] is False
    assert envoyer(lea, conversation["id"], "merci").status_code == 201


def test_l_administrateur_ne_lit_qu_une_conversation_signalee(lea, dupont, fabrique_compte, mails_envoyes) -> None:
    conversation = commencer(dupont, lea)
    ancien(lea, conversation["id"], "Payez-moi 50 € avant que je vienne, au 06 12 34 56 78")
    admin = fabrique_compte(administrateur=True)
    adresse = f"/api/admin/conversations/{conversation['id']}"

    avant = admin.client.get(adresse)
    trop_court = dupont.client.post(f"/api/conversations/{conversation['id']}/signaler", json={"motif": "Nul"})
    signalee = dupont.client.post(f"/api/conversations/{conversation['id']}/signaler",
                                  json={"motif": "Elle insiste pour être payée avant de venir"})
    deux_fois = dupont.client.post(f"/api/conversations/{conversation['id']}/signaler",
                                   json={"motif": "Elle insiste encore pour être payée avant"})
    fil = admin.client.get(adresse)
    liste = [s for s in admin.client.get("/api/admin/signalements").json() if s["conversation_id"] == conversation["id"]]
    prevenue = admin.client.post(f"/api/admin/signalements/{liste[0]['id']}", json={"action": "prevenir", "decision": "Pas de paiement d'avance"})

    assert avant.status_code == 404 and "pas été signalée" in avant.json()["detail"]
    assert trop_court.status_code == 400 and signalee.status_code == 201 and deux_fois.status_code == 400
    # L'administrateur lit le fil en clair (il doit pouvoir juger)
    assert fil.status_code == 200 and "06 12 34 56 78" in fil.json()["messages"][0]["texte"]
    assert fil.json()["messages"][0]["auteur"] == "Karim Benali"
    assert dupont.client.get(adresse).status_code == 403
    assert len(liste) == 1 and liste[0]["prestataire"] == "Karim Benali"
    assert prevenue.status_code == 200 and prevenue.json()["statut"] == "suivi"
    assert any(m["a"] == lea.email and "Pas de paiement d'avance" in m["texte"] for m in mails_envoyes)


def test_un_prestataire_signale_un_client(lea, dupont, fabrique_compte, mails_envoyes) -> None:
    conversation = commencer(dupont, lea)
    ancien(dupont, conversation["id"], "Vous venez gratuitement, sinon je mets un mauvais avis")
    lea.client.post(f"/api/conversations/{conversation['id']}/signaler", json={"motif": "Le client me menace d'un mauvais avis"})
    admin = fabrique_compte(administrateur=True)

    vu = next(s for s in admin.client.get("/api/admin/signalements").json() if s["conversation_id"] == conversation["id"])
    bloquer = admin.client.post(f"/api/admin/signalements/{vu['id']}", json={"action": "bloquer_prestataire", "decision": "Menaces"})
    prevenir = admin.client.post(f"/api/admin/signalements/{vu['id']}", json={"action": "prevenir", "decision": "Restez courtois"})

    assert vu["prestataire_id"] is None and vu["prestataire"] == "Essai ZZTEST (client)"
    assert bloquer.status_code == 400 and "vise un client" in bloquer.json()["detail"]
    assert prevenir.status_code == 200 and any(m["a"] == dupont.email and "Restez courtois" in m["texte"] for m in mails_envoyes)


# ---------- Données personnelles ----------


def test_conversation_effacee_apres_3_ans_sans_message(lea, dupont, base: Session) -> None:
    conversation = commencer(dupont, lea)
    ancien(dupont, conversation["id"], "Bonjour", [("a.jpg", JPG, "image/jpeg")])
    maintenant = datetime.now(UTC)

    trop_tot = messagerie.effacer_les_anciennes(base, maintenant + reglages.MESSAGE_CONSERVATION - timedelta(days=1))
    effacees = messagerie.effacer_les_anciennes(base, maintenant + reglages.MESSAGE_CONSERVATION + timedelta(days=1))
    base.commit()

    # (la base de test contient aussi les conversations des autres tests : on vérifie la nôtre)
    assert trop_tot == 0 and effacees >= 1
    assert dupont.client.get("/api/moi/conversations").json() == []


def test_compte_ferme_les_messages_restent_sans_le_nom(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    ancien(dupont, conversation["id"], "Bonjour, merci pour tout")
    dupont.client.post("/api/moi/fermer", json={"mot_de_passe": MOT_DE_PASSE_TEST})

    vue = lire(lea, conversation["id"])
    refus = envoyer(lea, conversation["id"], "merci")

    assert vue["avec"] == "Personne ayant quitté rafals" and vue["messages"][0]["texte"] == "Bonjour, merci pour tout"
    assert refus.status_code == 400 and "a quitté rafals" in refus.json()["detail"]


def test_mes_conversations_dans_telecharger_mes_donnees(lea, dupont) -> None:
    conversation = commencer(dupont, lea)
    ancien(dupont, conversation["id"], "Bonjour, êtes-vous libre samedi ?")

    donnees = dupont.client.get("/api/moi/donnees").json()

    assert donnees["conversations"] == [{"avec": "Karim Benali", "messages": [
        {"de_moi": True, "texte": "Bonjour, êtes-vous libre samedi ?", "le": donnees["conversations"][0]["messages"][0]["le"]}]}]
