"""Page « Demandes » classée pour chaque prestataire (lot 19.1, RM-DEMANDES.md « Décisions du 03/12/2026 » § 4 et § 5).

Façon A, « paliers » (recommandation de Claude, retenue le 08/12/2026, Raphael ayant demandé de tout faire sans
question) : un ordre strict, facile à expliquer au prestataire (« d'abord vos métiers près de chez vous ») :
1. le métier : un de ses métiers, puis un métier proche, puis les autres ;
2. la zone : dans son rayon, puis plus loin ;
3. la date : compatible, puis non compatible ;
4. la plus récente d'abord.

« Métier proche » = un métier du même dossier (ex. Jardinier et Taille de haies, dossier « Jardinage »), en attendant
la liste de paires que Raphael validera une par une (choix 2 de la règle). Proche ne veut pas dire « peut répondre » :
les règles pour répondre ne changent pas (métier exercé, rayon, lieu, SIRET).
« Date compatible » : seul « un jour précis » se compare à son agenda (un jour de la semaine où il a des horaires pour
ce métier) ; « dès que possible », « dans les 7 jours » et « pas pressé » comptent comme compatibles.
Visiteur sans compte ou client : la plus récente d'abord, comme avant.

Ex. Karim, plombier à Pessac (20 km) : « Fuite sous l'évier · Talence » (plombier, 5 km) avant « Changer un robinet
· Bordeaux, 30 km » (plombier, hors rayon), avant « Poser une étagère · Pessac » (bricolage, même dossier), avant
« Tondre ma pelouse · Pessac » (jardinage)."""

from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles.agenda import PlageHoraire
from app.modeles.demandes import Demande
from app.modeles.metiers import Metier
from app.modeles.prestataires import Commune, Prestataire
from app.services import communes
from app.services import prestataires as service_prestataires
from app.services.agenda import PARIS


def classer(db: Session, prestataire: Prestataire, demandes: list[Demande], maintenant: datetime) -> list[Demande]:
    from app.services.propositions import commune_de_depart  # (import ici : propositions importe demandes)

    aujourd_hui = maintenant.astimezone(PARIS).date()
    exerces = set(service_prestataires.metiers_exerces(db, prestataire, aujourd_hui))
    dossiers = dict(db.execute(select(Metier.id, Metier.categorie_id)).all())
    mes_dossiers = {dossiers.get(m) for m in exerces}
    depart = commune_de_depart(db, prestataire)
    villes = {c.id: c for c in db.scalars(select(Commune).where(Commune.id.in_({d.commune_id for d in demandes})))}
    jours_ouverts: dict[int, set[int]] = {}
    for metier_id, jour in db.execute(select(PlageHoraire.metier_id, PlageHoraire.jour_semaine).where(
            PlageHoraire.prestataire_id == prestataire.id)).all():
        jours_ouverts.setdefault(metier_id, set()).add(jour)

    def palier_metier(d: Demande) -> int:
        return 0 if d.metier_id in exerces else 1 if dossiers.get(d.metier_id) in mes_dossiers else 2

    def palier_zone(d: Demande) -> int:
        if depart is None or d.commune_id not in villes:
            return 1
        return 0 if communes.distance_km(depart, villes[d.commune_id]) <= prestataire.distance_km else 1

    def palier_date(d: Demande) -> int:
        if d.quand != "jour_precis" or d.jour is None or d.metier_id not in exerces:
            return 0
        return 0 if _ouvert(jours_ouverts.get(d.metier_id, set()), d.jour) else 1

    return sorted(demandes, key=lambda d: (palier_metier(d), palier_zone(d), palier_date(d),
                                           -d.cree_le.timestamp(), -d.id))


def _ouvert(jours: set[int], jour: date) -> bool:
    """Des horaires ce jour de la semaine (1 = lundi … 7 = dimanche). Sans aucun horaire : on ne sait pas → compatible."""
    return not jours or jour.isoweekday() in jours
