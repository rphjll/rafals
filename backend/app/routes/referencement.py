"""Plan du site pour Google (demande de Raphael du 11/12/2026 ; services/referencement.py). Règles : RM-RECHERCHE.md.

Adresse donnée à Google par frontend/public/robots.txt : https://rafals.fr/api/sitemap.xml
"""

from fastapi import APIRouter
from fastapi.responses import Response

from app import config
from app.routes.dependances import Base
from app.services import referencement as service

routeur = APIRouter(prefix="/api")


@routeur.get("/sitemap.xml")
def plan_du_site(db: Base) -> Response:
    """Ex. <url><loc>https://rafals.fr/prestataires/12</loc></url> pour chaque prestataire visible."""
    return Response(service.plan_du_site(config.ADRESSE_SITE, service.pages_publiques(db)), media_type="application/xml")
