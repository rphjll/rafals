"""Lots 12.1 et 12.2 (11/12/2026 ; services/devine_metier.py, GET /api/metiers/deviner) : l'IA libre « du sens »
devine le métier d'une demande d'après le sens de la phrase. Ici l'IA est remplacée par une fausse, qui range chaque
phrase dans un « sens » : plomberie, électricité, autre chose, ou nulle part."""

import math
import urllib.error

import pytest

from app import reglages
from app.services import devine_metier

PLOMBERIE, ELECTRICITE, AUTRE, NULLE_PART = (1.0, 0, 0, 0), (0, 1.0, 0, 0), (0, 0, 1.0, 0), (0, 0, 0, 1.0)


def _norme(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


QUESTIONS = {
    "query: l'eau ne descend plus dans la douche": PLOMBERIE,  # sûr : Plombier
    "query: ça grésille derrière le lavabo": _norme((1.0, 0.95, 0, 0)),  # hésite entre Plombier et Électricien
    "query: zzz qwerty sans aucun sens": NULLE_PART,  # rien d'assez proche
}


@pytest.fixture
def fausse_ia(monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    appels: list[list[str]] = []

    def interroger(textes: list[str]) -> list[list[float]]:
        appels.append(textes)
        resultat = []
        for t in textes:
            if t.startswith("query: "):
                resultat.append(list(QUESTIONS[t]))
            elif t.startswith("passage: Plombier :"):
                resultat.append(list(PLOMBERIE))
            elif t.startswith("passage: Électricien :"):
                resultat.append(list(ELECTRICITE))
            else:
                resultat.append(list(AUTRE))
        return resultat

    monkeypatch.setattr(devine_metier, "interroger", interroger)
    monkeypatch.setattr(devine_metier, "_catalogue", devine_metier._Catalogue())  # catalogue recalculé avec la fausse IA
    monkeypatch.setattr(reglages, "DEVINE_SEUIL_SUR", 0.80)
    monkeypatch.setattr(reglages, "DEVINE_ECART", 0.03)
    monkeypatch.setattr(reglages, "DEVINE_SEUIL_PROPOSITION", 0.50)
    return appels


def deviner(client, texte: str) -> dict:
    reponse = client.get("/api/metiers/deviner", params={"texte": texte})
    assert reponse.status_code == 200, reponse.text
    return reponse.json()


def test_metier_trouve_quand_l_ia_est_sure(client, fausse_ia) -> None:
    resultat = deviner(client, "l'eau ne descend plus dans la douche")
    assert resultat["trouve"]["nom"] == "Plombier" and resultat["propositions"] == []
    # Le catalogue n'est calculé qu'une fois : la 2ᵉ question n'envoie que la phrase du client
    deviner(client, "l'eau ne descend plus dans la douche")
    assert len(fausse_ia) == 3 and fausse_ia[2] == ["query: l'eau ne descend plus dans la douche"]
    assert all(t.startswith("passage: ") for t in fausse_ia[0])


def test_propositions_quand_l_ia_hesite(client, fausse_ia) -> None:
    resultat = deviner(client, "ça grésille derrière le lavabo")
    assert resultat["trouve"] is None
    assert [m["nom"] for m in resultat["propositions"]][:2] == ["Plombier", "Électricien"]


def test_rien_quand_rien_n_est_proche_ou_texte_trop_court(client, fausse_ia) -> None:
    assert deviner(client, "zzz qwerty sans aucun sens") == {"trouve": None, "propositions": []}
    assert deviner(client, "aide") == {"trouve": None, "propositions": []}  # trop court : on n'interroge pas l'IA
    assert all("query: aide" not in appel for appel in fausse_ia)


def test_ia_en_panne_le_client_choisit_lui_meme(client, monkeypatch: pytest.MonkeyPatch) -> None:
    def en_panne(_textes):
        raise urllib.error.URLError("conteneur moderation arrêté")

    monkeypatch.setattr(devine_metier, "interroger", en_panne)
    monkeypatch.setattr(devine_metier, "_catalogue", devine_metier._Catalogue())
    assert deviner(client, "l'eau ne descend plus dans la douche") == {"trouve": None, "propositions": []}
