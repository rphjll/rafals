"""Mon entreprise › Clients (lot 20.2) : une seule liste des clients rafals et des prospects, et l'historique des échanges.
Règles : .doc/regles-metier/RM-ENTREPRISE-PROSPECTS.md. Accès : SIRET vérifié ET prémium (routes/entreprise_acces.py).

- Client rafals : une personne qui a un rendez-vous confirmé ou un devis avec le prestataire (services/activite.clients_de,
  réutilisé tel quel : mêmes noms, mêmes règles de visibilité du téléphone).
- Prospect : une personne ajoutée à la main par le prestataire (table prospect). S'il est aussi un client rafals
  (prospect.client_compte_id), la liste n'en montre qu'une ligne, qui réunit les deux.
- Note d'échange : une ligne datée de l'historique, sur un prospect OU sur un client rafals (table note_echange).
"""

import re
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeles.devis import DemandeDevis, Devis
from app.modeles.entreprise_prospects import NoteEchange, Prospect
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import activite, journal
from app.services.entreprise_tableau import PARIS, douze_mois
from app.services.erreurs import ErreurRegle

ETATS = ("a_contacter", "en_discussion", "devenu_client", "perdu")
NOM_MAX, VILLE_MAX, SOURCE_MAX, EMAIL_MAX, NOTE_MAX = 80, 60, 40, 120, 1000
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------- Contrôles ----------


def chiffres_du_telephone(telephone: str | None) -> str | None:
    """Pour comparer deux numéros. Ex. « 06 12 34 56 78 » et « +33 6 12 34 56 78 » → « 0612345678 » ; vide → None."""
    if not telephone:
        return None
    chiffres = re.sub(r"\D", "", telephone)
    if chiffres.startswith("33") and len(chiffres) == 11:
        chiffres = "0" + chiffres[2:]
    return chiffres or None


def _texte(valeur: str | None, maximum: int, libelle: str) -> str | None:
    valeur = (valeur or "").strip()
    if len(valeur) > maximum:
        raise ErreurRegle(f"{libelle} : {maximum} caractères au plus.")
    return valeur or None


@dataclass
class Saisie:
    """Ce que le prestataire tape dans la fenêtre « Ajouter un prospect » ou « Modifier »."""

    nom: str
    telephone: str | None = None
    email: str | None = None
    ville: str | None = None
    etat: str = "a_contacter"
    source: str | None = None
    client_id: int | None = None  # « C'est un de mes clients rafals » (facultatif)


def _controler(saisie: Saisie) -> Saisie:
    """Ex. « Marc Durand », « 06 12 34 56 78 » → accepté ; nom vide, « 06 12 » ou « marc@ » → refusé avec la raison."""
    nom = _texte(saisie.nom, NOM_MAX, "Le nom")
    if nom is None:
        raise ErreurRegle("Le nom est obligatoire.")
    telephone = _texte(saisie.telephone, 25, "Le téléphone")
    if telephone is not None:
        chiffres = chiffres_du_telephone(telephone) or ""
        if re.search(r"[^\d\s+().-]", telephone) or not 10 <= len(chiffres) <= 15:
            raise ErreurRegle("Le téléphone doit avoir au moins 10 chiffres, ex. 06 12 34 56 78.")
    email = _texte(saisie.email, EMAIL_MAX, "L'e-mail")
    if email is not None:
        email = email.lower()
        if not _EMAIL.match(email):
            raise ErreurRegle("L'e-mail n'a pas la bonne forme, ex. marc.durand@orange.fr.")
    if saisie.etat not in ETATS:
        raise ErreurRegle("Choisissez l'état : à contacter, en discussion, devenu client ou perdu.")
    return Saisie(nom=nom, telephone=telephone, email=email, ville=_texte(saisie.ville, VILLE_MAX, "La ville"),
                  etat=saisie.etat, source=_texte(saisie.source, SOURCE_MAX, "La source"), client_id=saisie.client_id)


def _prospects(db: Session, prestataire: Prestataire) -> list[Prospect]:
    return list(db.scalars(select(Prospect).where(Prospect.prestataire_id == prestataire.id).order_by(Prospect.id)))


