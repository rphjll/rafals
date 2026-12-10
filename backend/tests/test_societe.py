"""Société ou auto-entreprise (10/12/2026, schema_v53). Règles : RM-PRESTATAIRES.md § « Société ou auto-entreprise ».
Une société (SARL, SAS…) n'a pas la déclaration URSSAF de rafals (réservée aux auto-entrepreneurs) et doit dire si elle
facture la TVA ; une auto-entreprise ne voit aucun changement."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles.prestataires import Prestataire
from app.services import demarches, prestataires as service_prestataires, siret
from tests.test_declarations_urssaf import URL, secu_valide
from tests.test_prestataires import fabrique_prestataire, metiers  # noqa: F401 (fixtures)

SIRET = "44306184100047"


def etat(nature: str | None) -> list[dict]:
    """La réponse du répertoire de l'État pour ce SIRET ; nom non public : accepté sans comparer le nom."""
    entreprise = {"siren": SIRET[:9], "nom_complet": "ZZTEST ESSAI", "statut_diffusion": "P",
                  "siege": {"siret": SIRET, "etat_administratif": "A"}}
    if nature is not None:
        entreprise["nature_juridique"] = nature
    return [entreprise]


def profil(base: Session, compte) -> Prestataire:
    base.expire_all()
    return base.scalars(select(Prestataire).where(Prestataire.compte_id == compte.id)).one()


def test_forme_de() -> None:
    assert siret.forme_de({"nature_juridique": "1000"}) == "individuelle"  # auto-entrepreneur
    assert siret.forme_de({"complements": {"est_entrepreneur_individuel": True}}) == "individuelle"
    assert siret.forme_de({"nature_juridique": "5499"}) == "societe"  # SARL
    assert siret.forme_de({"nature_juridique": "5710"}) == "societe"  # SAS
    assert siret.forme_de({}) == "inconnue"


def test_une_societe_n_a_pas_l_urssaf_et_choisit_sa_tva(fabrique_prestataire, repertoire_de_l_etat, base: Session) -> None:  # noqa: F811
    martin = fabrique_prestataire()
    repertoire_de_l_etat["reponse"] = etat("5499")
    ajout = martin.client.post("/api/moi/prestataire/siret", json={"siret": SIRET})
    assert ajout.status_code == 200, ajout.text
    assert profil(base, martin).forme_entreprise == "societe"

    activite = martin.client.get("/api/moi/activite").json()["prestataire"]
    assert (activite["societe"], activite["tva_a_choisir"]) == (True, True)
    assert activite["seuil_tva_centimes"] is None  # pas de barre de TVA pour une société
    assert martin.client.get("/api/moi/prestataire/demarches").json()["societe"] is True
    # Pas de déclaration URSSAF ni de rappels : refusés avec la raison
    mandat = martin.client.post(f"{URL}/mandat", json={"numero_secu": secu_valide(), "accepte": True})
    rappels = martin.client.post("/api/moi/prestataire/demarches/periodicite", json={"periodicite": "mois"})
    assert mandat.status_code == 403 and mandat.json()["detail"] == demarches.SOCIETE_URSSAF
    assert rappels.status_code == 403
    assert martin.client.post("/api/moi/prestataire/demarches/periodicite", json={"periodicite": None}).status_code == 200

    # « Oui, je facture la TVA » : la question disparaît, les devis et factures montreront la TVA
    assert martin.client.post("/api/moi/prestataire/tva", json={"facture_tva": True}).status_code == 200
    apres = martin.client.get("/api/moi/activite").json()["prestataire"]
    assert apres["tva_a_choisir"] is False and profil(base, martin).facture_tva is True


def test_une_auto_entreprise_ne_change_pas(fabrique_prestataire, repertoire_de_l_etat, base: Session) -> None:  # noqa: F811
    julie = fabrique_prestataire()
    repertoire_de_l_etat["reponse"] = etat("1000")
    assert julie.client.post("/api/moi/prestataire/siret", json={"siret": SIRET}).status_code == 200

    activite = julie.client.get("/api/moi/activite").json()["prestataire"]
    assert profil(base, julie).forme_entreprise == "individuelle"
    assert (activite["societe"], activite["tva_a_choisir"]) == (False, False)
    assert activite["seuil_tva_centimes"] is not None  # la barre de TVA reste pour une auto-entreprise
    assert julie.client.post("/api/moi/prestataire/demarches/periodicite", json={"periodicite": "mois"}).status_code == 200


def test_les_anciens_siret_recoivent_leur_forme(fabrique_prestataire, repertoire_de_l_etat, base: Session) -> None:  # noqa: F811
    """Un SIRET vérifié avant le 10/12/2026 (forme vide) : la tâche des 30 minutes la demande à l'État."""
    from datetime import UTC, datetime

    paul = fabrique_prestataire()
    p = profil(base, paul)
    p.siret, p.siret_statut, p.forme_entreprise = SIRET, "verifie", None
    base.commit()
    # État en panne : rien ne change, on redemandera
    service_prestataires.completer_formes(base, datetime.now(UTC))
    assert profil(base, paul).forme_entreprise is None

    repertoire_de_l_etat["reponse"] = etat("5710")
    service_prestataires.completer_formes(base, datetime.now(UTC), combien=500)
    base.commit()
    assert profil(base, paul).forme_entreprise == "societe"
