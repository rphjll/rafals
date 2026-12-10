"""Remplit le compte de démonstration de Karim (« ZZTEST Karim Benali », électricien à Pessac, n° 41 / prestataire n° 19)
comme une vraie petite entreprise qui tourne depuis janvier 2026 (demande de Raphael du 10/12/2026 : « remplis le
comme si c'était une vraie société qui fonctionne »).

Ce qui est créé, dans la VRAIE base (rafals_db), seulement autour de comptes déjà marqués « zztest …@example.com » :
- environ 50 rendez-vous de janvier à décembre 2026 (payés par carte ou en direct, 2 annulés, 2 encore à encaisser,
  4 à venir et 1 à accepter), leurs factures faites par rafals et une trentaine d'avis ;
- 8 devis (payés par carte en deux fois, payés en direct, accepté avec travaux à venir, refusé, 2 en attente) et
  2 demandes de devis à répondre ;
- les paiements par carte (versés, ou bloqués chez Stripe pour les plus récents) ;
- 5 prospects « ZZTEST … » avec leurs notes, 8 tâches, 7 documents PDF (attestations, Consuel, schémas…).
Les factures sont faites par les fonctions du site (services/factures.py), dans l'ordre des dates : leurs numéros
se suivent comme en vrai. Aucun e-mail n'est envoyé. Aucune donnée existante n'est modifiée ni effacée.

Le script refuse de tourner deux fois (Karim a déjà des rendez-vous) ; nettoyer-donnees-test.bat efface le tout avec
les comptes d'essai. Copie de la base faite avant : db-sync/avant-demo-karim-2026-12-10.sql.

Lancer :  docker compose exec backend python -m scripts.remplir_demo_karim
"""

import random
import sys
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import reglages
from app.db import moteur
from app.modeles.agenda import Blocage
from app.modeles.avis import Avis
from app.modeles.clients import Adresse
from app.modeles.comptes import Compte
from app.modeles.devis import DemandeDevis, Devis, LigneDevis
from app.modeles.entreprise_prospects import NoteEchange, Prospect
from app.modeles.entreprise_taches import Tache
from app.modeles.paiements import Paiement
from app.modeles.prestataires import Prestataire
from app.modeles.rendez_vous import RendezVous
from app.services import entreprise_documents, factures, paiements, pdf_facture
from app.services import devis as service_devis

PARIS = reglages.FUSEAU_AFFICHAGE
MAINTENANT = datetime.now(PARIS)
KARIM_COMPTE, KARIM, ELECTRICIEN = 41, 19, 2
hasard = random.Random(2026)

# Les clients d'essai (déjà dans la base) ; poids = combien de fois ils reviennent
CLIENTS = {42: 3, 43: 2, 44: 2, 46: 6, 47: 4, 49: 3, 50: 2, 51: 2, 52: 3, 53: 3}

SERVICES = [  # titre, prix en centimes, durée en heures
    ("Dépannage électrique", 9000, 1),
    ("Recherche de panne", 9500, 1),
    ("Remplacement de prises et interrupteurs", 14000, 2),
    ("Pose de luminaires", 12000, 2),
    ("Remplacement d'un disjoncteur différentiel", 18000, 2),
    ("Diagnostic de l'installation électrique", 11000, 2),
    ("Pose d'un radiateur électrique", 22000, 3),
    ("Installation d'un interphone", 16000, 2),
]
# Plus de travail en hiver (chauffage, pannes) qu'en été
PAR_MOIS = {1: 6, 2: 5, 3: 4, 4: 4, 5: 3, 6: 3, 7: 2, 8: 2, 9: 4, 10: 5, 11: 6}

