"""IA de modération des avis de rafals (RM-AVIS.md) : reçoit un texte, renvoie une note de 0 à 1
(0 = rien d'injurieux, 1 = très injurieux). Modèle libre Detoxify « multilingual » (Apache 2.0), sur le processeur.
Aucun texte n'est gardé : il est lu, noté, puis oublié."""

from detoxify import Detoxify
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

app = FastAPI(title="rafals - modération")
modele = Detoxify("multilingual")
# Lot 12.1 (11/12/2026) : IA libre « du sens » multilingual-e5-small (licence MIT). Elle transforme une phrase en une liste de 384 nombres ;
# deux phrases de même sens donnent des listes proches. Le serveur de rafals compare et choisit le métier.
sens = SentenceTransformer("intfloat/multilingual-e5-small", device="cpu")


class Texte(BaseModel):
    texte: str


@app.post("/analyser")
def analyser(donnees: Texte) -> dict[str, float]:
    """Ex. « Ponctuel et soigneux » → 0,00 ; « Karim est un gros nul qui arnaque les vieux » → note élevée."""
    resultat = modele.predict(donnees.texte[:2000])
    return {"toxicite": round(float(resultat["toxicity"]), 4)}


class Textes(BaseModel):
    textes: list[str]


@app.post("/vecteurs")
def vecteurs(donnees: Textes) -> dict[str, list[list[float]]]:
    """Ex. ["l'eau ne descend plus dans la douche", "Plombier"] → 2 listes de 384 nombres (longueur 1).
    Rien n'est gardé."""
    textes = [t[:500] for t in donnees.textes[:2000]]
    resultat = sens.encode(textes, normalize_embeddings=True, batch_size=64, convert_to_numpy=True)
    return {"vecteurs": [[round(float(x), 5) for x in v] for v in resultat]}


@app.get("/health")
def sante() -> dict[str, str]:
    return {"etat": "ok"}
