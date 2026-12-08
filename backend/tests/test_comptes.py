"""Un test par règle de .doc/regles-metier/RM-COMPTES.md (lot 1.1)."""

from datetime import UTC, date, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.conftest import MOT_DE_PASSE_TEST, email_essai, jeton_du_mail


def reponse_inscription(client: TestClient, email: str, **modifs: object):
    donnees = {
        "email": email,
        "mot_de_passe": MOT_DE_PASSE_TEST,
        "prenom": "Marie",
        "nom": "ZZTEST Dupont",
        "telephone": "06 12 34 56 78",
        "date_naissance": "1972-03-12",
        **modifs,
    }
    return client.post("/api/comptes", json=donnees)


def connexion(client: TestClient, email: str, mot_de_passe: str = MOT_DE_PASSE_TEST):
    return client.post("/api/connexion", json={"email": email, "mot_de_passe": mot_de_passe})


# ---------- Inscription ----------


def test_inscription_envoie_un_lien_de_verification(client, mails_envoyes) -> None:
    email = email_essai()
    reponse = reponse_inscription(client, email)

    assert reponse.status_code == 201
    assert reponse.json()["email_verifie"] is False
    assert len(mails_envoyes) == 1
    assert mails_envoyes[0]["a"] == email
    assert "/verifier-adresse?jeton=" in mails_envoyes[0]["texte"]


def test_adresse_enregistree_en_minuscules(client, mails_envoyes) -> None:
    email = email_essai()
    reponse = reponse_inscription(client, "  " + email.upper() + " ")

    assert reponse.json()["email"] == email


def test_une_adresse_ne_sert_qu_une_fois(client, mails_envoyes) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    reponse = reponse_inscription(client, email)

    assert reponse.status_code == 409
    assert reponse.json()["detail"] == "Un compte existe déjà avec cette adresse mail."


def test_mot_de_passe_trop_court_refuse(client, mails_envoyes) -> None:
    # RM-COMPTES (03/12/2026) : 6 caractères au moins, aucune autre règle : « abc12 » refusé, « soleil » accepté
    refuse = reponse_inscription(client, email_essai(), mot_de_passe="abc12")
    accepte = reponse_inscription(client, email_essai(), mot_de_passe="soleil")
    simple_accepte = reponse_inscription(client, email_essai(), mot_de_passe="aaaaaa")

    assert refuse.status_code == 400
    assert "au moins 6 caractères" in refuse.json()["detail"]
    assert accepte.status_code == 201
    assert simple_accepte.status_code == 201  # plus de refus des mots de passe « trop simples »


def test_moins_de_16_ans_refuse(client, mails_envoyes) -> None:
    aujourd_hui = datetime.now(UTC).date()
    quinze_ans = date(aujourd_hui.year - 15, aujourd_hui.month, 1)
    seize_ans_pile = aujourd_hui.replace(year=aujourd_hui.year - 16)

    refuse = reponse_inscription(client, email_essai(), date_naissance=quinze_ans.isoformat())
    accepte = reponse_inscription(client, email_essai(), date_naissance=seize_ans_pile.isoformat())

    assert refuse.status_code == 400
    assert "au moins 16 ans" in refuse.json()["detail"]
    assert accepte.status_code == 201


# ---------- Vérification de l'adresse ----------


def test_le_lien_verifie_l_adresse_une_seule_fois(client, mails_envoyes) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    jeton = jeton_du_mail(mails_envoyes[0])

    premier = client.post("/api/comptes/verification", json={"jeton": jeton})
    second = client.post("/api/comptes/verification", json={"jeton": jeton})
    connexion(client, email)

    assert premier.status_code == 200
    assert client.get("/api/moi").json()["email_verifie"] is True
    assert second.status_code == 400
    assert second.json()["detail"] == "Ce lien a déjà été utilisé. Demandez-en un nouveau."