AVIS = [
    (5, "Karim est arrivé à l'heure, a trouvé la panne en dix minutes et a tout expliqué. Je recommande."),
    (5, "Travail propre et soigné, il a même rangé derrière lui. Prix annoncé respecté."),
    (5, "Très réactif : appelé le matin, venu l'après-midi. Merci !"),
    (4, "Bon travail, un peu de retard à l'arrivée mais il avait prévenu."),
    (5, "Explications claires et conseils utiles pour la suite. Parfait."),
    (5, "Deuxième fois que je fais appel à lui, toujours aussi sérieux."),
    (4, "Intervention efficace. Le devis était clair."),
    (5, "Rapide, poli, efficace. Rien à redire."),
    (3, "Le travail est bien fait mais il a fallu revenir une deuxième fois pour une prise."),
    (5, "Je recommande sans hésiter, très professionnel."),
]
REPONSES = ["Merci beaucoup, au plaisir de vous revoir !", "Merci pour votre confiance.",
            "Merci ! N'hésitez pas si vous avez besoin d'autre chose."]


def a_paris(jour: date, heure: int, minute: int = 0) -> datetime:
    return datetime.combine(jour, time(heure, minute), tzinfo=PARIS)


def jour_ouvre(annee: int, mois: int, de: int = 1, a: int = 28) -> date:
    while True:
        d = date(annee, mois, hasard.randint(de, a))
        if d.weekday() < 5:
            return d


@dataclass(order=True)
class Etape:
    quand: datetime
    rang: int
    faire: object = field(compare=False)


etapes: list[Etape] = []


def plus_tard(quand: datetime, faire) -> None:
    etapes.append(Etape(quand, len(etapes), faire))


def frais_stripe(montant: int) -> int:
    return (montant * 15 + 500) // 1000 + 25  # 1,5 % + 0,25 €


# ---------- Rendez-vous ----------


def rendez_vous(db: Session, client_id: int, debut: datetime, titre: str, prix: int, heures: int, *, mode: str,
                statut: str = "confirme", paye_direct: str | None = None, avis: bool = False) -> None:
    """Le rendez-vous est réservé quelques jours avant ; la facture naît à la confirmation (lot 19.6)."""
    reserve = debut - timedelta(days=hasard.randint(2, 9), hours=hasard.randint(0, 6))
    reserve = min(reserve, MAINTENANT - timedelta(hours=3))  # un rendez-vous à venir est déjà réservé aujourd'hui

    def faire() -> None:
        adresse = db.scalar(select(Adresse).where(Adresse.compte_id == client_id))
        fin = debut + timedelta(hours=heures)
        rdv = RendezVous(
            client_id=client_id, prestataire_id=KARIM, metier_id=ELECTRICIEN, commune_id=adresse.commune_id, debut=debut,
            fin=fin, titre=titre, prix_centimes=prix, lieu="chez_client", adresse_ligne=adresse.ligne,
            adresse_complement=adresse.complement, code_postal=adresse.code_postal, mode_paiement=mode, statut=statut,
            cree_le=reserve, statut_change_le=reserve + timedelta(hours=2),
            reponse_avant=reserve + timedelta(days=1) if statut == "en_attente" else None,
            motif="Empêchement de dernière minute, désolé." if statut == "annule_client" else None,
        )
        db.add(rdv)
        db.flush()
        if statut != "confirme":
            return
        karim = db.get_one(Prestataire, KARIM)
        if mode == "carte":
            verse = fin + timedelta(hours=48)
            p = Paiement(rendez_vous_id=rdv.id, sorte="rendez_vous", montant_centimes=prix,
                         commission_centimes=paiements.commission(prix, karim, reserve),
                         statut="verse" if verse < MAINTENANT else "paye", stripe_paiement=f"pi_zztest_rdv_{rdv.id}",
                         cree_le=reserve, paye_le=reserve, frais_stripe_centimes=frais_stripe(prix),
                         verse_le=verse if verse < MAINTENANT else None,
                         stripe_versement=f"tr_zztest_rdv_{rdv.id}" if verse < MAINTENANT else None)
            db.add(p)
            db.flush()
        factures.document_du_rendez_vous(db, rdv, rdv.statut_change_le)
        if paye_direct:
            rdv.paye_direct_le, rdv.paye_direct_moyen = fin + timedelta(minutes=10), paye_direct
        if avis and fin < MAINTENANT:
            note, texte = AVIS[rdv.id % len(AVIS)]
            ecrit = fin + timedelta(days=hasard.randint(1, 4), hours=hasard.randint(1, 8))
            if ecrit < MAINTENANT:
                repondu = ecrit + timedelta(hours=5) if hasard.random() < 0.5 else None
                db.add(Avis(rendez_vous_id=rdv.id, client_id=client_id, prestataire_id=KARIM, note=note, texte=texte,
                            cree_le=ecrit, modifie_le=ecrit, reponse=hasard.choice(REPONSES) if repondu else None,
                            repondu_le=repondu))

    plus_tard(reserve + timedelta(hours=2), faire)


