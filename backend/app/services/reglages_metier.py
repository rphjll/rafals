"""Réglages conseillés de l'agenda selon le métier (.doc/regles-metier/RM-AGENDA.md, « Réglages conseillés par métier »).

Demande de Raphael du 08/12/2026 : « les paramètres par défaut doivent être en fonction du métier, par exemple pour un
coiffeur ce serait pas 1 h, ce serait plutôt 15 min ou aucun délai […] et ça pour chaque métier ».

- Un réglage par catégorie de métiers, puis des exceptions pour les métiers qui ne ressemblent pas à leur catégorie
  (ex. le tatoueur dans « Beauté », le serrurier dans « Maison et travaux »).
- Ils servent : 1) à la création du profil de prestataire (métier principal) ; 2) au bouton « Reprendre les réglages
  conseillés » de « Mon agenda › Réglages ». Une fois choisis par le prestataire, ses réglages ne bougent plus seuls.
- Chaque valeur fait partie des choix de l'écran (frontend/src/outils/agenda.ts et rendez_vous.ts) : contrôlé par
  backend/tests/test_reglages_metier.py.

Les 5 réglages, dans l'ordre : (heures de début tous les N min, pause entre deux rendez-vous en min,
au plus tôt en min, au plus tard en mois, annulation gratuite jusqu'à N h avant).
"""

from dataclasses import asdict, dataclass

from sqlalchemy.orm import Session

from app.modeles.metiers import CategorieMetier, Metier
from app.modeles.prestataires import Prestataire

H = 60
JOUR = 24 * 60
SEMAINE = 7 * JOUR


@dataclass(frozen=True)
class Conseil:
    pas_minutes: int
    pause_minutes: int
    delai_min_minutes: int
    delai_max_mois: int
    annulation_delai_heures: int


# Valeur de secours (métier inconnu, catégorie « autre ») : les réglages d'avant le 08/12/2026
PAR_DEFAUT = Conseil(15, 0, 2 * H, 2, 24)

# ---------- Par catégorie (categorie_metier.code) ----------
PAR_CATEGORIE: dict[str, Conseil] = {
    # Le client vient au salon, rendez-vous courts et serrés
    "beaute-bien-etre": Conseil(15, 0, 30, 2, 12),
    # Cabinet : séances à heure fixe, un petit battement
    "sante": Conseil(15, 0, 2 * H, 3, 24),
    # On se déplace chez le client et on prépare le chantier : la veille au plus tôt
    "maison-travaux": Conseil(60, 30, JOUR, 3, 48),
    "menage-entretien": Conseil(30, 30, JOUR, 3, 24),
    "jardin-exterieur": Conseil(60, 30, JOUR, 3, 24),
    "enfants-famille": Conseil(30, 15, JOUR, 3, 24),
    "cours-formation": Conseil(30, 15, JOUR, 3, 24),
    "sport-loisirs": Conseil(30, 15, 2 * H, 2, 12),
    # Un événement se prépare longtemps à l'avance
    "evenements": Conseil(60, 60, SEMAINE, 12, 48),
    "animaux": Conseil(30, 15, JOUR, 3, 24),
    "auto-transport": Conseil(60, 0, JOUR, 2, 24),
    "numerique-bureau": Conseil(30, 15, JOUR, 3, 24),
    "services-personne": Conseil(30, 15, JOUR, 3, 24),
}

