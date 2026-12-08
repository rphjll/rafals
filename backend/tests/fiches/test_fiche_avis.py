"""Tests de fiche du lot 4.7 : avis (sur un rendez-vous) et mot interdit ; réponse en fil sous un avis (lot 19.10).
Avis : ajout → modification → suppression du rendez-vous refusée tant que l'avis existe → suppression."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.avis import Avis, AvisClient, MotInterdit, ReponseAvis
from app.modeles.prestataires import AlerteCoupee
from app.modeles.rendez_vous import RendezVous
from tests.fiches.outils import relire_et_comparer, valeurs
from tests.fiches.test_fiche_local import _supprimer, decor, effacer_proposition_d_essai, proposition_d_essai  # noqa: F401 (le décor est une fixture)

LE_14 = datetime(2027, 10, 14, 8, 0, tzinfo=UTC)


def test_fiche_avis(base: Session, decor) -> None:  # noqa: F811
    compte, prestataire, (plombier, _), _ = decor
    proposition = proposition_d_essai(base, compte, prestataire, plombier)
    rdv = RendezVous(**valeurs(RendezVous, 1, {
        "client_id": compte.id, "prestataire_id": prestataire.id, "metier_id": plombier.id, "proposition_id": proposition.id, "remplace_id": None,
        "commune_id": None, "adresse_ligne": None, "code_postal": None, "debut": LE_14, "fin": LE_14 + timedelta(hours=1),
        "prix_centimes": 5000, "heures": None, "lieu": "chez_moi", "mode_paiement": "especes", "statut": "confirme",
        "absent": None, "absence_signalee_le": None, "contestation": None, "contestee_le": None, "absence_decision": None,
        "absence_decide_par_id": None, "absence_decide_le": None, "paye_direct_le": None, "paye_direct_moyen": None}))
    base.add(rdv)
    base.commit()
    liens = {"rendez_vous_id": rdv.id, "client_id": compte.id, "prestataire_id": prestataire.id, "cache_par_id": compte.id}

    ajout = valeurs(Avis, 1, {**liens, "note": 5})
    avis = Avis(**ajout)
    base.add(avis)
    base.commit()
    relire_et_comparer(base, Avis, avis.id, ajout)

    modification = valeurs(Avis, 2, {**liens, "note": 2})
    for rubrique, valeur in modification.items():
        setattr(avis, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, Avis, avis.id, modification)

    # L'avis dans l'autre sens (lot 8.5) : le prestataire note le client, mêmes rubriques
    ajout_client = valeurs(AvisClient, 1, {**liens, "note": 4})
    avis_client = AvisClient(**ajout_client)
    base.add(avis_client)
    base.commit()
    relire_et_comparer(base, AvisClient, avis_client.id, ajout_client)
    modification_client = valeurs(AvisClient, 2, {**liens, "note": 1})
    for rubrique, valeur in modification_client.items():
        setattr(avis_client, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, AvisClient, avis_client.id, modification_client)

    # Réponse en fil (lot 19.10) : ajout → modification → une réponse à la réponse → ni l'avis ni la 1re réponse
    # ne disparaissent tant qu'une réponse en dépend → suppression
    ajout_reponse = valeurs(ReponseAvis, 1, {"avis_id": avis.id, "avis_client_id": None, "parent_id": None, "auteur_id": compte.id})
    reponse = ReponseAvis(**ajout_reponse)
    base.add(reponse)
    base.commit()
    relire_et_comparer(base, ReponseAvis, reponse.id, ajout_reponse)
    modification_reponse = valeurs(ReponseAvis, 2, {"avis_id": None, "avis_client_id": avis_client.id, "parent_id": None,
                                                    "auteur_id": compte.id})
    for rubrique, valeur in modification_reponse.items():
        setattr(reponse, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, ReponseAvis, reponse.id, modification_reponse)
    sous_reponse = ReponseAvis(**valeurs(ReponseAvis, 1, {"avis_id": None, "avis_client_id": avis_client.id,
                                                          "parent_id": reponse.id, "auteur_id": compte.id}))
    base.add(sous_reponse)
    base.commit()
    for modele, identifiant in ((ReponseAvis, reponse.id), (AvisClient, avis_client.id)):
        base.delete(base.get_one(modele, identifiant))
        with pytest.raises(IntegrityError):
            base.commit()
        base.rollback()
    # Jamais sur les deux avis à la fois
    base.get_one(ReponseAvis, reponse.id).avis_id = avis.id
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()
    _supprimer(base, ReponseAvis, sous_reponse.id)
    _supprimer(base, ReponseAvis, reponse.id)

    # Le rendez-vous ne disparaît pas tant qu'un avis existe (dans un sens ou dans l'autre)
    base.delete(base.get_one(RendezVous, rdv.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()
    _supprimer(base, Avis, avis.id)
    base.delete(base.get_one(RendezVous, rdv.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()
    for modele, identifiant in ((AvisClient, avis_client.id), (RendezVous, rdv.id)):
        _supprimer(base, modele, identifiant)
    effacer_proposition_d_essai(base, proposition)


def test_fiche_alerte_coupee(base: Session, decor) -> None:  # noqa: F811
    """« Ne pas me prévenir » pour un métier : ajout → modification → le prestataire ne disparaît pas → suppression."""
    _, prestataire, (plombier, electricien), _ = decor
    ajout = valeurs(AlerteCoupee, 1, {"prestataire_id": prestataire.id, "metier_id": plombier.id})
    alerte = AlerteCoupee(**ajout)
    base.add(alerte)
    base.commit()
    relire_et_comparer(base, AlerteCoupee, alerte.id, ajout)
    modification = valeurs(AlerteCoupee, 2, {"prestataire_id": prestataire.id, "metier_id": electricien.id})
    for rubrique, valeur in modification.items():
        setattr(alerte, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, AlerteCoupee, alerte.id, modification)
    base.delete(base.get_one(type(prestataire), prestataire.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()
    _supprimer(base, AlerteCoupee, alerte.id)


def test_fiche_mot_interdit(base: Session, decor) -> None:  # noqa: F811
    compte, *_ = decor
    ajout = valeurs(MotInterdit, 1, {"ajoute_par_id": compte.id})
    mot = MotInterdit(**ajout)
    base.add(mot)
    base.commit()
    relire_et_comparer(base, MotInterdit, mot.id, ajout)
    modification = valeurs(MotInterdit, 2, {"ajoute_par_id": None})
    for rubrique, valeur in modification.items():
        setattr(mot, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, MotInterdit, mot.id, modification)
    _supprimer(base, MotInterdit, mot.id)