def prospect_du_prestataire(db: Session, prestataire: Prestataire, prospect_id: int) -> Prospect:
    """Refusé (404) pour le prospect d'un autre prestataire : on ne voit que les siens."""
    prospect = db.get(Prospect, prospect_id)
    if prospect is None or prospect.prestataire_id != prestataire.id:
        raise ErreurRegle("Ce prospect n'existe pas ou n'est pas dans votre liste.", 404)
    return prospect


def _clients(db: Session, prestataire: Prestataire, maintenant: datetime) -> dict[int, activite.ClientDuPrestataire]:
    return {c.client_id: c for c in activite.clients_de(db, prestataire, maintenant)}


def _pas_de_doublon(db: Session, prestataire: Prestataire, saisie: Saisie, maintenant: datetime,
                    sauf: Prospect | None = None) -> int | None:
    """Refuse un 2e prospect avec le même téléphone ou le même e-mail ; renvoie le client rafals à relier, s'il y en a un.
    Ex. Karim a déjà « Marc Durand, 06 12 34 56 78 » : « Marc D., +33 6 12 34 56 78 » est refusé.
    Ex. le numéro tapé est celui de sa cliente rafals Julie (téléphone visible) : le prospect est relié à Julie."""
    chiffres = chiffres_du_telephone(saisie.telephone)
    for autre in _prospects(db, prestataire):
        if sauf is not None and autre.id == sauf.id:
            continue
        if (chiffres and chiffres_du_telephone(autre.telephone) == chiffres) or (saisie.email and autre.email == saisie.email):
            raise ErreurRegle(f"« {autre.nom} » est déjà dans votre liste avec ce téléphone ou cet e-mail.", 409)
    clients = _clients(db, prestataire, maintenant)
    client_id = saisie.client_id
    deja_relie = sauf is not None and client_id is not None and client_id == sauf.client_compte_id
    if client_id is not None and client_id not in clients and not deja_relie:
        raise ErreurRegle("Cette personne ne fait pas partie de vos clients.", 404)
    if client_id is None and chiffres:
        client_id = next((c.client_id for c in clients.values() if chiffres_du_telephone(c.telephone) == chiffres), None)
    if client_id is not None:
        deja = next((p for p in _prospects(db, prestataire) if p.client_compte_id == client_id
                     and (sauf is None or p.id != sauf.id)), None)
        if deja is not None:
            raise ErreurRegle(f"Ce client est déjà relié à « {deja.nom} » dans votre liste.", 409)
    return client_id


# ---------- Prospects ----------


def ajouter(db: Session, prestataire: Prestataire, saisie: Saisie, auteur_id: int, maintenant: datetime) -> Prospect:
    saisie = _controler(saisie)
    client_id = _pas_de_doublon(db, prestataire, saisie, maintenant)
    prospect = Prospect(prestataire_id=prestataire.id, nom=saisie.nom, telephone=saisie.telephone, email=saisie.email,
                        ville=saisie.ville, etat=saisie.etat, source=saisie.source, client_compte_id=client_id,
                        cree_le=maintenant, modifie_le=maintenant)
    db.add(prospect)
    db.flush()
    # Journal sans donnée personnelle du prospect (c'est une personne extérieure à rafals)
    journal.noter(db, auteur_id=auteur_id, action="ajouter_prospect", table_cible="prospect", ligne_id=prospect.id,
                  apres={"etat": prospect.etat, "client_compte_id": client_id}, maintenant=maintenant)
    return prospect


def modifier(db: Session, prestataire: Prestataire, prospect_id: int, saisie: Saisie, auteur_id: int,
             maintenant: datetime) -> Prospect:
    prospect = prospect_du_prestataire(db, prestataire, prospect_id)
    saisie = _controler(saisie)
    if saisie.client_id is None and prospect.client_compte_id is not None:
        saisie.client_id = prospect.client_compte_id  # le lien déjà fait reste (il ne se défait pas par oubli)
    client_id = _pas_de_doublon(db, prestataire, saisie, maintenant, sauf=prospect)
    avant = {"etat": prospect.etat, "client_compte_id": prospect.client_compte_id}
    prospect.nom, prospect.telephone, prospect.email = saisie.nom, saisie.telephone, saisie.email
    prospect.ville, prospect.etat, prospect.source = saisie.ville, saisie.etat, saisie.source
    prospect.client_compte_id = client_id
    prospect.modifie_le = maintenant
    db.flush()
    journal.noter(db, auteur_id=auteur_id, action="modifier_prospect", table_cible="prospect", ligne_id=prospect.id,
                  avant=avant, apres={"etat": prospect.etat, "client_compte_id": client_id}, maintenant=maintenant)
    return prospect


