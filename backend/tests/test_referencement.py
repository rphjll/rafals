"""Plan du site pour Google (demande de Raphael du 11/12/2026 ; services/referencement.py, route /api/sitemap.xml) :
l'accueil, « Trouver » et chaque prestataire visible ; jamais un prestataire en pause ni une donnée de test."""

from xml.etree import ElementTree

from sqlalchemy import text
from sqlalchemy.orm import Session

from app import config
from app.services import referencement
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)

ESPACE = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def adresses(client) -> list[str]:
    reponse = client.get("/api/sitemap.xml")
    assert reponse.status_code == 200, reponse.text
    assert reponse.headers["content-type"].startswith("application/xml")
    racine = ElementTree.fromstring(reponse.content)  # un XML mal formé lèverait une erreur ici
    return [loc.text or "" for loc in racine.iter(f"{ESPACE}loc")]


def id_de(compte) -> int:
    return compte.client.get("/api/moi/prestataire").json()["id"]


def test_accueil_trouver_et_prestataire_visible(fabrique_prestataire, client) -> None:  # noqa: F811
    # Karim, plombier actif à Pessac : sa page est donnée à Google, avec l'adresse complète du site
    karim = fabrique_prestataire()
    liste = adresses(client)
    base = config.ADRESSE_SITE.rstrip("/")

    assert f"{base}/" in liste and f"{base}/trouver" in liste
    assert f"{base}/prestataires/{id_de(karim)}" in liste
    assert not any("/profil" in a or "/messages" in a or "/catalogue" in a for a in liste)


def test_prestataire_en_pause_absent(fabrique_prestataire, client) -> None:  # noqa: F811
    # Léa met son profil en pause : sa page n'est plus lisible, donc plus donnée à Google
    lea = fabrique_prestataire()
    assert lea.client.post("/api/moi/prestataire/statut", json={"action": "pause"}).status_code == 200

    assert not any(a.endswith(f"/prestataires/{id_de(lea)}") for a in adresses(client))


def test_donnee_de_test_absente(fabrique_prestataire, client, base: Session) -> None:  # noqa: F811
    # Un prestataire « ZZTEST … » (données de test marquées) n'est jamais montré à Google
    marque = fabrique_prestataire()
    base.execute(text("UPDATE prestataire SET nom_affiche = 'ZZTEST Paul Martin' WHERE compte_id = :id"), {"id": marque.id})
    base.commit()

    assert not any(a.endswith(f"/prestataires/{id_de(marque)}") for a in adresses(client))


def test_caracteres_speciaux_echappes() -> None:
    # Une adresse avec « & » reste un XML valide : « &amp; »
    xml = referencement.plan_du_site("https://rafals.fr/", ["/trouver?a=1&b=2"])
    assert "<loc>https://rafals.fr/trouver?a=1&amp;b=2</loc>" in xml
    ElementTree.fromstring(xml)
