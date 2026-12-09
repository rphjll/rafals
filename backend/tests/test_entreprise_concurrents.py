"""« Mon entreprise › Concurrents » (lot 20.5, RM-ENTREPRISE-CONCURRENTS.md ; services/entreprise_concurrents.py,
route /api/moi/entreprise/concurrents) : seuil de 3 prix, rayon 10 / 20 / 50 km, prestataires cachés exclus, médiane.

Les vitriers d'essai sont autour de Strasbourg (les autres tests travaillent autour de Pessac) ; à la fin de chaque
test, ils sont mis en pause pour ne pas compter dans le test suivant (ils restent marqués ZZTEST / @example.com)."""

import pytest
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.modeles.prestataires import Commune
from app.services.entreprise_concurrents import conseil, mediane

STRASBOURG, SCHILTIGHEIM, ILLKIRCH, BISCHHEIM, HAGUENAU, COLMAR = "67482", "67447", "67218", "67043", "67180", "68066"
ADRESSE = "/api/moi/entreprise/concurrents"


@pytest.fixture
def vitriers(fabrique_compte, client, base: Session):
    """Fabrique un vitrier d'essai dans une ville donnée, avec un prix de l'heure. Ex. vitrier(SCHILTIGHEIM, 4500)."""
    crees: list[int] = []
    # Les vitriers d'essai d'un test arrêté en route (seulement les nôtres, marqués « ZZTEST Vitrerie ») : en pause
    base.execute(text("UPDATE prestataire SET statut = 'en_pause' WHERE nom_affiche LIKE 'ZZTEST Vitrerie %' AND statut = 'actif'"))
    base.commit()
    metier_id = next(m["id"] for m in client.get("/api/metiers/recherche", params={"q": "Vitrier"}).json() if m["nom"] == "Vitrier")
    autre_id = next(m["id"] for m in client.get("/api/metiers/recherche", params={"q": "Maçon"}).json() if m["nom"] == "Maçon")

    def fabriquer(code_insee: str, prix_centimes: int | None, *, metier: str = "vitrier"):
        compte = fabrique_compte()
        commune_id = base.scalar(select(Commune.id).where(Commune.code_insee == code_insee))
        principal = metier_id if metier == "vitrier" else autre_id
        reponse = compte.client.post("/api/moi/prestataire", json={
            "nom_affiche": f"ZZTEST Vitrerie {len(crees) + 1}", "metier_principal_id": principal,
            "commune_id": commune_id, "distance_km": 30, "metiers_secondaires": []})
        assert reponse.status_code == 201, reponse.text
        crees.append(reponse.json()["id"])
        if prix_centimes is not None:
            prix = compte.client.post("/api/moi/prestataire/prix", json={"metier_id": principal, "prix_centimes": prix_centimes})
            assert prix.status_code == 200, prix.text
        compte.prestataire_id = crees[-1]
        return compte

    yield fabriquer
    base.execute(text("UPDATE prestataire SET statut = 'en_pause' WHERE id = ANY(:ids)"), {"ids": crees})
    base.commit()


def ouvrir(base: Session, compte) -> None:
    """« Mon entreprise » demande un SIRET vérifié (et le prémium, déjà ouvert partout dans les tests, conftest).
    Remis juste avant chaque appel : les tests lancés en même temps retirent le SIRET d'essai à leur début."""
    base.execute(text("UPDATE prestataire SET siret = '44306184100047', siret_statut = 'verifie' WHERE compte_id = :id"),
                 {"id": compte.id})
    base.commit()


@pytest.fixture
def voir(base: Session):
    """Ex. voir(moi, rayon_km=50) → la réponse de /api/moi/entreprise/concurrents pour ce prestataire."""
    def appeler(compte, **params):
        for _ in range(3):  # un autre test, lancé en même temps, peut avoir retiré le SIRET juste avant l'appel
            ouvrir(base, compte)
            reponse = compte.client.get(ADRESSE, params=params)
            if reponse.status_code != 403:
                break
        return reponse

    return appeler


def vitrier_de(reponse) -> dict:
    assert reponse.status_code == 200, reponse.text
    return next(m for m in reponse.json()["metiers"] if m["metier"] == "Vitrier")


def test_moins_de_trois_prix_aucun_chiffre(vitriers, voir) -> None:
    moi = vitriers(STRASBOURG, 5500)
    vitriers(SCHILTIGHEIM, 4500)
    vitriers(ILLKIRCH, 7000)
    c = vitrier_de(voir(moi))

    # 2 concurrents : on les voit dans la liste (déjà publics dans « Trouver »), mais aucune statistique
    assert c["nombre_concurrents"] == 2 and len(c["concurrents"]) == 2
    assert c["prix"] is None and c["moins_chers"] == 0 and c["plus_chers"] == 0
    assert c["conseil"].startswith("Pas assez de prestataires dans votre zone")
    # Le 3e prix fait apparaître les chiffres
    vitriers(BISCHHEIM, 6000)
    c = vitrier_de(voir(moi))
    assert c["prix"] == {"plus_bas": 4500, "median": 6000, "plus_haut": 7000, "tous": [4500, 6000, 7000]}