def tirer_client() -> int:
    return hasard.choices(list(CLIENTS), weights=list(CLIENTS.values()))[0]


def tous_les_rendez_vous() -> list[tuple]:
    plan: set[tuple[date, int]] = set()
    for mois, nombre in PAR_MOIS.items():
        while sum(1 for j, _ in plan if j.month == mois) < nombre:  # jamais deux rendez-vous à la même heure
            plan.add((jour_ouvre(2026, mois), hasard.choice([8, 9, 10, 14, 15, 16])))
    for jour in (1, 3, 8):  # début décembre
        plan.add((date(2026, 12, jour), hasard.choice([9, 14])))
    return sorted(plan)


def creer_les_rendez_vous(db: Session) -> None:
    passes = tous_les_rendez_vous()
    annules = {7, 31}
    a_encaisser = {len(passes) - 2, len(passes) - 1}  # les deux derniers en espèces : pas encore notés payés
    for rang, (jour, heure) in enumerate(passes):
        titre, prix, heures = hasard.choice(SERVICES)
        client = tirer_client()
        debut = a_paris(jour, heure)
        if rang in annules:
            rendez_vous(db, client, debut, titre, prix, heures, mode="especes", statut="annule_client")
        elif rang in a_encaisser:
            rendez_vous(db, client, debut, titre, prix, heures, mode="especes")
        elif hasard.random() < 0.55:
            rendez_vous(db, client, debut, titre, prix, heures, mode="carte", avis=hasard.random() < 0.7)
        else:
            moyen = hasard.choices(["especes", "cheque", "virement"], weights=[5, 3, 2])[0]
            rendez_vous(db, client, debut, titre, prix, heures, mode="especes", paye_direct=moyen, avis=hasard.random() < 0.6)
    # À venir
    for jour, heure, client, (titre, prix, heures), mode in [
        (11, 9, 46, SERVICES[3], "carte"), (12, 14, 43, SERVICES[0], "especes"),
        (17, 10, 49, SERVICES[6], "carte"), (19, 9, 52, SERVICES[5], "especes"),
    ]:
        rendez_vous(db, client, a_paris(date(2026, 12, jour), heure), titre, prix, heures, mode=mode)
    rendez_vous(db, 44, a_paris(date(2026, 12, 22), 15), *SERVICES[2], mode="especes", statut="en_attente")


# ---------- Devis ----------


@dataclass
class Projet:
    client_id: int
    demande_le: datetime
    texte: str
    lignes: list[tuple[str, int, int]]  # libellé, quantité (en unités), prix unitaire en centimes
    travaux: tuple[date, date]
    issue: str  # carte · direct · accepte · refuse · envoye
    moyen: str | None = None
    devis: Devis | None = None


