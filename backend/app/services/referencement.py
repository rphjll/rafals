"""Être trouvé sur Google (demande de Raphael du 11/12/2026). Règles : RM-RECHERCHE.md, « Référencement ».

Le plan du site (*sitemap*) donne à Google la liste des pages publiques à lire : l'accueil, « Trouver » et la page de chaque prestataire visible. Jamais une page privée (profil, messages, agenda…), ni une donnée de test.
"""

from xml.sax.saxutils import escape

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles.prestataires import Prestataire

# Pages publiques fixes, ouvertes sans compte
PAGES_FIXES = ("/", "/trouver")
# Données de test marquées à la création (CLAUDE.md, « Données de test ») : jamais montrées à Google
MARQUE_TEST = "ZZTEST"


def pages_publiques(db: Session) -> list[str]:
    """Les chemins à donner à Google, ex. ["/", "/trouver", "/prestataires/12"].
    Un prestataire en pause, bloqué ou arrêté n'y est pas : sa page publique n'est pas lisible (recherche.page_publique_visible)."""
    prestataires = db.scalars(
        select(Prestataire).where(Prestataire.statut == "actif").order_by(Prestataire.id)
    )
    return [*PAGES_FIXES, *(f"/prestataires/{p.id}" for p in prestataires if not p.nom_affiche.upper().startswith(MARQUE_TEST))]


def plan_du_site(adresse_site: str, chemins: list[str]) -> str:
    """Le fichier XML attendu par Google (format sitemaps.org), ex. <loc>https://rafals.fr/prestataires/12</loc>."""
    base = adresse_site.rstrip("/")
    lignes = "".join(f"<url><loc>{escape(base + c)}</loc></url>" for c in chemins)
    return f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{lignes}</urlset>'