def test_prix_median_et_place(vitriers, voir) -> None:
    moi = vitriers(STRASBOURG, 5500)
    for ville, prix in ((SCHILTIGHEIM, 4500), (ILLKIRCH, 7000), (BISCHHEIM, 6000), (SCHILTIGHEIM, 5000)):
        vitriers(ville, prix)
    vitriers(ILLKIRCH, None)  # sans prix : compté comme concurrent, pas dans les prix
    c = vitrier_de(voir(moi))

    assert c["nombre_concurrents"] == 5 and c["nombre_avec_prix"] == 4
    assert c["prix"]["median"] == 5500  # (50 + 60) / 2
    assert (c["moins_chers"], c["plus_chers"]) == (2, 2)
    assert c["mon_prix_centimes"] == 5500 and c["conseil"] == "Votre prix est dans la moyenne de votre zone."
    # Les plus proches d'abord, 5 au plus, sans téléphone ni e-mail
    distances = [x["distance_km"] for x in c["concurrents"]]
    assert distances == sorted(distances) and len(distances) == 5
    assert not {"telephone", "email", "adresse"} & set(c["concurrents"][0])


def test_rayon(vitriers, voir) -> None:
    moi = vitriers(STRASBOURG, 5500)
    haguenau = vitriers(HAGUENAU, 4000)  # ≈ 30 km
    colmar = vitriers(COLMAR, 4000)  # ≈ 60 km

    a_20 = {x["prestataire_id"] for x in vitrier_de(voir(moi)).get("concurrents")}
    a_50 = {x["prestataire_id"] for x in vitrier_de(voir(moi, rayon_km=50))["concurrents"]}
    assert haguenau.prestataire_id not in a_20 and haguenau.prestataire_id in a_50
    assert colmar.prestataire_id not in a_50
    assert voir(moi, rayon_km=30).json()["detail"] == "Choisissez un rayon de 10, 20 ou 50 km."


def test_prestataires_caches_exclus(vitriers, voir, base: Session) -> None:
    moi = vitriers(STRASBOURG, 5500)
    visible = vitriers(SCHILTIGHEIM, 4500)
    en_pause = vitriers(ILLKIRCH, 4000)
    bloque = vitriers(BISCHHEIM, 4000)
    macon = vitriers(SCHILTIGHEIM, 4000, metier="macon")
    base.execute(text("UPDATE prestataire SET statut = 'en_pause' WHERE id = :id"), {"id": en_pause.prestataire_id})
    base.execute(text("UPDATE prestataire SET statut = 'bloque' WHERE id = :id"), {"id": bloque.prestataire_id})
    base.commit()

    ids = {x["prestataire_id"] for x in vitrier_de(voir(moi))["concurrents"]}
    assert ids == {visible.prestataire_id}
    assert macon.prestataire_id not in ids and moi.prestataire_id not in ids


def test_reserve_aux_prestataires(fabrique_compte) -> None:
    client_seul = fabrique_compte()
    assert client_seul.client.get(ADRESSE).status_code == 404


def test_refuse_sans_siret_verifie(vitriers, base: Session) -> None:
    from app.routes.entreprise_acces import MESSAGE_SIRET

    moi = vitriers(STRASBOURG, 5500)
    base.execute(text("UPDATE prestataire SET siret = '44306184100047', siret_statut = 'a_verifier' WHERE id = :id"),
                 {"id": moi.prestataire_id})
    base.commit()
    reponse = moi.client.get(ADRESSE)
    assert reponse.status_code == 403 and reponse.json()["detail"] == MESSAGE_SIRET


@pytest.mark.formule_reelle
def test_refuse_en_gratuit(vitriers, base: Session) -> None:
    from app.services import formules

    moi = vitriers(STRASBOURG, 5500)  # un nouveau prestataire commence en gratuit
    ouvrir(base, moi)
    reponse = moi.client.get(ADRESSE)
    assert reponse.status_code == 403 and reponse.json()["detail"] == formules.MESSAGE_PREMIUM


def test_concurrents_en_gratuit_comptes(vitriers, voir, base: Session) -> None:
    # Les concurrents comparés : tous les prestataires visibles, en gratuit comme en prémium
    moi = vitriers(STRASBOURG, 5500)
    gratuit = vitriers(SCHILTIGHEIM, 4500)
    base.execute(text("UPDATE prestataire SET formule = 'gratuit' WHERE id = :id"), {"id": gratuit.prestataire_id})
    base.commit()
    assert gratuit.prestataire_id in {x["prestataire_id"] for x in vitrier_de(voir(moi))["concurrents"]}


def test_conseils_tires_des_chiffres() -> None:
    from app.services.entreprise_concurrents import Comparatif, Prix

    def avec(mon_prix, moins, plus):
        return Comparatif(1, "Vitrier", True, mon_prix, 4, 4, Prix(4500, 5500, 7000, [4500, 5000, 6000, 7000]), moins, plus,
                          None, 0, 0)

    assert mediane([4500, 5000, 7000]) == 5000 and mediane([4500, 5000, 6000, 7000]) == 5500
    assert conseil(avec(4000, 0, 4), 20) == "Vous êtes le moins cher de votre zone."
    assert conseil(avec(4500, 0, 3), 20) == "Votre prix est parmi les plus bas de votre zone."
    assert conseil(avec(7000, 3, 0), 20) == "Votre prix est parmi les plus hauts de votre zone."
    assert conseil(avec(9000, 4, 0), 20) == "Vous êtes le plus cher de votre zone."
    assert "la moitié demandent 55 € ou moins" in conseil(avec(None, 0, 0), 20)
