"""Limites d'un prestataire sans SIRET vérifié (RM-PRESTATAIRES.md § « Limites d'un prestataire sans SIRET »,
RM-METIERS-SANS-SIRET.md) : métiers interdits, adresse et case, 100 € par proposition, plus de limite par mois (retirée le 25/11/2026),
2 000 € sur 12 mois, propositions retirées au plafond. Avec un SIRET vérifié, aucune limite."""

from datetime import UTC, datetime, time, timedelta

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import reglages
from app.services import particuliers
from tests.test_demandes import AUJOURD_HUI, pelouse, publier, sur_l_accueil
from tests.test_prestataires import devenir, id_commune, id_metier, siret_verifie

pytestmark = pytest.mark.limites_particulier  # ici, les prestataires sans SIRET ont vraiment leurs limites

PARIS = reglages.FUSEAU_AFFICHAGE


def a(jours: int, heure: int = 10) -> datetime:
    return datetime.combine(AUJOURD_HUI + timedelta(days=jours), time(heure), tzinfo=PARIS)


@pytest.fixture
def metiers(client) -> dict[str, int]:
    """Deux métiers autorisés sans SIRET, un métier qui en demande un."""
    return {nom: id_metier(client, nom) for nom in ("Promeneur de chiens", "Jardinier", "Plombier", "Coiffeur / Coiffeuse")}


@pytest.fixture
def fabrique_emma(fabrique_compte, client, metiers):
    """Emma, sans SIRET : promeneuse de chiens (principal), jardinière et plombière (secondaires), Pessac, 15 km."""

    def fabriquer(prete: bool = True):
        compte = fabrique_compte()
        reponse = devenir(compte, {
            "nom_affiche": "Emma Leroy", "metier_principal_id": metiers["Promeneur de chiens"],
            "commune_id": id_commune(client, "33600", "Pessac"), "distance_km": 15,
            "metiers_secondaires": [metiers["Jardinier"], metiers["Plombier"]],
        })
        assert reponse.status_code == 201, reponse.text
        if prete:
            preparer(compte, client)
        return compte

    return fabriquer


def preparer(compte, client) -> None:
    """Son adresse, puis la case « Mon activité est occasionnelle… »."""
    adresse = compte.client.post("/api/moi/adresse", json={"ligne": "3 rue du Moulin", "commune_id": id_commune(client, "33600", "Pessac"),
                                                           "code_postal": "33600"})
    assert adresse.status_code in (200, 201), adresse.text
    assert compte.client.post("/api/moi/prestataire/activite-occasionnelle").status_code == 200


@pytest.fixture
def fabrique_demande(fabrique_compte, metiers):
    def fabriquer(metier: str = "Promeneur de chiens", titre: str = "Promener mon chien le midi"):
        cliente = fabrique_compte()
        reponse = publier(cliente, pelouse(metiers[metier], titre=titre, description="Un labrador calme, une demi-heure autour du parc."))
        assert reponse.status_code == 201, reponse.text
        cliente.demande = reponse.json()["id"]
        return cliente

    return fabriquer


def repondre(prestataire, demande_id: int):
    return prestataire.client.post(f"/api/demandes/{demande_id}/repondre")


def proposer(prestataire, cliente, debut: datetime, prix: int = 1500):
    conversation = repondre(prestataire, cliente.demande)
    assert conversation.status_code == 201, conversation.text
    return prestataire.client.post(f"/api/conversations/{conversation.json()['conversation_id']}/propositions", json={
        "prix_centimes": prix, "debut": debut.isoformat(), "duree_minutes": 30, "demande_id": cliente.demande, "paiement_especes": True})


def accepter(cliente, proposition_id: int):
    return cliente.client.post(f"/api/propositions/{proposition_id}/accepter", json={"mode_paiement": "especes", "risques_acceptes": True})