# ---------- Exceptions par métier (metier.code) ----------
PAR_METIER: dict[str, Conseil] = {
    # Beauté
    "coiffure": Conseil(15, 0, 30, 2, 12),
    "barbier": Conseil(15, 0, 0, 1, 2),  # on passe souvent dans l'heure
    "estheticienne": Conseil(15, 0, 60, 2, 12),
    "onglerie": Conseil(15, 15, 60, 2, 24),  # nettoyage du poste
    "cils": Conseil(15, 15, 60, 2, 24),
    "massage": Conseil(30, 15, 60, 2, 24),
    "maquillage": Conseil(30, 30, JOUR, 6, 48),  # souvent un mariage, à domicile
    "relooking": Conseil(30, 30, JOUR, 3, 48),
    "tatoueur": Conseil(60, 30, 2 * JOUR, 6, 48),  # dessin préparé avant
    # Santé
    "infirmier": Conseil(15, 15, 60, 1, 12),  # tournées à domicile
    "kinesitherapeute": Conseil(15, 0, 2 * H, 3, 24),
    "osteopathe": Conseil(15, 15, 2 * H, 3, 24),
    "podologue": Conseil(15, 0, 2 * H, 3, 24),
    "sage-femme": Conseil(30, 15, 2 * H, 6, 24),
    "psychologue": Conseil(30, 15, JOUR, 3, 48),
    "sophrologue": Conseil(30, 15, JOUR, 3, 24),
    "naturopathe": Conseil(30, 15, JOUR, 3, 24),
    "dieteticien": Conseil(30, 15, JOUR, 3, 24),
    "orthophoniste": Conseil(30, 15, JOUR, 3, 24),
    "ergotherapeute": Conseil(30, 15, JOUR, 3, 24),
    "psychomotricien": Conseil(30, 15, JOUR, 3, 24),
    # Maison et travaux : les dépannages vont vite
    "serrurier": Conseil(30, 30, 0, 1, 2),
    "plombier": Conseil(30, 30, 2 * H, 1, 12),
    "electricien": Conseil(30, 30, 2 * H, 2, 12),
    "chauffagiste": Conseil(30, 30, 2 * H, 2, 12),
    "vitrier": Conseil(30, 30, 2 * H, 1, 12),
    "multiservices": Conseil(30, 30, JOUR, 2, 24),
    "montage-meubles": Conseil(30, 30, JOUR, 2, 24),
    "ramoneur": Conseil(60, 30, JOUR, 6, 24),
    "architecte-interieur": Conseil(60, 30, JOUR, 3, 24),
    "diagnostiqueur": Conseil(60, 30, JOUR, 2, 24),
    # Maison et travaux : les gros chantiers
    "macon": Conseil(60, 60, 2 * JOUR, 6, 48),
    "couvreur": Conseil(60, 60, 2 * JOUR, 6, 48),
    "facadier": Conseil(60, 60, 2 * JOUR, 6, 48),
    "carreleur": Conseil(60, 60, 2 * JOUR, 6, 48),
    "cuisiniste": Conseil(60, 60, 2 * JOUR, 6, 48),
    "pisciniste": Conseil(60, 30, 2 * JOUR, 6, 48),
    # Ménage et entretien
    "desinsectisation": Conseil(30, 30, 2 * H, 1, 12),
    "debarras": Conseil(60, 60, 2 * JOUR, 3, 48),
    "grand-nettoyage": Conseil(60, 60, 2 * JOUR, 3, 48),
    "repassage": Conseil(30, 15, JOUR, 2, 24),
    # Jardin et extérieur
    "elagueur": Conseil(60, 60, 2 * JOUR, 6, 48),
    "terrassier": Conseil(60, 60, 2 * JOUR, 6, 48),
    "paysagiste": Conseil(60, 60, 2 * JOUR, 6, 48),
    "cloture": Conseil(60, 60, 2 * JOUR, 6, 48),
    # Enfants et famille
    "garde-enfants": Conseil(30, 30, 4 * H, 2, 12),
    "assistante-maternelle": Conseil(30, 0, JOUR, 6, 48),
    "animateur-enfants": Conseil(60, 60, SEMAINE, 6, 48),
    # Cours et formation
    "moniteur-conduite": Conseil(60, 0, JOUR, 2, 48),
    "formateur": Conseil(60, 30, 2 * JOUR, 6, 48),
    "cours-cuisine": Conseil(60, 30, 2 * JOUR, 3, 48),
    # Sport et loisirs
    "guide": Conseil(60, 60, 2 * JOUR, 6, 48),
    "equitation": Conseil(60, 15, JOUR, 3, 24),
    "sports-nautiques": Conseil(60, 15, JOUR, 3, 24),
    "natation": Conseil(30, 15, JOUR, 3, 24),
    # Événements
    "photographe": Conseil(30, 60, 2 * JOUR, 12, 48),
    "videaste": Conseil(60, 60, 2 * JOUR, 12, 48),
    "chef-domicile": Conseil(60, 60, 2 * JOUR, 6, 48),
    "patissier-evenements": Conseil(60, 30, 2 * JOUR, 6, 48),
    # Animaux
    "toiletteur": Conseil(15, 15, 2 * H, 2, 12),
    "promeneur-chiens": Conseil(30, 15, 2 * H, 1, 12),
    "pet-sitter": Conseil(60, 30, JOUR, 6, 24),
    "veterinaire": Conseil(15, 0, 60, 1, 12),
    "marechal-ferrant": Conseil(60, 30, 2 * JOUR, 3, 48),
    # Auto et transport
    "depannage-auto": Conseil(30, 30, 0, 1, 2),
    "coursier": Conseil(15, 15, 60, 1, 2),
    "chauffeur": Conseil(30, 30, 2 * H, 3, 24),
    "lavage-auto": Conseil(30, 15, 2 * H, 1, 12),
    "velo": Conseil(30, 0, 2 * H, 1, 12),
    "controle-technique": Conseil(30, 0, 2 * H, 2, 12),
    "demenageur": Conseil(60, 60, SEMAINE, 6, 48),
    # Numérique et bureau : les réparations vont vite
    "depannage-informatique": Conseil(30, 30, 2 * H, 1, 12),
    "reparation-telephone": Conseil(15, 0, 60, 1, 2),
    # Services à la personne
    "conciergerie": Conseil(60, 30, JOUR, 6, 48),
    "cordonnier": Conseil(15, 0, 60, 1, 2),
    "horloger": Conseil(15, 0, 60, 2, 12),
    "retouches": Conseil(15, 0, 60, 2, 12),
    "courses": Conseil(30, 15, 2 * H, 1, 12),
    "reparation-electromenager": Conseil(30, 30, 2 * H, 1, 12),
}


