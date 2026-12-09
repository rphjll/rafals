"""Avis (RM-AVIS.md ; lot 4.7, lot 19.10) : laisser, modifier, supprimer, réponses en fils, injures, note, rappel."""

from datetime import datetime, time, timedelta

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import reglages
from app.services import avis as service
from tests.test_absences import passe
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)

PARIS = reglages.FUSEAU_AFFICHAGE


@pytest.fixture
def rdv_tenu(lea, dupont, base: Session) -> int:
    """Mme Dupont a eu sa coupe chez Léa hier."""
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()
    passe(base, rdv["id"])
    return rdv["id"]


def noter(compte, rdv_id: int, note: int = 5, texte: str = "Ponctuelle et soigneuse, je recommande."):
    return compte.client.post(f"/api/moi/rendez-vous/{rdv_id}/avis", json={"note": note, "texte": texte})


def prestataire_id(lea) -> int:
    return lea.client.get("/api/moi/prestataire").json()["id"]


# ---------- Laisser un avis ----------


def test_laisser_un_avis_apres_un_rendez_vous_tenu(lea, dupont, rdv_tenu, client) -> None:
    reponse = noter(dupont, rdv_tenu)
    publics = client.get(f"/api/prestataires/{prestataire_id(lea)}/avis").json()
    page = client.get(f"/api/prestataires/{prestataire_id(lea)}").json()

    assert reponse.status_code == 201 and reponse.json()["auteur"] == "Essai Z."  # « Essai ZZTEST » → prénom + initiale
    assert publics[0]["note"] == 5 and publics[0]["texte"].startswith("Ponctuelle")
    assert page["note"] == 5 and page["nombre_avis"] == 1


def test_pas_d_avis_avant_le_rendez_vous_ni_deux_fois(lea, dupont, rdv_tenu) -> None:
    a_venir = reserver(dupont, lea, a(MARDI, 11)).json()

    avant = noter(dupont, a_venir["id"])
    noter(dupont, rdv_tenu)
    deuxieme = noter(dupont, rdv_tenu)

    assert avant.status_code == 400 and "rendez-vous tenu" in avant.json()["detail"]
    assert deuxieme.status_code == 400 and "déjà laissé" in deuxieme.json()["detail"]


def test_pas_d_avis_apres_30_jours(dupont, rdv_tenu, base: Session) -> None:
    passe(base, rdv_tenu, jours=31)

    assert noter(dupont, rdv_tenu).status_code == 400


def test_pas_d_avis_sur_un_rendez_vous_avec_absence(lea, dupont, rdv_tenu) -> None:
    lea.client.post(f"/api/moi/prestataire/rendez-vous/{rdv_tenu}/absent")

    assert noter(dupont, rdv_tenu).status_code == 400


@pytest.mark.parametrize(("note", "texte", "morceau"), [
    (6, "Très bien, merci beaucoup", "1 à 5"),
    (4, "Bien", "entre 10 et 1000"),
    (1, "Léa est une CONNASSE !", "Votre avis contient des mots injurieux. Veuillez modifier votre texte avant de le publier."),
])
def test_avis_refuses(dupont, rdv_tenu, note, texte, morceau) -> None:
    reponse = noter(dupont, rdv_tenu, note, texte)

    assert reponse.status_code == 400 and morceau in reponse.json()["detail"]


def test_l_ia_refuse_une_injure_sans_gros_mot(dupont, rdv_tenu) -> None:
    # « ZZINJURE » : marque que la fausse IA des tests juge injurieuse (la vraie lit le sens du texte)
    reponse = noter(dupont, rdv_tenu, 1, "Une arnaqueuse ZZINJURE qui profite des vieux")

    assert reponse.status_code == 400 and "contient des mots injurieux" in reponse.json()["detail"]


def test_ia_en_panne_l_avis_passe_avec_la_liste_seule(dupont, rdv_tenu, ia_de_moderation) -> None:
    ia_de_moderation["panne"] = 1

    assert noter(dupont, rdv_tenu, 4, "Très bien, rien à redire ZZINJURE").status_code == 201


def test_un_mot_seulement_s_il_est_entier(base: Session) -> None:
    assert service.mot_interdit_dans(base, "Une conserve de qualité, un concours réussi") is None
    assert service.mot_interdit_dans(base, "Quel Connard !") == "connard"


def test_on_ne_note_pas_le_rendez_vous_d_un_autre(fabrique_compte, rdv_tenu) -> None:
    assert noter(fabrique_compte(), rdv_tenu).status_code == 404


# ---------- Modifier, supprimer ----------


