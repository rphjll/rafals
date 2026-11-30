"""Niveau 16, « Simplifier la vie sans compliquer le site » (lots 16.1 à 16.4, 26/11/2026) : refaire la même demande,
prix habituel d'un métier, dernière proposition déjà remplie, ville trouvée depuis l'adresse choisie pendant la frappe.
Règles : RM-DEMANDES.md (« Refaire la même demande », « Prix habituel »), RM-MESSAGES-IHM.md, RM-CLIENTS.md."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import text
from sqlalchemy.orm import Session

from app import reglages
from app.services import propositions
from tests.test_demandes import pelouse, publier
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_propositions import proposer, repondre

PESSAC = (44.786, -0.681)
STRASBOURG = (48.573, 7.752)
# Les propositions de ce fichier sont « vieillies » de 5 ans : le calcul ne compte alors qu'elles, pas celles des
# autres tests (faites aujourd'hui), car une proposition faite « après » la date du calcul n'est jamais comptée.
RECUL = timedelta(days=5 * 365 + 17)


def demande_de_plombier(fabrique_compte, metiers, titre: str) -> int:  # noqa: F811
    reponse = publier(fabrique_compte(), pelouse(metiers["Plombier"], titre=titre,
                                                 description="Le siphon goutte depuis hier soir, sous l'évier."))
    assert reponse.status_code == 201, reponse.text
    return reponse.json()["id"]


def proposer_a(prestataire, demande_id: int, prix_centimes: int, duree_minutes: int = 60) -> int:
    conversation = repondre(prestataire, demande_id).json()["conversation_id"]
    reponse = proposer(prestataire, conversation, demande_id=demande_id, prix_centimes=prix_centimes, duree_minutes=duree_minutes)
    assert reponse.status_code == 201, reponse.text
    return reponse.json()["id"]


def vieillir(base: Session, ids: list[int]) -> datetime:
    base.execute(text("UPDATE proposition SET cree_le = cree_le - make_interval(days => :j) WHERE id = ANY(:ids)"),
                 {"j": RECUL.days, "ids": ids})
    base.commit()
    return datetime.now(UTC) - RECUL + timedelta(hours=1)


# ---------- 16.1 Refaire la même demande ----------


def test_refaire_la_meme_demande(fabrique_compte, metiers) -> None:  # noqa: F811
    julie = fabrique_compte()
    premiere = publier(julie, pelouse(metiers["Plombier"], titre="Ménage 3 h, appartement 60 m²")).json()
    julie.client.post(f"/api/demandes/{premiere['id']}/fermer")
    ancienne = next(d for d in julie.client.get("/api/moi/demandes").json() if d["id"] == premiere["id"])

    # L'écran renvoie ce qu'il a recopié (rien n'a été changé ici) : même adresse, même ville
    refaite = publier(julie, pelouse(
        ancienne["metier_id"], titre=ancienne["titre"], description=ancienne["description"], lieu=ancienne["lieu"],
        budget_centimes=ancienne["budget_centimes"], adresse_ligne=ancienne["adresse_ligne"], code_postal=ancienne["code_postal"],
        code_insee=ancienne["code_insee"], latitude=ancienne["latitude"], longitude=ancienne["longitude"],
    ))

    assert ancienne["code_insee"] == "33318"  # Pessac
    assert refaite.status_code == 201, refaite.text
    assert refaite.json()["ville"] == "Pessac" and refaite.json()["id"] != premiere["id"]
    assert refaite.json()["titre"] == "Ménage 3 h, appartement 60 m²"


# ---------- 16.2 Prix habituel ----------


def test_prix_habituel_seulement_avec_assez_de_propositions(fabrique_prestataire, fabrique_compte, metiers, base: Session) -> None:  # noqa: F811
    karim, sophie, nadia = fabrique_prestataire(), fabrique_prestataire(), fabrique_prestataire()
    fuite = demande_de_plombier(fabrique_compte, metiers, "Fuite sous l'évier")
    robinet = demande_de_plombier(fabrique_compte, metiers, "Robinet qui goutte")
    a_deux = [proposer_a(karim, fuite, 2500), proposer_a(sophie, fuite, 3000), proposer_a(karim, robinet, 3500),
              proposer_a(sophie, robinet, 4000)]
    plombier = metiers["Plombier"]

    quand = vieillir(base, a_deux)
    quatre_de_deux = propositions.prix_habituel(base, plombier, *PESSAC, quand)
    cinq_de_deux = propositions.prix_habituel(base, plombier, *PESSAC, vieillir(base, [proposer_a(sophie, demande_de_plombier(
        fabrique_compte, metiers, "Chasse d'eau cassée"), 3200)]))
    trois = vieillir(base, [proposer_a(nadia, fuite, 4500)])
    vu = propositions.prix_habituel(base, plombier, *PESSAC, trois)
    loin = propositions.prix_habituel(base, plombier, *STRASBOURG, trois)

    assert quatre_de_deux is None  # moins de 5 propositions
    assert cinq_de_deux is None  # 5 propositions, mais de 2 prestataires seulement
    assert vu is not None and vu.nombre == 6
    # 25, 30, 32, 35, 40, 45 € : du 1er quart (30 €) au 3e quart (40 €), arrondis à 5 €
    assert (vu.min_centimes, vu.max_centimes) == (3000, 4000)
    assert loin is None  # à plus de 30 km


def test_prix_habituel_par_l_adresse_du_serveur(fabrique_compte, metiers) -> None:  # noqa: F811
    reponse = fabrique_compte().client.get(
        f"/api/demandes/prix-habituel?metier_id={metiers['Plombier']}&latitude={STRASBOURG[0]}&longitude={STRASBOURG[1]}")

    assert reponse.status_code == 200 and reponse.json() is None  # personne n'a jamais rien proposé là-bas


def test_rang_et_arrondi() -> None:
    assert propositions._rang([2000, 3000, 3500, 4000, 6000], 0.25) == 3000
    assert propositions._rang([2000, 3000, 3500, 4000, 6000], 0.75) == 4000
    assert reglages.PRIX_HABITUEL_PROPOSITIONS_MIN == 5 and reglages.PRIX_HABITUEL_RAYON_KM == 30


# ---------- 16.3 La fenêtre « Faire une proposition » se souvient ----------


def test_derniere_proposition_pour_le_meme_metier(fabrique_prestataire, fabrique_compte, metiers) -> None:  # noqa: F811
    emma = fabrique_prestataire()
    adresse = f"/api/moi/prestataire/derniere-proposition?metier_id={metiers['Plombier']}"

    avant = emma.client.get(adresse)
    proposer_a(emma, demande_de_plombier(fabrique_compte, metiers, "Fuite sous l'évier"), 6000, 60)
    proposer_a(emma, demande_de_plombier(fabrique_compte, metiers, "Robinet qui goutte"), 4500, 90)
    apres = emma.client.get(adresse)
    autre_metier = emma.client.get(f"/api/moi/prestataire/derniere-proposition?metier_id={metiers['Électricien']}")
    pas_prestataire = fabrique_compte().client.get(adresse)

    assert avant.status_code == 200 and avant.json() is None
    assert apres.json() == {"prix_centimes": 4500, "duree_minutes": 90}  # la plus récente
    assert autre_metier.json() is None
    assert pas_prestataire.status_code == 404


# ---------- 16.4 La ville trouvée depuis l'adresse choisie ----------


def test_ville_de_l_adresse_choisie(fabrique_compte) -> None:
    client = fabrique_compte().client

    pessac = client.get("/api/communes/de-l-adresse?code_insee=33318&code_postal=33600")
    paris_11e = client.get("/api/communes/de-l-adresse?code_insee=75111&code_postal=75011")  # code d'arrondissement
    inconnue = client.get("/api/communes/de-l-adresse?code_insee=99999&code_postal=00000")

    assert pessac.status_code == 200 and pessac.json()["nom"] == "Pessac" and "33600" in pessac.json()["codes_postaux"]
    assert paris_11e.status_code == 200 and paris_11e.json()["nom"] == "Paris"
    assert inconnue.status_code == 404
