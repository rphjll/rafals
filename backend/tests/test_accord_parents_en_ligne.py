"""Accord des parents signé en ligne (décision de Raphael du 11/12/2026, « A » ; schema_v57 ; services/accords.py) :
le mineur donne l'adresse d'un parent, le parent reçoit un lien et signe ; avant 15 ans, sans cet accord, le compte peut
seulement regarder (ni message, ni abonnement, ni réservation)."""

import re

from tests.test_prestataires import fabrique_prestataire, id_commune, metiers  # noqa: F401 (fixtures)

LIEN = re.compile(r"/autorisation-parentale\?jeton=(\S+)")


def demander(compte, adresse: str):
    return compte.client.post("/api/moi/accord-parental/parent", json={"email_parent": adresse})


def jeton_du_mail(mails_envoyes, adresse: str) -> str:
    mail = [m for m in mails_envoyes if m["a"] == adresse][-1]
    trouve = LIEN.search(mail["texte"])
    assert trouve, mail["texte"]
    return trouve.group(1)


def signer(client, jeton: str, **modifs):
    donnees = {"jeton": jeton, "accepte": True, "nom_parent": "Sophie Martin", "lien_parent": "mere", "certifie": True} | modifs
    return client.post("/api/autorisation-parentale", json=donnees)


def test_noe_14_ans_bloque_puis_sa_mere_signe(fabrique_compte, fabrique_prestataire, mails_envoyes, client) -> None:  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    karim_id = karim.client.get("/api/moi/prestataire").json()["id"]
    noe = fabrique_compte(age=14)
    moi = noe.client.get("/api/moi").json()
    assert moi["en_attente_des_parents"] is True and moi["accord_parental_attendu"] is True

    # Sans accord : ni conversation, ni abonnement
    ecrire = noe.client.post("/api/conversations", json={"prestataire_id": karim_id})
    abonner = noe.client.post(f"/api/prestataires/{karim_id}/abonnement")
    assert ecrire.status_code == 403 and "accord de tes parents" in ecrire.json()["detail"]
    assert abonner.status_code == 403

    # Noé donne l'adresse de sa mère : elle reçoit le lien et voit qui le demande
    envoi = demander(noe, "maman.zztest@example.com")
    assert envoi.status_code == 200, envoi.text
    assert envoi.json()["statut"] == "en_attente" and envoi.json()["email_parent"] == "maman.zztest@example.com"
    jeton = jeton_du_mail(mails_envoyes, "maman.zztest@example.com")
    page = client.get("/api/autorisation-parentale", params={"jeton": jeton}).json()
    assert page["nom"] == "ZZTEST" and page["age"] == 14

    # Elle signe : Noé peut tout faire, le lien ne resert plus
    assert signer(client, jeton).json() == {"statut": "accepte"}
    moi = noe.client.get("/api/moi").json()
    etat = noe.client.get("/api/moi/accord-parental").json()
    assert moi["en_attente_des_parents"] is False and moi["accord_parental_attendu"] is False
    assert etat["nom_parent"] == "Sophie Martin" and etat["lien_parent"] == "Mère"
    assert noe.client.post("/api/conversations", json={"prestataire_id": karim_id}).status_code == 201
    assert signer(client, jeton).status_code == 400
    assert any(m["a"] == noe.email and "donné son accord" in m["texte"] for m in mails_envoyes)


def test_signature_incomplete_refus_et_renvoi(fabrique_compte, mails_envoyes, client) -> None:
    lea = fabrique_compte(age=13)
    demander(lea, "papa.zztest@example.com")
    premier = jeton_du_mail(mails_envoyes, "papa.zztest@example.com")

    sans_nom = signer(client, premier, nom_parent="Paul")
    sans_case = signer(client, premier, certifie=False)
    sans_lien = signer(client, premier, lien_parent=None)
    assert sans_nom.status_code == 400 and "prénom et votre nom" in sans_nom.json()["detail"]
    assert sans_case.status_code == 400 and sans_lien.status_code == 400

    # Renvoi : l'ancien lien ne marche plus, le nouveau oui ; le père refuse
    demander(lea, "papa.zztest@example.com")
    second = jeton_du_mail(mails_envoyes, "papa.zztest@example.com")
    assert second != premier
    assert client.get("/api/autorisation-parentale", params={"jeton": premier}).status_code == 404
    assert signer(client, second, accepte=False).json() == {"statut": "refuse"}
    etat = lea.client.get("/api/moi/accord-parental").json()
    assert etat["statut"] == "refuse" and lea.client.get("/api/moi").json()["en_attente_des_parents"] is True

    # Après un refus, une nouvelle demande est possible
    assert demander(lea, "maman.zztest@example.com").json()["statut"] == "en_attente"


def test_demandes_refusees(fabrique_compte) -> None:
    noe, adulte = fabrique_compte(age=14), fabrique_compte(age=30)
    pas_verifie = fabrique_compte(age=14, verifie=False)

    assert demander(noe, noe.email).status_code == 400  # sa propre adresse
    assert demander(noe, "pas-une-adresse").status_code == 400
    assert demander(adulte, "maman.zztest@example.com").status_code == 400
    assert demander(pas_verifie, "maman.zztest@example.com").status_code == 403


def test_a_16_ans_il_peut_s_abonner_sans_accord(fabrique_compte, fabrique_prestataire) -> None:  # noqa: F811
    # Lucas, 16 ans : la pause complète ne vaut qu'avant 15 ans ; il lui faut l'accord pour écrire et réserver (règle
    # d'avant), pas pour s'abonner
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    karim_id = karim.client.get("/api/moi/prestataire").json()["id"]
    lucas = fabrique_compte(age=16)
    moi = lucas.client.get("/api/moi").json()

    assert moi["en_attente_des_parents"] is False and moi["accord_parental_attendu"] is True
    assert lucas.client.post(f"/api/prestataires/{karim_id}/abonnement").status_code == 200
    assert lucas.client.post("/api/conversations", json={"prestataire_id": karim_id}).status_code == 403
