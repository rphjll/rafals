"""« Mon entreprise » › « À faire » (lot 20.3) : les tâches du prestataire. Règles : RM-ENTREPRISE-TACHES.md."""

from datetime import UTC, date, datetime, time, timedelta

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.entreprise_taches import Tache
from app.services import entreprise_taches as service
from tests.test_devis import envoye, paul  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_rendez_vous import dupont  # noqa: F401 (fixture)

ADRESSE = "/api/moi/entreprise/taches"
PARIS = reglages.FUSEAU_AFFICHAGE
MERCREDI_15H = datetime(2026, 12, 9, 15, 0, tzinfo=PARIS)  # mercredi 09/12/2026


def aujourd_hui() -> date:
    return datetime.now(PARIS).date()


def ajouter(compte, **donnees):
    return compte.client.post(ADRESSE, json={"titre": "Rappeler Mme Dupont", "echeance": aujourd_hui().isoformat()} | donnees)


def mes_taches(compte, **parametres) -> dict:
    reponse = compte.client.get(ADRESSE, params=parametres)
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


@pytest.fixture
def paul_seul(fabrique_prestataire, base: Session):  # noqa: F811
    """Un autre prestataire (SIRET vérifié), pour vérifier que chacun ne voit que ses tâches."""
    compte = fabrique_prestataire("Maçon", ())
    siret_verifie(base, compte)
    return compte


# ---------- Le rangement (sans la base) ----------


@pytest.mark.parametrize(("echeance", "heure", "groupe"), [
    (date(2026, 12, 8), None, "en_retard"),  # hier
    (date(2026, 12, 9), time(9, 0), "en_retard"),  # aujourd'hui, 9 h passé
    (date(2026, 12, 9), time(17, 0), "aujourd_hui"),
    (date(2026, 12, 9), None, "aujourd_hui"),
    (date(2026, 12, 13), None, "cette_semaine"),  # dimanche
    (date(2026, 12, 14), None, "plus_tard"),  # lundi suivant
])
def test_rangement_a_l_heure_de_paris(echeance, heure, groupe) -> None:
    tache = Tache(titre="Essai", echeance=echeance, heure=heure, priorite="normale", faite_le=None)
    assert service.groupe_de(tache, MERCREDI_15H) == groupe
    tache.faite_le = MERCREDI_15H
    assert service.groupe_de(tache, MERCREDI_15H) == "faites"


def test_mercredi_23h30_en_utc_c_est_deja_jeudi_a_paris() -> None:
    jeudi_00h30_paris = datetime(2026, 12, 9, 23, 30, tzinfo=UTC)
    tache = Tache(titre="Essai", echeance=date(2026, 12, 9), heure=None, priorite="normale", faite_le=None)
    assert service.groupe_de(tache, jeudi_00h30_paris) == "en_retard"


# ---------- Qui peut entrer ----------


def test_il_faut_etre_connecte_et_prestataire(client, dupont) -> None:  # noqa: F811
    assert client.get(ADRESSE).status_code == 401
    assert dupont.client.get(ADRESSE).status_code == 404


def test_refuse_sans_siret_verifie(fabrique_prestataire) -> None:  # noqa: F811
    karim = fabrique_prestataire()  # SIRET absent
    reponse = karim.client.get(ADRESSE)
    assert reponse.status_code == 403 and "SIRET" in reponse.json()["detail"]
    assert ajouter(karim).status_code == 403


@pytest.mark.formule_reelle
def test_refuse_en_gratuit(paul) -> None:  # noqa: F811
    # Paul a un SIRET vérifié, mais un nouveau prestataire commence en gratuit
    assert paul.client.get(ADRESSE).status_code == 403
    assert ajouter(paul).status_code == 403


# ---------- Ajouter, modifier, cocher, retirer ----------