def rendez_vous_passe(base: Session, rdv_id: int, il_y_a_jours: int) -> None:
    """Fait comme si ce rendez-vous avait eu lieu il y a quelques jours."""
    base.execute(text("UPDATE rendez_vous SET debut = now() - make_interval(days => :j), fin = now() - make_interval(days => :j)"
                      " + interval '30 minutes' WHERE id = :id"), {"j": il_y_a_jours, "id": rdv_id})
    base.commit()


def limites(compte) -> dict:
    return compte.client.get("/api/moi/prestataire/limites").json()


# ---------- Règle 1 : les métiers ----------


def test_metiers_ranges_par_la_liste(base: Session) -> None:
    obligatoire = dict(base.execute(text("SELECT nom, siret_obligatoire FROM metier")).all())

    assert obligatoire["Plombier"] and obligatoire["Coiffeur / Coiffeuse"] and obligatoire["Coach sportif"] and obligatoire["Autre"]
    assert not obligatoire["Promeneur de chiens"] and not obligatoire["Jardinier"] and not obligatoire["Repassage"]
    assert not obligatoire["Garde d'enfants / Baby-sitting"] and not obligatoire["Montage de meubles"]
    assert sum(1 for oui in obligatoire.values() if not oui) == 49  # 50 moins « Location matériel de fête », retiré le 11/12/2026 (lot 18.3)


def test_un_metier_ajoute_plus_tard_demande_un_siret(base: Session) -> None:
    categorie = base.execute(text("SELECT id FROM categorie_metier LIMIT 1")).scalar_one()
    base.execute(text("INSERT INTO metier (categorie_id, code, nom) VALUES (:c, 'zztest-metier-nouveau', 'ZZTEST Métier nouveau')"), {"c": categorie})
    obligatoire = base.execute(text("SELECT siret_obligatoire FROM metier WHERE code = 'zztest-metier-nouveau'")).scalar_one()
    base.rollback()

    assert obligatoire is True


def test_sans_siret_pas_de_reponse_a_un_metier_a_diplome(fabrique_emma, fabrique_sarah, fabrique_demande, base: Session) -> None:
    """10/12/2026 : Emma répond à « Plombier » (petits dépannages) ; Sarah pas à « Coiffeur » sans son diplôme."""
    emma, sarah = fabrique_emma(), fabrique_sarah()
    chien, fuite = fabrique_demande(), fabrique_demande("Plombier", "Fuite sous l'évier")
    coupe = fabrique_demande("Coiffeur / Coiffeuse", "Coupe à domicile")

    carte_coupe = sur_l_accueil(sarah.client, coupe.demande)
    refus = repondre(sarah, coupe.demande)

    assert sur_l_accueil(emma.client, chien.demande)["peut_repondre"] is True
    assert sur_l_accueil(emma.client, fuite.demande)["peut_repondre"] is True
    assert carte_coupe["peut_repondre"] is False and "« Coiffeur / Coiffeuse » demande un diplôme" in carte_coupe["raison_verrou"]
    assert "Mon profil › Mes diplômes" in carte_coupe["raison_verrou"]
    assert refus.status_code == 403 and "demande un diplôme" in refus.json()["detail"]
    assert repondre(emma, fuite.demande).status_code == 201
    # SIRET vérifié : plus aucune limite
    siret_verifie(base, sarah)
    assert sur_l_accueil(sarah.client, coupe.demande)["peut_repondre"] is True and repondre(sarah, coupe.demande).status_code == 201


# ---------- Règle 1 bis : le nom montré sans SIRET (10/12/2026) ----------


def test_chaque_metier_a_siret_a_un_acces_sans_siret(base: Session) -> None:
    """Liste lue dans la base : un métier libre ne demande pas de SIRET ; un métier « petits travaux » a sa précision."""
    lignes = base.execute(text("SELECT code, siret_obligatoire, acces_sans_siret, precision_non_pro FROM metier")).all()
    for code, oblige, acces, precision in lignes:
        if code.startswith("zztest"):
            continue
        assert (acces == "libre") == (not oblige), code
        assert (acces == "petits_travaux") == bool(precision), code


