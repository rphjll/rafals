"""Coordonnées publiques au choix du prestataire (lot 19.15, RM-PRESTATAIRES.md § « Coordonnées publiques du
prestataire ») : rien sans son accord ; téléphone et e-mail chacun avec sa case."""

from sqlalchemy.orm import Session

from app.modeles.comptes import Compte
from tests.test_agenda import lea  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)


def page(client, lea) -> dict:
    identifiant = lea.client.get("/api/moi/prestataire").json()["id"]
    return client.get(f"/api/prestataires/{identifiant}").json()


def regler(lea, telephone: bool, email: bool):
    return lea.client.post("/api/moi/prestataire/coordonnees", json={"telephone": telephone, "email": email})


def test_rien_sans_son_accord(lea, client) -> None:
    publique = page(client, lea)
    reglage = lea.client.get("/api/moi/prestataire/coordonnees").json()

    assert publique["telephone"] is None and publique["email"] is None
    assert reglage["telephone"] is False and reglage["email"] is False and reglage["adresse"] == lea.email


def test_telephone_seul_puis_les_deux(lea, client, base: Session) -> None:
    base.get_one(Compte, lea.id).telephone = "0612345678"
    base.commit()

    assert regler(lea, True, False).status_code == 200
    seul = page(client, lea)
    assert regler(lea, True, True).status_code == 200
    les_deux = page(client, lea)

    assert seul["telephone"] == "0612345678" and seul["email"] is None
    assert les_deux["telephone"] == "0612345678" and les_deux["email"] == lea.email


def test_pas_de_telephone_sans_numero(lea, base: Session) -> None:
    base.get_one(Compte, lea.id).telephone = None
    base.commit()

    refus = regler(lea, True, False)

    assert refus.status_code == 400 and "numéro de téléphone" in refus.json()["detail"]


def test_seul_un_prestataire_regle(fabrique_compte) -> None:
    dupont = fabrique_compte()
    assert dupont.client.post("/api/moi/prestataire/coordonnees", json={"telephone": False, "email": True}).status_code == 404
