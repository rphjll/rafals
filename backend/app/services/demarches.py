"""Démarches administratives : le chiffre d'affaires à déclarer à l'URSSAF, par mois et par trimestre, préparé à
partir des factures faites par rafals (RM-DEMARCHES.md, lot 6.1 ; choix proposés par Claude le 03/10/2026, à valider
par Raphael). rafals prépare le chiffre et rappelle la date ; il ne déclare rien à la place du prestataire.
Rien n'est enregistré : tout se calcule à partir des factures."""

import calendar
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import reglages
from app.modeles.devis import DemandeDevis, Devis
from app.modeles.factures import Facture
from app.modeles.journal import JournalAction
from app.modeles.comptes import Compte
from app.modeles.prestataires import EncaisseAilleurs, Prestataire
from app.modeles.rendez_vous import RendezVous
from app.modeles.signalements import RappelDeclaration
from app.modeles.urssaf import DeclarationUrssaf
from app.services import factures, journal, mails, notifications, paiements
from app.services.erreurs import ErreurRegle

PARIS = reglages.FUSEAU_AFFICHAGE


@dataclass
class Periode:
    """Un mois (rang 1 à 12) ou un trimestre (rang 1 à 4) : ce qui a été encaissé, et jusqu'à quand le déclarer."""

    rang: int
    debut: date
    fin: date  # dernier jour compris
    encaisse_centimes: int
    nombre_factures: int
    a_declarer_avant: date
    terminee: bool  # la période est finie : le chiffre ne bougera plus


def limite_du_mois(annee: int, mois: int) -> date:
    """La fin du mois suivant. Ex. octobre 2026 → 30/11/2026 ; décembre 2026 → 31/01/2027."""
    annee_suivante, mois_suivant = (annee + 1, 1) if mois == 12 else (annee, mois + 1)
    return date(annee_suivante, mois_suivant, calendar.monthrange(annee_suivante, mois_suivant)[1])


def limite_du_trimestre(annee: int, trimestre: int) -> date:
    """30 avril, 31 juillet, 31 octobre, 31 janvier. Ex. juillet à septembre 2026 → 31/10/2026."""
    return (date(annee, 4, 30), date(annee, 7, 31), date(annee, 10, 31), date(annee + 1, 1, 31))[trimestre - 1]


def encaisse(db: Session, facture: Facture) -> int:
    """Ce qui compte pour l'URSSAF : le total payé par le client ; hors taxe si le prestataire facture la TVA.
    Un avoir (remboursement) est négatif."""
    t = factures.totaux(db, facture)
    return t.ht if facture.mention_tva is None else t.ttc


def encaisse_le(db: Session, facture: Facture) -> datetime | None:
    """Le moment où l'argent est arrivé (l'URSSAF compte les encaissements, pas les factures), ou None s'il n'est pas
    encore arrivé. Lot 19.6 : une facture de rendez-vous est faite dès la confirmation, « À régler » (sans moyen de
    paiement) ; elle compte le jour du [Payé…]. Ex. facture du 02/12, payée en espèces le 12/12 → compte en décembre
    le 12 ; jamais payée puis annulée → ni elle ni son avoir ne comptent."""
    if facture.moyen_paiement is not None:  # payée quand elle a été faite (carte, devis réglé en direct, avant 19.6)
        return facture.emise_le
    origine = db.get(Facture, facture.avoir_de_id) if facture.avoir_de_id else facture
    rdv = db.get(RendezVous, origine.rendez_vous_id) if origine is not None and origine.rendez_vous_id else None
    return rdv.paye_direct_le if rdv is not None else None


def chiffre_d_affaires(db: Session, prestataire: Prestataire, annee: int, maintenant: datetime) -> tuple[list[Periode], list[Periode]]:
    """Les 12 mois et les 4 trimestres de l'année : ventes moins avoirs, au jour de l'encaissement (heure de Paris).
    Une facture « À régler » ne compte qu'une fois payée (lot 19.6, `encaisse_le`).
    Ex. octobre : 50,00 € + 1 190,00 € + 60,00 € - 50,00 € (un avoir) = 1 250,00 €, à déclarer avant le 30/11."""
    aujourd_hui = maintenant.astimezone(PARIS).date()
    par_mois = {mois: [0, 0] for mois in range(1, 13)}  # mois → [centimes, nombre de factures]
    lignes = db.scalars(select(Facture).where(Facture.prestataire_id == prestataire.id, Facture.sorte.in_(("vente", "avoir"))))
    for facture in lignes:
        if (quand := encaisse_le(db, facture)) is None:
            continue
        jour = quand.astimezone(PARIS).date()
        if jour.year == annee:
            par_mois[jour.month][0] += encaisse(db, facture)
            par_mois[jour.month][1] += 1
    mois = []
    for rang in range(1, 13):
        fin = date(annee, rang, calendar.monthrange(annee, rang)[1])
        mois.append(Periode(rang, date(annee, rang, 1), fin, par_mois[rang][0], par_mois[rang][1], limite_du_mois(annee, rang),
                            fin < aujourd_hui))
    trimestres = []
    for rang in range(1, 5):
        les_mois = mois[(rang - 1) * 3:rang * 3]
        trimestres.append(Periode(rang, les_mois[0].debut, les_mois[-1].fin, sum(m.encaisse_centimes for m in les_mois),
                                  sum(m.nombre_factures for m in les_mois), limite_du_trimestre(annee, rang),
                                  les_mois[-1].terminee))
    return mois, trimestres


