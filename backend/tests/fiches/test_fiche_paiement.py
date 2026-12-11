"""Test de fiche du lot 5.1 : paiement par carte (sur un rendez-vous).
Ajout → modification → suppression du rendez-vous refusée tant que le paiement existe → suppression."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.paiements import CarteCommission, CommissionDirecte, Paiement, PrelevementCommission
from app.modeles.rendez_vous import RendezVous
from tests.fiches.outils import relire_et_comparer, valeurs
from tests.fiches.test_fiche_local import _supprimer, decor, effacer_proposition_d_essai, proposition_d_essai  # noqa: F401 (le décor est une fixture)

LE_14 = datetime(2027, 10, 14, 8, 0, tzinfo=UTC)


def test_fiche_paiement(base: Session, decor) -> None:  # noqa: F811
    compte, prestataire, (plombier, _), _ = decor
    proposition = proposition_d_essai(base, compte, prestataire, plombier)
    rdv = RendezVous(**valeurs(RendezVous, 1, {
        "client_id": compte.id, "prestataire_id": prestataire.id, "metier_id": plombier.id, "proposition_id": proposition.id, "remplace_id": None,
        "commune_id": None, "adresse_ligne": None, "code_postal": None, "debut": LE_14, "fin": LE_14 + timedelta(hours=1),
        "prix_centimes": 5000, "heures": None, "lieu": "chez_moi", "mode_paiement": "carte", "statut": "confirme",
        "absent": None, "absence_signalee_le": None, "contestation": None, "contestee_le": None, "absence_decision": None,
        "absence_decide_par_id": None, "absence_decide_le": None, "paye_direct_le": None, "paye_direct_moyen": None}))
    base.add(rdv)
    base.commit()
    # Valeurs imposées par les contraintes : versé (date de versement, pas de remboursement), puis remboursé
    imposees = [
        {"rendez_vous_id": rdv.id, "devis_id": None, "sorte": "rendez_vous", "montant_centimes": 5000, "commission_centimes": 250, "commission_directe_centimes": 100, "statut": "verse",
         "rembourse_le": None, "rembourse_centimes": None},
        {"rendez_vous_id": rdv.id, "devis_id": None, "sorte": "rendez_vous", "montant_centimes": 12000, "commission_centimes": 600, "commission_directe_centimes": 0, "statut": "rembourse",
         "verse_le": None, "rembourse_centimes": 11795},
    ]

    ajout = valeurs(Paiement, 1, imposees[0])
    p = Paiement(**ajout)
    base.add(p)
    base.commit()
    relire_et_comparer(base, Paiement, p.id, ajout)

    modification = valeurs(Paiement, 2, imposees[1])
    for rubrique, valeur in modification.items():
        setattr(p, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, Paiement, p.id, modification)

    # Commission due sur un paiement en direct (schema_v59), liée au même rendez-vous
    ajout = valeurs(CommissionDirecte, 1, {"prestataire_id": prestataire.id, "rendez_vous_id": rdv.id, "devis_id": None,
                                           "montant_centimes": 5000, "commission_centimes": 250})
    directe = CommissionDirecte(**ajout)
    base.add(directe)
    base.commit()
    relire_et_comparer(base, CommissionDirecte, directe.id, ajout)
    directe.commission_centimes = 0
    base.commit()
    relire_et_comparer(base, CommissionDirecte, directe.id, ajout | {"commission_centimes": 0})

    base.delete(base.get_one(RendezVous, rdv.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()
    for modele, identifiant in ((CommissionDirecte, directe.id), (Paiement, p.id), (RendezVous, rdv.id)):
        _supprimer(base, modele, identifiant)
    effacer_proposition_d_essai(base, proposition)


def test_fiche_carte_et_prelevement_de_commission(base: Session, decor) -> None:  # noqa: F811
    """Schema_v60 : la carte du prestataire (liée au compte), et ce qui est pris dessus (lié au prestataire)."""
    compte, prestataire, _, _ = decor
    for modele, lien, modification_imposee, ajout_impose in (
        (CarteCommission, {"compte_id": compte.id}, {}, {}),
        (PrelevementCommission, {"prestataire_id": prestataire.id}, {"statut": "reussi"}, {"statut": "en_cours", "regle_le": None}),
    ):
        ajout = valeurs(modele, 1, lien | ajout_impose)
        ligne = modele(**ajout)
        base.add(ligne)
        base.commit()
        relire_et_comparer(base, modele, ligne.id, ajout)
        modification = valeurs(modele, 2, lien | modification_imposee)
        for rubrique, valeur in modification.items():
            setattr(ligne, rubrique, valeur)
        base.commit()
        relire_et_comparer(base, modele, ligne.id, modification)

        principale = type(prestataire) if "prestataire_id" in lien else type(compte)
        base.delete(base.get_one(principale, next(iter(lien.values()))))
        with pytest.raises(IntegrityError):
            base.commit()
        base.rollback()
        _supprimer(base, modele, ligne.id)