def supprimer(db: Session, prestataire: Prestataire, prospect_id: int, auteur_id: int, maintenant: datetime) -> int:
    """Supprime le prospect ET ses notes (la fenêtre de confirmation dit combien). Refusé (409) tant qu'une autre fiche
    le désigne encore (ex. une tâche « À faire » d'un autre onglet) : la base l'interdit, on explique. Renvoie le
    nombre de notes supprimées. Un client rafals relié reste dans la liste (seule la fiche ajoutée à la main part)."""
    prospect = prospect_du_prestataire(db, prestataire, prospect_id)
    notes = list(db.scalars(select(NoteEchange).where(NoteEchange.prospect_id == prospect.id)))
    try:
        with db.begin_nested():
            for note in notes:
                db.delete(note)
            db.flush()
            db.delete(prospect)
            db.flush()
    except IntegrityError:
        raise ErreurRegle(f"« {prospect.nom} » est encore lié à un autre élément de « Mon entreprise » (une tâche, un "
                          "document…) : retirez d'abord ce lien, puis supprimez-le.", 409) from None
    journal.noter(db, auteur_id=auteur_id, action="supprimer_prospect", table_cible="prospect", ligne_id=prospect_id,
                  avant={"notes": len(notes)}, maintenant=maintenant)
    return len(notes)


# ---------- La liste unique ----------


@dataclass
class Personne:
    """Une ligne de la liste « Clients » : un client rafals, un prospect, ou les deux réunis (relié)."""

    cle: str  # « client-41 » ou « prospect-7 » : unique dans la liste
    client_id: int | None  # rempli pour un client rafals : sa fiche /clients/41 existe
    prospect_id: int | None  # rempli pour une fiche ajoutée à la main (modifiable, supprimable)
    nom: str
    telephone: str | None
    email: str | None
    ville: str | None
    etat: str  # un de ETATS ; un client rafals sans fiche ajoutée est « devenu_client »
    source: str | None
    rendez_vous: int
    devis: int
    paye_centimes: int
    prochain_rendez_vous: datetime | None
    peut_ecrire: bool
    notes: int
    derniere_note: str | None
    derniere_note_le: datetime | None
    vu_le: datetime  # pour l'ordre : la dernière nouvelle (note, rendez-vous, devis, ajout)