PROJETS = [
    Projet(47, a_paris(date(2026, 3, 2), 18), "Mon tableau électrique date de 1985, il faudrait le refaire entièrement.",
           [("Tableau électrique 3 rangées", 1, 42000), ("Disjoncteurs divisionnaires", 12, 2800), ("Main-d'œuvre", 8, 4500)],
           (date(2026, 3, 23), date(2026, 3, 24)), "carte"),
    Projet(51, a_paris(date(2026, 4, 6), 20), "Je voudrais une borne de recharge 7 kW dans mon garage pour ma voiture électrique.",
           [("Borne de recharge 7 kW", 1, 89000), ("Câble et goulotte (mètres)", 15, 1800), ("Protection dédiée", 1, 16000),
            ("Main-d'œuvre", 6, 4500)],
           (date(2026, 4, 27), date(2026, 4, 27)), "direct", "virement"),
    Projet(52, a_paris(date(2026, 6, 1), 19), "Appartement de 60 m² acheté ancien : mise aux normes complète avant d'emménager.",
           [("Tableau et protections", 1, 58000), ("Remplacement des prises (unités)", 22, 3500),
            ("Mise à la terre", 1, 32000), ("Main-d'œuvre", 16, 4500)],
           (date(2026, 6, 22), date(2026, 6, 24)), "carte"),
    Projet(53, a_paris(date(2026, 9, 7), 12), "Éclairage du jardin et deux prises étanches sur la terrasse.",
           [("Projecteurs LED extérieurs", 4, 6500), ("Prises étanches", 2, 4500), ("Câble enterré (mètres)", 20, 1200),
            ("Main-d'œuvre", 7, 4500)],
           (date(2026, 9, 28), date(2026, 9, 28)), "direct", "cheque"),
    Projet(49, a_paris(date(2026, 10, 12), 9), "Remplacer les 6 vieux grille-pain de la maison par des radiateurs à inertie.",
           [("Radiateurs à inertie 1 500 W", 6, 23000), ("Main-d'œuvre", 14, 4500)],
           (date(2026, 11, 3), date(2026, 11, 4)), "carte"),
    Projet(50, a_paris(date(2026, 11, 16), 18), "Rénovation de la cuisine : il faut refaire tout le circuit électrique.",
           [("Circuits spécialisés (plaques, four, lave-vaisselle)", 3, 14000), ("Prises plan de travail", 6, 3800),
            ("Spots encastrés", 8, 3200), ("Main-d'œuvre", 10, 4500)],
           (date(2026, 12, 15), date(2026, 12, 16)), "accepte"),
    Projet(46, a_paris(date(2026, 11, 20), 21), "Installer une VMC et refaire l'électricité de la salle de bain.",
           [("VMC simple flux hygroréglable", 1, 38000), ("Mise en conformité volumes salle de bain", 1, 25000),
            ("Main-d'œuvre", 5, 4500)],
           (date(2026, 12, 8), date(2026, 12, 8)), "refuse"),
    Projet(43, a_paris(date(2026, 12, 3), 19), "Des spots LED au plafond du salon, avec variateur.",
           [("Spots LED orientables", 10, 2900), ("Variateur", 1, 6500), ("Main-d'œuvre", 6, 4500)],
           (date(2026, 12, 21), date(2026, 12, 21)), "envoye"),
    Projet(44, a_paris(date(2026, 12, 6), 10), "Motoriser et piloter mes 5 volets roulants depuis le téléphone.",
           [("Moteurs de volets connectés", 5, 16500), ("Box domotique", 1, 14000), ("Main-d'œuvre", 8, 4500)],
           (date(2027, 1, 12), date(2027, 1, 13)), "envoye"),
]

A_REPONDRE = [
    (42, a_paris(date(2026, 12, 8), 20), "Ajouter trois prises et un éclairage dans le garage (environ 20 m²)."),
    (53, a_paris(date(2026, 12, 9), 8), "Ça disjoncte dès que j'allume les plaques de cuisson, pouvez-vous regarder ?"),
]


