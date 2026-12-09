"""Mon entreprise › Clients (lot 20.2) : liste unique clients rafals + prospects, prospects, historique des échanges.
Règles : RM-ENTREPRISE-PROSPECTS.md. Accès : SIRET vérifié ET prémium (routes/entreprise_acces.py)."""

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.modeles.entreprise_prospects import NoteEchange
from app.routes.entreprise_acces import MESSAGE_SIRET
from app.services import formules
from app.services.entreprise_prospects import chiffres_du_telephone
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, metiers, siret_verifie  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)

PROSPECTS = "/api/moi/entreprise/prospects"
NOTES = "/api/moi/entreprise/notes"
MARC = {"nom": "ZZTEST Marc Durand", "telephone": "07 12 34 56 78", "email": "zztest.marc@example.com", "ville": "Pessac",
        "etat": "a_contacter", "source": "voisin de Mme Petit"}


@pytest.fixture
def karim(fabrique_prestataire, base: Session):  # noqa: F811
    """Karim, plombier, SIRET vérifié (prémium : tests/conftest.py, tout_en_premium)."""
    compte = fabrique_prestataire()
    siret_verifie(base, compte)
    return compte


def ajouter(compte, **modifs) -> dict:
    reponse = compte.client.post(PROSPECTS, json=MARC | modifs)
    assert reponse.status_code == 201, reponse.text
    return reponse.json()


def liste(compte) -> list[dict]:
    reponse = compte.client.get(PROSPECTS)
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def test_chiffres_du_telephone() -> None:
    assert chiffres_du_telephone("06 12 34 56 78") == chiffres_du_telephone("+33 6 12 34 56 78") == "0612345678"
    assert chiffres_du_telephone("") is None


# ---------- Accès ----------


def test_refuse_sans_siret_verifie(fabrique_prestataire) -> None:  # noqa: F811
    karim = fabrique_prestataire()
    reponse = karim.client.get(PROSPECTS)
    assert (reponse.status_code, reponse.json()["detail"]) == (403, MESSAGE_SIRET)


@pytest.mark.formule_reelle
def test_refuse_en_gratuit_puis_ouvert_en_premium(fabrique_prestataire, base: Session) -> None:  # noqa: F811
    karim = fabrique_prestataire()
    siret_verifie(base, karim)
    reponse = karim.client.post(PROSPECTS, json=MARC)
    assert (reponse.status_code, reponse.json()["detail"]) == (403, formules.MESSAGE_PREMIUM)
    assert karim.client.post("/api/moi/prestataire/formule", json={"formule": "premium"}).status_code == 200
    assert karim.client.get(PROSPECTS).json() == []


def test_un_client_sans_profil_est_refuse(fabrique_compte) -> None:
    assert fabrique_compte().client.get(PROSPECTS).status_code == 404


# ---------- Prospects ----------


def test_ajouter_modifier_lister(karim) -> None:
    marc = ajouter(karim)
    modifie = karim.client.post(f"{PROSPECTS}/{marc['id']}", json=MARC | {"etat": "en_discussion", "ville": "Talence"})
    vus = liste(karim)

    assert (marc["nom"], marc["etat"], marc["client_id"]) == ("ZZTEST Marc Durand", "a_contacter", None)
    assert modifie.status_code == 200, modifie.text
    assert [(p["cle"], p["etat"], p["ville"], p["notes"], p["client_id"]) for p in vus] == [
        (f"prospect-{marc['id']}", "en_discussion", "Talence", 0, None)]


@pytest.mark.parametrize("modif, message", [
    ({"nom": "  "}, "Le nom est obligatoire."),
    ({"telephone": "06 12"}, "Le téléphone doit avoir au moins 10 chiffres, ex. 06 12 34 56 78."),
    ({"email": "marc@"}, "L'e-mail n'a pas la bonne forme, ex. marc.durand@orange.fr."),
    ({"etat": "fache"}, "Choisissez l'état : à contacter, en discussion, devenu client ou perdu."),
    ({"source": "x" * 41}, "La source : 40 caractères au plus."),
])
def test_controles(karim, modif: dict, message: str) -> None:
    reponse = karim.client.post(PROSPECTS, json=MARC | modif)
    assert (reponse.status_code, reponse.json()["detail"]) == (400, message)