def test_lien_de_verification_expire(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    jeton = jeton_du_mail(mails_envoyes[0])
    base.execute(
        text("UPDATE jeton_mail SET expire_le = now() - interval '1 minute' "
             "WHERE compte_id = (SELECT id FROM compte WHERE email = :e)"),
        {"e": email},
    )
    base.commit()

    reponse = client.post("/api/comptes/verification", json={"jeton": jeton})

    assert reponse.status_code == 400
    assert reponse.json()["detail"] == "Ce lien a expiré. Demandez-en un nouveau."


# ---------- Connexion et blocage ----------


def test_connexion_puis_deconnexion(client, mails_envoyes) -> None:
    email = email_essai()
    reponse_inscription(client, email)

    reponse = connexion(client, email)
    assert reponse.status_code == 200
    assert client.get("/api/moi").json()["email"] == email

    client.post("/api/deconnexion")
    assert client.get("/api/moi").status_code == 401


def test_mauvais_mot_de_passe_meme_message_qu_adresse_inconnue(client, mails_envoyes) -> None:
    email = email_essai()
    reponse_inscription(client, email)

    mauvais = connexion(client, email, "MotDePasseFaux1")
    inconnu = connexion(client, email_essai())

    assert mauvais.status_code == inconnu.status_code == 401
    assert mauvais.json()["detail"] == inconnu.json()["detail"] == "Adresse mail ou mot de passe incorrect."


def test_dix_erreurs_bloquent_1_minute_puis_plus_longtemps(client, mails_envoyes, base: Session) -> None:
    # RM-COMPTES (03/12/2026) : rien avant la 10e erreur ; 1 min à la 10e, 5 min à la 11e ; un mail à chaque blocage
    email = email_essai()
    reponse_inscription(client, email)
    mails_avant = len(mails_envoyes)

    for _ in range(9):
        assert connexion(client, email, "MotDePasseFaux1").status_code == 401
    dixieme = connexion(client, email, "MotDePasseFaux1")
    bon_mot_de_passe_pendant_blocage = connexion(client, email)

    assert dixieme.status_code == 423
    assert "connexion bloquée jusqu'à" in dixieme.json()["detail"]
    assert bon_mot_de_passe_pendant_blocage.status_code == 423
    assert "réessayez après" in bon_mot_de_passe_pendant_blocage.json()["detail"]
    duree = base.execute(text("SELECT bloque_jusqu_au - now() FROM compte WHERE email = :e"), {"e": email}).scalar_one()
    assert timedelta(seconds=50) < duree <= timedelta(minutes=1)
    assert len(mails_envoyes) == mails_avant + 1
    assert "bloquée" in mails_envoyes[-1]["sujet"] and "1 minute" in mails_envoyes[-1]["texte"]
    note = base.execute(
        text("SELECT j.apres FROM journal_action j JOIN compte c ON c.id = j.ligne_id "
             "WHERE j.action = 'bloque_connexion' AND j.table_cible = 'compte' AND c.email = :e"), {"e": email}
    ).scalar_one()
    assert note == {"erreurs": 10, "duree": "1 minute"}

    # La minute passe ; une 11e erreur bloque 5 minutes
    base.execute(text("UPDATE compte SET bloque_jusqu_au = now() - interval '1 second' WHERE email = :e"), {"e": email})
    base.commit()
    assert connexion(client, email, "MotDePasseFaux1").status_code == 423
    duree = base.execute(text("SELECT bloque_jusqu_au - now() FROM compte WHERE email = :e"), {"e": email}).scalar_one()
    assert timedelta(minutes=4) < duree <= timedelta(minutes=5)
    assert "5 minutes" in mails_envoyes[-1]["texte"]

    # Fin du blocage : le bon mot de passe marche
    base.execute(text("UPDATE compte SET bloque_jusqu_au = now() - interval '1 second' WHERE email = :e"), {"e": email})
    base.commit()
    assert connexion(client, email).status_code == 200


def test_duree_du_blocage_suit_le_nombre_d_erreurs() -> None:
    from app.services.comptes import duree_du_blocage

    assert duree_du_blocage(9) is None
    assert duree_du_blocage(10) == timedelta(minutes=1)
    assert duree_du_blocage(11) == timedelta(minutes=5)
    assert duree_du_blocage(12) == timedelta(minutes=15)
    assert duree_du_blocage(13) == duree_du_blocage(40) == timedelta(hours=1)


def test_une_connexion_reussie_remet_le_compteur_a_zero(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    for _ in range(4):
        connexion(client, email, "MotDePasseFaux1")

    connexion(client, email)

    echecs = base.execute(text("SELECT echecs_connexion FROM compte WHERE email = :e"), {"e": email}).scalar_one()
    assert echecs == 0


def test_session_expiree_apres_6_mois(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    connexion(client, email)
    assert client.get("/api/moi").status_code == 200

    expire = base.execute(
        text("SELECT expire_le - cree_le FROM session WHERE compte_id = (SELECT id FROM compte WHERE email = :e)"),
        {"e": email},
    ).scalar_one()
    base.execute(
        text("UPDATE session SET expire_le = now() - interval '1 second' "
             "WHERE compte_id = (SELECT id FROM compte WHERE email = :e)"),
        {"e": email},
    )
    base.commit()

    assert expire == timedelta(days=183)
    assert client.get("/api/moi").status_code == 401


# ---------- Mot de passe oublié ----------


def test_mot_de_passe_oublie_adresse_inconnue_meme_reponse_sans_mail(client, mails_envoyes) -> None:
    reponse = client.post("/api/mot-de-passe/oubli", json={"email": email_essai()})

    assert reponse.status_code == 200
    assert mails_envoyes == []


def test_mot_de_passe_oublie_change_le_mot_de_passe(client, mails_envoyes) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    connexion(client, email)
    client.post("/api/mot-de-passe/oubli", json={"email": email})
    jeton = jeton_du_mail(mails_envoyes[-1])

    reponse = client.post("/api/mot-de-passe/nouveau", json={"jeton": jeton, "mot_de_passe": "JardinVert2027"})

    assert reponse.status_code == 200
    assert client.get("/api/moi").status_code == 401  # les appareils déjà connectés sont déconnectés
    assert connexion(client, email).status_code == 401  # l'ancien mot de passe ne marche plus
    assert connexion(client, email, "JardinVert2027").status_code == 200


def test_lien_mot_de_passe_valable_1_heure(client, mails_envoyes, base: Session) -> None:
    # RM-COMPTES : lien envoyé à 14 h 00, cliqué à 15 h 10 → expiré
    email = email_essai()
    reponse_inscription(client, email)
    client.post("/api/mot-de-passe/oubli", json={"email": email})
    jeton = jeton_du_mail(mails_envoyes[-1])
    duree = base.execute(
        text("SELECT expire_le - cree_le FROM jeton_mail WHERE usage = 'mot_de_passe' "
             "AND compte_id = (SELECT id FROM compte WHERE email = :e)"),
        {"e": email},
    ).scalar_one()
    base.execute(
        text("UPDATE jeton_mail SET cree_le = now() - interval '70 minutes', expire_le = now() - interval '10 minutes' "
             "WHERE usage = 'mot_de_passe' AND compte_id = (SELECT id FROM compte WHERE email = :e)"),
        {"e": email},
    )
    base.commit()

    reponse = client.post("/api/mot-de-passe/nouveau", json={"jeton": jeton, "mot_de_passe": "JardinVert2027"})

    assert duree == timedelta(hours=1)
    assert reponse.status_code == 400
    assert reponse.json()["detail"] == "Ce lien a expiré. Demandez-en un nouveau."


def test_nouveau_mot_de_passe_trop_court_refuse(client, mails_envoyes) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    client.post("/api/mot-de-passe/oubli", json={"email": email})
    jeton = jeton_du_mail(mails_envoyes[-1])

    reponse = client.post("/api/mot-de-passe/nouveau", json={"jeton": jeton, "mot_de_passe": "abc12"})

    assert reponse.status_code == 400
    assert "au moins 6 caractères" in reponse.json()["detail"]


def test_mot_de_passe_jamais_stocke_en_clair(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)

    hache = base.execute(text("SELECT mot_de_passe_hache FROM compte WHERE email = :e"), {"e": email}).scalar_one()

    assert MOT_DE_PASSE_TEST not in hache
    assert hache.startswith("$argon2")


# ---------- Liens envoyés par mail (lot 19.7, 03/12/2026) ----------


def test_lien_de_verification_valable_24_heures(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)

    duree = base.execute(
        text("SELECT expire_le - cree_le FROM jeton_mail WHERE usage = 'verification' "
             "AND compte_id = (SELECT id FROM compte WHERE email = :e)"),
        {"e": email},
    ).scalar_one()

    assert duree == timedelta(hours=24)
    assert "24 heures" in mails_envoyes[0]["texte"]


def _vieillir_les_liens(base: Session, email: str, secondes: int) -> None:
    """Fait comme si les liens du compte avaient été envoyés il y a « secondes » secondes."""
    base.execute(
        text("UPDATE jeton_mail SET cree_le = cree_le - make_interval(secs => :s) "
             "WHERE compte_id = (SELECT id FROM compte WHERE email = :e)"),
        {"e": email, "s": secondes},
    )
    base.commit()


def test_30_secondes_entre_deux_liens_de_verification(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)  # 1er lien, à l'inscription

    trop_tot = client.post("/api/comptes/verification/renvoi", json={"email": email})
    assert trop_tot.status_code == 200  # même réponse, mais aucun mail : le lien d'avant reste valable
    assert len(mails_envoyes) == 1

    _vieillir_les_liens(base, email, 31)
    client.post("/api/comptes/verification/renvoi", json={"email": email})
    assert len(mails_envoyes) == 2


def test_un_nouveau_lien_rend_l_ancien_inutilisable(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    ancien = jeton_du_mail(mails_envoyes[0])
    _vieillir_les_liens(base, email, 31)
    client.post("/api/comptes/verification/renvoi", json={"email": email})
    nouveau = jeton_du_mail(mails_envoyes[-1])

    refuse = client.post("/api/comptes/verification", json={"jeton": ancien})
    accepte = client.post("/api/comptes/verification", json={"jeton": nouveau})

    assert refuse.status_code == 400
    assert accepte.status_code == 200


def test_mot_de_passe_oublie_30_secondes_et_ancien_lien_inutilisable(client, mails_envoyes, base: Session) -> None:
    email = email_essai()
    reponse_inscription(client, email)
    client.post("/api/mot-de-passe/oubli", json={"email": email})
    client.post("/api/mot-de-passe/oubli", json={"email": email})  # 2 s plus tard : ignoré
    assert len(mails_envoyes) == 2  # inscription + un seul lien
    ancien = jeton_du_mail(mails_envoyes[-1])

    _vieillir_les_liens(base, email, 31)
    client.post("/api/mot-de-passe/oubli", json={"email": email})
    nouveau = jeton_du_mail(mails_envoyes[-1])

    assert client.post("/api/mot-de-passe/nouveau", json={"jeton": ancien, "mot_de_passe": "soleil"}).status_code == 400
    assert client.post("/api/mot-de-passe/nouveau", json={"jeton": nouveau, "mot_de_passe": "soleil"}).status_code == 200


# ---------- Appareils connectés (lot 19.7, 03/12/2026) ----------


def test_appareils_connectes_liste_et_deconnexion_d_un_seul(client, mails_envoyes) -> None:
    from app.main import app

    email = email_essai()
    reponse_inscription(client, email)
    telephone = TestClient(app, headers={"user-agent": "Mozilla/5.0 (Linux; Android 14) Chrome/130.0 Mobile Safari/537.36"})
    ordinateur = TestClient(app, headers={"user-agent": "Mozilla/5.0 (Windows NT 10.0) Chrome/130.0 Safari/537.36 Edg/130.0"})
    connexion(telephone, email)
    connexion(ordinateur, email)

    liste = ordinateur.get("/api/appareils-connectes").json()
    assert [a["navigateur"] for a in liste] == ["Edge sur Windows", "Chrome sur Android"]
    assert [a["actuel"] for a in liste] == [True, False]
    assert liste[1]["appareil"] == "telephone"

    reponse = ordinateur.post(f"/api/appareils-connectes/{liste[1]['id']}/deconnecter")

    assert reponse.status_code == 200
    assert telephone.get("/api/moi").status_code == 401  # le téléphone doit se reconnecter
    assert ordinateur.get("/api/moi").status_code == 200  # l'ordinateur reste connecté
    assert len(ordinateur.get("/api/appareils-connectes").json()) == 1


def test_on_ne_deconnecte_pas_l_appareil_d_un_autre(client, mails_envoyes) -> None:
    from app.main import app

    marie, paul = email_essai(), email_essai()
    reponse_inscription(client, marie)
    reponse_inscription(client, paul)
    appareil_marie, appareil_paul = TestClient(app), TestClient(app)
    connexion(appareil_marie, marie)
    connexion(appareil_paul, paul)
    session_marie = appareil_marie.get("/api/appareils-connectes").json()[0]["id"]

    reponse = appareil_paul.post(f"/api/appareils-connectes/{session_marie}/deconnecter")

    assert reponse.status_code == 404
    assert appareil_marie.get("/api/moi").status_code == 200


# ---------- Lot 19.8 : code par e-mail sur un appareil nouveau, mot de passe et e-mail changés une fois connecté ----------

TELEPHONE_ANDROID = "Mozilla/5.0 (Linux; Android 14) Chrome/130.0 Mobile Safari/537.36"


def _code_du_mail(mail: dict[str, str]) -> str:
    import re

    trouve = re.search(r"Votre code : (\d{6})", mail["texte"])
    assert trouve, mail["texte"]
    return trouve.group(1)


def test_code_par_email_sur_un_appareil_nouveau_puis_reconnu(client, mails_envoyes, monkeypatch) -> None:
    # Décision de Raphael du 05/12/2026 : code à 6 chiffres par e-mail, seulement sur un appareil nouveau
    from app import reglages
    from app.main import app

    monkeypatch.setattr(reglages, "DOUBLE_AUTHENTIFICATION_PAR_DEFAUT", True)
    email = email_essai()
    assert reponse_inscription(client, email).json()["double_authentification"] is True
    telephone = TestClient(app, headers={"user-agent": TELEPHONE_ANDROID})

    demande = connexion(telephone, email)

    assert demande.status_code == 202
    assert demande.json()["code_demande"] is True and demande.json()["email_masque"].endswith("@example.com")
    assert telephone.get("/api/moi").status_code == 401  # pas encore connecté
    mail = mails_envoyes[-1]
    assert mail["a"] == email and "Chrome sur Android" in mail["texte"] and "10 minutes" in mail["texte"]

    bon = telephone.post("/api/connexion/code", json={"attente": demande.json()["attente"], "code": _code_du_mail(mail)})

    assert bon.status_code == 200 and telephone.get("/api/moi").status_code == 200
    # Le lendemain, sur ce même téléphone : plus de code
    telephone.post("/api/deconnexion")
    mails_avant = len(mails_envoyes)
    assert connexion(telephone, email).status_code == 200
    assert len(mails_envoyes) == mails_avant


def test_l_appareil_de_l_inscription_est_reconnu(client, mails_envoyes, monkeypatch) -> None:
    from app import reglages

    monkeypatch.setattr(reglages, "DOUBLE_AUTHENTIFICATION_PAR_DEFAUT", True)
    email = email_essai()
    reponse_inscription(client, email)

    assert connexion(client, email).status_code == 200  # même navigateur : pas de code juste après l'inscription


def test_code_faux_5_essais_puis_nouveau_code(client, mails_envoyes, monkeypatch) -> None:
    from app import reglages
    from app.main import app

    monkeypatch.setattr(reglages, "DOUBLE_AUTHENTIFICATION_PAR_DEFAUT", True)
    email = email_essai()
    reponse_inscription(client, email)
    ami = TestClient(app)
    attente = connexion(ami, email).json()["attente"]
    bon_code = _code_du_mail(mails_envoyes[-1])
    faux = "000000" if bon_code != "000000" else "111111"

    erreurs = [ami.post("/api/connexion/code", json={"attente": attente, "code": faux}).json()["detail"] for _ in range(5)]
    trop_tard = ami.post("/api/connexion/code", json={"attente": attente, "code": bon_code})

    assert erreurs[0] == "Ce code n'est pas le bon. Il vous reste 4 essais."
    assert erreurs[3] == "Ce code n'est pas le bon. Il vous reste 1 essai."
    assert erreurs[4] == "Trop d'essais : reconnectez-vous pour recevoir un nouveau code."
    assert trop_tard.status_code == 400 and "Reconnectez-vous" in trop_tard.json()["detail"]
    # Se reconnecter envoie un nouveau code, qui marche ; l'ancien ticket reste refusé
    nouvelle = connexion(ami, email).json()["attente"]
    assert ami.post("/api/connexion/code", json={"attente": nouvelle, "code": _code_du_mail(mails_envoyes[-1])}).status_code == 200


def test_code_expire_apres_10_minutes(client, mails_envoyes, base: Session, monkeypatch) -> None:
    from app import reglages
    from app.main import app

    monkeypatch.setattr(reglages, "DOUBLE_AUTHENTIFICATION_PAR_DEFAUT", True)
    email = email_essai()
    reponse_inscription(client, email)
    ami = TestClient(app)
    attente = connexion(ami, email).json()["attente"]
    base.execute(text("UPDATE code_connexion SET expire_le = now() - interval '1 second' "
                      "WHERE compte_id = (SELECT id FROM compte WHERE email = :e)"), {"e": email})
    base.commit()

    reponse = ami.post("/api/connexion/code", json={"attente": attente, "code": _code_du_mail(mails_envoyes[-1])})

    assert reponse.status_code == 400 and "plus valable" in reponse.json()["detail"]


def test_sans_double_authentification_un_email_par_appareil_nouveau(client, mails_envoyes) -> None:
    from app.main import app

    email = email_essai()
    reponse_inscription(client, email)  # comptes de test : double authentification désactivée
    telephone = TestClient(app, headers={"user-agent": TELEPHONE_ANDROID})

    assert connexion(telephone, email).status_code == 200
    assert mails_envoyes[-1]["sujet"] == "rafals : nouvelle connexion à votre compte"
    assert "Chrome sur Android" in mails_envoyes[-1]["texte"]
    telephone.post("/api/deconnexion")
    mails_avant = len(mails_envoyes)
    assert connexion(telephone, email).status_code == 200
    assert len(mails_envoyes) == mails_avant  # appareil déjà connu : pas de nouvel e-mail


def test_desactiver_la_double_authentification_demande_le_mot_de_passe(client, mails_envoyes, monkeypatch) -> None:
    from app import reglages

    monkeypatch.setattr(reglages, "DOUBLE_AUTHENTIFICATION_PAR_DEFAUT", True)
    email = email_essai()
    reponse_inscription(client, email)
    connexion(client, email)

    sans = client.post("/api/moi/double-authentification", json={"active": False, "mot_de_passe": "mauvais"})
    avec = client.post("/api/moi/double-authentification", json={"active": False, "mot_de_passe": MOT_DE_PASSE_TEST})
    remise = client.post("/api/moi/double-authentification", json={"active": True})

    assert sans.status_code == 400
    assert avec.status_code == 200 and avec.json()["double_authentification"] is False
    assert any(m["sujet"] == "rafals : code de connexion désactivé" for m in mails_envoyes)
    assert remise.status_code == 200 and remise.json()["double_authentification"] is True


def test_changer_son_mot_de_passe_deconnecte_les_autres_appareils(client, mails_envoyes) -> None:
    from app.main import app

    email = email_essai()
    reponse_inscription(client, email)
    connexion(client, email)
    telephone = TestClient(app, headers={"user-agent": TELEPHONE_ANDROID})
    connexion(telephone, email)

    faux = client.post("/api/moi/mot-de-passe", json={"actuel": "mauvais", "nouveau": "marmotte"})
    court = client.post("/api/moi/mot-de-passe", json={"actuel": MOT_DE_PASSE_TEST, "nouveau": "abc"})
    bon = client.post("/api/moi/mot-de-passe", json={"actuel": MOT_DE_PASSE_TEST, "nouveau": "marmotte"})

    assert faux.status_code == 400 and "actuel" in faux.json()["detail"]
    assert court.status_code == 400
    assert bon.status_code == 200
    assert client.get("/api/moi").status_code == 200  # cet appareil reste connecté
    assert telephone.get("/api/moi").status_code == 401  # l'autre doit se reconnecter
    assert mails_envoyes[-1]["sujet"] == "rafals : votre mot de passe a changé"
    assert connexion(telephone, email, "marmotte").status_code == 200


def test_changer_son_email_avec_confirmation(client, mails_envoyes, base: Session) -> None:
    email, nouvelle = email_essai(), email_essai()
    reponse_inscription(client, email)
    connexion(client, email)

    faux = client.post("/api/moi/email", json={"mot_de_passe": "mauvais", "nouvel_email": nouvelle})
    reponse = client.post("/api/moi/email", json={"mot_de_passe": MOT_DE_PASSE_TEST, "nouvel_email": nouvelle})

    assert faux.status_code == 400
    assert reponse.status_code == 200
    lien = next(m for m in mails_envoyes if m["a"] == nouvelle)
    prevenu = next(m for m in mails_envoyes if m["a"] == email and "changement d'adresse" in m["sujet"])
    assert "/confirmer-email?jeton=" in lien["texte"] and "•••@example.com" in prevenu["texte"]
    assert client.get("/api/moi").json()["email"] == email  # rien ne change avant le clic

    confirme = client.post("/api/comptes/changer-email", json={"jeton": jeton_du_mail(lien)})
    deux_fois = client.post("/api/comptes/changer-email", json={"jeton": jeton_du_mail(lien)})

    assert confirme.status_code == 200 and client.get("/api/moi").json()["email"] == nouvelle
    assert deux_fois.status_code == 400
    note = base.execute(text("SELECT avant, apres FROM journal_action WHERE action = 'changer_email' AND apres->>'email' = :e"),
                        {"e": nouvelle}).one()
    assert note == ({"email": email}, {"email": nouvelle})


def test_on_ne_prend_pas_l_adresse_d_un_autre_compte(client, mails_envoyes) -> None:
    marie, paul = email_essai(), email_essai()
    reponse_inscription(client, paul)
    reponse_inscription(client, marie)
    connexion(client, marie)

    reponse = client.post("/api/moi/email", json={"mot_de_passe": MOT_DE_PASSE_TEST, "nouvel_email": paul})

    assert reponse.status_code == 409


# ---------- Lot 19.9 : adresse de secours (décision de Raphael du 08/12/2026 : seul moyen de récupération) ----------


def _ajouter_secours(client: TestClient, mails_envoyes, secours: str) -> None:
    reponse = client.post("/api/moi/email-secours", json={"mot_de_passe": MOT_DE_PASSE_TEST, "adresse": secours})
    assert reponse.status_code == 200, reponse.text
    lien = next(m for m in reversed(mails_envoyes) if m["a"] == secours)
    assert "/confirmer-email?secours=1&jeton=" in lien["texte"]
    assert client.post("/api/comptes/email-secours", json={"jeton": jeton_du_mail(lien)}).status_code == 200


def test_ajouter_une_adresse_de_secours(client, mails_envoyes, base: Session) -> None:
    email, secours = email_essai(), email_essai()
    reponse_inscription(client, email)
    connexion(client, email)

    faux = client.post("/api/moi/email-secours", json={"mot_de_passe": "mauvais", "adresse": secours})
    la_meme = client.post("/api/moi/email-secours", json={"mot_de_passe": MOT_DE_PASSE_TEST, "adresse": email})
    reponse = client.post("/api/moi/email-secours", json={"mot_de_passe": MOT_DE_PASSE_TEST, "adresse": secours})

    assert faux.status_code == 400 and la_meme.status_code == 400
    assert reponse.status_code == 200
    assert client.get("/api/moi").json()["email_secours"] is None  # rien avant le clic
    prevenu = next(m for m in mails_envoyes if m["a"] == email and "secours" in m["sujet"])
    assert "•••@example.com" in prevenu["texte"]
    lien = next(m for m in mails_envoyes if m["a"] == secours)
    assert client.post("/api/comptes/email-secours", json={"jeton": jeton_du_mail(lien)}).status_code == 200
    assert client.get("/api/moi").json()["email_secours"] == secours
    note = base.execute(text("SELECT apres FROM journal_action WHERE action = 'email_secours' AND apres->>'email_secours' = :e"),
                        {"e": secours}).scalar_one()
    assert note == {"email_secours": secours}


def test_mot_de_passe_oublie_avec_l_adresse_de_secours(client, mails_envoyes) -> None:
    # Julie n'a plus accès à son adresse principale : elle tape son adresse de secours, le lien y arrive
    email, secours = email_essai(), email_essai()
    reponse_inscription(client, email)
    connexion(client, email)
    _ajouter_secours(client, mails_envoyes, secours)
    mails_avant = len(mails_envoyes)

    client.post("/api/mot-de-passe/oubli", json={"email": secours.upper()})

    nouveaux = mails_envoyes[mails_avant:]
    assert sorted(m["a"] for m in nouveaux) == sorted([email, secours])  # aux deux adresses
    lien = next(m for m in nouveaux if m["a"] == secours)
    assert client.post("/api/mot-de-passe/nouveau", json={"jeton": jeton_du_mail(lien), "mot_de_passe": "marmotte"}).status_code == 200
    assert connexion(client, email, "marmotte").status_code == 200


def test_le_code_de_connexion_part_aussi_a_l_adresse_de_secours(client, mails_envoyes, monkeypatch) -> None:
    from app import reglages
    from app.main import app

    email, secours = email_essai(), email_essai()
    reponse_inscription(client, email)
    connexion(client, email)
    _ajouter_secours(client, mails_envoyes, secours)
    client.post("/api/moi/double-authentification", json={"active": True})
    ami = TestClient(app)

    attente = connexion(ami, email).json()["attente"]

    code = next(m for m in reversed(mails_envoyes) if m["a"] == secours)
    assert "code de connexion" in code["sujet"]
    assert ami.post("/api/connexion/code", json={"attente": attente, "code": _code_du_mail(code)}).status_code == 200


def test_retirer_l_adresse_de_secours(client, mails_envoyes) -> None:
    email, secours = email_essai(), email_essai()
    reponse_inscription(client, email)
    connexion(client, email)
    _ajouter_secours(client, mails_envoyes, secours)

    faux = client.post("/api/moi/email-secours/retirer", json={"mot_de_passe": "mauvais"})
    bon = client.post("/api/moi/email-secours/retirer", json={"mot_de_passe": MOT_DE_PASSE_TEST})

    assert faux.status_code == 400
    assert bon.status_code == 200 and bon.json()["email_secours"] is None
    assert mails_envoyes[-1]["a"] == email and mails_envoyes[-1]["sujet"] == "rafals : adresse de secours retirée"
    mails_avant = len(mails_envoyes)
    client.post("/api/mot-de-passe/oubli", json={"email": secours})
    assert len(mails_envoyes) == mails_avant  # l'ancienne adresse de secours ne sert plus


def test_une_adresse_ne_sert_qu_a_un_compte(client, mails_envoyes) -> None:
    marie, paul, secours = email_essai(), email_essai(), email_essai()
    reponse_inscription(client, paul)
    reponse_inscription(client, marie)
    connexion(client, marie)
    _ajouter_secours(client, mails_envoyes, secours)

    principale_de_paul = client.post("/api/moi/email-secours", json={"mot_de_passe": MOT_DE_PASSE_TEST, "adresse": paul})
    client.post("/api/deconnexion")
    connexion(client, paul)
    secours_de_marie = client.post("/api/moi/email-secours", json={"mot_de_passe": MOT_DE_PASSE_TEST, "adresse": secours})
    devenir_principale = client.post("/api/moi/email", json={"mot_de_passe": MOT_DE_PASSE_TEST, "nouvel_email": secours})

    assert principale_de_paul.status_code == 409
    assert secours_de_marie.status_code == 409
    assert devenir_principale.status_code == 409