def test_modifier_puis_supprimer(lea, dupont, rdv_tenu, client) -> None:
    avis = noter(dupont, rdv_tenu, 3, "Correct, sans plus.....").json()

    modifie = dupont.client.post(f"/api/moi/avis/{avis['id']}/modifier", json={"note": 4, "texte": "Finalement très bien."})
    retire = dupont.client.post(f"/api/moi/avis/{avis['id']}/retirer")

    assert modifie.json()["note"] == 4
    assert retire.json()["retire"] is True
    assert client.get(f"/api/prestataires/{prestataire_id(lea)}/avis").json() == []  # sans réponse : il disparaît
    assert client.get(f"/api/prestataires/{prestataire_id(lea)}").json()["nombre_avis"] == 0
    assert dupont.client.post(f"/api/moi/avis/{avis['id']}/modifier", json={"note": 5, "texte": "Encore changé !"}).status_code == 400


def test_supprimer_son_avis_meme_apres_30_jours(dupont, rdv_tenu, base: Session) -> None:
    avis = noter(dupont, rdv_tenu).json()
    passe(base, rdv_tenu, jours=60)

    assert dupont.client.post(f"/api/moi/avis/{avis['id']}/modifier", json={"note": 2, "texte": "Trop tard pour changer"}).status_code == 400
    assert dupont.client.post(f"/api/moi/avis/{avis['id']}/retirer").json()["retire"] is True


# ---------- Réponses en fils (lot 19.10) ----------


def repondre(compte, avis_id: int, texte: str, parent_id: int | None = None):
    return compte.client.post(f"/api/avis/{avis_id}/reponses", json={"texte": texte, "parent_id": parent_id})


def test_tout_le_monde_repond_en_fils_sans_limite(lea, dupont, rdv_tenu, fabrique_compte, client) -> None:
    avis = noter(dupont, rdv_tenu, 2, "En retard d'une heure.").json()
    passant = fabrique_compte()

    fil = repondre(lea, avis["id"], "Bouchon sur la rocade, désolée.").json()
    fil = repondre(dupont, avis["id"], "D'accord, merci de l'explication.", parent_id=fil[0]["id"]).json()
    fil = repondre(passant, avis["id"], "Même chose pour moi la semaine dernière.", parent_id=fil[1]["id"]).json()
    fil = repondre(lea, avis["id"], "Je préviendrai par SMS la prochaine fois.").json()
    publics = client.get(f"/api/prestataires/{prestataire_id(lea)}/avis").json()

    assert [(r["parent_id"], r["role"]) for r in fil] == [(None, "prestataire"), (fil[0]["id"], "client"), (fil[1]["id"], None),
                                                          (None, "prestataire")]
    assert fil[0]["auteur"].endswith(".") and fil[2]["texte"].startswith("Même chose")
    assert publics[0]["reponses"] == fil and publics[0]["note"] == 2  # la note ne change pas


def test_repondre_demande_un_compte_verifie(lea, dupont, rdv_tenu, fabrique_compte, client) -> None:
    avis = noter(dupont, rdv_tenu).json()

    sans_compte = client.post(f"/api/avis/{avis['id']}/reponses", json={"texte": "Bonjour à tous"})
    non_verifie = repondre(fabrique_compte(verifie=False), avis["id"], "Bonjour à tous")

    assert sans_compte.status_code == 401
    assert non_verifie.status_code == 403 and "Confirmez d'abord votre adresse e-mail" in non_verifie.json()["detail"]


def test_une_reponse_injurieuse_est_refusee(lea, dupont, rdv_tenu) -> None:
    avis = noter(dupont, rdv_tenu).json()

    refusee = repondre(lea, avis["id"], "Quelle connasse cette cliente")

    assert refusee.status_code == 400
    assert refusee.json()["detail"] == "Votre réponse contient des mots injurieux. Veuillez modifier votre texte avant de le publier."


def test_chacun_modifie_ou_supprime_seulement_ses_reponses(lea, dupont, rdv_tenu, client) -> None:
    avis = noter(dupont, rdv_tenu).json()
    premiere = repondre(lea, avis["id"], "Merci beaucoup Madame !").json()[0]

    par_un_autre = dupont.client.post(f"/api/reponses-avis/{premiere['id']}/modifier", json={"texte": "Piraté"})
    modifiee = lea.client.post(f"/api/reponses-avis/{premiere['id']}/modifier", json={"texte": "Merci beaucoup, à bientôt !"})
    supprimee_par_un_autre = dupont.client.post(f"/api/reponses-avis/{premiere['id']}/supprimer")

    assert par_un_autre.status_code == 404 and supprimee_par_un_autre.status_code == 404
    assert modifiee.json()[0]["texte"] == "Merci beaucoup, à bientôt !" and modifiee.json()[0]["modifiee"] is True