def test_pas_de_doublon_meme_telephone_ou_email(karim) -> None:
    ajouter(karim)
    meme_numero = karim.client.post(PROSPECTS, json=MARC | {"telephone": "+33 7 12 34 56 78", "email": None})
    meme_email = karim.client.post(PROSPECTS, json=MARC | {"telephone": None, "email": "ZZTEST.MARC@example.com"})
    autre = karim.client.post(PROSPECTS, json=MARC | {"nom": "ZZTEST Anne", "telephone": "07 99 99 99 99", "email": None})

    assert meme_numero.status_code == meme_email.status_code == 409
    assert "« ZZTEST Marc Durand » est déjà dans votre liste" in meme_numero.json()["detail"]
    assert autre.status_code == 201


def test_on_ne_voit_que_ses_prospects(karim, fabrique_prestataire, base: Session) -> None:  # noqa: F811
    marc = ajouter(karim)
    autre = fabrique_prestataire()
    siret_verifie(base, autre)

    assert liste(autre) == []
    assert autre.client.post(f"{PROSPECTS}/{marc['id']}", json=MARC).status_code == 404
    assert autre.client.post(f"{PROSPECTS}/{marc['id']}/supprimer").status_code == 404
    assert autre.client.post(NOTES, json={"prospect_id": marc["id"], "texte": "Coucou"}).status_code == 404
    assert autre.client.get(NOTES, params={"prospect_id": marc["id"]}).status_code == 404


# ---------- Historique des échanges ----------


def test_notes_ajouter_corriger_supprimer(karim) -> None:
    marc = ajouter(karim)
    premiere = karim.client.post(NOTES, json={"prospect_id": marc["id"], "texte": "  Appelé, pas de réponse  "}).json()
    seconde = karim.client.post(NOTES, json={"prospect_id": marc["id"], "texte": "Rappelé, veut un devis salle de bain"}).json()
    corrigee = karim.client.post(f"{NOTES}/{premiere['id']}", json={"texte": "Appelé, messagerie"}).json()
    historique = karim.client.get(NOTES, params={"prospect_id": marc["id"]}).json()
    ligne = liste(karim)[0]

    assert premiere["texte"] == "Appelé, pas de réponse"  # espaces retirés
    assert corrigee["cree_le"] == premiere["cree_le"]  # la date reste celle de l'échange
    assert [n["texte"] for n in historique] == ["Rappelé, veut un devis salle de bain", "Appelé, messagerie"]  # récente d'abord
    assert (ligne["notes"], ligne["derniere_note"]) == (2, "Rappelé, veut un devis salle de bain")

    vide = karim.client.post(NOTES, json={"prospect_id": marc["id"], "texte": "   "})
    deux_cibles = karim.client.post(NOTES, json={"prospect_id": marc["id"], "client_id": 1, "texte": "x"})
    assert vide.status_code == deux_cibles.status_code == 400
    assert karim.client.post(f"{NOTES}/{seconde['id']}/supprimer").status_code == 200
    assert [n["id"] for n in karim.client.get(NOTES, params={"prospect_id": marc["id"]}).json()] == [premiere["id"]]


def test_supprimer_un_prospect_supprime_ses_notes(karim, base: Session) -> None:
    marc = ajouter(karim)
    for texte in ("Appelé", "Devis envoyé"):
        karim.client.post(NOTES, json={"prospect_id": marc["id"], "texte": texte})
    reponse = karim.client.post(f"{PROSPECTS}/{marc['id']}/supprimer")

    assert reponse.json() == {"notes_supprimees": 2}
    assert liste(karim) == []
    assert base.scalar(select(func.count()).select_from(NoteEchange).where(NoteEchange.prospect_id == marc["id"])) == 0


# ---------- Clients rafals et prospects ensemble ----------


def test_client_rafals_dans_la_liste_et_ses_notes(lea, dupont, base: Session) -> None:  # noqa: F811
    assert reserver(dupont, lea, a(MARDI, 10)).json()["statut"] == "confirme"
    siret_verifie(base, lea)  # après la réservation : elle remet le SIRET d'essai à « absent »
    [julie] = liste(lea)
    note = lea.client.post(NOTES, json={"client_id": dupont.id, "texte": "Préfère être appelée après 18 h"})

    assert (julie["cle"], julie["client_id"], julie["prospect_id"], julie["etat"]) == (f"client-{dupont.id}", dupont.id, None, "devenu_client")
    assert julie["rendez_vous"] == 1 and julie["peut_ecrire"] is True
    assert note.status_code == 201, note.text
    assert liste(lea)[0]["derniere_note"] == "Préfère être appelée après 18 h"
    # Quelqu'un qui n'est pas son client : refusé
    assert lea.client.post(NOTES, json={"client_id": lea.id, "texte": "x"}).status_code == 404


