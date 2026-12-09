"""Test de fiche du lot 20.3 : tâche (« Mon entreprise » › « À faire »), db/schema_v51.sql.
Ajout → modification → fiches liées (le prestataire ne peut pas disparaître tant que sa tâche existe ; un devis lié qui
disparaît laisse la tâche, sans lien) → suppression. Rubriques lues dans le modèle, jamais listées à la main."""

from datetime import date, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.devis import DemandeDevis, Devis
from app.modeles.entreprise_taches import Tache
from app.modeles.prestataires import Prestataire
from tests.fiches.outils import relire_et_comparer, valeurs
from tests.fiches.test_fiche_devis import _demande
from tests.fiches.test_fiche_local import _supprimer, decor  # noqa: F401 (le décor est une fixture)

LE_14 = date(2027, 10, 14)


def _devis(base: Session, demande_id: int) -> Devis:
    devis = Devis(**valeurs(Devis, 1, {
        "demande_devis_id": demande_id, "blocage_id": None, "annee": 2027, "numero": 9001, "arrhes_pourcent": 30,
        "travaux_debut": LE_14, "travaux_fin": LE_14 + timedelta(days=1), "statut": "envoye", "mode_paiement": None,
        "accepte_le": None, "probleme": None, "probleme_le": None, "moyen_direct": None}))
    base.add(devis)
    base.commit()
    return devis


def test_fiche_tache(base: Session, decor) -> None:  # noqa: F811
    compte, prestataire, (plombier, _), (pessac, _) = decor
    demande = _demande(base, compte, prestataire, plombier, pessac.id)
    devis = _devis(base, demande.id)

    # Valeurs imposées : la liste des priorités, un seul lien à la fois, la date de fin vide ou non
    ajout = valeurs(Tache, 1, {"prestataire_id": prestataire.id, "priorite": "normale", "client_compte_id": compte.id,
                               "prospect_id": None, "devis_id": None})
    tache = Tache(**ajout)
    base.add(tache)
    base.commit()
    relire_et_comparer(base, Tache, tache.id, ajout)

    modification = valeurs(Tache, 2, {"prestataire_id": prestataire.id, "priorite": "urgente", "client_compte_id": None,
                                      "prospect_id": None, "devis_id": devis.id, "faite_le": None})
    for rubrique, valeur in modification.items():
        setattr(tache, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, Tache, tache.id, modification)

    # La base refuse deux liens à la fois et une priorité inconnue
    for erreur in ({"client_compte_id": compte.id}, {"priorite": "moyenne"}):
        for rubrique, valeur in erreur.items():
            setattr(tache, rubrique, valeur)
        with pytest.raises(IntegrityError):
            base.commit()
        base.rollback()

    # Fiche liée : le prestataire ne peut pas disparaître tant que sa tâche existe
    base.delete(base.get_one(Prestataire, prestataire.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()

    # Le devis lié disparaît : la tâche reste, sans lien
    _supprimer(base, Devis, devis.id)
    base.expire_all()
    assert base.get_one(Tache, tache.id).devis_id is None

    _supprimer(base, Tache, tache.id)
    _supprimer(base, DemandeDevis, demande.id)