def creer_les_devis(db: Session) -> None:
    for projet in PROJETS:
        envoye = projet.demande_le + timedelta(days=hasard.randint(1, 3), hours=2)

        def demander_et_envoyer(projet=projet, envoye=envoye) -> None:
            adresse = db.scalar(select(Adresse).where(Adresse.compte_id == projet.client_id))
            demande = DemandeDevis(client_id=projet.client_id, prestataire_id=KARIM, metier_id=ELECTRICIEN, texte=projet.texte,
                                   commune_id=adresse.commune_id, adresse_ligne=adresse.ligne, code_postal=adresse.code_postal,
                                   statut="devis_recu", cree_le=projet.demande_le, statut_change_le=envoye)
            db.add(demande)
            db.flush()
            dernier = db.scalar(select(func.max(Devis.numero)).join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
                                .where(DemandeDevis.prestataire_id == KARIM, Devis.annee == 2026)) or 0
            devis = Devis(demande_devis_id=demande.id, annee=2026, numero=dernier + 1, facture_tva=False, arrhes_pourcent=30,
                          travaux_debut=projet.travaux[0], travaux_fin=projet.travaux[1],
                          valable_jusqu_au=(envoye + timedelta(days=30)).date(), statut="envoye", envoye_le=envoye,
                          statut_change_le=envoye)
            db.add(devis)
            db.flush()
            for rang, (libelle, quantite, prix) in enumerate(projet.lignes, start=1):
                db.add(LigneDevis(devis_id=devis.id, ordre=rang, libelle=libelle, quantite_centiemes=quantite * 100,
                                  prix_unitaire_centimes=prix))
            db.flush()
            projet.devis = devis

        plus_tard(envoye, demander_et_envoyer)
        if projet.issue == "envoye":
            continue
        reponse = envoye + timedelta(days=hasard.randint(2, 5), hours=3)
        if projet.issue == "refuse":
            def refuser(projet=projet, quand=reponse) -> None:
                d = projet.devis
                d.statut, d.statut_change_le = "refuse", quand
            plus_tard(reponse, refuser)
            continue

        def accepter(projet=projet, quand=reponse) -> None:
            d = projet.devis
            mode = "carte" if projet.issue in ("carte", "accepte") else "direct"
            de = a_paris(d.travaux_debut, 8)
            a = a_paris(d.travaux_fin, 18)
            blocage = Blocage(prestataire_id=KARIM, metier_id=ELECTRICIEN, debut=de, fin=a,
                              motif=f"Travaux {service_devis.numero(d)}", cree_le=quand)
            db.add(blocage)
            db.flush()
            d.blocage_id = blocage.id
            d.statut, d.statut_change_le, d.accepte_le, d.mode_paiement = "accepte", quand, quand, mode
            if mode == "carte":
                t = service_devis.totaux_du_devis(db, d)
                verse = a + timedelta(hours=48)
                p = Paiement(devis_id=d.id, sorte="arrhes", montant_centimes=t.arrhes,
                             commission_centimes=paiements.commission(t.arrhes, db.get_one(Prestataire, KARIM), quand),
                             statut="verse" if verse < MAINTENANT else "paye", stripe_paiement=f"pi_zztest_arrhes_{d.id}",
                             cree_le=quand, paye_le=quand, frais_stripe_centimes=frais_stripe(t.arrhes),
                             verse_le=verse if verse < MAINTENANT else None,
                             stripe_versement=f"tr_zztest_arrhes_{d.id}" if verse < MAINTENANT else None)
                db.add(p)
                db.flush()
                factures.pour_paiement(db, p, quand)

        plus_tard(reponse, accepter)
        if projet.issue == "accepte":
            continue
        fini = a_paris(projet.travaux[1], 17)
        paye = fini + timedelta(hours=hasard.randint(2, 30))

        def terminer_et_payer(projet=projet, fini=fini, paye=paye) -> None:
            d = projet.devis
            d.termine_le = fini
            if projet.issue == "carte":
                t = service_devis.totaux_du_devis(db, d)
                p = Paiement(devis_id=d.id, sorte="solde", montant_centimes=t.solde,
                             commission_centimes=paiements.commission(t.solde, db.get_one(Prestataire, KARIM), paye),
                             statut="verse", stripe_paiement=f"pi_zztest_solde_{d.id}", cree_le=paye, paye_le=paye,
                             frais_stripe_centimes=frais_stripe(t.solde), verse_le=paye + timedelta(hours=48),
                             stripe_versement=f"tr_zztest_solde_{d.id}")
                db.add(p)
                db.flush()
                d.statut, d.statut_change_le, d.paye_le = "paye", paye, paye
                factures.pour_paiement(db, p, paye)
            else:
                d.statut, d.statut_change_le, d.paye_le, d.moyen_direct = "paye", paye, paye, projet.moyen
                factures.pour_devis_en_direct(db, d, paye)

        plus_tard(paye, terminer_et_payer)

    for client_id, quand, texte in A_REPONDRE:
        def demander(client_id=client_id, quand=quand, texte=texte) -> None:
            adresse = db.scalar(select(Adresse).where(Adresse.compte_id == client_id))
            db.add(DemandeDevis(client_id=client_id, prestataire_id=KARIM, metier_id=ELECTRICIEN, texte=texte,
                                commune_id=adresse.commune_id, adresse_ligne=adresse.ligne, code_postal=adresse.code_postal,
                                statut="envoyee", cree_le=quand, statut_change_le=quand))
        plus_tard(quand, demander)


