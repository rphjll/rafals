"""Qui entre dans « Mon entreprise » (niveau 20) : décision de Raphael du 08/12/2026, mot pour mot :
« c que quand on a le siret verifié que on a acces a cette page et que quand c l'abonnement prénium ».
Les deux sont obligatoires : un SIRET vérifié ET rafals prémium. Toutes les adresses /api/moi/entreprise/… passent par ici.
Ex. Karim, SIRET vérifié, prémium : il entre. Julie, prémium mais SIRET « à vérifier » : refusée (403). Règles : RM-ENTREPRISE.md."""

from app.modeles.comptes import Compte
from app.modeles.prestataires import Prestataire
from app.routes.dependances import Base, maintenant
from app.routes.prestataires import mon_profil_ou_404
from app.services import formules
from app.services.erreurs import ErreurRegle

MESSAGE_SIRET = "« Mon entreprise » est réservé aux prestataires dont le SIRET est vérifié. Ajoutez-le dans « Mon profil »."


def prestataire_entreprise(db: Base, compte: Compte) -> Prestataire:
    """Le profil du prestataire connecté, s'il a le droit d'entrer ; sinon une erreur 403 qui dit quoi faire."""
    prestataire = mon_profil_ou_404(db, compte)
    if prestataire.siret_statut != "verifie":
        raise ErreurRegle(MESSAGE_SIRET, 403)
    formules.exiger_premium(prestataire, maintenant())
    return prestataire