def test_nom_non_pro_coherent(client, metiers) -> None:
    infirmier = id_metier(client, "Infirmier / Infirmière")

    plombier = client.get(f"/api/metiers/{metiers['Plombier']}/sans-siret").json()
    soin = client.get(f"/api/metiers/{infirmier}/sans-siret").json()
    jardin = client.get(f"/api/metiers/{metiers['Jardinier']}/sans-siret").json()

    assert plombier == {"siret_obligatoire": True, "acces": "petits_travaux", "nom_non_pro": "Plombier (petits dépannages)"}
    assert soin == {"siret_obligatoire": True, "acces": "diplome", "nom_non_pro": "Infirmier / Infirmière (diplômé)"}
    assert jardin == {"siret_obligatoire": False, "acces": "libre", "nom_non_pro": "Jardinier"}
    assert client.get("/api/metiers/999999999/sans-siret").status_code == 404


# ---------- Règle 7 : l'adresse et la case ----------


def test_adresse_et_case_avant_la_premiere_reponse(fabrique_emma, fabrique_demande, client) -> None:
    emma = fabrique_emma(prete=False)
    chien = fabrique_demande()

    avant = limites(emma)
    carte = sur_l_accueil(emma.client, chien.demande)
    refus = repondre(emma, chien.demande)
    preparer(emma, client)
    apres = limites(emma)

    assert avant["particulier"] is True and avant["adresse_remplie"] is False and avant["case_cochee_le"] is None
    assert avant["etiquette"] == "Particulier, non professionnel" and "Pas de facture" in avant["avertissement"]
    assert carte["peut_repondre"] is False and "Ajoutez votre adresse" in carte["raison_verrou"]
    assert refus.status_code == 403 and "Ajoutez votre adresse" in refus.json()["detail"]
    assert apres["adresse_remplie"] is True and apres["case_cochee_le"] is not None
    assert repondre(emma, chien.demande).status_code == 201
    # La date de la case est gardée : cocher une 2e fois ne la change pas
    assert emma.client.post("/api/moi/prestataire/activite-occasionnelle").json()["case_cochee_le"] == apres["case_cochee_le"]


# ---------- Règle 2 : 100 € par proposition ----------


def test_cent_euros_au_plus_par_proposition(fabrique_emma, fabrique_demande, base: Session) -> None:
    emma = fabrique_emma()
    garage = fabrique_demande("Jardinier", "Débarrasser le jardin")

    trop = proposer(emma, garage, a(3), prix=25000)
    juste = proposer(emma, garage, a(3), prix=10000)

    assert trop.status_code == 400 and "ne peut pas dépasser 100,00 €" in trop.json()["detail"]
    assert juste.status_code == 201 and juste.json()["particulier"] is True and juste.json()["modes_de_paiement"] == ["especes"]
    siret_verifie(base, emma)
    assert proposer(emma, garage, a(4), prix=25000).status_code == 201


# ---------- Plus de limite par mois (retirée par Raphael le 25/11/2026) ----------


def test_plus_de_limite_de_rendez_vous_par_mois(fabrique_emma, fabrique_demande) -> None:
    """Avant : 2 rendez-vous par mois au plus. Désormais, 4 rendez-vous dans le même mois sont tous acceptés."""
    emma = fabrique_emma()
    clientes = [fabrique_demande(titre=f"Promener mon chien n° {n}") for n in (1, 2, 3, 4)]
    reference = AUJOURD_HUI + timedelta(days=40)
    jour = lambda n: datetime.combine(reference.replace(day=20 + n), time(12), tzinfo=PARIS)  # noqa: E731

    reponses = [accepter(c, proposer(emma, c, jour(n)).json()["id"]) for n, c in enumerate(clientes)]

    assert [r.status_code for r in reponses] == [201, 201, 201, 201]
    assert "rendez_vous_par_mois" not in limites(emma)


# ---------- Règle 4 : 2 000 € sur 12 mois ----------