def liste(db: Session, prestataire: Prestataire, maintenant: datetime) -> list[Personne]:
    """Clients rafals et prospects ensemble, sans doublon, la dernière nouvelle d'abord.
    Ex. Karim : Julie (cliente rafals, reliée à sa fiche « Julie Martin », 2 notes), Marc Durand (à contacter), Paul M. (client)."""
    clients = _clients(db, prestataire, maintenant)
    prospects = _prospects(db, prestataire)
    notes = list(db.scalars(select(NoteEchange).where(NoteEchange.prestataire_id == prestataire.id)
                            .order_by(NoteEchange.cree_le.desc(), NoteEchange.id.desc())))

    def notes_de(prospect_id: int | None, client_id: int | None) -> list[NoteEchange]:
        return [n for n in notes if (prospect_id is not None and n.prospect_id == prospect_id)
                or (client_id is not None and n.client_compte_id == client_id)]

    def personne(prospect: Prospect | None, client: activite.ClientDuPrestataire | None) -> Personne:
        siennes = notes_de(prospect.id if prospect else None, client.client_id if client else None)
        dates = [n.cree_le for n in siennes[:1]] + ([client.vu_le] if client else []) + ([prospect.modifie_le] if prospect else [])
        return Personne(
            cle=f"client-{client.client_id}" if client else f"prospect-{prospect.id}",  # type: ignore[union-attr]
            client_id=client.client_id if client else None,
            prospect_id=prospect.id if prospect else None,
            # Ce que le prestataire a tapé lui-même passe avant le nom court « Julie M. » de rafals
            nom=prospect.nom if prospect else client.nom,  # type: ignore[union-attr]
            telephone=(prospect.telephone if prospect else None) or (client.telephone if client else None),
            email=prospect.email if prospect else None,
            ville=prospect.ville if prospect else None,
            etat=prospect.etat if prospect else "devenu_client",
            source=prospect.source if prospect else None,
            rendez_vous=client.rendez_vous if client else 0,
            devis=client.devis if client else 0,
            paye_centimes=client.paye_centimes if client else 0,
            prochain_rendez_vous=client.prochain_rendez_vous if client else None,
            peut_ecrire=client.peut_ecrire if client else False,
            notes=len(siennes),
            derniere_note=siennes[0].texte if siennes else None,
            derniere_note_le=siennes[0].cree_le if siennes else None,
            vu_le=max(dates),
        )

    relies = {p.client_compte_id: p for p in prospects if p.client_compte_id in clients}
    resultat = [personne(relies.get(client_id), client) for client_id, client in clients.items()]
    resultat += [personne(p, None) for p in prospects if p.client_compte_id not in clients]
    return sorted(resultat, key=lambda p: p.vu_le, reverse=True)


# ---------- Notes d'échange ----------


def _cible(db: Session, prestataire: Prestataire, prospect_id: int | None, client_id: int | None,
           maintenant: datetime) -> tuple[int | None, int | None]:
    """Une note va sur un prospect OU sur un client rafals. Pour une ligne réunie (prospect relié à un client),
    l'écran envoie le client : la note va sur le client. Refusé (404) pour la personne d'un autre prestataire."""
    if (prospect_id is None) == (client_id is None):
        raise ErreurRegle("Choisissez la personne de la note.")
    if prospect_id is not None:
        prospect_du_prestataire(db, prestataire, prospect_id)
        return prospect_id, None
    relie = any(p.client_compte_id == client_id for p in _prospects(db, prestataire))
    if not relie and client_id not in _clients(db, prestataire, maintenant):
        raise ErreurRegle("Cette personne ne fait pas partie de vos clients.", 404)
    return None, client_id


def notes(db: Session, prestataire: Prestataire, prospect_id: int | None, client_id: int | None) -> list[NoteEchange]:
    """L'historique d'une ligne de la liste, la plus récente d'abord. Pour une ligne réunie, on donne les deux
    (prospect_id ET client_id) : les notes des deux sont mélangées par date. Seules les notes de ce prestataire."""
    if prospect_id is None and client_id is None:
        raise ErreurRegle("Choisissez la personne.")
    if prospect_id is not None:
        prospect_du_prestataire(db, prestataire, prospect_id)
    conditions = []
    if prospect_id is not None:
        conditions.append(NoteEchange.prospect_id == prospect_id)
    if client_id is not None:
        conditions.append(NoteEchange.client_compte_id == client_id)
    return list(db.scalars(select(NoteEchange).where(NoteEchange.prestataire_id == prestataire.id, or_(*conditions))
                           .order_by(NoteEchange.cree_le.desc(), NoteEchange.id.desc())))


def _texte_de_note(texte: str) -> str:
    propre = (texte or "").strip()
    if not propre:
        raise ErreurRegle("Écrivez la note, ex. « Rappelée, veut un devis pour la salle de bain ».")
    if len(propre) > NOTE_MAX:
        raise ErreurRegle(f"Une note fait {NOTE_MAX} caractères au plus.")
    return propre


def noter(db: Session, prestataire: Prestataire, *, prospect_id: int | None, client_id: int | None, texte: str,
          maintenant: datetime) -> NoteEchange:
    """Ex. sur Marc Durand, le 10/12/2026 : « Rappelé, veut un devis salle de bain ». Pas de journal : notes privées."""
    cible_prospect, cible_client = _cible(db, prestataire, prospect_id, client_id, maintenant)
    note = NoteEchange(prestataire_id=prestataire.id, prospect_id=cible_prospect, client_compte_id=cible_client,
                       texte=_texte_de_note(texte), cree_le=maintenant)
    db.add(note)
    db.flush()
    return note


