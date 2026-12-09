"""Test de fiche du document déposé (lot 20.4, db/schema_v52.sql) : ajout → modification → fiches liées
(le prestataire ne peut pas être supprimé tant qu'il a un document ; un client lié effacé laisse le document, sans lien)
→ suppression. Rubriques lues dans le modèle, jamais listées à la main."""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.comptes import Compte
from app.modeles.entreprise_documents import DocumentPro
from app.modeles.prestataires import Prestataire
from tests.fiches.outils import relire_et_comparer, valeurs
from tests.fiches.test_fiche_local import _supprimer, decor  # noqa: F401 (le décor est une fixture)


def test_fiche_document_pro(base: Session, decor) -> None:  # noqa: F811
    compte, prestataire, _metiers, _communes = decor
    client = Compte(**valeurs(Compte, 2))
    base.add(client)
    base.commit()
    # Liens imposés : le prestataire, le client ; prospect et tâche vides (leurs tables ont leurs propres tests de fiche)
    liens = {"prestataire_id": prestataire.id, "client_compte_id": client.id, "prospect_id": None, "tache_id": None}

    # 1. Ajout, puis relecture
    ajout = valeurs(DocumentPro, 1, liens)
    document = DocumentPro(**ajout)
    base.add(document)
    base.commit()
    relire_et_comparer(base, DocumentPro, document.id, ajout)

    # 2. Modification de toutes les rubriques, puis relecture
    modification = valeurs(DocumentPro, 2, liens)
    for rubrique, valeur in modification.items():
        setattr(document, rubrique, valeur)
    base.commit()
    relire_et_comparer(base, DocumentPro, document.id, modification)

    # 3. Fiches liées : le prestataire ne s'efface pas tant que le document existe
    base.delete(base.get_one(Prestataire, prestataire.id))
    with pytest.raises(IntegrityError):
        base.commit()
    base.rollback()

    # Le client lié effacé : le document reste, sans lien (ON DELETE SET NULL)
    _supprimer(base, Compte, client.id)
    assert base.get_one(DocumentPro, document.id).client_compte_id is None

    # 4. Suppression du document (le décor efface ensuite le prestataire, désormais possible)
    _supprimer(base, DocumentPro, document.id)