def conseil_pour_codes(metier_code: str | None, categorie_code: str | None) -> Conseil:
    """Exception du métier, sinon réglage de sa catégorie, sinon valeur de secours.
    Ex. « coiffure » → toutes les 15 min, aucune pause ; « tatoueur » → toutes les heures, 30 min de pause."""
    if metier_code in PAR_METIER:
        return PAR_METIER[metier_code]
    return PAR_CATEGORIE.get(categorie_code or "", PAR_DEFAUT)


def conseil_du_metier(db: Session, metier_id: int) -> tuple[str, Conseil]:
    """(nom du métier, réglages conseillés)."""
    ligne = db.query(Metier.nom, Metier.code, CategorieMetier.code).join(
        CategorieMetier, CategorieMetier.id == Metier.categorie_id).filter(Metier.id == metier_id).one_or_none()
    if ligne is None:
        return "", PAR_DEFAUT
    nom, code, categorie = ligne
    return nom, conseil_pour_codes(code, categorie)


def appliquer(prestataire: Prestataire, conseil: Conseil) -> None:
    """Pose les 5 réglages conseillés sur le prestataire (à la création de son profil)."""
    prestataire.agenda_pas_minutes = conseil.pas_minutes
    prestataire.agenda_pause_minutes = conseil.pause_minutes
    prestataire.reservation_delai_min_minutes = conseil.delai_min_minutes
    prestataire.reservation_delai_max_mois = conseil.delai_max_mois
    prestataire.annulation_delai_heures = conseil.annulation_delai_heures


def en_dict(conseil: Conseil) -> dict:
    return asdict(conseil)