# ---------- Mois ou trimestre, rappels par mail (lot 6.3) ----------

MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")


# ---------- Société ou auto-entreprise (schema_v53, RM-PRESTATAIRES.md § « Société ou auto-entreprise ») ----------

SOCIETE_URSSAF = ("Votre société déclare à l'URSSAF par votre comptable ou votre logiciel de paie : "
                  "rafals ne peut pas le faire à votre place.")


def est_societe(prestataire: Prestataire) -> bool:
    """Vrai pour une société (SARL, SAS…) reconnue par l'État. Forme inconnue ou pas encore demandée : traité comme une
    auto-entreprise, comme avant le 10/12/2026. Ex. « Plomberie Martin SARL » → vrai ; Julie, auto-entrepreneuse → faux."""
    return prestataire.forme_entreprise == "societe"


def exiger_auto_entreprise(prestataire: Prestataire) -> None:
    """La déclaration URSSAF de rafals (« API Tierce Déclaration auto-entrepreneur ») ne sert qu'aux auto-entrepreneurs."""
    if est_societe(prestataire):
        raise ErreurRegle(SOCIETE_URSSAF, 403)


def tva_a_choisir(prestataire: Prestataire) -> bool:
    """Une société au SIRET vérifié qui n'a pas encore dit si elle facture la TVA : la question s'affiche."""
    return est_societe(prestataire) and prestataire.siret_statut == "verifie" and prestataire.tva_choisie_le is None


def choisir_tva(db: Session, prestataire: Prestataire, facture_tva: bool, auteur_id: int, maintenant: datetime) -> Prestataire:
    """Réponse à « Votre société facture-t-elle la TVA ? ». Oui : les prochains devis et factures montrent HT, TVA et TTC.
    Non : « TVA non applicable, art. 293 B du CGI ». Pas de barre du seuil de TVA pour une société."""
    avant = prestataire.facture_tva
    prestataire.facture_tva = facture_tva
    prestataire.tva_choisie_le = maintenant
    journal.noter(db, auteur_id=auteur_id, action="choisir_tva", table_cible="prestataire", ligne_id=prestataire.id,
                  avant={"facture_tva": avant}, apres={"facture_tva": facture_tva}, maintenant=maintenant)
    return prestataire


def choisir_periodicite(db: Session, prestataire: Prestataire, periodicite: str | None, maintenant: datetime) -> Prestataire:
    """« Je déclare chaque mois » ou « chaque trimestre » (comme choisi à l'URSSAF) ; vide : pas de rappel."""
    if periodicite not in (None, "mois", "trimestre"):
        raise ErreurRegle("Choisissez : chaque mois, chaque trimestre, ou pas de rappel.")
    if periodicite is not None:
        exiger_auto_entreprise(prestataire)  # les rappels parlent de la déclaration d'un auto-entrepreneur
    avant = prestataire.declaration_periodicite
    prestataire.declaration_periodicite = periodicite
    journal.noter(db, auteur_id=prestataire.compte_id, action="choisir_periodicite_urssaf", table_cible="prestataire",
                  ligne_id=prestataire.id, avant={"declaration_periodicite": avant}, apres={"declaration_periodicite": periodicite},
                  maintenant=maintenant)
    return prestataire