# ---------- Mon entreprise : prospects, tâches, documents ----------


def pdf(titre: str, lignes: list[str]) -> bytes:
    page = pdf_facture.Page()
    page.ligne(titre, taille=16, police="gras")
    page.descendre(10)
    for texte in lignes:
        for morceau in pdf_facture.couper(texte, 95):
            page.ligne(morceau)
        page.descendre(4)
    page.descendre(10)
    page.ligne("Document de démonstration (ZZTEST) : il n'a aucune valeur.", taille=8)
    return pdf_facture.assembler(page, titre)


def creer_l_entreprise(db: Session) -> None:
    karim = db.get_one(Prestataire, KARIM)
    prospects = {}
    for nom, tel, ville, etat, source, cree, notes in [
        ("ZZTEST Syndic Résidence Les Chênes", "0556000101", "Pessac", "en_discussion", "Bouche-à-oreille", date(2026, 10, 14),
         [(date(2026, 10, 14), "Appel du syndic : éclairage des parties communes à refaire (3 halls)."),
          (date(2026, 11, 5), "Visite sur place. Ils veulent l'attestation décennale avant de demander un devis."),
          (date(2026, 12, 2), "Relancé par téléphone : passage en conseil syndical le 18/12.")]),
        ("ZZTEST Boulangerie Moreau", "0556000202", "Talence", "a_contacter", "Passage en boutique", date(2026, 11, 26),
         [(date(2026, 11, 26), "La patronne parle d'un four qui fait sauter le disjoncteur. Rappeler pour un rendez-vous.")]),
        ("ZZTEST Agence Immo Pessac Centre", "0556000303", "Pessac", "en_discussion", "Salon des artisans", date(2026, 9, 18),
         [(date(2026, 9, 18), "Rencontrés au salon : ils cherchent un électricien pour les diagnostics avant location."),
          (date(2026, 10, 20), "Envoyé ma grille de prix. Ils me proposent un premier logement en janvier.")]),
        ("ZZTEST M. Lefèvre", "0656000404", "Mérignac", "perdu", "Site rafals", date(2026, 8, 3),
         [(date(2026, 8, 3), "Demande pour un garage, trop loin de ses dates. A pris quelqu'un d'autre.")]),
        ("ZZTEST Mme Garcia", "0656000505", "Bordeaux", "a_contacter", "Recommandée par Marion Fabre", date(2026, 12, 7),
         [(date(2026, 12, 7), "Recommandée par Mme Fabre : maison à rénover, l'appeler avant Noël.")]),
    ]:
        p = Prospect(prestataire_id=KARIM, nom=nom, telephone=tel, email=f"zztest.{unicodedata.normalize('NFD', nom.split()[-1].lower()).encode('ascii', 'ignore').decode()}@example.com",
                     ville=ville, etat=etat, source=source, cree_le=a_paris(cree, 18), modifie_le=a_paris(notes[-1][0], 18))
        db.add(p)
        db.flush()
        prospects[nom.split()[-1]] = p.id
        for jour, texte in notes:
            db.add(NoteEchange(prestataire_id=KARIM, prospect_id=p.id, texte=texte, cree_le=a_paris(jour, 18, 30)))
    for client_id, jour, texte in [
        (46, date(2026, 6, 12), "Cliente fidèle, préfère être appelée le matin. Portail : code 2580."),
        (47, date(2026, 3, 25), "Tableau refait. Prévoir un contrôle dans un an (mars 2027)."),
        (52, date(2026, 6, 25), "Consuel passé sans remarque. Très content, va me recommander à son frère."),
    ]:
        db.add(NoteEchange(prestataire_id=KARIM, client_compte_id=client_id, texte=texte, cree_le=a_paris(jour, 19)))

    devis_hugo = db.scalar(select(Devis.id).join(DemandeDevis, DemandeDevis.id == Devis.demande_devis_id)
                           .where(DemandeDevis.prestataire_id == KARIM, DemandeDevis.client_id == 43, Devis.statut == "envoye"))
    taches = {}
    for titre, echeance, priorite, faite, lien in [
        ("Commander le matériel de la cuisine Lemoine", date(2026, 12, 11), "urgente", None, {"client_compte_id": 50}),
        ("Relancer Hugo Petit pour le devis des spots", date(2026, 12, 14), "normale", None, {"devis_id": devis_hugo}),
        ("Envoyer l'attestation décennale au syndic", date(2026, 12, 10), "urgente", None, {"prospect_id": prospects["Chênes"]}),
        ("Rappeler la boulangerie Moreau", date(2026, 12, 8), "normale", None, {"prospect_id": prospects["Moreau"]}),
        ("Déclarer le chiffre d'affaires à l'URSSAF", date(2026, 12, 31), "normale", None, {}),
        ("Faire réviser la camionnette", date(2026, 12, 18), "normale", None, {}),
        ("Passage du Consuel chez M. Aziz", date(2026, 6, 25), "normale", a_paris(date(2026, 6, 25), 11), {"client_compte_id": 52}),
        ("Renouveler l'assurance RC Pro", date(2026, 1, 15), "urgente", a_paris(date(2026, 1, 12), 10), {}),
    ]:
        t = Tache(prestataire_id=KARIM, titre=titre, echeance=echeance, priorite=priorite, faite_le=faite,
                  cree_le=a_paris(echeance - timedelta(days=10), 8), **lien)
        db.add(t)
        db.flush()
        taches[titre] = t.id

    for nom_fichier, nom, dossier, lien, quand, titre, lignes in [
        ("attestation_decennale_2026.pdf", "Attestation d'assurance décennale 2026", "Administratif", {}, date(2026, 1, 12),
         "ATTESTATION D'ASSURANCE DÉCENNALE", ["Assuré : Karim Benali, électricien, 60 avenue de Beutre, 33600 Pessac.",
                                               "Période de validité : du 01/01/2026 au 31/12/2026.",
                                               "Activités garanties : électricité, courants faibles, bornes de recharge."]),
        ("attestation_rc_pro_2026.pdf", "Attestation RC Pro 2026", "Administratif", {}, date(2026, 1, 12),
         "ATTESTATION DE RESPONSABILITÉ CIVILE PROFESSIONNELLE", ["Assuré : Karim Benali, électricien.",
                                                                    "Validité : année 2026. Plafond : 1 500 000 € par sinistre."]),
        ("avis_situation_sirene.pdf", "Avis de situation SIRENE", "Administratif", {}, date(2026, 2, 3),
         "AVIS DE SITUATION AU RÉPERTOIRE SIRENE", ["Entrepreneur individuel : Karim Benali.",
                                                    "Activité : travaux d'installation électrique dans tous locaux (43.21A)."]),
        ("consuel_aziz.pdf", "Certificat Consuel - appartement Aziz", "Chantiers", {"client_compte_id": 52}, date(2026, 6, 25),
         "ATTESTATION DE CONFORMITÉ (CONSUEL)", ["Installation : appartement de 60 m², M. Samir Aziz.",
                                                  "Visite du 25/06/2026 : aucune remarque. Installation conforme."]),
        ("schema_tableau_duval.pdf", "Schéma du tableau - M. Duval", "Chantiers", {"client_compte_id": 47}, date(2026, 3, 24),
         "SCHÉMA UNIFILAIRE DU TABLEAU", ["Client : Olivier Duval. Tableau 3 rangées, 2 interrupteurs différentiels 40 A.",
                                           "Rangée 1 : éclairages. Rangée 2 : prises. Rangée 3 : circuits spécialisés."]),
        ("plan_cuisine_lemoine.pdf", "Plan électrique cuisine Lemoine", "Chantiers", {"client_compte_id": 50,
         "tache_id": taches["Commander le matériel de la cuisine Lemoine"]}, date(2026, 11, 21),
         "PLAN ÉLECTRIQUE DE LA CUISINE", ["Client : Kevin Lemoine. 3 circuits spécialisés, 6 prises plan de travail.",
                                            "8 spots encastrés, 2 allumages. Travaux prévus les 15 et 16/12/2026."]),
        ("commande_materiel_novembre.pdf", "Bon de commande matériel - novembre", "Autre", {}, date(2026, 11, 28),
         "BON DE COMMANDE", ["Fournisseur : grossiste électricité, Mérignac.",
                             "6 radiateurs à inertie, 12 disjoncteurs, 50 m de câble 2,5 mm². Total : 1 642,80 €."]),
    ]:
        entreprise_documents.deposer(
            db, karim, nom_fichier=nom_fichier, contenu=pdf(titre, lignes), nom=nom, dossier=dossier,
            client_compte_id=lien.get("client_compte_id"), prospect_id=None, tache_id=lien.get("tache_id"),
            maintenant=a_paris(quand, 19),
        )


