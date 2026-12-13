"""Lot 18.4 (11/12/2026 ; RM-PROMOTIONS.md § 3 ; services/promotions.py) : réductions des prestataires, appliquées à la
réservation directe. Karim, électricien à 55 €/h : 2 h = 110 €."""

from datetime import timedelta

from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.test_prestataires import AUJOURD_HUI, fabrique_prestataire, id_commune, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_reservations import cliente, creneau, installer, reserver

FIN = (AUJOURD_HUI + timedelta(days=30)).isoformat()


def ajouter(compte, **donnees):
    return compte.client.post("/api/moi/prestataire/promotions", json={"fin_le": FIN, **donnees})


def prix_du_rdv(base: Session, rdv_id: int) -> tuple[int, int | None]:
    ligne = base.execute(text("SELECT prix_centimes, prix_avant_reduction_centimes FROM rendez_vous WHERE id = :id"), {"id": rdv_id}).one()
    return ligne.prix_centimes, ligne.prix_avant_reduction_centimes


def karim_electricien(fabrique_prestataire, client, base, metiers):  # noqa: F811
    karim = fabrique_prestataire(principal="Électricien", secondaires=())
    siret_verifie(base, karim)
    return karim, installer(karim, client, metiers["Électricien"], 55, immediat=True)


def test_pourcentage_a_chaque_reservation(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    karim, karim_id = karim_electricien(fabrique_prestataire, client, base, metiers)
    ajout = ajouter(karim, metier_id=metiers["Électricien"], genre="pourcentage", valeur=20)
    assert ajout.status_code == 201, ajout.text
    assert ajout.json()["texte"].startswith("−20 % · jusqu'au ")

    # La page publique et la fenêtre « Réserver » montrent la réduction et le prix barré
    metier = client.get(f"/api/prestataires/{karim_id}").json()["metiers"][0]
    assert metier["reduction"].startswith("−20 %") and metier["prix_reduit_centimes"] == 4400
    marion = cliente(fabrique_compte, client)
    dispo, debut = creneau(marion, karim_id, metiers["Électricien"])
    assert (dispo["prix_centimes"], dispo["prix_avant_reduction_centimes"]) == (8800, 11000)

    premiere = reserver(marion, karim_id, metiers["Électricien"], debut)
    assert premiere.status_code == 201, premiere.text
    assert prix_du_rdv(base, premiere.json()["rendez_vous_id"]) == (8800, 11000)
    # La facture (SIRET vérifié) dit la réduction déduite
    libelle = base.execute(text("SELECT l.libelle FROM ligne_facture l JOIN facture f ON f.id = l.facture_id"
                                " WHERE f.rendez_vous_id = :id"), {"id": premiere.json()["rendez_vous_id"]}).scalar_one()
    assert libelle == "Électricien (réduction de 22,00 € déduite)"

    # Raphael (11/12/2026) : « doit y avoir toujours la réduction » : la 2ᵉ réservation de Marion aussi
    dispo, debut = creneau(marion, karim_id, metiers["Électricien"], jour=5)
    assert dispo["prix_centimes"] == 8800 and dispo["reduction"].startswith("−20 %")
    deuxieme = reserver(marion, karim_id, metiers["Électricien"], debut)
    assert prix_du_rdv(base, deuxieme.json()["rendez_vous_id"]) == (8800, 11000)
    paul = cliente(fabrique_compte, client)
    _, debut = creneau(paul, karim_id, metiers["Électricien"], jour=6)
    assert prix_du_rdv(base, reserver(paul, karim_id, metiers["Électricien"], debut).json()["rendez_vous_id"]) == (8800, 11000)
    assert karim.client.get("/api/moi/prestataire/promotions").json()[0]["utilisations"] == 3

    # La carte de « Trouver » montre la réduction sur le métier
    autour = client.get("/api/recherche/autour", params={"commune_id": id_commune(client, "33600", "Pessac")}).json()
    carte = next(c for c in autour["resultats"] if c["prestataire_id"] == karim_id)
    assert carte["prix_reduit_centimes"] == 4400 and carte["metiers"][0]["reduction"].startswith("−20 %")


def test_montant_limite_remplace_puis_arrete(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    karim, karim_id = karim_electricien(fabrique_prestataire, client, base, metiers)
    ajouter(karim, metier_id=metiers["Électricien"], genre="pourcentage", valeur=10)
    # Une nouvelle réduction sur le même métier remplace l'ancienne
    nouvelle = ajouter(karim, metier_id=metiers["Électricien"], genre="montant", valeur=1000, utilisations_max=1)
    assert nouvelle.status_code == 201, nouvelle.text
    liste = karim.client.get("/api/moi/prestataire/promotions").json()
    assert [r["texte"].split(" · ")[0] for r in liste] == ["−10,00 €"]

    marion = cliente(fabrique_compte, client)
    _, debut = creneau(marion, karim_id, metiers["Électricien"])
    assert prix_du_rdv(base, reserver(marion, karim_id, metiers["Électricien"], debut).json()["rendez_vous_id"]) == (10000, 11000)
    # 1 utilisation au plus : le client suivant paie le prix normal
    paul = cliente(fabrique_compte, client)
    dispo, debut = creneau(paul, karim_id, metiers["Électricien"], jour=5)
    assert dispo["reduction"] is None and dispo["prix_centimes"] == 11000

    # Arrêtée : plus rien sur la page
    arret = karim.client.post(f"/api/moi/prestataire/promotions/{liste[0]['id']}/arreter")
    assert arret.status_code == 200, arret.text
    assert karim.client.get("/api/moi/prestataire/promotions").json() == []
    assert client.get(f"/api/prestataires/{karim_id}").json()["metiers"][0]["reduction"] is None


def test_saisies_refusees(fabrique_prestataire, client, base: Session, metiers) -> None:  # noqa: F811
    karim, _ = karim_electricien(fabrique_prestataire, client, base, metiers)
    electricien = metiers["Électricien"]
    assert "90 %" in ajouter(karim, metier_id=electricien, genre="pourcentage", valeur=95).json()["detail"]
    assert "1 000 €" in ajouter(karim, metier_id=electricien, genre="montant", valeur=50).json()["detail"]
    hier = (AUJOURD_HUI - timedelta(days=1)).isoformat()
    assert "passée" in ajouter(karim, metier_id=electricien, genre="pourcentage", valeur=20, fin_le=hier).json()["detail"]
    assert "un de vos métiers" in ajouter(karim, metier_id=metiers["Maçon"], genre="pourcentage", valeur=20).json()["detail"]
    debut_apres = (AUJOURD_HUI + timedelta(days=40)).isoformat()
    assert "avant la date de fin" in ajouter(karim, metier_id=electricien, genre="pourcentage", valeur=20, debut_le=debut_apres).json()["detail"]


def test_administrateur_arrete_une_reduction(fabrique_prestataire, fabrique_compte, client, base: Session, metiers) -> None:  # noqa: F811
    admin = fabrique_compte(administrateur=True)
    karim, karim_id = karim_electricien(fabrique_prestataire, client, base, metiers)
    reduction = ajouter(karim, metier_id=metiers["Électricien"], genre="pourcentage", valeur=50).json()

    liste = [r for r in admin.client.get("/api/admin/promotions").json() if r["prestataire_id"] == karim_id]
    assert len(liste) == 1 and liste[0]["prix_heure_centimes"] == 5500 and liste[0]["texte"].startswith("−50 %")
    assert karim.client.get("/api/admin/promotions").status_code == 403  # réservé aux administrateurs

    assert "motif" in admin.client.post(f"/api/admin/promotions/{reduction['id']}/arreter", json={"motif": "non"}).json()["detail"]
    arret = admin.client.post(f"/api/admin/promotions/{reduction['id']}/arreter",
                              json={"motif": "ZZTEST Prix augmenté juste avant la réduction"})
    assert arret.status_code == 200, arret.text
    assert karim.client.get("/api/moi/prestataire/promotions").json() == []
    notes = karim.client.get("/api/moi/notifications").json()["notifications"]
    assert any(n["titre"] == "Réduction arrêtée" and "ZZTEST Prix augmenté" in n["texte"] for n in notes)
