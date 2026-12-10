"""« Mon entreprise » > Documents (lot 20.4) : la bibliothèque de fichiers du prestataire.
Règles : .doc/regles-metier/RM-ENTREPRISE-DOCUMENTS.md.

Deux sortes de documents dans une seule liste :
- automatiques : ses devis et ses factures, lus dans leurs propres tables (rien n'est recopié) ;
- déposés par lui : une ligne DOCUMENT_PRO + le fichier dans le stockage (Garage sur le PC, OVH en ligne).
Réservé (SIRET vérifié + prémium, routes/entreprise_acces.py), dans la limite de place ci-dessous."""

import logging
import unicodedata
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeles.comptes import Compte
from app.modeles.devis import DemandeDevis, Devis
from app.modeles.entreprise_documents import DocumentPro
from app.modeles.entreprise_prospects import Prospect
from app.modeles.entreprise_taches import Tache
from app.modeles.prestataires import Prestataire
from app.services import activite, messagerie, stockage
from app.services import factures as service_factures
from app.services.erreurs import ErreurRegle
from app.services.paiements import numero_devis

journal = logging.getLogger(__name__)

# ---------- Limites (décision de Claude du 08/12/2026) ----------
# 10 Mo par fichier : un PDF scanné de plusieurs pages ou une photo de téléphone passent largement.
# 200 fichiers et 500 Mo en tout : de quoi garder des années de papiers ; coût pour rafals chez OVH : quelques centimes
# par mois et par prestataire au maximum.
TAILLE_MAX_OCTETS = 10 * 1024 * 1024
NOMBRE_MAX = 200
PLACE_MAX_OCTETS = 500 * 1024 * 1024
NOM_LONGUEUR_MAX = 120
DOSSIER_LONGUEUR_MAX = 40

DOSSIERS_PROPOSES = ("Administratif", "Chantiers", "Clients", "Autre")

# Formats acceptés : type → (nom montré, extension du fichier téléchargé).
# On reconnaît le format en lisant le début du fichier, jamais sur la seule foi de son nom.
FORMATS: dict[str, tuple[str, str]] = {
    "application/pdf": ("PDF", "pdf"),
    "image/jpeg": ("JPG", "jpg"),
    "image/png": ("PNG", "png"),
    "image/webp": ("WEBP", "webp"),
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ("Word", "docx"),
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ("Excel", "xlsx"),
    "application/vnd.oasis.opendocument.text": ("Texte LibreOffice", "odt"),
    "application/vnd.oasis.opendocument.spreadsheet": ("Tableur LibreOffice", "ods"),
    "application/msword": ("Word", "doc"),
    "application/vnd.ms-excel": ("Excel", "xls"),
}
# Formats rangés dans une archive ZIP (Word, Excel, LibreOffice récents) : distingués par l'extension du nom
_PAR_EXTENSION_ZIP = {
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "odt": "application/vnd.oasis.opendocument.text",
    "ods": "application/vnd.oasis.opendocument.spreadsheet",
}
# Anciens Word et Excel (même signature « D0 CF 11 E0 ») : distingués par l'extension
_PAR_EXTENSION_ANCIEN = {"doc": "application/msword", "xls": "application/vnd.ms-excel"}
FORMATS_LISIBLES = "PDF, photo (JPG, PNG, WEBP), Word, Excel ou LibreOffice"


def _extension(nom_fichier: str) -> str:
    return nom_fichier.rsplit(".", 1)[-1].lower() if "." in nom_fichier else ""


def reconnaitre(contenu: bytes, nom_fichier: str) -> str:
    """Le type du fichier, lu dans ses premiers octets. Ex. un PDF commence par « %PDF » ; un .docx est une archive ZIP
    (« PK ») ; un fichier .exe renommé en .pdf est refusé."""
    if not contenu:
        raise ErreurRegle("Le fichier est vide.")
    extension = _extension(nom_fichier)
    if contenu.startswith(b"%PDF"):
        return "application/pdf"
    if contenu.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if contenu.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if contenu[:4] == b"RIFF" and contenu[8:12] == b"WEBP":
        return "image/webp"
    if contenu.startswith(b"PK\x03\x04") and extension in _PAR_EXTENSION_ZIP:
        return _PAR_EXTENSION_ZIP[extension]
    if contenu.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1") and extension in _PAR_EXTENSION_ANCIEN:
        return _PAR_EXTENSION_ANCIEN[extension]
    raise ErreurRegle(f"Ce fichier n'est pas accepté : envoyez un {FORMATS_LISIBLES}.")