def test_prospect_au_meme_telephone_qu_un_client_est_relie_sans_doublon(lea, dupont, base: Session) -> None:  # noqa: F811
    reserver(dupont, lea, a(MARDI, 10))
    siret_verifie(base, lea)  # après la réservation : elle remet le SIRET d'essai à « absent »
    telephone = base.scalar(text("SELECT telephone FROM compte WHERE id = :id"), {"id": dupont.id})
    prospect = ajouter(lea, nom="ZZTEST Julie Dupont", telephone=telephone, email=None, etat="en_discussion")
    lea.client.post(NOTES, json={"prospect_id": prospect["id"], "texte": "Vue au salon"})
    lea.client.post(NOTES, json={"client_id": dupont.id, "texte": "Rendez-vous pris"})
    vus = liste(lea)
    historique = lea.client.get(NOTES, params={"prospect_id": prospect["id"], "client_id": dupont.id}).json()

    assert prospect["client_id"] == dupont.id  # relié tout seul : même téléphone (visible) que sa cliente rafals
    assert [(p["cle"], p["prospect_id"], p["nom"], p["etat"], p["notes"]) for p in vus] == [
        (f"client-{dupont.id}", prospect["id"], "ZZTEST Julie Dupont", "en_discussion", 2)]  # une seule ligne
    assert sorted(n["texte"] for n in historique) == ["Rendez-vous pris", "Vue au salon"]
    # Un 2e prospect relié au même client : refusé
    deuxieme = lea.client.post(PROSPECTS, json=MARC | {"telephone": None, "email": None, "client_id": dupont.id})
    assert deuxieme.status_code == 409
    # Supprimer la fiche ajoutée à la main : la cliente rafals reste dans la liste
    assert lea.client.post(f"{PROSPECTS}/{prospect['id']}/supprimer").json() == {"notes_supprimees": 1}
    assert [(p["cle"], p["prospect_id"], p["notes"]) for p in liste(lea)] == [(f"client-{dupont.id}", None, 1)]


# ---------- Évolution des clients (graphique de l'onglet) ----------


def test_evolution_des_clients(lea, dupont, base: Session) -> None:  # noqa: F811
    """Julie réserve un 1er rendez-vous (encore à venir) : nouvelle cliente ce mois-ci. Puis, vu 10 semaines plus tard,
    avec un 2e rendez-vous 5 semaines après le 1er : nouvelle le mois du 1er, revenue le mois du 2e, fidèle."""
    from datetime import datetime, timedelta

    from app.modeles.prestataires import Prestataire
    from app.services import entreprise_prospects as service

    premier = reserver(dupont, lea, a(MARDI, 10)).json()
    deuxieme = reserver(dupont, lea, a(MARDI, 15)).json()
    siret_verifie(base, lea)  # après la réservation : elle remet le SIRET d'essai à « absent »
    vue = lea.client.get("/api/moi/entreprise/clients/evolution")
    assert vue.status_code == 200, vue.text
    resultat = vue.json()
    assert (resultat["total"], resultat["nouveaux_mois"], resultat["fideles"], len(resultat["mois"])) == (1, 1, 1, 12)
    assert sum(m["revenus"] for m in resultat["mois"]) == 0  # rien de passé : personne n'est encore « revenu »

    # 5 semaines plus tard : forcément un autre mois
    base.execute(text("UPDATE rendez_vous SET debut = debut + interval '35 days', fin = fin + interval '35 days' WHERE id = :id"), {"id": deuxieme["id"]})
    base.commit()
    debut = datetime.fromisoformat(a(MARDI, 10))
    prestataire = base.scalars(select(Prestataire).where(Prestataire.compte_id == lea.id)).one()
    plus_tard = service.evolution(base, prestataire, debut + timedelta(days=70))
    par_mois = {m.cle: (m.nouveaux, m.revenus) for m in plus_tard.mois}
    assert par_mois[f"{debut:%Y-%m}"] == (1, 0)
    assert par_mois[f"{debut + timedelta(days=35):%Y-%m}"] == (0, 1)
    assert premier["id"] != deuxieme["id"]
