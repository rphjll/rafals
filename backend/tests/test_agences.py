"""Entreprises à plusieurs agences et leurs employés (lot 19.18, RM-PRESTATAIRES.md « Lot 19.18 ») : ajouter une
agence (son SIRET), choisir celle qu'on gère, Stripe commun, inviter un employé qui accepte, son agenda de l'agence."""

import random
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from tests.test_agenda import MARDI, lea  # noqa: F401 (fixtures)
from tests.test_prestataires import fabrique_prestataire, id_commune, metiers  # noqa: F401 (fixtures)
from tests.test_rendez_vous import a, dupont, reserver  # noqa: F401 (fixtures)


def un_siret() -> str:
    """Un SIRET d'essai au bon format (14 chiffres, clé de Luhn juste), jamais le même."""
    debut = "9" + "".join(random.choice("0123456789") for _ in range(12))
    for cle in "0123456789":
        total = 0
        for rang, chiffre in enumerate(reversed(debut + cle)):
            valeur = int(chiffre) * (2 if rang % 2 else 1)
            total += valeur - 9 if valeur > 9 else valeur
        if total % 10 == 0:
            return debut + cle
    raise AssertionError


def ajouter(compte, client, nom: str = "Coiffure Léa Talence", siret: str | None = None, **autres):
    return compte.client.post("/api/moi/agences", json={
        "nom_affiche": nom, "commune_id": id_commune(client, "33400", "Talence"), "siret": siret or un_siret()} | autres)


def mes_agences(compte) -> dict:
    return compte.client.get("/api/moi/agences").json()


def test_ajouter_une_agence_puis_choisir_celle_qu_on_gere(lea, client, base: Session) -> None:
    premiere = lea.client.get("/api/moi/prestataire").json()["id"]
    base.execute(text("UPDATE prestataire SET stripe_compte = :s, stripe_pret = true WHERE id = :id"),
                 {"s": f"acct_zztest{premiere}", "id": premiere})
    base.commit()
    siret = un_siret()

    reponse = ajouter(lea, client, siret=siret)
    agences = reponse.json()["agences"]
    seconde = agences[1]["id"]
    vue = lea.client.get("/api/moi").json()
    nom_gere = lea.client.get("/api/moi/prestataire").json()["nom_affiche"]
    meme_nom = ajouter(lea, client, nom="coiffure léa talence")
    meme_siret = ajouter(lea, client, nom="Coiffure Léa Bègles", siret=siret)
    sans_siret = ajouter(lea, client, nom="Coiffure Léa Cenon", siret=" ")
    retour = lea.client.post(f"/api/moi/agences/{premiere}/choisir").json()

    assert reponse.status_code == 201, reponse.text
    assert [(x["id"], x["active"]) for x in agences] == [(premiere, False), (seconde, True)]  # on arrive dans la nouvelle
    assert agences[1]["ville"] == "Talence" and agences[1]["siret"] == siret
    assert all(x["stripe_commun"] for x in agences)  # même compte Stripe par défaut
    assert vue["prestataire_id"] == seconde and nom_gere == "Coiffure Léa Talence"
    assert meme_nom.status_code == 400 and "porte déjà ce nom" in meme_nom.json()["detail"]
    assert meme_siret.status_code == 400 and "une autre de vos agences" in meme_siret.json()["detail"]
    assert sans_siret.status_code == 400 and "propre SIRET" in sans_siret.json()["detail"]
    assert [x["active"] for x in retour["agences"]] == [True, False]
    assert lea.client.get("/api/moi/prestataire").json()["id"] == premiere
    # Chaque agence a sa page publique
    assert client.get(f"/api/prestataires/{seconde}").json()["nom_affiche"] == "Coiffure Léa Talence"


def test_stripe_separe_et_pas_d_agence_sans_etre_prestataire(lea, dupont, client) -> None:
    separe = ajouter(lea, client, stripe_commun=False).json()["agences"]
    pas_prestataire = ajouter(dupont, client)
    ailleurs = lea.client.post("/api/moi/agences/999999/choisir")

    assert [x["stripe_commun"] for x in separe] == [False, False]
    assert pas_prestataire.status_code == 404 and "Proposez d'abord vos services" in pas_prestataire.json()["detail"]
    assert ailleurs.status_code == 404