def test_le_plafond_est_de_2000_euros() -> None:
    assert reglages.PARTICULIER_TOTAL_CENTIMES == 2000_00


def test_total_des_12_mois_et_propositions_retirees(fabrique_emma, fabrique_demande, base: Session, mails_envoyes, monkeypatch) -> None:
    monkeypatch.setattr(reglages, "PARTICULIER_TOTAL_CENTIMES", 3000)  # 2 000 € dans la règle ; 30 € ici
    emma = fabrique_emma()
    clientes = [fabrique_demande(titre=f"Promener mon chien n° {n}") for n in (1, 2, 3, 4)]
    acceptees = [accepter(c, proposer(emma, c, a(40 + 31 * n)).json()["id"]).json()["rendez_vous_id"] for n, c in enumerate(clientes[:3])]
    en_attente = proposer(emma, clientes[3], a(200))
    assert en_attente.status_code == 201

    # Rien n'a encore eu lieu : 0 € ; un rendez-vous à venir ne compte pas
    assert limites(emma)["total_12_mois_centimes"] == 0 and limites(emma)["plafond_atteint"] is False
    rendez_vous_passe(base, acceptees[0], 10)   # 15 € il y a 10 jours
    rendez_vous_passe(base, acceptees[1], 400)  # 15 € il y a plus de 12 mois : ne compte pas
    assert limites(emma)["total_12_mois_centimes"] == 1500
    assert particuliers.retirer_au_plafond(base, datetime.now(UTC)) == 0
    rendez_vous_passe(base, acceptees[2], 5)    # 15 € de plus : 30 €, le plafond
    etat = limites(emma)
    retirees = particuliers.retirer_au_plafond(base, datetime.now(UTC))
    base.commit()

    assert etat["total_12_mois_centimes"] == 3000 and etat["plafond_atteint"] is True
    assert retirees == 1 and particuliers.retirer_au_plafond(base, datetime.now(UTC)) == 0
    conversation = en_attente.json()["conversation_id"]
    vues = clientes[3].client.get(f"/api/conversations/{conversation}/propositions").json()
    assert vues[0]["statut"] == "retiree"
    recus = [m for m in mails_envoyes if m["a"] == emma.email and "limite des particuliers" in m["sujet"]]
    assert len(recus) == 1 and "Vos rendez-vous déjà confirmés restent" in recus[0]["texte"]
    # Elle ne peut plus répondre ni proposer ; la cliente ne peut plus accepter
    nouvelle = fabrique_demande(titre="Promener mon chien demain")
    carte = sur_l_accueil(emma.client, nouvelle.demande)
    assert carte["peut_repondre"] is False and "limite des particuliers" in carte["raison_verrou"]
    assert repondre(emma, nouvelle.demande).status_code == 403
    assert accepter(clientes[3], en_attente.json()["id"]).status_code == 400
    # Avec un SIRET vérifié, tout repart
    siret_verifie(base, emma)
    assert repondre(emma, nouvelle.demande).status_code == 201


def test_un_rendez_vous_avec_absence_ne_compte_pas(fabrique_emma, fabrique_demande, base: Session) -> None:
    emma = fabrique_emma()
    cliente = fabrique_demande()
    rdv = accepter(cliente, proposer(emma, cliente, a(3)).json()["id"]).json()["rendez_vous_id"]
    rendez_vous_passe(base, rdv, 2)
    assert limites(emma)["total_12_mois_centimes"] == 1500

    base.execute(text("UPDATE rendez_vous SET absent = 'client', absence_signalee_le = now() WHERE id = :id"), {"id": rdv})
    base.commit()

    assert limites(emma)["total_12_mois_centimes"] == 0


# ---------- Avec un SIRET vérifié : aucune limite ----------


def test_avec_un_siret_verifie_aucune_limite(fabrique_emma, fabrique_demande, base: Session) -> None:
    emma = fabrique_emma()
    siret_verifie(base, emma)
    fuite = fabrique_demande("Plombier", "Fuite sous l'évier")

    proposition = proposer(emma, fuite, a(3), prix=45000)

    assert limites(emma)["particulier"] is False
    assert proposition.status_code == 201 and proposition.json()["particulier"] is False
    assert accepter(fuite, proposition.json()["id"]).status_code == 201


