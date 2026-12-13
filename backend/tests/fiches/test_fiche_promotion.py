"""Test de fiche de la réduction (lot 18.4, db/schema_v58.sql) : ajout → modification → fiches liées (le prestataire ne
s'efface pas tant qu'il a une réduction ; la réduction ne s'efface pas tant qu'un rendez-vous l'a utilisée) → suppression.
Rubriques lues dans le modèle, jamais listées à la main."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.prestataires import Prestataire
from app.modeles.promotions import Promotion
from app.modeles.rendez_vous import RendezVous
from tests.fiches.outils import relire_et_comparer, valeurs
from tests.fiches.test_fiche_local import _supprimer, decor  # noqa: F401 (le décor est une fixture)

LE_14 = datetime(2027, 10, 14, 8, 0, tzinfo=UTC)


def test_fiche_promotion(base: Session, decor) -> None:  # noqa: F811
    compte, prestataire, (plombier, electricien), _ = decor
    # Valeurs imposées par les contraintes : −20 % puis −10,00 € ; une seule réduction en cours par métier
    imposees = [
        {"prestataire_id": prestataire.id, "metier_id": plombier.id, "genre": "pourcentage", "valeur": 20, "arretee_le": None},
        {"prestataire_id": prestataire.id, "metier_id": electricien.id, "genre": "montant", "valeur": 1000},
    ]

    # 1. Ajout, puis relecture
    ajout = valeurs(Promotion, 1, imposees[0])
    promotion = Promotion(**ajout)
    base.add(promotion)
    base.commit()
    relire_et_comparer(base, Promotion, promotion.id, ajout)

    # 2. Modification de toutes les rubriques, puis relecture
    modification = valeurs(Promotion, 2, imposees[1])
    for rubrique, valeur in modification.items():
        setattr(promotion, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, Promotion, promotion.id, modification)

    # 3. Fiches liées : un rendez-vous qui a utilisé la réduction, puis le prestataire
    rdv = RendezVous(**valeurs(RendezVous, 1, {
        "client_id": compte.id, "prestataire_id": prestataire.id, "metier_id": electricien.id, "proposition_id": None,
        "remplace_id": None, "commune_id": None, "adresse_ligne": None, "code_postal": None, "debut": LE_14,
        "fin": LE_14 + timedelta(hours=1), "prix_centimes": 4500, "heures": None, "lieu": "chez_moi",
        "mode_paiement": "especes", "statut": "confirme", "absent": None, "absence_signalee_le": None, "contestation": None,
        "contestee_le": None, "absence_decision": None, "absence_decide_par_id": None, "absence_decide_le": None,
        "paye_direct_le": None, "paye_direct_moyen": None,
        "promotion_id": promotion.id, "prix_avant_reduction_centimes": 5500}))
    base.add(rdv)
    base.commit()
    base.delete(base.get_one(Promotion, promotion.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()
    _supprimer(base, RendezVous, rdv.id)

    base.delete(base.get_one(Prestataire, prestataire.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()

    # 4. Suppression de la réduction (le décor efface ensuite le prestataire, désormais possible)
    _supprimer(base, Promotion, promotion.id)
