"""« Mon entreprise » (niveau 20) : ce qui concerne les 5 onglets ensemble. Règles : RM-ENTREPRISE.md § E3.

Fermeture du compte : prospects, notes d'échanges, tâches et documents déposés sont des notes personnelles du prestataire,
effacés avec ses autres données personnelles (choix de Claude du 09/12/2026, comme l'adresse de son local).
Ex. Karim ferme son compte : ses 3 prospects, 12 notes, 5 tâches et 2 PDF (et leurs fichiers dans Garage) disparaissent."""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.modeles.entreprise_documents import DocumentPro
from app.modeles.entreprise_prospects import NoteEchange, Prospect
from app.modeles.entreprise_taches import Tache
from app.services import entreprise_documents


def effacer_espace_du_prestataire(db: Session, prestataire_id: int) -> None:
    """Dans l'ordre des liens : documents (ils visent tâches et prospects), notes, tâches, puis prospects.
    Les fichiers quittent le stockage tout de suite : la fermeture d'un compte ne se défait pas."""
    for document in db.scalars(select(DocumentPro).where(DocumentPro.prestataire_id == prestataire_id)):
        entreprise_documents.retirer_du_stockage(entreprise_documents.supprimer(db, document))
    db.execute(delete(NoteEchange).where(NoteEchange.prestataire_id == prestataire_id))
    db.execute(delete(Tache).where(Tache.prestataire_id == prestataire_id))
    db.execute(delete(Prospect).where(Prospect.prestataire_id == prestataire_id))
    db.flush()
