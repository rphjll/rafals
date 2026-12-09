"""« Mon entreprise » (niveau 20) : ce qui concerne les 5 onglets ensemble. Règles : RM-ENTREPRISE.md § E3.

Fermeture du compte : prospects, notes d'échanges, tâches et documents déposés sont des notes personnelles du prestataire,
effacés avec ses autres données personnelles (choix de Claude du 09/12/2026, comme l'adresse de son local).
Ex. Karim ferme son compte : ses 3 prospects, 12 notes, 5 tâches et 2 PDF (et leurs fichiers dans Garage) disparaissent."""

from datetime import date, datetime, time
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.modeles.entreprise_documents import DocumentPro
from app.modeles.entreprise_prospects import NoteEchange, Prospect
from app.modeles.entreprise_taches import Tache
from app.services import entreprise_documents


def _texte(valeur: date | datetime | time | None) -> str | None:
    return valeur.isoformat() if valeur is not None else None


def exporter_espace_du_prestataire(db: Session, prestataire_id: int) -> dict[str, Any]:
    """Pour « Télécharger mes données » (RM-ENTREPRISE § E3) : ce que le prestataire a saisi lui-même.
    Les fichiers déposés sont listés (nom, taille, date), pas joints ; ils restent téléchargeables dans l'onglet.
    Ex. Karim reçoit « prospects : [Mme Martin, à rappeler] », « taches : [Rappeler Mme Martin, 10/12] »."""
    return {
        "prospects": [
            {"nom": p.nom, "telephone": p.telephone, "email": p.email, "ville": p.ville, "etat": p.etat,
             "source": p.source, "cree_le": _texte(p.cree_le)}
            for p in db.scalars(select(Prospect).where(Prospect.prestataire_id == prestataire_id).order_by(Prospect.id))
        ],
        "notes_d_echanges": [
            {"texte": n.texte, "le": _texte(n.cree_le)}
            for n in db.scalars(select(NoteEchange).where(NoteEchange.prestataire_id == prestataire_id).order_by(NoteEchange.id))
        ],
        "taches": [
            {"titre": t.titre, "detail": t.detail, "echeance": _texte(t.echeance), "heure": _texte(t.heure),
             "priorite": t.priorite, "faite_le": _texte(t.faite_le)}
            for t in db.scalars(select(Tache).where(Tache.prestataire_id == prestataire_id).order_by(Tache.id))
        ],
        "documents_deposes": [
            {"nom": d.nom, "dossier": d.dossier, "type": d.type_mime, "taille_octets": d.taille_octets,
             "depose_le": _texte(d.cree_le)}
            for d in db.scalars(select(DocumentPro).where(DocumentPro.prestataire_id == prestataire_id).order_by(DocumentPro.id))
        ],
    }


def effacer_espace_du_prestataire(db: Session, prestataire_id: int) -> None:
    """Dans l'ordre des liens : documents (ils visent tâches et prospects), notes, tâches, puis prospects.
    Les fichiers quittent le stockage tout de suite : la fermeture d'un compte ne se défait pas."""
    for document in db.scalars(select(DocumentPro).where(DocumentPro.prestataire_id == prestataire_id)):
        entreprise_documents.retirer_du_stockage(entreprise_documents.supprimer(db, document))
    db.execute(delete(NoteEchange).where(NoteEchange.prestataire_id == prestataire_id))
    db.execute(delete(Tache).where(Tache.prestataire_id == prestataire_id))
    db.execute(delete(Prospect).where(Prospect.prestataire_id == prestataire_id))
    db.flush()