def test_reponse_supprimee_garde_ses_reponses(lea, dupont, rdv_tenu, client) -> None:
    avis = noter(dupont, rdv_tenu).json()
    mere = repondre(lea, avis["id"], "Merci beaucoup Madame !").json()[0]
    repondre(dupont, avis["id"], "Avec plaisir !", parent_id=mere["id"])
    seule = repondre(lea, avis["id"], "Une petite précision.").json()[2]

    lea.client.post(f"/api/reponses-avis/{mere['id']}/supprimer")
    fil = lea.client.post(f"/api/reponses-avis/{seule['id']}/supprimer").json()
    sous_une_supprimee = repondre(lea, avis["id"], "Encore moi", parent_id=mere["id"])

    # La 1re garde sa place (« Réponse supprimée », sans texte ni auteur) ; la 3e, sans réponse, disparaît
    assert [(r["id"], r["supprimee"], r["texte"], r["auteur"]) for r in fil] == [
        (mere["id"], True, "", ""), (fil[1]["id"], False, "Avec plaisir !", fil[1]["auteur"])]
    assert sous_une_supprimee.status_code == 400


def test_avis_supprime_avec_reponses_reste_affiche(lea, dupont, rdv_tenu, client) -> None:
    avis = noter(dupont, rdv_tenu, 1, "Très déçue par la coupe.").json()
    repondre(lea, avis["id"], "Je vous ai proposé de revenir gratuitement.")

    dupont.client.post(f"/api/moi/avis/{avis['id']}/retirer")
    publics = client.get(f"/api/prestataires/{prestataire_id(lea)}/avis").json()
    directe = repondre(lea, avis["id"], "Encore une réponse")

    assert publics[0]["supprime"] is True and publics[0]["texte"] == "" and publics[0]["note"] == 0
    assert publics[0]["reponses"][0]["texte"].startswith("Je vous ai proposé")
    assert client.get(f"/api/prestataires/{prestataire_id(lea)}").json()["nombre_avis"] == 0  # sa note ne compte plus
    assert directe.status_code == 400 and "supprimé" in directe.json()["detail"]


def test_plus_de_signalement_des_avis(lea, dupont, rdv_tenu, fabrique_compte) -> None:
    avis = noter(dupont, rdv_tenu).json()

    assert lea.client.post(f"/api/moi/prestataire/avis/{avis['id']}/signaler", json={"texte": "Injuste"}).status_code == 404
    assert fabrique_compte(administrateur=True).client.get("/api/admin/avis-signales").status_code == 404


# ---------- Liste des mots interdits (administrateur) ----------


def test_l_administrateur_ajoute_et_retire_un_mot(fabrique_compte, dupont, rdv_tenu) -> None:
    raphael = fabrique_compte(administrateur=True)

    ajoute = raphael.client.post("/api/admin/mots-interdits", json={"mot": "Zzinterdit"})
    refuse = noter(dupont, rdv_tenu, 3, "Un vrai zzinterdit, ce rendez-vous.")
    raphael.client.post(f"/api/admin/mots-interdits/{ajoute.json()['id']}/retirer")
    accepte = noter(dupont, rdv_tenu, 3, "Un vrai zzinterdit, ce rendez-vous.")

    assert ajoute.json()["mot"] == "zzinterdit"
    assert refuse.status_code == 400 and accepte.status_code == 201
    assert dupont.client.get("/api/admin/mots-interdits").status_code == 403


# ---------- La recherche utilise les avis ----------


def test_la_vraie_note_classe_la_recherche(lea, dupont, rdv_tenu, client, metiers, base: Session) -> None:  # noqa: F811
    noter(dupont, rdv_tenu, 4, "Bonne coupe, rapide et efficace.")
    page = client.get("/api/recherche", params={"metier_id": metiers["Coiffeur"], "commune_id": base.execute(
        text("SELECT commune_id FROM prestataire WHERE id = :id"), {"id": prestataire_id(lea)}).scalar_one(), "tri": "note"}).json()

    carte = next(r for r in page["resultats"] if r["prestataire_id"] == prestataire_id(lea))
    assert carte["nouveau"] is False and carte["note"] == 4 and carte["nombre_avis"] == 1


# ---------- Rappel le lendemain ----------


def test_rappel_le_lendemain_une_seule_fois(lea, dupont, base: Session, mails_envoyes) -> None:
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()
    lendemain_10h = datetime.combine(MARDI + timedelta(days=1), time(10, 5), tzinfo=PARIS)

    service.envoyer_rappels(base, lendemain_10h)
    service.envoyer_rappels(base, lendemain_10h + timedelta(hours=1))
    base.commit()

    rappels = [m for m in mails_envoyes if m["a"] == dupont.email and "comment s'est passé" in m["sujet"]]
    assert len(rappels) == 1 and rdv["id"]


def test_moyenne_au_dixieme_le_meme_calcul_partout() -> None:
    """Point 7 (09/12/2026) : arrondi au plus proche, 0,05 vers le haut, en nombres entiers."""
    from app.services import avis as service_avis

    assert [service_avis.moyenne(s, n) for s, n in ((9, 2), (14, 3), (97, 20), (5, 1), (0, 0))] == [4.5, 4.7, 4.9, 5.0, None]
    assert service_avis.moyenne_dixiemes(97, 20) == 49 and service_avis.moyenne_dixiemes(85, 20) == 43  # 4,25 → 4,3