def taille_lisible(octets: int) -> str:
    """Ex. 245 760 → « 240 Ko » ; 2 202 009 → « 2,1 Mo »."""
    if octets < 1024 * 1024:
        return f"{max(1, round(octets / 1024))} Ko"
    return f"{octets / (1024 * 1024):.1f} Mo".replace(".", ",")


# ---------- Place utilisée ----------


@dataclass
class Place:
    nombre: int
    octets: int


def place_utilisee(db: Session, prestataire: Prestataire) -> Place:
    nombre, octets = db.execute(select(func.count(DocumentPro.id), func.coalesce(func.sum(DocumentPro.taille_octets), 0))
                                .where(DocumentPro.prestataire_id == prestataire.id)).one()
    return Place(nombre=nombre, octets=int(octets))


# ---------- Textes saisis ----------


def _sans_accents(texte: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn").casefold()


def nettoyer_nom(nom: str) -> str:
    """Espaces en trop retirés ; 1 à 120 caractères. Ex. « Attestation   décennale  » → « Attestation décennale »."""
    nom = " ".join(nom.split())
    if not nom:
        raise ErreurRegle("Donnez un nom au document.")
    if len(nom) > NOM_LONGUEUR_MAX:
        raise ErreurRegle(f"Nom trop long : {NOM_LONGUEUR_MAX} caractères au maximum.")
    return nom


def nom_depuis_fichier(nom_fichier: str) -> str:
    """Le nom du fichier sans son extension, les « _ » remplacés par des espaces. Ex. « kbis_2026.pdf » → « kbis 2026 »."""
    base = nom_fichier.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    if "." in base:
        base = base.rsplit(".", 1)[0]
    base = " ".join(base.replace("_", " ").split())[:NOM_LONGUEUR_MAX]
    return base or "Document"


def nettoyer_dossier(db: Session, prestataire: Prestataire, dossier: str | None) -> str:
    """Un dossier proposé ou libre (1 à 40 caractères ; vide → « Autre »). Écrit comme un dossier qui existe déjà,
    sans tenir compte des majuscules ni des accents : « chantiers » → « Chantiers », « administratif » → « Administratif »."""
    dossier = " ".join((dossier or "").split()) or "Autre"
    if len(dossier) > DOSSIER_LONGUEUR_MAX:
        raise ErreurRegle(f"Nom de dossier trop long : {DOSSIER_LONGUEUR_MAX} caractères au maximum.")
    for connu in (*DOSSIERS_PROPOSES, *dossiers_utilises(db, prestataire)):
        if _sans_accents(connu) == _sans_accents(dossier):
            return connu
    return dossier[:1].upper() + dossier[1:]


def dossiers_utilises(db: Session, prestataire: Prestataire) -> list[str]:
    return list(db.scalars(select(DocumentPro.dossier).where(DocumentPro.prestataire_id == prestataire.id)
                           .distinct().order_by(DocumentPro.dossier)))


def dossiers_a_proposer(db: Session, prestataire: Prestataire) -> list[str]:
    """Les 4 dossiers proposés, puis ceux qu'il a créés lui-même. Ex. Administratif, Chantiers, Clients, Autre, Véhicule."""
    libres = [d for d in dossiers_utilises(db, prestataire) if d not in DOSSIERS_PROPOSES]
    return [*DOSSIERS_PROPOSES, *libres]


# ---------- Liens facultatifs (client, prospect, tâche) ----------


@dataclass
class Choix:
    id: int
    nom: str


def clients_possibles(db: Session, prestataire: Prestataire, maintenant: datetime) -> list[Choix]:
    """Ses clients rafals (ceux de « Mes clients » : un rendez-vous confirmé ou un devis avec lui)."""
    return [Choix(c.client_id, c.nom) for c in activite.clients_de(db, prestataire, maintenant)]


def prospects_possibles(db: Session, prestataire: Prestataire) -> list[Choix]:
    return [Choix(p.id, p.nom) for p in db.scalars(select(Prospect).where(Prospect.prestataire_id == prestataire.id)
                                                   .order_by(Prospect.nom))]


def taches_possibles(db: Session, prestataire: Prestataire) -> list[Choix]:
    """Ses tâches, celles à faire d'abord (les plus proches en premier), puis les faites."""
    return [Choix(t.id, t.titre) for t in db.scalars(select(Tache).where(Tache.prestataire_id == prestataire.id)
                                                     .order_by(Tache.faite_le.is_not(None), Tache.echeance))]


def _verifier_liens(db: Session, prestataire: Prestataire, client_compte_id: int | None, prospect_id: int | None,
                    tache_id: int | None, maintenant: datetime, document: DocumentPro | None = None) -> None:
    """Chaque lien doit désigner SON client, SON prospect ou SA tâche. Un lien déjà posé reste accepté (ex. un client dont
    le seul rendez-vous a été annulé depuis)."""
    if client_compte_id is not None and not (document and document.client_compte_id == client_compte_id):
        if client_compte_id not in {c.id for c in clients_possibles(db, prestataire, maintenant)}:
            raise ErreurRegle("Ce client n'est pas dans vos clients.", 404)
    if prospect_id is not None:
        prospect = db.get(Prospect, prospect_id)
        if prospect is None or prospect.prestataire_id != prestataire.id:
            raise ErreurRegle("Ce prospect n'existe pas.", 404)
    if tache_id is not None:
        tache = db.get(Tache, tache_id)
        if tache is None or tache.prestataire_id != prestataire.id:
            raise ErreurRegle("Cette tâche n'existe pas.", 404)


# ---------- Déposer, modifier, supprimer ----------


def deposer(db: Session, prestataire: Prestataire, *, nom_fichier: str, contenu: bytes, nom: str | None, dossier: str | None,
            client_compte_id: int | None, prospect_id: int | None, tache_id: int | None, maintenant: datetime) -> DocumentPro:
    """Ex. Karim dépose « attestation.pdf » (245 Ko) dans « Administratif » → document « attestation », rangé dans Garage."""
    type_mime = reconnaitre(contenu, nom_fichier)
    if len(contenu) > TAILLE_MAX_OCTETS:
        raise ErreurRegle(f"Le fichier est trop lourd : {TAILLE_MAX_OCTETS // (1024 * 1024)} Mo au maximum.")
    place = place_utilisee(db, prestataire)
    if place.nombre >= NOMBRE_MAX:
        raise ErreurRegle(f"Vous avez atteint {NOMBRE_MAX} documents : supprimez-en un pour en ajouter un autre.")
    if place.octets + len(contenu) > PLACE_MAX_OCTETS:
        reste = max(0, PLACE_MAX_OCTETS - place.octets)
        raise ErreurRegle(f"Plus assez de place : il vous reste {taille_lisible(reste)} sur "
                          f"{PLACE_MAX_OCTETS // (1024 * 1024)} Mo. Supprimez des documents pour en ajouter.")
    nom_propre = nettoyer_nom(nom) if nom and nom.strip() else nom_depuis_fichier(nom_fichier)
    dossier_propre = nettoyer_dossier(db, prestataire, dossier)
    _verifier_liens(db, prestataire, client_compte_id, prospect_id, tache_id, maintenant)
    document = DocumentPro(
        prestataire_id=prestataire.id, nom=nom_propre, dossier=dossier_propre,
        cle_stockage=stockage.deposer(contenu, type_mime), type_mime=type_mime, taille_octets=len(contenu),
        client_compte_id=client_compte_id, prospect_id=prospect_id, tache_id=tache_id, cree_le=maintenant,
    )
    db.add(document)
    db.flush()
    return document


def document_du_prestataire(db: Session, prestataire: Prestataire, document_id: int) -> DocumentPro:
    """Seulement le sien : le document d'un autre prestataire « n'existe pas » (on ne dit pas qu'il existe ailleurs)."""
    document = db.get(DocumentPro, document_id)
    if document is None or document.prestataire_id != prestataire.id:
        raise ErreurRegle("Ce document n'existe pas.", 404)
    return document


def modifier(db: Session, prestataire: Prestataire, document: DocumentPro, *, nom: str, dossier: str,
             client_compte_id: int | None, prospect_id: int | None, tache_id: int | None, maintenant: datetime) -> DocumentPro:
    """Renommer, changer de dossier, poser ou retirer un lien. Le fichier lui-même ne change pas."""
    nom_propre = nettoyer_nom(nom)
    dossier_propre = nettoyer_dossier(db, prestataire, dossier)
    _verifier_liens(db, prestataire, client_compte_id, prospect_id, tache_id, maintenant, document)
    document.nom, document.dossier = nom_propre, dossier_propre
    document.client_compte_id, document.prospect_id, document.tache_id = client_compte_id, prospect_id, tache_id
    db.flush()
    return document


def supprimer(db: Session, document: DocumentPro) -> str:
    """Retire la ligne et renvoie la clé du fichier, à effacer du stockage APRÈS l'enregistrement en base
    (retirer_du_stockage) : si la base refusait, le fichier serait encore là."""
    cle = document.cle_stockage
    db.delete(document)
    db.flush()
    return cle


def retirer_du_stockage(cle: str) -> None:
    """Le fichier quitte Garage (ou OVH). Une panne du stockage ne bloque pas la suppression : elle est notée dans le
    journal du serveur (le fichier orphelin ne se voit plus nulle part)."""
    try:
        stockage.supprimer(cle)
    except Exception:  # noqa: BLE001 (stockage injoignable : on le note, la suppression est faite)
        journal.exception("Document supprimé, mais fichier %s non retiré du stockage", cle)


def contenu(document: DocumentPro) -> bytes:
    return stockage.lire(document.cle_stockage)


def nom_de_telechargement(document: DocumentPro) -> str:
    """Ex. « Attestation décennale 2026.pdf » (caractères interdits dans un nom de fichier remplacés par « - »)."""
    propre = "".join("-" if c in '\\/:*?"<>|' or ord(c) < 32 else c for c in document.nom).strip() or "document"
    return f"{propre}.{FORMATS.get(document.type_mime, ('', 'bin'))[1]}"


# ---------- La bibliothèque : déposés + automatiques ----------


@dataclass
class Element:
    """Une carte de la bibliothèque. cle : « depose-12 », « facture-5 », « devis-3 » (unique dans la liste)."""
    cle: str
    sorte: str  # depose · facture · devis
    id: int  # le numéro du document, de la facture ou du devis
    nom: str
    dossier: str | None  # seulement pour un document déposé
    type_mime: str | None  # devis : aucun fichier (il se lit sur la page « Devis et factures »)
    format: str  # « PDF », « JPG », « Devis »…
    taille_octets: int | None  # inconnue pour une facture (le PDF est fabriqué à la demande)
    cree_le: datetime
    lien: str  # adresse du fichier, ou de la page pour un devis
    client_compte_id: int | None
    client_nom: str | None
    prospect_id: int | None
    prospect_nom: str | None
    tache_id: int | None
    tache_nom: str | None


def _depose(document: DocumentPro, clients: dict[int, str], prospects: dict[int, str], taches: dict[int, str],
            db: Session) -> Element:
    client_nom = None
    if document.client_compte_id is not None:
        client_nom = clients.get(document.client_compte_id) or messagerie.nom_du_client(db.get_one(Compte, document.client_compte_id))
    return Element(
        cle=f"depose-{document.id}", sorte="depose", id=document.id, nom=document.nom, dossier=document.dossier,
        type_mime=document.type_mime, format=FORMATS.get(document.type_mime, ("Fichier", ""))[0],
        taille_octets=document.taille_octets, cree_le=document.cree_le,
        lien=f"/api/moi/entreprise/documents/{document.id}/fichier",
        client_compte_id=document.client_compte_id, client_nom=client_nom,
        prospect_id=document.prospect_id, prospect_nom=prospects.get(document.prospect_id) if document.prospect_id else None,
        tache_id=document.tache_id, tache_nom=taches.get(document.tache_id) if document.tache_id else None,
    )


def _automatiques(db: Session, prestataire: Prestataire, client_compte_id: int | None) -> list[Element]:
    """Ses factures (ventes, avoirs, commissions de rafals, et celles reçues comme client) et ses devis, déjà produits par rafals."""
    elements = []
    for facture in service_factures.du_prestataire(db, prestataire.id):
        if client_compte_id is not None and facture.client_id != client_compte_id:
            continue
        numero = service_factures.numero(facture)
        titre = {"avoir": "Avoir", "commission": "Facture de rafals"}.get(facture.sorte, "Facture")
        nom = f"{titre} {numero}" if facture.sorte == "commission" else f"{titre} {numero} · {facture.acheteur_nom}"
        elements.append(Element(
            cle=f"facture-{facture.id}", sorte="facture", id=facture.id, nom=nom, dossier=None, type_mime="application/pdf",
            format="PDF", taille_octets=None, cree_le=facture.emise_le, lien=f"/api/factures/{facture.id}/pdf",
            client_compte_id=facture.client_id, client_nom=facture.acheteur_nom if facture.client_id else None,
            prospect_id=None, prospect_nom=None, tache_id=None, tache_nom=None,
        ))
    # Ce qu'il a acheté comme client (10/12/2026 : plus de Porte-monnaie pour SIRET + prémium, tout est ici).
    # Ex. Karim fait couper ses cheveux chez Léa → « Facture reçue F-2026-0012 · Léa Martin ».
    if client_compte_id is None:
        for facture in service_factures.du_client(db, prestataire.compte_id):
            if facture.prestataire_id == prestataire.id:
                continue
            titre = "Avoir reçu" if facture.sorte == "avoir" else "Facture reçue"
            elements.append(Element(
                cle=f"facture-{facture.id}", sorte="facture", id=facture.id,
                nom=f"{titre} {service_factures.numero(facture)} · {facture.vendeur_nom}", dossier=None,
                type_mime="application/pdf", format="PDF", taille_octets=None, cree_le=facture.emise_le,
                lien=f"/api/factures/{facture.id}/pdf", client_compte_id=None, client_nom=None,
                prospect_id=None, prospect_nom=None, tache_id=None, tache_nom=None,
            ))
    requete = (select(Devis, DemandeDevis.client_id).join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
               .where(DemandeDevis.prestataire_id == prestataire.id))
    if client_compte_id is not None:
        requete = requete.where(DemandeDevis.client_id == client_compte_id)
    for devis, client_id in db.execute(requete):
        client_nom = messagerie.nom_du_client(db.get_one(Compte, client_id))
        elements.append(Element(
            cle=f"devis-{devis.id}", sorte="devis", id=devis.id, nom=f"Devis {numero_devis(devis)} · {client_nom}",
            dossier=None, type_mime=None, format="Devis", taille_octets=None, cree_le=devis.envoye_le,
            lien="/devis?onglet=recus", client_compte_id=client_id, client_nom=client_nom,
            prospect_id=None, prospect_nom=None, tache_id=None, tache_nom=None,
        ))
    # Les devis qu'il a reçus comme client (10/12/2026, avec les factures reçues : plus de Porte-monnaie pour lui).
    # Ex. Karim demande un devis de peinture à Léa → « Devis reçu D-2026-0004 · Léa Martin ».
    if client_compte_id is None:
        recus = (select(Devis, DemandeDevis.prestataire_id).join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
                 .where(DemandeDevis.client_id == prestataire.compte_id, DemandeDevis.prestataire_id != prestataire.id))
        for devis, vendeur_id in db.execute(recus):
            vendeur = db.get_one(Prestataire, vendeur_id)
            elements.append(Element(
                cle=f"devis-{devis.id}", sorte="devis", id=devis.id, nom=f"Devis reçu {numero_devis(devis)} · {vendeur.nom_affiche}",
                dossier=None, type_mime=None, format="Devis", taille_octets=None, cree_le=devis.envoye_le,
                lien="/devis?onglet=demandes", client_compte_id=None, client_nom=None,
                prospect_id=None, prospect_nom=None, tache_id=None, tache_nom=None,
            ))
    return elements


def bibliotheque(db: Session, prestataire: Prestataire, maintenant: datetime, *, client_compte_id: int | None = None,
                 prospect_id: int | None = None, tache_id: int | None = None) -> list[Element]:
    """Tous ses documents, le plus récent d'abord. Filtres pour les autres onglets :
    - tache_id ou prospect_id : les documents déposés joints à cette tâche ou à ce prospect (aucun automatique) ;
    - client_compte_id : les documents déposés joints à ce client, plus ses devis et factures.
    Ex. ?tache_id=7 → « Salle de bain avant travaux » ; ?client_compte_id=41 → cette photo + « Facture F-2026-0003 · Julie Martin »."""
    requete = select(DocumentPro).where(DocumentPro.prestataire_id == prestataire.id)
    if client_compte_id is not None:
        requete = requete.where(DocumentPro.client_compte_id == client_compte_id)
    if prospect_id is not None:
        requete = requete.where(DocumentPro.prospect_id == prospect_id)
    if tache_id is not None:
        requete = requete.where(DocumentPro.tache_id == tache_id)
    documents = list(db.scalars(requete))
    clients = {c.id: c.nom for c in clients_possibles(db, prestataire, maintenant)} if any(
        d.client_compte_id for d in documents) else {}
    prospects = {p.id: p.nom for p in prospects_possibles(db, prestataire)} if any(d.prospect_id for d in documents) else {}
    taches = {t.id: t.nom for t in taches_possibles(db, prestataire)} if any(d.tache_id for d in documents) else {}
    elements = [_depose(d, clients, prospects, taches, db) for d in documents]
    if prospect_id is None and tache_id is None:
        elements += _automatiques(db, prestataire, client_compte_id)
    return sorted(elements, key=lambda e: e.cree_le, reverse=True)