# ---------- Diplôme sur l'honneur et case du client (10/12/2026) ----------

PDF = b"%PDF-1.4 zztest diplome"


@pytest.fixture
def fabrique_sarah(fabrique_compte, client, metiers):
    """Sarah, sans SIRET : promeneuse de chiens (principal) et coiffeuse (secondaire, demande un diplôme)."""

    def fabriquer():
        compte = fabrique_compte()
        reponse = devenir(compte, {
            "nom_affiche": "Sarah Martin", "metier_principal_id": metiers["Promeneur de chiens"],
            "commune_id": id_commune(client, "33600", "Pessac"), "distance_km": 15,
            "metiers_secondaires": [metiers["Coiffeur / Coiffeuse"]],
        })
        assert reponse.status_code == 201, reponse.text
        preparer(compte, client)
        return compte

    return fabriquer


def ajouter_diplome(compte, metier_id: int, atteste: bool = True, contenu: bytes = PDF, type_mime: str = "application/pdf"):
    return compte.client.post("/api/moi/prestataire/diplomes", data={"metier_id": str(metier_id), "atteste": str(atteste).lower()},
                              files={"fichier": ("diplome.pdf", contenu, type_mime)})


def test_diplome_sur_l_honneur_leve_le_cadenas(fabrique_sarah, fabrique_demande, metiers, client) -> None:
    sarah, coupe = fabrique_sarah(), fabrique_demande("Coiffeur / Coiffeuse", "Coupe à domicile")
    coiffeur = metiers["Coiffeur / Coiffeuse"]

    avant = sarah.client.get("/api/moi/prestataire/diplomes").json()
    sans_case = ajouter_diplome(sarah, coiffeur, atteste=False)
    mauvais_fichier = ajouter_diplome(sarah, coiffeur, contenu=b"zztest", type_mime="text/plain")
    pas_son_metier = ajouter_diplome(sarah, metiers["Plombier"])
    ajoute = ajouter_diplome(sarah, coiffeur)
    deux_fois = ajouter_diplome(sarah, coiffeur)

    assert "J'atteste avoir ce diplôme" in avant["attestation"]
    assert avant["metiers"] == [{"metier_id": coiffeur, "nom": "Coiffeur / Coiffeuse", "diplome_id": None, "atteste_le": None, "bloque": False}]
    assert sans_case.status_code == 400 and mauvais_fichier.status_code == 400 and pas_son_metier.status_code == 404
    assert ajoute.status_code == 201, ajoute.text
    diplome = ajoute.json()["metiers"][0]["diplome_id"]
    assert diplome is not None and deux_fois.status_code in (400, 409)
    # Le cadenas s'en va : elle répond, et sa page montre « Coiffeur / Coiffeuse (diplômé) » avec le bouton de signalement
    assert sur_l_accueil(sarah.client, coupe.demande)["peut_repondre"] is True
    prestataire_id = sarah.client.get("/api/moi/prestataire").json()["id"]
    page = client.get(f"/api/prestataires/{prestataire_id}").json()
    noms = {m["nom"]: m["diplome_id"] for m in page["metiers"]}
    assert noms == {"Promeneur de chiens": None, "Coiffeur / Coiffeuse (diplômé)": diplome}
    assert "pas un professionnel" in page["case_client"]
    # Elle le retire : le cadenas revient
    assert sarah.client.post(f"/api/moi/prestataire/diplomes/{diplome}/retirer").status_code == 200
    assert sur_l_accueil(sarah.client, coupe.demande)["peut_repondre"] is False


