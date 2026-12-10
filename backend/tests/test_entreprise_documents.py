"""« Mon entreprise » > Documents (lot 20.4) : la bibliothèque de fichiers du prestataire.
Règles : RM-ENTREPRISE-DOCUMENTS.md. Les fichiers vont dans le compartiment de test « rafals-test » (vidé au début)."""

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modeles.entreprise_documents import DocumentPro
from app.services import entreprise_documents as service
from app.services import stockage
from app.services.erreurs import ErreurRegle
from tests.test_devis import envoye, paul  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_rendez_vous import dupont  # noqa: F401 (fixture)

ADRESSE = "/api/moi/entreprise/documents"
PDF = b"%PDF-1.4\n% attestation d'essai\n%%EOF\n"
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 200
DOCX = b"PK\x03\x04" + b"\x00" * 100


def deposer(compte, nom_fichier: str = "attestation_decennale.pdf", contenu: bytes = PDF, **donnees):
    return compte.client.post(ADRESSE, files={"fichier": (nom_fichier, contenu, "application/octet-stream")},
                              data={cle: str(valeur) for cle, valeur in donnees.items()})


def mes_documents(compte, **filtres) -> list[dict]:
    reponse = compte.client.get(ADRESSE, params=filtres)
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


@pytest.fixture
def jean(fabrique_prestataire, base: Session):  # noqa: F811
    """Un autre prestataire (SIRET vérifié), pour vérifier que chacun ne voit que ses documents."""
    compte = fabrique_prestataire("Électricien", ())
    # Un SIRET à lui (celui de siret_verifie est déjà pris par Paul : un SIRET ne sert qu'à un profil)
    base.execute(text("UPDATE prestataire SET siret = '73282932000074', siret_statut = 'verifie' WHERE compte_id = :id"),
                 {"id": compte.id})
    base.commit()
    return compte


# ---------- Reconnaître le format (sans la base) ----------