def main() -> None:
    with Session(moteur) as db:
        karim = db.get(Prestataire, KARIM)
        compte = db.get(Compte, KARIM_COMPTE)
        if karim is None or compte is None or compte.email != "zztest.karim@example.com" or karim.compte_id != KARIM_COMPTE:
            sys.exit("Karim (compte n° 41, prestataire n° 19) introuvable : rien n'est fait.")
        for client_id in CLIENTS:
            client = db.get(Compte, client_id)
            if client is None or not client.email.endswith("@example.com"):
                sys.exit(f"Le compte n° {client_id} n'est pas un compte d'essai : rien n'est fait.")
        if db.scalar(select(func.count()).select_from(RendezVous).where(RendezVous.prestataire_id == KARIM)):
            sys.exit("Karim a déjà des rendez-vous : le script a déjà tourné, rien n'est fait.")
        creer_les_rendez_vous(db)
        creer_les_devis(db)
        for etape in sorted(etapes):  # dans l'ordre des dates : numéros de factures et de devis dans l'ordre
            if etape.quand < MAINTENANT:
                etape.faire()
        # Les étapes dans le futur (paiement après des travaux à venir) n'ont pas encore eu lieu : elles ne sont pas jouées.
        if "--essai" in sys.argv:  # tout est fait puis annulé ; les documents ne sont pas déposés (fichiers dans Garage)
            compter(db)
            db.rollback()
            print("Essai : tout a été annulé, rien n'est enregistré.")
            return
        creer_l_entreprise(db)
        db.commit()
        compter(db)
    print("Karim est rempli : rendez-vous, devis, factures, paiements, avis, prospects, tâches et documents.")


def compter(db: Session) -> None:
    from app.modeles.factures import Facture

    rdv = db.scalars(select(RendezVous).where(RendezVous.prestataire_id == KARIM)).all()
    ventes = db.scalars(select(Facture).where(Facture.prestataire_id == KARIM)).all()
    total = sum(factures.totaux(db, f).ttc for f in ventes)
    print(f"{len(rdv)} rendez-vous ({sum(r.statut == 'confirme' for r in rdv)} confirmés), {len(ventes)} factures, "
          f"{total / 100:.2f} € facturés, {db.scalar(select(func.count()).select_from(Paiement))} paiements dans la base, "
          f"{db.scalar(select(func.count()).select_from(Avis).where(Avis.prestataire_id == KARIM))} avis.")
    print("Premières factures :", [(factures.numero(f), f.emise_le.date().isoformat()) for f in ventes[:3]])



if __name__ == "__main__":
    main()
