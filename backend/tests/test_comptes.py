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