@pytest.mark.parametrize(("nom", "contenu", "attendu"), [
    ("kbis.pdf", PDF, "application/pdf"),
    ("photo.JPG", JPG, "image/jpeg"),
    ("chantier.webp", b"RIFF\x00\x00\x00\x00WEBPVP8 ", "image/webp"),
    ("devis.docx", DOCX, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    ("compta.xlsx", DOCX, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
    ("vieux.doc", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 20, "application/msword"),
    ("faux.pdf", b"MZ\x90\x00 programme", None),  # un programme renommé en .pdf
    ("archive.zip", DOCX, None),  # une archive ZIP quelconque
    ("page.svg", b"<svg onload='alert(1)'>", None),
])
def test_le_format_se_lit_dans_le_fichier(nom, contenu, attendu) -> None:
    if attendu is None:
        with pytest.raises(ErreurRegle):
            service.reconnaitre(contenu, nom)
    else:
        assert service.reconnaitre(contenu, nom) == attendu


def test_textes_montres() -> None:
    assert service.nom_depuis_fichier("kbis_2026.pdf") == "kbis 2026"
    assert service.nom_depuis_fichier(".pdf") == "Document"
    assert service.taille_lisible(245_760) == "240 Ko"
    assert service.taille_lisible(2_202_009) == "2,1 Mo"


# ---------- Déposer, ranger, télécharger, supprimer ----------


def test_deposer_renommer_telecharger_supprimer(paul, base: Session) -> None:  # noqa: F811
    reponse = deposer(paul, dossier="administratif")
    assert reponse.status_code == 201, reponse.text
    document = reponse.json()
    # Nom tiré du fichier, dossier écrit comme le dossier proposé
    assert (document["sorte"], document["nom"], document["dossier"], document["format"], document["taille_octets"]) == (
        "depose", "attestation decennale", "Administratif", "PDF", len(PDF))
    cle = base.get_one(DocumentPro, document["id"]).cle_stockage
    assert stockage.lire(cle) == PDF

    # Aperçu dans le navigateur, puis téléchargement sous son nom
    apercu = paul.client.get(document["lien"])
    assert apercu.status_code == 200 and apercu.content == PDF
    assert apercu.headers["content-type"] == "application/pdf"
    assert apercu.headers["content-disposition"].startswith("inline")
    telecharge = paul.client.get(document["lien"], params={"telecharger": True})
    assert telecharge.headers["content-disposition"].startswith("attachment")

    # Renommer et changer de dossier (dossier libre)
    modifie = paul.client.put(f"{ADRESSE}/{document['id']}", json={"nom": "  Attestation   décennale 2026 ", "dossier": "véhicule"})
    assert modifie.status_code == 200, modifie.text
    assert (modifie.json()["nom"], modifie.json()["dossier"]) == ("Attestation décennale 2026", "Véhicule")
    disposition = paul.client.get(document["lien"], params={"telecharger": True}).headers["content-disposition"]
    assert "filename*=UTF-8''Attestation%20d%C3%A9cennale%202026.pdf" in disposition
    reperes = paul.client.get(f"{ADRESSE}/reperes").json()
    assert reperes["dossiers"] == ["Administratif", "Chantiers", "Clients", "Autre", "Véhicule"]
    assert (reperes["nombre"], reperes["octets"]) == (1, len(PDF))

    # Supprimer : la ligne ET le fichier dans le stockage
    assert paul.client.post(f"{ADRESSE}/{document['id']}/supprimer").status_code == 200
    assert mes_documents(paul) == []
    assert cle not in stockage.lister_cles()
    assert paul.client.get(document["lien"]).status_code == 404


def test_fichiers_refuses(paul, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    refus = deposer(paul, "programme.pdf", b"MZ\x90\x00")
    assert refus.status_code == 400 and "n'est pas accepté" in refus.json()["detail"]
    assert deposer(paul, "vide.pdf", b"").status_code == 400
    assert paul.client.put(f"{ADRESSE}/1", json={"nom": "x", "dossier": "Autre"}).status_code == 404

    monkeypatch.setattr(service, "TAILLE_MAX_OCTETS", 10)
    trop_lourd = deposer(paul)
    assert trop_lourd.status_code == 400 and "trop lourd" in trop_lourd.json()["detail"]


def test_limites_de_place(paul, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    monkeypatch.setattr(service, "NOMBRE_MAX", 1)
    assert deposer(paul).status_code == 201
    refus = deposer(paul, "photo.jpg", JPG)
    assert refus.status_code == 400 and "1 documents" in refus.json()["detail"]

    monkeypatch.setattr(service, "NOMBRE_MAX", 200)
    monkeypatch.setattr(service, "PLACE_MAX_OCTETS", len(PDF) + 50)
    refus = deposer(paul, "photo.jpg", JPG)
    assert refus.status_code == 400 and "Plus assez de place" in refus.json()["detail"]


def test_chacun_ne_voit_que_ses_documents(paul, jean) -> None:  # noqa: F811
    reponse = deposer(paul)
    assert reponse.status_code == 201, reponse.text
    document = reponse.json()
    assert mes_documents(jean) == []
    assert jean.client.get(document["lien"]).status_code == 404
    assert jean.client.put(f"{ADRESSE}/{document['id']}", json={"nom": "Pris", "dossier": "Autre"}).status_code == 404
    assert jean.client.post(f"{ADRESSE}/{document['id']}/supprimer").status_code == 404
    assert len(mes_documents(paul)) == 1


# ---------- Liens et filtres pour les autres onglets ----------


def test_liens_et_documents_joints(paul, jean, dupont, envoye) -> None:  # noqa: F811
    tache = paul.client.post("/api/moi/entreprise/taches", json={"titre": "Chantier Dupont", "echeance": "2027-01-15"})
    assert tache.status_code == 201, tache.text
    prospect = paul.client.post("/api/moi/entreprise/prospects", json={"nom": "Mme Leroy"})
    assert prospect.status_code == 201, prospect.text
    tache_id, prospect_id = tache.json()["id"], prospect.json()["id"]

    # Les choix proposés : son client Mme Dupont (devis envoyé), son prospect, sa tâche
    reperes = paul.client.get(f"{ADRESSE}/reperes").json()
    assert [c["id"] for c in reperes["clients"]] == [dupont.id]
    assert [p["nom"] for p in reperes["prospects"]] == ["Mme Leroy"]
    assert [t["nom"] for t in reperes["taches"]] == ["Chantier Dupont"]

    photo = deposer(paul, "salle_de_bain.jpg", JPG, dossier="Chantiers", client_compte_id=dupont.id, tache_id=tache_id).json()
    assert (photo["format"], photo["tache_nom"], photo["client_compte_id"]) == ("JPG", "Chantier Dupont", dupont.id)
    assert photo["client_nom"]
    devis_leroy = deposer(paul, "devis_leroy.docx", DOCX, prospect_id=prospect_id).json()
    assert (devis_leroy["format"], devis_leroy["prospect_nom"], devis_leroy["dossier"]) == ("Word", "Mme Leroy", "Autre")

    # Toute la bibliothèque : 2 déposés + le devis automatique
    toutes = mes_documents(paul)
    assert {d["cle"] for d in toutes} == {f"depose-{photo['id']}", f"depose-{devis_leroy['id']}", f"devis-{envoye}"}
    automatique = next(d for d in toutes if d["sorte"] == "devis")
    assert automatique["nom"].startswith("Devis D-") and automatique["lien"] == "/devis?onglet=recus"
    # Filtres des autres onglets
    assert [d["id"] for d in mes_documents(paul, tache_id=tache_id)] == [photo["id"]]
    assert [d["id"] for d in mes_documents(paul, prospect_id=prospect_id)] == [devis_leroy["id"]]
    assert {d["cle"] for d in mes_documents(paul, client_compte_id=dupont.id)} == {f"depose-{photo['id']}", f"devis-{envoye}"}

    # Retirer les liens
    sans_lien = paul.client.put(f"{ADRESSE}/{photo['id']}", json={"nom": "Salle de bain", "dossier": "Chantiers"}).json()
    assert (sans_lien["client_compte_id"], sans_lien["tache_id"]) == (None, None)

    # Les liens d'un autre prestataire sont refusés
    assert deposer(jean, tache_id=tache_id).status_code == 404
    assert deposer(jean, prospect_id=prospect_id).status_code == 404
    assert deposer(jean, client_compte_id=dupont.id).status_code == 404


# ---------- Qui entre (SIRET vérifié + prémium, routes/entreprise_acces.py) ----------


def test_refuse_sans_siret_verifie(fabrique_prestataire) -> None:  # noqa: F811
    karim = fabrique_prestataire()  # sans SIRET
    assert karim.client.get(ADRESSE).status_code == 403
    assert deposer(karim).status_code == 403


@pytest.mark.formule_reelle
def test_refuse_en_gratuit(fabrique_prestataire, base: Session) -> None:  # noqa: F811
    karim = fabrique_prestataire()
    siret_verifie(base, karim)  # SIRET vérifié, mais rafals gratuit (formule de départ)
    assert karim.client.get(ADRESSE).status_code == 403
    assert karim.client.get(f"{ADRESSE}/reperes").status_code == 403
    assert deposer(karim).status_code == 403


def test_refuse_sans_connexion(client) -> None:
    assert client.get(ADRESSE).status_code == 401


def test_devis_recu_comme_client_dans_ses_documents(paul, jean, dupont, base: Session) -> None:  # noqa: F811
    """10/12/2026 : plus de Porte-monnaie pour SIRET + prémium ; le devis que Jean reçoit de Paul est dans ses Documents."""
    from tests.test_devis import demander, envoyer

    demande = demander(jean, paul).json()
    devis_id = envoyer(paul, demande["id"]).json()["demande"]["devis"]["id"]

    chez_jean = next(d for d in mes_documents(jean) if d["cle"] == f"devis-{devis_id}")
    assert chez_jean["nom"].startswith("Devis reçu D-") and chez_jean["lien"] == "/devis?onglet=demandes"
    assert [d["nom"] for d in mes_documents(paul) if d["cle"] == f"devis-{devis_id}"][0].startswith("Devis D-")