def test_employe_invite_accepte_et_gere_l_agenda(lea, dupont, fabrique_compte, base: Session, mails_envoyes) -> None:
    rdv = reserver(dupont, lea, a(MARDI, 10))
    assert rdv.status_code == 201, rdv.text
    agence = lea.client.get("/api/moi/prestataire").json()["id"]
    sarah, curieux = fabrique_compte(), fabrique_compte()

    inconnu = lea.client.post(f"/api/moi/agences/{agence}/employes", json={"email": "personne.zztest@example.com"})
    soi_meme = lea.client.post(f"/api/moi/agences/{agence}/employes", json={"email": lea.email})
    invite = lea.client.post(f"/api/moi/agences/{agence}/employes", json={"email": sarah.email.upper()})
    deux_fois = lea.client.post(f"/api/moi/agences/{agence}/employes", json={"email": sarah.email})
    par_un_autre = curieux.client.post(f"/api/moi/agences/{agence}/employes", json={"email": curieux.email})
    invitation = mes_agences(sarah)["invitations"][0]
    avant = sarah.client.get(f"/api/agences/{agence}/agenda")
    accepte = sarah.client.post(f"/api/moi/invitations/{invitation['id']}", json={"accepter": True})
    agenda = sarah.client.get(f"/api/agences/{agence}/agenda").json()

    assert inconnu.status_code == 400 and "créer son compte" in inconnu.json()["detail"]
    assert soi_meme.status_code == 400 and deux_fois.status_code == 400 and par_un_autre.status_code == 404
    assert invite.status_code == 201 and invite.json()["agences"][0]["employes"][0]["statut"] == "invite"
    assert any(m["a"] == sarah.email and "vous invite" in m["sujet"] for m in mails_envoyes)
    assert invitation["agence"] == "Karim Benali" and invitation["statut"] == "invite"
    assert avant.status_code == 404 and accepte.status_code == 200
    assert mes_agences(lea)["agences"][0]["employes"][0]["statut"] == "actif"
    assert [r["id"] for r in agenda["rendez_vous"]] == [rdv.json()["id"]] and agenda["rendez_vous"][0]["client"] == "Essai Z."

    # Elle ferme le mardi de 9 h à 12 h : le rendez-vous de 10 h est gardé (un employé n'annule jamais un client)
    ferme = sarah.client.post(f"/api/agences/{agence}/creneaux-fermes", json={"debut": a(MARDI, 9), "fin": a(MARDI, 12), "motif": "Formation"})
    base.expire_all()
    assert ferme.status_code == 201, ferme.text
    assert base.get_one(RendezVous, rdv.json()["id"]).statut == "confirme"
    blocage = ferme.json()["creneaux_fermes"][0]
    assert blocage["motif"] == "Formation"
    assert sarah.client.post(f"/api/agences/{agence}/creneaux-fermes/{blocage['id']}/rouvrir").json()["creneaux_fermes"] == []

    # Ni l'argent, ni le profil : elle n'est pas prestataire
    assert sarah.client.get("/api/moi/prestataire").status_code == 404
    assert curieux.client.get(f"/api/agences/{agence}/agenda").status_code == 404
    # Le responsable la retire : plus d'accès
    employe = mes_agences(lea)["agences"][0]["employes"][0]["id"]
    assert lea.client.post(f"/api/moi/employes/{employe}/retirer").status_code == 200
    assert sarah.client.get(f"/api/agences/{agence}/agenda").status_code == 404


def test_refuser_une_invitation(lea, fabrique_compte) -> None:
    agence = lea.client.get("/api/moi/prestataire").json()["id"]
    sarah = fabrique_compte()
    lea.client.post(f"/api/moi/agences/{agence}/employes", json={"email": sarah.email})
    invitation = mes_agences(sarah)["invitations"][0]

    refus = sarah.client.post(f"/api/moi/invitations/{invitation['id']}", json={"accepter": False})

    assert refus.status_code == 200 and refus.json()["invitations"] == []
    assert mes_agences(lea)["agences"][0]["employes"] == []


def test_suspendre_le_responsable_bloque_toutes_ses_agences(lea, client, fabrique_compte, base: Session) -> None:
    ajouter(lea, client)
    raphael = fabrique_compte(administrateur=True)

    suspendu = raphael.client.post(f"/api/admin/comptes/{lea.id}/suspendre", json={"motif": "Essai ZZTEST de suspension"})
    statuts = set(base.scalars(select(Prestataire.statut).where(Prestataire.compte_id == lea.id)))
    leve = raphael.client.post(f"/api/admin/suspensions/{lea.id}/lever")
    base.expire_all()
    apres = set(base.scalars(select(Prestataire.statut).where(Prestataire.compte_id == lea.id)))

    assert suspendu.status_code == 200, suspendu.text
    assert statuts == {"bloque"} and leve.status_code == 200 and apres == {"actif"}


def test_un_rendez_vous_reste_dans_son_agence(lea, dupont, client, base: Session) -> None:
    """Chaque agence a son agenda : un rendez-vous pris à Pessac n'apparaît pas dans l'agenda de Talence."""
    pessac = lea.client.get("/api/moi/prestataire").json()["id"]
    rdv = reserver(dupont, lea, a(MARDI, 10)).json()["id"]
    talence = ajouter(lea, client).json()["agences"][1]["id"]

    assert lea.client.get(f"/api/agences/{talence}/agenda").json()["rendez_vous"] == []
    assert [r["id"] for r in lea.client.get(f"/api/agences/{pessac}/agenda").json()["rendez_vous"]] == [rdv]
    assert base.get_one(RendezVous, rdv).prestataire_id == pessac