def test_ajout_rapide_puis_detail(paul) -> None:  # noqa: F811
    vide = mes_taches(paul)
    reponse = ajouter(paul, titre="  Acheter   les parpaings ")
    assert reponse.status_code == 201, reponse.text
    tache = reponse.json()
    assert (tache["titre"], tache["priorite"], tache["groupe"], tache["lien_sorte"]) == (
        "Acheter les parpaings", "normale", "aujourd_hui", None)
    assert vide == {"taches": [], "faites_cachees": 0, "compteurs": {"en_retard": 0, "aujourd_hui": 0, "a_venir": 0}}

    demain = (aujourd_hui() + timedelta(days=1)).isoformat()
    modifie = paul.client.put(f"{ADRESSE}/{tache['id']}", json={
        "titre": "Acheter 40 parpaings", "detail": "Chez Point P, 20 x 20 x 50", "echeance": demain, "heure": "08:30",
        "priorite": "urgente"})
    assert modifie.status_code == 200, modifie.text
    assert {k: modifie.json()[k] for k in ("titre", "detail", "echeance", "heure", "priorite")} == {
        "titre": "Acheter 40 parpaings", "detail": "Chez Point P, 20 x 20 x 50", "echeance": demain, "heure": "08:30:00",
        "priorite": "urgente"}
    assert paul.client.get(f"{ADRESSE}/{tache['id']}").json() == modifie.json()


@pytest.mark.parametrize(("donnees", "morceau"), [
    ({"titre": "   "}, "Écrivez ce qu'il y a à faire"),
    ({"titre": "x" * 121}, "trop long"),
    ({"detail": "x" * 2001}, "trop long"),
    ({"priorite": "moyenne"}, "Priorité inconnue"),
    ({"echeance": "2206-01-01"}, "5 ans"),
])
def test_saisie_verifiee(paul, donnees, morceau) -> None:  # noqa: F811
    reponse = ajouter(paul, **donnees)
    assert reponse.status_code == 400 and morceau in reponse.json()["detail"], reponse.text


def test_cocher_decocher_et_compteurs(paul) -> None:  # noqa: F811
    hier = (aujourd_hui() - timedelta(days=1)).isoformat()
    en_retard = ajouter(paul, titre="Relancer le devis", echeance=hier).json()
    ajouter(paul, titre="Plus tard", echeance=(aujourd_hui() + timedelta(days=30)).isoformat())
    avant = mes_taches(paul)
    assert avant["compteurs"] == {"en_retard": 1, "aujourd_hui": 0, "a_venir": 1}
    assert [t["groupe"] for t in avant["taches"]] == ["en_retard", "plus_tard"]

    faite = paul.client.post(f"{ADRESSE}/{en_retard['id']}/faite", json={"faite": True}).json()
    assert faite["groupe"] == "faites" and faite["faite_le"] is not None
    assert mes_taches(paul)["compteurs"]["en_retard"] == 0
    defaite = paul.client.post(f"{ADRESSE}/{en_retard['id']}/faite", json={"faite": False}).json()
    assert (defaite["groupe"], defaite["faite_le"]) == ("en_retard", None)


def test_urgentes_d_abord_puis_par_heure(paul) -> None:  # noqa: F811
    for titre, heure, priorite in (("B", "16:00", "normale"), ("A", "10:00", "normale"), ("Sans heure", None, "normale"),
                                   ("Urgent", "18:00", "urgente")):
        ajouter(paul, titre=titre, heure=heure, priorite=priorite,
                echeance=(aujourd_hui() + timedelta(days=60)).isoformat())
    assert [t["titre"] for t in mes_taches(paul)["taches"]] == ["Urgent", "A", "B", "Sans heure"]


def test_faites_anciennes_cachees(paul, base: Session) -> None:  # noqa: F811
    tache = ajouter(paul, titre="Vieille tâche").json()
    paul.client.post(f"{ADRESSE}/{tache['id']}/faite", json={"faite": True})
    base.execute(text("UPDATE tache SET faite_le = now() - interval '40 days' WHERE id = :id"), {"id": tache["id"]})
    base.commit()
    assert mes_taches(paul) == {"taches": [], "faites_cachees": 1, "compteurs": {"en_retard": 0, "aujourd_hui": 0, "a_venir": 0}}
    assert [t["id"] for t in mes_taches(paul, toutes_faites="true")["taches"]] == [tache["id"]]


