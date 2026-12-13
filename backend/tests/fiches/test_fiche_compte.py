"""Test de fiche du compte : ajout → modification → fiches liées (session, lien par e-mail, fichier, appareil reconnu,
code de connexion, texte refusé, notification, communication)
→ suppression du compte refusée tant qu'un lien existe → suppression."""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.comptes import AppareilReconnu, CodeConnexion, Compte, JetonMail, RefusTexte, SessionConnexion
from sqlalchemy import select

from app.modeles.clients import Adresse
from app.modeles.fichiers import Fichier
from app.modeles.notifications import Communication, Notification
from app.modeles.prestataires import Commune
from tests.fiches.outils import relire_et_comparer, valeurs

# Rubriques limitées par la base à une liste de valeurs (contrainte jeton_mail_usage_connu) ; « nouvel_email » est
# rempli seulement pour « changer_email » (contrainte jeton_mail_nouvel_email_si_changement, schema_v39)
USAGES = {1: "changer_email", 2: "mot_de_passe"}


def modifier(db: Session, ligne: object, nouvelles_valeurs: dict) -> None:
    for rubrique, valeur in nouvelles_valeurs.items():
        setattr(ligne, rubrique, valeur)
    db.commit()


def suppression_du_compte_refusee(db: Session, compte: Compte) -> None:
    db.delete(compte)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_fiche_compte(base: Session) -> None:
    # Communes réelles pour l'adresse (données de référence chargées au début des tests) : Talence, Pessac
    communes = {
        1: base.scalar(select(Commune.id).where(Commune.code_insee == "33522")),
        2: base.scalar(select(Commune.id).where(Commune.code_insee == "33318")),
    }

    # 1. Ajout, toutes les rubriques remplies, puis relecture
    ajout = valeurs(Compte, 1)
    compte = Compte(**ajout)
    base.add(compte)
    base.commit()
    relire_et_comparer(base, Compte, compte.id, ajout)

    # 2. Modification de toutes les rubriques, puis relecture
    modification = valeurs(Compte, 2)
    modifier(base, compte, modification)
    relire_et_comparer(base, Compte, compte.id, modification)

    # 3. Fiches liées : ajout, modification, suppression du compte refusée, suppression de la fiche liée
    for modele, imposees in (
        (SessionConnexion, lambda v: {"compte_id": compte.id}),
        (JetonMail, lambda v: {"compte_id": compte.id, "usage": USAGES[v]} | ({} if v == 1 else {"nouvel_email": None})),
        (AppareilReconnu, lambda v: {"compte_id": compte.id}),
        (CodeConnexion, lambda v: {"compte_id": compte.id}),
        (RefusTexte, lambda v: {"compte_id": compte.id}),
        (Notification, lambda v: {"compte_id": compte.id}),
        (Communication, lambda v: {"auteur_id": compte.id, "destinataires": ("un", "clients")[v - 1],
                                   "comptes_ids": ([compte.id], None)[v - 1], "canal": ("notification", "email")[v - 1]}),
        (Fichier, lambda v: {"depose_par_id": compte.id}),
        (Adresse, lambda v: {"compte_id": compte.id, "commune_id": communes[v], "code_postal": ("33400", "33600")[v - 1]}),
    ):
        ajout_lie = valeurs(modele, 1, imposees(1))
        liee = modele(**ajout_lie)
        base.add(liee)
        base.commit()
        relire_et_comparer(base, modele, liee.id, ajout_lie)

        modification_liee = valeurs(modele, 2, imposees(2))
        modifier(base, liee, modification_liee)
        relire_et_comparer(base, modele, liee.id, modification_liee)

        suppression_du_compte_refusee(base, base.get_one(Compte, compte.id))

        base.delete(base.get_one(modele, liee.id))
        base.commit()
        assert base.get(modele, liee.id) is None

    # 4. Suppression du compte, désormais possible
    identifiant = compte.id
    base.delete(base.get_one(Compte, identifiant))
    base.commit()
    base.expire_all()
    assert base.get(Compte, identifiant) is None