def test_trois_signalements_retirent_le_diplome(fabrique_sarah, fabrique_demande, fabrique_compte, metiers, base: Session) -> None:
    sarah = fabrique_sarah()
    coiffeur = metiers["Coiffeur / Coiffeuse"]
    diplome = ajouter_diplome(sarah, coiffeur).json()["metiers"][0]["diplome_id"]
    clientes = []
    for jour in (3, 4, 5):
        cliente = fabrique_demande("Coiffeur / Coiffeuse", "Coupe à domicile")
        proposition = proposer(sarah, cliente, a(jour))
        assert proposition.status_code == 201, proposition.text
        assert accepter(cliente, proposition.json()["id"]).status_code in (200, 201)
        clientes.append(cliente)
    inconnue = fabrique_compte()

    sans_rdv = inconnue.client.post(f"/api/diplomes/{diplome}/signaler")
    premier = clientes[0].client.post(f"/api/diplomes/{diplome}/signaler")
    encore = clientes[0].client.post(f"/api/diplomes/{diplome}/signaler")
    deuxieme = clientes[1].client.post(f"/api/diplomes/{diplome}/signaler")
    troisieme = clientes[2].client.post(f"/api/diplomes/{diplome}/signaler")

    assert sans_rdv.status_code == 403 and encore.status_code == 409
    assert premier.json() == {"signale": True, "retire": False} and deuxieme.json()["retire"] is False
    assert troisieme.json() == {"signale": True, "retire": True}
    mes = sarah.client.get("/api/moi/prestataire/diplomes").json()["metiers"][0]
    assert mes["diplome_id"] is None and mes["bloque"] is True
    assert ajouter_diplome(sarah, coiffeur).status_code in (400, 403)
    retraits = base.execute(text("SELECT count(*) FROM journal_action WHERE action = 'diplome_retire_signalements' AND ligne_id = :d"),
                            {"d": diplome}).scalar_one()
    assert retraits == 1


def test_le_client_coche_la_case_avant_d_accepter(fabrique_emma, fabrique_demande, base: Session) -> None:
    emma, fuite = fabrique_emma(), fabrique_demande("Plombier", "Fuite sous l'évier")
    proposition = proposer(emma, fuite, a(3))
    assert proposition.status_code == 201, proposition.text
    vue = proposition.json()

    sans_case = fuite.client.post(f"/api/propositions/{vue['id']}/accepter", json={"mode_paiement": "especes"})
    avec_case = accepter(fuite, vue["id"])

    assert vue["metier"] == "Plombier (petits dépannages)" and "Emma Leroy n'est pas un professionnel" in vue["case_client"]
    assert sans_case.status_code == 400 and "Cochez la case" in sans_case.json()["detail"]
    assert avec_case.status_code in (200, 201), avec_case.text
    coche = base.execute(text("SELECT risques_acceptes_le FROM rendez_vous WHERE id = :id"),
                         {"id": avec_case.json()["rendez_vous_id"]}).scalar_one()
    assert coche is not None


def test_un_pro_coche_une_fois_diplome_ou_experience(fabrique_emma, fabrique_sarah, base: Session) -> None:
    """Choix C de Raphael (10/12/2026) : avec un SIRET vérifié, une seule case, sans photo ni cadenas."""
    emma, sarah = fabrique_emma(), fabrique_sarah()

    sans_siret = emma.client.post("/api/moi/prestataire/qualification")
    avant_siret = emma.client.get("/api/moi/prestataire/diplomes").json()
    siret_verifie(base, emma)
    avant = emma.client.get("/api/moi/prestataire/diplomes").json()
    coche = emma.client.post("/api/moi/prestataire/qualification")

    assert sans_siret.status_code == 400 and avant_siret["qualification_a_cocher"] is False
    assert avant["qualification"] == "J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers."
    assert avant["qualification_a_cocher"] is True and avant["metiers"] == []  # Plombier : un métier qui demande un SIRET
    assert coche.status_code == 200 and coche.json()["qualification_a_cocher"] is False
    assert sarah.client.get("/api/moi/prestataire/diplomes").json()["qualification_a_cocher"] is False  # sans SIRET
