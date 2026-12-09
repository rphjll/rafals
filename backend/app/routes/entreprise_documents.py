"""Adresses de « Mon entreprise » > Documents (lot 20.4). Règles : RM-ENTREPRISE-DOCUMENTS.md.
Réservé aux prestataires au SIRET vérifié et en rafals prémium (contrôle commun : entreprise_acces.py).
Les autres onglets lisent les documents joints par GET /api/moi/entreprise/documents?tache_id=7 (ou ?prospect_id=3, ?client_compte_id=41)."""

from dataclasses import asdict
from datetime import datetime
from typing import Annotated, Literal
from urllib.parse import quote

from fastapi import APIRouter, Form, Response, UploadFile
from pydantic import BaseModel

from app.routes.dependances import Base, CompteConnecte, maintenant
from app.routes.entreprise_acces import prestataire_entreprise
from app.services import entreprise_documents as service

routeur = APIRouter(prefix="/api/moi/entreprise/documents")


class DocumentVisible(BaseModel):
    cle: str  # « depose-12 », « facture-5 », « devis-3 »
    sorte: Literal["depose", "facture", "devis"]
    id: int
    nom: str
    dossier: str | None
    type_mime: str | None
    format: str  # « PDF », « JPG », « Word », « Devis »
    taille_octets: int | None
    cree_le: datetime
    lien: str  # le fichier ; pour un devis, la page « Devis et factures »
    client_compte_id: int | None
    client_nom: str | None
    prospect_id: int | None
    prospect_nom: str | None
    tache_id: int | None
    tache_nom: str | None


class Choix(BaseModel):
    id: int
    nom: str


class Reperes(BaseModel):
    """Ce qu'il faut à l'écran pour ranger : la place, les dossiers, les liens possibles."""
    nombre: int
    nombre_max: int
    octets: int
    octets_max: int
    taille_max_fichier: int
    formats: str  # « PDF, photo (JPG, PNG, WEBP), Word, Excel ou LibreOffice »
    dossiers: list[str]
    clients: list[Choix]
    prospects: list[Choix]
    taches: list[Choix]


class Modification(BaseModel):
    nom: str
    dossier: str
    client_compte_id: int | None = None
    prospect_id: int | None = None
    tache_id: int | None = None


def _visible(element: service.Element) -> DocumentVisible:
    return DocumentVisible(**asdict(element))


def _un(db: Base, prestataire, document_id: int, instant: datetime) -> DocumentVisible:
    elements = service.bibliotheque(db, prestataire, instant)
    return _visible(next(e for e in elements if e.cle == f"depose-{document_id}"))


@routeur.get("")
def mes_documents(db: Base, compte: CompteConnecte, client_compte_id: int | None = None, prospect_id: int | None = None,
                  tache_id: int | None = None) -> list[DocumentVisible]:
    """Toute la bibliothèque, la plus récente d'abord ; ou seulement les documents joints à un client, un prospect, une tâche."""
    prestataire = prestataire_entreprise(db, compte)
    elements = service.bibliotheque(db, prestataire, maintenant(), client_compte_id=client_compte_id,
                                    prospect_id=prospect_id, tache_id=tache_id)
    return [_visible(e) for e in elements]


@routeur.get("/reperes")
def reperes(db: Base, compte: CompteConnecte) -> Reperes:
    prestataire = prestataire_entreprise(db, compte)
    instant = maintenant()
    place = service.place_utilisee(db, prestataire)
    choix = lambda liste: [Choix(id=c.id, nom=c.nom) for c in liste]  # noqa: E731
    return Reperes(
        nombre=place.nombre, nombre_max=service.NOMBRE_MAX, octets=place.octets, octets_max=service.PLACE_MAX_OCTETS,
        taille_max_fichier=service.TAILLE_MAX_OCTETS, formats=service.FORMATS_LISIBLES,
        dossiers=service.dossiers_a_proposer(db, prestataire),
        clients=choix(service.clients_possibles(db, prestataire, instant)),
        prospects=choix(service.prospects_possibles(db, prestataire)), taches=choix(service.taches_possibles(db, prestataire)),
    )


@routeur.post("", status_code=201)
async def deposer(
    fichier: UploadFile, db: Base, compte: CompteConnecte,
    nom: Annotated[str | None, Form()] = None, dossier: Annotated[str | None, Form()] = None,
    client_compte_id: Annotated[int | None, Form()] = None, prospect_id: Annotated[int | None, Form()] = None,
    tache_id: Annotated[int | None, Form()] = None,
) -> DocumentVisible:
    prestataire = prestataire_entreprise(db, compte)
    instant = maintenant()
    # Lecture bornée : un fichier énorme est refusé sans être chargé en entier en mémoire
    contenu = await fichier.read(service.TAILLE_MAX_OCTETS + 1)
    document = service.deposer(db, prestataire, nom_fichier=fichier.filename or "document", contenu=contenu, nom=nom,
                               dossier=dossier, client_compte_id=client_compte_id, prospect_id=prospect_id,
                               tache_id=tache_id, maintenant=instant)
    db.commit()
    return _un(db, prestataire, document.id, instant)


@routeur.put("/{document_id}")
def modifier(document_id: int, donnees: Modification, db: Base, compte: CompteConnecte) -> DocumentVisible:
    prestataire = prestataire_entreprise(db, compte)
    instant = maintenant()
    document = service.document_du_prestataire(db, prestataire, document_id)
    service.modifier(db, prestataire, document, nom=donnees.nom, dossier=donnees.dossier,
                     client_compte_id=donnees.client_compte_id, prospect_id=donnees.prospect_id,
                     tache_id=donnees.tache_id, maintenant=instant)
    db.commit()
    return _un(db, prestataire, document_id, instant)


@routeur.post("/{document_id}/supprimer")
def supprimer(document_id: int, db: Base, compte: CompteConnecte) -> dict[str, str]:
    """Efface la ligne, puis le fichier dans le stockage."""
    prestataire = prestataire_entreprise(db, compte)
    cle = service.supprimer(db, service.document_du_prestataire(db, prestataire, document_id))
    db.commit()
    service.retirer_du_stockage(cle)
    return {"message": "Document supprimé."}


@routeur.get("/{document_id}/fichier")
def fichier(document_id: int, db: Base, compte: CompteConnecte, telecharger: bool = False) -> Response:
    """Le fichier, pour son seul propriétaire. Sans « telecharger » : ouvert dans le navigateur (aperçu d'un PDF ou d'une
    photo) ; avec : enregistré sous son nom (« Attestation décennale 2026.pdf »)."""
    prestataire = prestataire_entreprise(db, compte)
    document = service.document_du_prestataire(db, prestataire, document_id)
    nom = service.nom_de_telechargement(document)
    secours = nom.encode("ascii", "replace").decode().replace("?", "_")
    maniere = "attachment" if telecharger else "inline"
    return Response(content=service.contenu(document), media_type=document.type_mime, headers={
        "Content-Disposition": f"{maniere}; filename=\"{secours}\"; filename*=UTF-8''{quote(nom)}",
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "private, max-age=300",
    })