def note_du_prestataire(db: Session, prestataire: Prestataire, note_id: int) -> NoteEchange:
    note = db.get(NoteEchange, note_id)
    if note is None or note.prestataire_id != prestataire.id:
        raise ErreurRegle("Cette note n'existe pas.", 404)
    return note


def corriger_note(db: Session, prestataire: Prestataire, note_id: int, texte: str) -> NoteEchange:
    """Corrige le texte ; la date reste celle de l'échange."""
    note = note_du_prestataire(db, prestataire, note_id)
    note.texte = _texte_de_note(texte)
    db.flush()
    return note


def supprimer_note(db: Session, prestataire: Prestataire, note_id: int) -> None:
    db.delete(note_du_prestataire(db, prestataire, note_id))
    db.flush()


# ---------- Évolution des clients (graphique de l'onglet) ----------


@dataclass
class MoisClients:
    """Une barre du graphique. Ex. « nov. » 2026 : 2 nouveaux clients, 3 clients déjà venus qui sont revenus."""

    cle: str  # « 2026-11 »
    libelle: str  # « nov. »
    libelle_long: str  # « novembre 2026 »
    nouveaux: int
    revenus: int


@dataclass
class EvolutionClients:
    total: int  # clients rafals en tout (même règle que « Mes clients »)
    nouveaux_mois: int  # nouveaux ce mois-ci
    nouveaux_mois_precedent: int
    fideles: int  # clients venus au moins 2 fois (rendez-vous confirmés + devis)
    mois: list[MoisClients]


def evolution(db: Session, prestataire: Prestataire, maintenant: datetime) -> EvolutionClients:
    """Les 12 derniers mois des clients rafals. Un client compte comme « nouveau » le mois de sa 1re venue (1er rendez-vous
    confirmé ou 1er devis ; un 1er rendez-vous encore à venir compte ce mois-ci), puis « revenu » chaque mois suivant où
    il a un rendez-vous passé ou un devis. Ex. Julie : devis le 03/10, rendez-vous le 12/11 → nouvelle en octobre, revenue
    en novembre. Les prospects ajoutés à la main ne comptent pas (ils n'ont pas de date de venue)."""
    dates: dict[int, list[datetime]] = {}
    for client_id, debut in db.execute(select(RendezVous.client_id, RendezVous.debut).where(
            RendezVous.prestataire_id == prestataire.id, RendezVous.statut == "confirme")):
        dates.setdefault(client_id, []).append(debut)
    for client_id, envoye_le in db.execute(select(DemandeDevis.client_id, Devis.envoye_le).join(
            DemandeDevis, DemandeDevis.id == Devis.demande_devis_id).where(DemandeDevis.prestataire_id == prestataire.id)):
        dates.setdefault(client_id, []).append(envoye_le)

    def mois_de(moment: datetime) -> str:
        return f"{moment.astimezone(PARIS):%Y-%m}"

    les_mois = douze_mois(maintenant.astimezone(PARIS).date())
    nouveaux = {m.cle: 0 for m in les_mois}
    revenus = {m.cle: 0 for m in les_mois}
    for les_dates in dates.values():
        premier = mois_de(min(min(les_dates), maintenant))
        if premier in nouveaux:
            nouveaux[premier] += 1
        for mois in {mois_de(d) for d in les_dates if d <= maintenant} - {premier}:
            if mois in revenus:
                revenus[mois] += 1

    return EvolutionClients(
        total=len(dates),
        nouveaux_mois=nouveaux[les_mois[-1].cle],
        nouveaux_mois_precedent=nouveaux[les_mois[-2].cle],
        fideles=sum(1 for les_dates in dates.values() if len(les_dates) >= 2),
        mois=[MoisClients(m.cle, m.libelle, m.libelle_long, nouveaux[m.cle], revenus[m.cle]) for m in les_mois],
    )
