"""Lot 12.1 (11/12/2026) : l'IA libre « du sens » devine le métier d'une demande écrite avec ses mots (RM-IA.md § 2.3,
RM-DEMANDES.md). Ex. « l'eau ne descend plus dans la douche » → Plombier ; « mon écran reste tout noir » → Dépannage
informatique.

Le conteneur « moderation » transforme chaque phrase en 384 nombres ; deux phrases de même sens donnent des nombres
proches. Ici on compare la phrase du client au nom et aux mots-clés de chaque métier :
- assez proche et nettement devant le 2ᵉ → « Métier trouvé » ;
- sinon, jusqu'à 3 métiers proposés (« C'est peut-être : … »), jamais de choix au hasard ;
- IA en panne → rien de proposé, le client choisit lui-même : la publication n'est jamais bloquée.
Aucun texte n'est gardé. Gratuit : le modèle tourne sur le serveur de rafals."""

import json
import logging
import math
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config, reglages
from app.modeles.metiers import CategorieMetier, Metier

journal_serveur = logging.getLogger("rafals")


def interroger(textes: list[str]) -> list[list[float]]:
    """Demande les vecteurs à l'IA ; lève une erreur si elle ne répond pas (les tests remplacent cette fonction)."""
    requete = urllib.request.Request(
        f"{config.MODERATION_ADRESSE}/vecteurs", data=json.dumps({"textes": textes}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(requete, timeout=reglages.DEVINE_DELAI_SECONDES) as reponse:
        return json.load(reponse)["vecteurs"]


@dataclass
class _Catalogue:
    """Les vecteurs des métiers, calculés une fois puis gardés en mémoire tant que le catalogue ne change pas."""

    signature: tuple = ()
    phrases: list[tuple[int, list[float]]] = field(default_factory=list)  # (metier_id, vecteur)


_catalogue = _Catalogue()


def _phrases_du_catalogue(db: Session) -> list[tuple[int, str]]:
    """Une phrase par métier actif : son nom puis ses mots-clés, ex. « passage: Plombier : fuite, robinet, wc bouché ».
    (Essai du 11/12/2026 sur 50 phrases : une phrase par métier trouve mieux qu'un vecteur par mot-clé, 43 contre 33.)
    « passage: » et « query: » : la façon dont l'IA e5 distingue ce qu'on cherche de ce qu'on lit."""
    metiers = db.scalars(select(Metier).join(CategorieMetier, CategorieMetier.id == Metier.categorie_id)
                         .where(Metier.est_active, CategorieMetier.est_active).order_by(Metier.id)).all()
    return [(m.id, f"passage: {m.nom} : " + ", ".join(mot for mot in m.mots_cles if mot.strip())) for m in metiers]


def _vecteurs_du_catalogue(db: Session) -> list[tuple[int, list[float]]]:
    phrases = _phrases_du_catalogue(db)
    signature = tuple(phrases)
    if signature != _catalogue.signature:
        vecteurs = interroger([texte for _, texte in phrases])
        _catalogue.signature, _catalogue.phrases = signature, [(i, v) for (i, _), v in zip(phrases, vecteurs, strict=True)]
    return _catalogue.phrases


def _proximite(a: list[float], b: list[float]) -> float:
    """De -1 à 1 : 1 = même sens (les vecteurs reçus ont déjà une longueur de 1)."""
    return math.fsum(x * y for x, y in zip(a, b, strict=True))


@dataclass
class Devine:
    metier_id: int | None  # sûr : « Métier trouvé »
    propositions: list[int]  # pas sûr : jusqu'à 3 métiers à proposer, du plus proche au moins proche
    scores: dict[int, float]  # pour les essais (non montré au client)


def deviner(db: Session, texte: str) -> Devine:
    """Ex. « l'eau ne descend plus dans la douche » → Devine(metier_id=Plombier, …)."""
    texte = " ".join((texte or "").split())[:500]
    if len(texte) < reglages.DEVINE_LONGUEUR_MIN:
        return Devine(None, [], {})
    try:
        catalogue = _vecteurs_du_catalogue(db)
        (phrase,) = interroger([f"query: {texte}"])
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError):
        journal_serveur.warning("IA du sens injoignable : le client choisit le métier lui-même")
        return Devine(None, [], {})
    meilleurs: dict[int, float] = {}
    for metier_id, vecteur in catalogue:
        p = _proximite(phrase, vecteur)
        if p > meilleurs.get(metier_id, -1.0):
            meilleurs[metier_id] = p
    classes = sorted(meilleurs.items(), key=lambda paire: paire[1], reverse=True)
    if not classes:
        return Devine(None, [], {})
    premier = classes[0]
    ecart = premier[1] - (classes[1][1] if len(classes) > 1 else 0.0)
    if premier[1] >= reglages.DEVINE_SEUIL_SUR and ecart >= reglages.DEVINE_ECART:
        return Devine(premier[0], [], dict(classes[:5]))
    proposes = [i for i, score in classes[:3] if score >= reglages.DEVINE_SEUIL_PROPOSITION]
    return Devine(None, proposes, dict(classes[:5]))