def periode_a_declarer(periodicite: str, aujourd_hui: date) -> tuple[date, date, str]:
    """La dernière période finie : son 1er jour, sa date limite, son nom. Ex. le 23/11/2026, chaque mois →
    (01/10/2026, 30/11/2026, « octobre 2026 ») ; chaque trimestre → (01/07/2026, 31/10/2026, « 3e trimestre 2026 »)."""
    if periodicite == "mois":
        annee, mois = (aujourd_hui.year - 1, 12) if aujourd_hui.month == 1 else (aujourd_hui.year, aujourd_hui.month - 1)
        return date(annee, mois, 1), limite_du_mois(annee, mois), f"{MOIS[mois - 1]} {annee}"
    trimestre = (aujourd_hui.month - 1) // 3  # trimestre en cours, de 0 à 3 → le précédent est fini
    annee, rang = (aujourd_hui.year - 1, 4) if trimestre == 0 else (aujourd_hui.year, trimestre)
    return date(annee, (rang - 1) * 3 + 1, 1), limite_du_trimestre(annee, rang), f"{rang}{'er' if rang == 1 else 'e'} trimestre {annee}"


def envoyer_rappels(db: Session, maintenant: datetime) -> dict[str, int]:
    """Lancé toutes les heures : un e-mail 7 jours avant la date limite, un autre la veille, jamais deux fois le même.
    Aucun tant que le prémium est fermé (RM-PAIEMENTS N19) ; le choix du prestataire est gardé pour l'ouverture.
    Ex. « Déclaration URSSAF d'octobre 2026 : 1 250,00 € à déclarer avant le 30/11/2026. »"""
    from app.services import formules, paiements  # (import ici : même raison que dans factures)

    compte = {"rappels": 0}
    if not formules.premium_ouvert():
        return compte
    aujourd_hui = maintenant.astimezone(PARIS).date()
    concernes = db.scalars(select(Prestataire).where(Prestataire.declaration_periodicite.is_not(None),
                                                     Prestataire.siret_statut == "verifie",
                                                     Prestataire.forme_entreprise.is_distinct_from("societe"),
                                                     Prestataire.statut.in_(("actif", "en_pause"))))
    for prestataire in concernes:
        debut, limite, nom = periode_a_declarer(prestataire.declaration_periodicite or "mois", aujourd_hui)
        if aujourd_hui > limite or aujourd_hui < limite - reglages.RAPPEL_URSSAF_AVANT:
            continue
        sorte = "veille" if aujourd_hui >= limite - timedelta(days=1) else "sept_jours"
        deja = db.scalar(select(RappelDeclaration.id).where(RappelDeclaration.prestataire_id == prestataire.id,
                                                            RappelDeclaration.periode_debut == debut,
                                                            RappelDeclaration.sorte == sorte))
        if deja is not None:
            continue
        declaree = db.scalar(select(DeclarationUrssaf.id).where(
            DeclarationUrssaf.prestataire_id == prestataire.id, DeclarationUrssaf.periode_debut == debut,
            DeclarationUrssaf.periodicite == prestataire.declaration_periodicite))
        if declaree is not None:  # déjà déclarée depuis rafals (lot 7.3) : plus de rappel
            continue
        mois, trimestres = chiffre_d_affaires(db, prestataire, debut.year, maintenant)
        periode = mois[debut.month - 1] if prestataire.declaration_periodicite == "mois" else trimestres[(debut.month - 1) // 3]
        db.add(RappelDeclaration(prestataire_id=prestataire.id, periode_debut=debut, sorte=sorte, envoye_le=maintenant))
        apostrophe = "d'" if nom[0] in "ao" else "de "
        mails.envoyer_mail(
            db.get_one(Compte, prestataire.compte_id).email, f"rafals : déclaration URSSAF {apostrophe}{nom}",
            f"Déclaration URSSAF {apostrophe}{nom} : {paiements.euros(periode.encaisse_centimes)} à déclarer avant le "
            f"{limite:%d/%m/%Y} (d'après vos factures sur rafals ; ajoutez ce que vous avez encaissé ailleurs). "
            "La déclaration se fait sur le site de l'URSSAF, même pour 0 €.")
        compte["rappels"] += 1
    return compte


# ---------- La barre de la TVA (demandes de Raphael du 17/10/2026) ----------


def encaisse_ailleurs(db: Session, prestataire: Prestataire, annee: int) -> list[EncaisseAilleurs]:
    """Les montants encaissés hors de rafals, datés dans cette année, le plus récent d'abord."""
    return list(db.scalars(select(EncaisseAilleurs).where(
        EncaisseAilleurs.prestataire_id == prestataire.id,
        EncaisseAilleurs.encaisse_le >= date(annee, 1, 1), EncaisseAilleurs.encaisse_le <= date(annee, 12, 31),
    ).order_by(EncaisseAilleurs.encaisse_le.desc(), EncaisseAilleurs.id.desc())))


def total_barre_tva(db: Session, prestataire: Prestataire, annee: int, maintenant: datetime) -> int:
    """Ce que compte la barre : encaissé sur rafals + encaissé ailleurs, dans l'année.
    Ex. Karim : 5 320,00 € sur rafals + 2 000,00 € ailleurs = 7 320,00 €."""
    mois, _ = chiffre_d_affaires(db, prestataire, annee, maintenant)
    return sum(m.encaisse_centimes for m in mois) + sum(e.montant_centimes for e in encaisse_ailleurs(db, prestataire, annee))


def _franchir_seuils(db: Session, prestataire: Prestataire, avant: int, apres: int, annee: int, maintenant: datetime) -> None:
    """Le total de la barre passe de « avant » à « apres ». Barre pleine (le seuil atteint) : la TVA s'active seule,
    avec une notification et un e-mail. Passage de 80 % : une notification et un e-mail pour prévenir.
    Ex. 1 : seuil 37 500 € ; Karim passe de 29 800 € à 30 050 € → « Vous approchez du seuil de TVA ».
    Ex. 2 : il passe de 37 400 € à 37 600 € → « TVA activée », ses prochains devis et factures portent la TVA."""
    if prestataire.facture_tva or est_societe(prestataire):  # la barre ne concerne que les auto-entreprises (10/12/2026)
        return
    seuil = reglages.SEUIL_TVA_SERVICES_CENTIMES
    alerte = seuil * reglages.SEUIL_TVA_PREVENIR_POUR_CENT // 100
    if avant < seuil <= apres:
        prestataire.facture_tva = True
        journal.noter(db, auteur_id=None, action="tva_activee_par_la_barre", table_cible="prestataire", ligne_id=prestataire.id,
                      avant={"facture_tva": False}, apres={"facture_tva": True}, maintenant=maintenant)
        titre, sujet = "TVA activée", "rafals : votre TVA est activée"
        texte = (f"Vous avez encaissé {paiements.euros(apres)} en {annee} : le seuil de TVA ({paiements.euros(seuil)}) est atteint. "
                 "Vos prochains devis et factures indiqueront la TVA. Parlez-en à votre comptable ou à votre service des impôts.")
    elif avant < alerte <= apres:
        titre, sujet = "Vous approchez du seuil de TVA", "rafals : vous approchez du seuil de TVA"
        texte = (f"Vous avez encaissé {paiements.euros(apres)} en {annee} : {reglages.SEUIL_TVA_PREVENIR_POUR_CENT} % du seuil de "
                 f"TVA ({paiements.euros(seuil)}). Il vous reste {paiements.euros(seuil - apres)}. "
                 "Une fois le seuil atteint, la TVA s'activera toute seule.")
    else:
        return
    notifications.prevenir(db, prestataire.compte_id, titre, texte, "/mon-activite", maintenant)
    compte = db.get_one(Compte, prestataire.compte_id)
    if compte.ferme_le is None:
        from app.services import formules  # (import ici : ces modules se chargent entre eux)

        if formules.a_le_premium(prestataire, maintenant):  # la carte « Encaissé en 2026 » est prémium : cachée en gratuit
            texte += f"\n\nLe détail est dans « Mon activité », sous « Encaissé en {annee} »."
        mails.envoyer_mail(compte.email, sujet, texte)


def prevenir_seuil_tva(db: Session, prestataire: Prestataire, facture: Facture, maintenant: datetime) -> None:
    """Appelé à chaque nouvelle facture de vente : compare le total de la barre avant et après cette facture.
    Rien n'est enregistré pour s'en souvenir, donc chaque palier ne sonne qu'une fois."""
    if prestataire.facture_tva or facture.sorte != "vente" or (quand := encaisse_le(db, facture)) is None:
        return  # une facture « À régler » remplit la barre au [Payé…] (lot 19.6)
    annee = quand.astimezone(PARIS).year
    apres = total_barre_tva(db, prestataire, annee, maintenant)
    _franchir_seuils(db, prestataire, apres - encaisse(db, facture), apres, annee, maintenant)


def ajouter_ailleurs(db: Session, prestataire: Prestataire, montant_centimes: int, jour: date, maintenant: datetime) -> EncaisseAilleurs:
    """[Ajouter ce que j'ai encaissé ailleurs] : un montant et sa date. Ex. 2 000,00 € le 03/02/2026.
    Refusé : sans SIRET vérifié, 0 € ou moins, plus de 1 000 000 €, une date à venir."""
    from app.services import particuliers  # ici : évite une boucle d'imports
    if particuliers.est_particulier(prestataire):  # audit du 14/11/2026 (D5) : la TVA ne concerne qu'une entreprise
        raise ErreurRegle("Sans SIRET vérifié, il n'y a pas de seuil de TVA à suivre : "
                          "ajoutez d'abord votre SIRET dans « Mon activité ».", 403)
    if not 0 < montant_centimes <= 100_000_000:
        raise ErreurRegle("Indiquez un montant plus grand que 0 € (1 000 000 € au plus).")
    aujourd_hui = maintenant.astimezone(PARIS).date()
    if jour > aujourd_hui:
        raise ErreurRegle("La date ne peut pas être à venir : indiquez le jour où vous avez été payé.")
    avant = total_barre_tva(db, prestataire, jour.year, maintenant)
    ligne = EncaisseAilleurs(prestataire_id=prestataire.id, montant_centimes=montant_centimes, encaisse_le=jour)
    db.add(ligne)
    db.flush()
    journal.noter(db, auteur_id=prestataire.compte_id, action="ajouter_encaisse_ailleurs", table_cible="encaisse_ailleurs",
                  ligne_id=ligne.id, avant=None, apres={"montant_centimes": montant_centimes, "encaisse_le": jour.isoformat()},
                  maintenant=maintenant)
    if jour.year == aujourd_hui.year:  # une année passée ne remplit pas la barre d'aujourd'hui
        _franchir_seuils(db, prestataire, avant, avant + montant_centimes, jour.year, maintenant)
    return ligne


def _activee_par_la_barre_le(db: Session, prestataire: Prestataire) -> datetime | None:
    """Le moment où la barre a activé la TVA (journal), ou None si elle a été activée autrement."""
    return db.scalar(select(JournalAction.fait_le).where(
        JournalAction.action == "tva_activee_par_la_barre", JournalAction.table_cible == "prestataire",
        JournalAction.ligne_id == prestataire.id).order_by(JournalAction.fait_le.desc()).limit(1))


def tva_deja_facturee(db: Session, prestataire: Prestataire, depuis: datetime) -> bool:
    """Un devis ou une facture de vente avec TVA est-il parti depuis ce moment ?"""
    facture = db.scalar(select(Facture.id).where(
        Facture.prestataire_id == prestataire.id, Facture.sorte == "vente", Facture.mention_tva.is_(None),
        Facture.emise_le >= depuis).limit(1))
    devis = db.scalar(select(Devis.id).join(DemandeDevis, Devis.demande_devis_id == DemandeDevis.id).where(
        DemandeDevis.prestataire_id == prestataire.id, Devis.facture_tva.is_(True), Devis.envoye_le >= depuis).limit(1))
    return facture is not None or devis is not None


def supprimer_ailleurs(db: Session, prestataire: Prestataire, ligne_id: int, maintenant: datetime) -> str:
    """Un ajout fait par erreur disparaît. Rend le message à montrer.
    Exception pour une erreur de saisie (décision de Raphael du 09/11/2026, RM-MON-ACTIVITE.md) : si la barre avait activé
    la TVA, que le total de l'année repasse sous le seuil et qu'aucun devis ni facture avec TVA n'est parti depuis,
    la TVA se désactive et la barre revient. Ex. Karim tape 40 000 au lieu de 4 000, puis retire la ligne."""
    ligne = db.get(EncaisseAilleurs, ligne_id)
    if ligne is None or ligne.prestataire_id != prestataire.id:
        raise ErreurRegle("Ce montant n'existe pas.", 404)
    journal.noter(db, auteur_id=prestataire.compte_id, action="supprimer_encaisse_ailleurs", table_cible="encaisse_ailleurs",
                  ligne_id=ligne.id, avant={"montant_centimes": ligne.montant_centimes, "encaisse_le": ligne.encaisse_le.isoformat()},
                  apres=None, maintenant=maintenant)
    retire = f"{paiements.euros(ligne.montant_centimes)} retirés."
    db.delete(ligne)
    db.flush()
    if not prestataire.facture_tva:
        return retire
    annee = maintenant.astimezone(PARIS).year
    activee_le = _activee_par_la_barre_le(db, prestataire)
    if activee_le is None or total_barre_tva(db, prestataire, annee, maintenant) >= reglages.SEUIL_TVA_SERVICES_CENTIMES:
        return retire
    if tva_deja_facturee(db, prestataire, activee_le):
        return f"{retire} Vous avez déjà facturé la TVA : elle reste activée."
    prestataire.facture_tva = False
    journal.noter(db, auteur_id=prestataire.compte_id, action="tva_desactivee_erreur_saisie", table_cible="prestataire",
                  ligne_id=prestataire.id, avant={"facture_tva": True}, apres={"facture_tva": False}, maintenant=maintenant)
    return f"{retire} Vous êtes sous le seuil : la TVA est désactivée."