def test_retirer(paul) -> None:  # noqa: F811
    tache = ajouter(paul).json()
    assert paul.client.post(f"{ADRESSE}/{tache['id']}/retirer").json() == {"retiree": True}
    assert paul.client.get(f"{ADRESSE}/{tache['id']}").status_code == 404


def test_chacun_ses_taches(paul, paul_seul) -> None:  # noqa: F811
    tache = ajouter(paul).json()
    assert mes_taches(paul_seul)["taches"] == []
    for reponse in (paul_seul.client.get(f"{ADRESSE}/{tache['id']}"),
                    paul_seul.client.put(f"{ADRESSE}/{tache['id']}", json={"titre": "Pris", "echeance": "2027-01-01"}),
                    paul_seul.client.post(f"{ADRESSE}/{tache['id']}/faite", json={"faite": True}),
                    paul_seul.client.post(f"{ADRESSE}/{tache['id']}/retirer")):
        assert reponse.status_code == 404, reponse.text


# ---------- Les liens : client, prospect, devis ----------


def test_lier_un_client_ou_un_devis(paul, dupont, envoye, paul_seul) -> None:  # noqa: F811
    choix = paul.client.get(f"{ADRESSE}/choix").json()
    assert [c["id"] for c in choix["clients"]] == [dupont.id]
    assert len(choix["devis"]) == 1 and choix["devis"][0]["id"] == envoye
    assert choix["devis"][0]["texte"].startswith("Devis D-") and "Essai Z." in choix["devis"][0]["texte"]
    assert isinstance(choix["prospects_disponibles"], bool)

    avec_client = ajouter(paul, client_compte_id=dupont.id).json()
    assert (avec_client["lien_sorte"], avec_client["lien_id"]) == ("client", dupont.id)
    assert avec_client["lien_texte"] == choix["clients"][0]["texte"]
    avec_devis = ajouter(paul, devis_id=envoye).json()
    assert (avec_devis["lien_sorte"], avec_devis["lien_texte"]) == ("devis", choix["devis"][0]["texte"])

    deux = ajouter(paul, client_compte_id=dupont.id, devis_id=envoye)
    assert deux.status_code == 400 and "un seul" in deux.json()["detail"]
    # Le devis et la cliente de Paul ne sont pas à l'autre prestataire
    assert "pas un de vos devis" in ajouter(paul_seul, devis_id=envoye).json()["detail"]
    assert "pas dans vos clients" in ajouter(paul_seul, client_compte_id=dupont.id).json()["detail"]
    assert paul_seul.client.get(f"{ADRESSE}/choix").json()["clients"] == []

    # Retirer le lien en modifiant
    sans = paul.client.put(f"{ADRESSE}/{avec_devis['id']}", json={"titre": "Sans lien", "echeance": avec_devis["echeance"]}).json()
    assert sans["lien_sorte"] is None


def test_compter_taches_pour_le_tableau_de_bord(paul, base: Session) -> None:  # noqa: F811
    from tests.test_messagerie import id_prestataire

    ajouter(paul, echeance=(aujourd_hui() - timedelta(days=2)).isoformat())
    ajouter(paul)
    ajouter(paul, heure="23:59")
    ajouter(paul, echeance=(aujourd_hui() + timedelta(days=10)).isoformat())
    compte = service.compter_taches(base, id_prestataire(paul))
    assert compte["en_retard"] + compte["aujourd_hui"] == 3 and compte["a_venir"] == 1


# ---------- « Télécharger mes données » (RM-ENTREPRISE § E3) ----------


def test_mes_donnees_contiennent_mon_entreprise(paul) -> None:  # noqa: F811
    ajouter(paul, titre="Rappeler Mme Martin", priorite="urgente")
    assert paul.client.post("/api/moi/entreprise/prospects", json={"nom": "ZZTEST Mme Martin"}).status_code == 201

    espace = paul.client.get("/api/moi/donnees").json()["profil_prestataire"]["mon_entreprise"]

    assert [(t["titre"], t["priorite"]) for t in espace["taches"]] == [("Rappeler Mme Martin", "urgente")]
    assert [p["nom"] for p in espace["prospects"]] == ["ZZTEST Mme Martin"]
    assert espace["notes_d_echanges"] == [] and espace["documents_deposes"] == []
