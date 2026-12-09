"""Test de fiche du lot 20.2 : prospect et note_echange (db/schema_v50.sql, Mon entreprise › Clients).
Ajout → modification → fiches liées (le prospect ne peut pas disparaître tant qu'une note le désigne ; ni le prestataire
tant qu'il a un prospect ; ni le client rafals relié) → suppression. Rubriques lues dans le modèle (tests/fiches/outils.py).

Décision : la base refuse (pas d'effacement en cascade). L'application, elle, supprime d'abord les notes du prospect
puis le prospect, après la fenêtre de confirmation qui dit combien de notes partent (RM-ENTREPRISE-PROSPECTS.md)."""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.comptes import Compte
from app.modeles.entreprise_prospects import NoteEchange, Prospect
from app.modeles.prestataires import Prestataire
from tests.fiches.outils import relire_et_comparer, valeurs
from tests.fiches.test_fiche_local import _supprimer, decor  # noqa: F401 (fixture)


def _refuse(base: Session, modele: type, identifiant: int) -> None:
    base.delete(base.get_one(modele, identifiant))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()


def test_fiche_prospect_et_note(base: Session, decor) -> None:  # noqa: F811
    _, prestataire, _, _ = decor
    clients = [Compte(**valeurs(Compte, v)) for v in (1, 2)]
    base.add_all(clients)
    base.commit()

    # Ajout : état dans sa liste, source de 40 caractères au plus (la valeur d'essai en fait 36)
    ajout = valeurs(Prospect, 1, {"prestataire_id": prestataire.id, "etat": "a_contacter", "client_compte_id": clients[0].id})
    prospect = Prospect(**ajout)
    base.add(prospect)
    base.commit()
    relire_et_comparer(base, Prospect, prospect.id, ajout)

    modification = valeurs(Prospect, 2, {"prestataire_id": prestataire.id, "etat": "perdu", "client_compte_id": clients[1].id})
    for rubrique, valeur in modification.items():
        setattr(prospect, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, Prospect, prospect.id, modification)

    # Fiche liée : une note sur le prospect, puis déplacée sur un client rafals (une seule cible à la fois)
    ajout_note = valeurs(NoteEchange, 1, {"prestataire_id": prestataire.id, "prospect_id": prospect.id, "client_compte_id": None})
    note = NoteEchange(**ajout_note)
    base.add(note)
    base.commit()
    relire_et_comparer(base, NoteEchange, note.id, ajout_note)

    # Le prospect ne peut pas disparaître tant que sa note existe ; ni le prestataire tant que son prospect existe
    _refuse(base, Prospect, prospect.id)
    _refuse(base, Prestataire, prestataire.id)
    _refuse(base, Compte, clients[1].id)  # le client rafals relié non plus

    # Deux cibles, ou aucune : refusé par la base
    for prospect_id, client_id in ((prospect.id, clients[0].id), (None, None)):
        base.add(NoteEchange(**valeurs(NoteEchange, 1, {"prestataire_id": prestataire.id, "prospect_id": prospect_id,
                                                        "client_compte_id": client_id})))
        with pytest.raises(IntegrityError):
            base.commit()
        base.rollback()

    modification_note = valeurs(NoteEchange, 2, {"prestataire_id": prestataire.id, "prospect_id": None,
                                                 "client_compte_id": clients[0].id})
    for rubrique, valeur in modification_note.items():
        setattr(note, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, NoteEchange, note.id, modification_note)
    _refuse(base, Compte, clients[0].id)  # le client rafals de la note non plus

    # Suppression : la note, le prospect, puis les comptes d'essai
    _supprimer(base, NoteEchange, note.id)
    _supprimer(base, Prospect, prospect.id)
    for client in clients:
        _supprimer(base, Compte, client.id)
