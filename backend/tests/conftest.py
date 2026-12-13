"""Garde-fou et outils communs des tests.

Garde-fou : les tests ne tournent QUE sur rafals_test_db, avec le compte rafals_app.
Vérifié deux fois : dans les réglages, puis auprès de la base elle-même
(au cas où un réglage mentirait). Sinon, les tests s'arrêtent avant d'avoir rien écrit.
"""

import re
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

BASE_DE_TEST = "rafals_test_db"
COMPTE_APPLICATION = "rafals_app"
COMPARTIMENT_DE_TEST = "rafals-test"
MOT_DE_PASSE_TEST = "MaisonBleue44"


def pytest_sessionstart(session: pytest.Session) -> None:
    from app import config
    from app.db import moteur

    if config.DB_NOM != BASE_DE_TEST or config.DB_UTILISATEUR != COMPTE_APPLICATION:
        pytest.exit(
            f"STOP : les tests doivent tourner sur {BASE_DE_TEST} avec {COMPTE_APPLICATION} "
            f"(réglages actuels : {config.DB_NOM} / {config.DB_UTILISATEUR}). "
            "Lance-les avec lancer-tests.bat.",
            returncode=2,
        )

    with moteur.connect() as connexion:
        base, compte = connexion.execute(text("SELECT current_database(), current_user")).one()
    if base != BASE_DE_TEST or compte != COMPTE_APPLICATION:
        pytest.exit(
            f"STOP : connecté à {base} avec {compte}, au lieu de {BASE_DE_TEST} avec {COMPTE_APPLICATION}.",
            returncode=2,
        )

    # Même protection pour le stockage : compartiment des tests seulement, vidé au début
    if config.S3_COMPARTIMENT != COMPARTIMENT_DE_TEST:
        pytest.exit(
            f"STOP : les tests doivent utiliser le compartiment {COMPARTIMENT_DE_TEST} "
            f"(réglage actuel : {config.S3_COMPARTIMENT}). Lance-les avec lancer-tests.bat.",
            returncode=2,
        )
    from app.services import stockage

    for cle in stockage.lister_cles():
        stockage.supprimer(cle)

    # Données de référence : la liste des métiers (la base de test ne reçoit que la structure)
    from scripts.charger_communes import charger as charger_communes
    from scripts.charger_metiers import charger
    from scripts.charger_mots_interdits import charger as charger_mots_interdits

    with Session(moteur) as db:
        charger(db)
        charger_communes(db)
        charger_mots_interdits(db)
        db.commit()


def email_essai() -> str:
    """Adresse d'essai unique, marquée @example.com (jamais une vraie adresse)."""
    return f"zztest.{uuid4().hex[:10]}@example.com"


def jeton_du_mail(mail: dict[str, str]) -> str:
    trouve = re.search(r"jeton=([\w-]+)", mail["texte"])
    assert trouve, f"Aucun lien dans l’e-mail : {mail['texte']}"
    return trouve.group(1)


@pytest.fixture
def client() -> TestClient:
    from app.main import app

    return TestClient(app)


@pytest.fixture
def base() -> Iterator[Session]:
    from app.db import moteur

    with Session(moteur) as db:
        yield db


@dataclass
class CompteEssai:
    id: int
    email: str
    client: TestClient  # navigateur à part, déjà connecté avec ce compte


@pytest.fixture
def fabrique_compte(mails_envoyes, base: Session) -> Callable[..., CompteEssai]:
    """Crée un compte d'essai connecté. Ex. fabrique_compte(age=16) → Lucas, 16 ans, adresse vérifiée."""
    from app.main import app

    def fabriquer(*, age: int = 30, verifie: bool = True, administrateur: bool = False) -> CompteEssai:
        client = TestClient(app)
        email = email_essai()
        aujourd_hui = datetime.now(UTC).date()
        reponse = client.post(
            "/api/comptes",
            json={
                "email": email,
                "mot_de_passe": MOT_DE_PASSE_TEST,
                "prenom": "Essai",
                "nom": "ZZTEST",
                "telephone": "0600000000",
                "date_naissance": date(aujourd_hui.year - age, 1, 1).isoformat(),
            },
        )
        assert reponse.status_code == 201, reponse.text
        identifiant = reponse.json()["id"]
        base.execute(
            text("UPDATE compte SET email_verifie_le = CASE WHEN :v THEN now() END, est_administrateur = :a WHERE id = :id"),
            {"v": verifie, "a": administrateur, "id": identifiant},
        )
        base.commit()
        assert client.post("/api/connexion", json={"email": email, "mot_de_passe": MOT_DE_PASSE_TEST}).status_code == 200
        return CompteEssai(identifiant, email, client)

    return fabriquer


@pytest.fixture(autouse=True)
def sans_double_authentification(monkeypatch: pytest.MonkeyPatch) -> None:
    """Les comptes créés par les tests n'ont pas le code par e-mail (lot 19.8), sinon chaque connexion d'essai
    demanderait un code. Les tests du code la remettent : monkeypatch.setattr(reglages, ..., True)."""
    from app import reglages

    monkeypatch.setattr(reglages, "DOUBLE_AUTHENTIFICATION_PAR_DEFAUT", False)


@pytest.fixture(autouse=True)
def sirets_des_tests_d_avant_liberes() -> None:
    """Un SIRET ne sert qu'à un profil (audit du 14/11/2026), et la base de test garde les prestataires des tests
    d'avant, qui ont tous le même SIRET d'essai : on le leur retire avant chaque test."""
    from app.db import moteur

    with Session(moteur) as db:
        db.execute(text("UPDATE prestataire SET siret = NULL, siret_statut = 'absent', siret_verifie_le = NULL WHERE siret IS NOT NULL"))
        db.commit()


@pytest.fixture(autouse=True)
def repertoire_de_l_etat(monkeypatch: pytest.MonkeyPatch) -> dict[str, list]:
    """Les tests n'appellent jamais le vrai service de l'État (internet) : par défaut il est « en panne » ;
    un test y met la réponse voulue : repertoire_de_l_etat["reponse"] = [ {entreprise…} ]."""
    from app.services import siret

    faux: dict[str, list] = {}

    def interroger(_siret: str) -> list:
        if "reponse" not in faux:
            raise siret.ServiceIndisponible("service de l'État simulé en panne")
        return faux["reponse"]

    monkeypatch.setattr(siret, "interroger", interroger)
    return faux


@pytest.fixture(autouse=True)
def ia_de_moderation(monkeypatch: pytest.MonkeyPatch) -> dict[str, float]:
    """Les tests n'appellent jamais la vraie IA : un texte qui contient « ZZINJURE » reçoit 0,99, les autres 0,01 ;
    un test peut simuler une panne : ia_de_moderation["panne"] = 1."""
    from app.services import moderation

    reglage: dict[str, float] = {}

    def interroger(texte: str) -> float:
        if reglage.get("panne"):
            raise OSError("IA de modération simulée en panne")
        return 0.99 if "ZZINJURE" in texte else 0.01

    monkeypatch.setattr(moderation, "interroger", interroger)
    return reglage


@pytest.fixture(autouse=True)
def sans_limites_de_particulier(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Les prestataires d'essai n'ont pas de SIRET (Karim, Léa…) : sans cette précaution, aucun ne pourrait répondre à
    une demande de plombier ou de coiffeur. Partout, on fait donc comme s'ils avaient un SIRET vérifié pour les
    limites des particuliers ; seuls les tests marqués `limites_particulier` (tests/test_particuliers.py) les subissent."""
    if "limites_particulier" in request.keywords:
        return
    from app.services import particuliers

    monkeypatch.setattr(particuliers, "est_particulier", lambda _prestataire: False)


@pytest.fixture(autouse=True)
def tout_en_premium(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """rafals gratuit / prémium (RM-PAIEMENTS N15) : un nouveau prestataire commence en gratuit. Les tests écrits avant
    essaient les fonctions prémium (devis, carte…) : partout, on fait donc comme si le prémium était ouvert et choisi ;
    seuls les tests marqués `formule_reelle` (tests/test_formules.py) subissent la vraie formule."""
    from app import config
    from app.services import formules

    monkeypatch.setattr(config, "PREMIUM_OUVERT", True)
    if "formule_reelle" in request.keywords:
        return
    monkeypatch.setattr(formules, "formule_du_jour", lambda _prestataire, _maintenant: formules.PREMIUM)
    # Créer son auto-entreprise (prémium) : les tests de la création partent d'un compte sans profil de prestataire
    from app.services import creation_entreprise

    monkeypatch.setattr(creation_entreprise, "besoin_premium", lambda _db, _compte: None)


@pytest.fixture(autouse=True)
def reglages_d_avant(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Réglages conseillés par métier (08/12/2026, services/reglages_metier.py) : les tests écrits avant comptent sur les
    réglages d'avant (toutes les 15 min, au plus tôt 2 h, au plus tard 2 mois, annulation 24 h) ; partout, un nouveau
    prestataire les garde donc, sauf dans les tests marqués `reglages_metier` (tests/test_reglages_metier.py)."""
    if "reglages_metier" in request.keywords:
        return
    from app.services import reglages_metier

    monkeypatch.setattr(reglages_metier, "conseil_pour_codes", lambda _metier, _categorie: reglages_metier.PAR_DEFAUT)


class FaussesNotifications:
    """Remplace l'envoi réel des notifications (lot 8.7) : chacune est gardée dans `envoyees`
    ({"compte_id", "titre", "texte", "lien"}). Une adresse mise dans `disparues` répond « n'existe plus »."""

    def __init__(self) -> None:
        self.envoyees: list[dict] = []
        self.disparues: set[str] = set()

    def pousser(self, appareil, donnees: str) -> None:
        import json

        from app.services import notifications

        if appareil.adresse in self.disparues:
            raise notifications.AppareilDisparu
        self.envoyees.append({"compte_id": appareil.compte_id, **json.loads(donnees)})

    def pour(self, compte_id: int) -> list[str]:
        return [n["texte"] for n in self.envoyees if n["compte_id"] == compte_id]


@pytest.fixture(autouse=True)
def notifications_envoyees(monkeypatch: pytest.MonkeyPatch) -> FaussesNotifications:
    """Partout : jamais d'envoi réel vers Google ou Mozilla, des clés d'essai à la place de celles de .env."""
    from app import config
    from app.services import notifications

    fausses = FaussesNotifications()
    monkeypatch.setattr(config, "VAPID_PUBLIQUE", "zztest-cle-publique")
    monkeypatch.setattr(config, "VAPID_PRIVEE", "zztest-cle-privee")
    monkeypatch.setattr(notifications, "BIBLIOTHEQUE", True)
    monkeypatch.setattr(notifications, "_pousser", fausses.pousser)
    return fausses


@pytest.fixture
def mails_envoyes(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, str]]:
    """Remplace l'envoi réel : les mails sont gardés dans une liste que le test peut lire."""
    from app.services import mails

    envoyes: list[dict[str, str]] = []
    monkeypatch.setattr(
        mails, "envoyer_mail", lambda a, sujet, texte: envoyes.append({"a": a, "sujet": sujet, "texte": texte})
    )
    return envoyes


class FauxStripe:
    """Stripe simulé : comptes des prestataires, pages de paiement, paiements, remboursements, soldes, versements.
    Frais de carte comme le vrai : 1,5 % + 0,25 € (ex. 1,00 € sur 50 €). `appels` garde chaque demande faite à Stripe ;
    `panne = True` simule un Stripe injoignable."""

    SECRET = "whsec_zztest"

    def __init__(self) -> None:
        self.appels: list[dict] = []
        self.panne = False
        self.refus = False  # la banque refuse la carte du prestataire (commissions, lot 19.5)
        self.comptes: dict[str, dict] = {}
        self.sessions: dict[str, dict] = {}
        self.intents: dict[str, dict] = {}
        self.prelevements: list[dict] = []
        # compte → {"available": …, "pending": …} en centimes ; vide pour les comptes laissés par les tests d'avant
        self.soldes: dict[str, dict[str, int]] = defaultdict(lambda: {"available": 0, "pending": 0})
        self._deja: dict[str, dict] = {}
        self._numero = 0

    def _id(self, prefixe: str) -> str:
        self._numero += 1  # unique d'un test à l'autre : les lignes d'essai restent dans la base de test
        return f"{prefixe}_zztest{uuid4().hex[:8]}{self._numero}"

    @staticmethod
    def frais(montant: int) -> int:
        return (montant * 15 + 500) // 1000 + 25

    def appeler(self, methode: str, chemin: str, donnees: dict | None = None, *, compte: str | None = None,
                cle_unique: str | None = None) -> dict:
        from app.services.stripe_api import StripeIndisponible

        donnees = donnees or {}
        self.appels.append({"methode": methode, "chemin": chemin, "donnees": donnees, "compte": compte, "cle": cle_unique})
        if self.panne:
            raise StripeIndisponible("Stripe simulé en panne")
        if cle_unique and cle_unique in self._deja:  # même demande refaite : Stripe ne la refait pas
            return self._deja[cle_unique]
        reponse = self._repondre(methode, chemin, donnees, compte)
        if cle_unique:
            self._deja[cle_unique] = reponse
        return reponse

    def _repondre(self, methode: str, chemin: str, donnees: dict, compte: str | None) -> dict:
        morceaux = chemin.strip("/").split("/")
        if chemin == "/v1/accounts" and methode == "POST":
            identifiant = self._id("acct")
            self.comptes[identifiant] = {"id": identifiant, "charges_enabled": False, "payouts_enabled": False,
                                         "details_submitted": False, **donnees}
            self.soldes[identifiant] = {"available": 0, "pending": 0}
            return self.comptes[identifiant]
        if chemin == "/v1/account_links":
            return {"url": f"https://connect.stripe.com/setup/zztest/{donnees['account']}"}
        if morceaux[:2] == ["v1", "accounts"] and methode == "GET":
            return self.comptes[morceaux[2]]
        if chemin == "/v1/customers":
            return {"id": self._id("cus")}
        if morceaux[:3] == ["v1", "checkout", "sessions"] and methode == "GET":
            return self.sessions.get(morceaux[3], {"id": morceaux[3], "status": "expired"})  # (d'un test d'avant)
        if morceaux[:3] == ["v1", "checkout", "sessions"] and morceaux[-1] == "expire":
            self.sessions[morceaux[3]]["status"] = "expired"
            return self.sessions[morceaux[3]]
        if chemin == "/v1/payment_intents" and methode == "POST":  # commission prise sur la carte du prestataire
            from app.services.stripe_api import StripeRefus

            if self.refus:
                raise StripeRefus("Stripe refuse (402) : Your card was declined.")
            self.prelevements.append({"id": self._id("pi"), "status": "succeeded", **donnees})
            return self.prelevements[-1]
        if chemin == "/v1/payment_intents":
            return {"data": [p for p in self.prelevements if p["customer"] == donnees["customer"]]}
        if chemin == "/v1/checkout/sessions":
            identifiant = self._id("cs")
            self.sessions[identifiant] = {"id": identifiant, "compte": compte, "status": "open", "payment_status": "unpaid", **donnees}
            return {"id": identifiant, "url": f"https://checkout.stripe.com/c/pay/{identifiant}"}
        if morceaux[:2] == ["v1", "payment_intents"]:
            pi = self.intents.get(morceaux[2], {"id": morceaux[2], "frais": 0, "commission": 0})  # (d'un test d'avant)
            return {"id": pi["id"], "latest_charge": {"application_fee": f"fee_{pi['id']}", "balance_transaction": {
                "fee_details": [{"type": "stripe_fee", "amount": pi["frais"]},
                                {"type": "application_fee", "amount": pi["commission"]}]}}}
        if chemin == "/v1/refunds":
            # Sans montant précisé : tout le paiement, comme le vrai Stripe
            montant = int(donnees.get("amount") or self.intents[donnees["payment_intent"]]["montant"])
            self.soldes[compte or ""]["available"] -= montant
            return {"id": self._id("re"), "amount": montant}
        if morceaux[:2] == ["v1", "application_fees"]:
            pi = self.intents.get(morceaux[2].removeprefix("fee_"), {"compte": "", "commission": 0})
            self.soldes[pi["compte"]]["available"] += pi["commission"]
            return {"id": self._id("fr")}
        if chemin == "/v1/balance":
            solde = self.soldes[compte or ""]
            return {"available": [{"amount": solde["available"], "currency": "eur"}],
                    "pending": [{"amount": solde["pending"], "currency": "eur"}]}
        if chemin == "/v1/payouts":
            self.soldes[compte or ""]["available"] -= int(donnees["amount"])
            return {"id": self._id("po"), "amount": donnees["amount"]}
        raise AssertionError(f"Appel à Stripe non prévu dans le faux Stripe : {methode} {chemin}")

    # ---------- Ce que fait le client ou Stripe, pour les tests ----------

    def payer(self, session_id: str | None = None, *, en_attente: bool = False) -> dict:
        """Le client paie sur la page de Stripe (la dernière ouverte par défaut) : l'argent arrive sur le compte du
        prestataire (moins la commission de rafals et les frais). Renvoie le message que Stripe envoie à rafals."""
        session = self.sessions[session_id or list(self.sessions)[-1]]
        montant = int(session["line_items"][0]["price_data"]["unit_amount"])
        commission = int(session["payment_intent_data"].get("application_fee_amount", 0))  # absente en gratuit
        pi = self._id("pi")
        self.intents[pi] = {"id": pi, "compte": session["compte"], "montant": montant, "commission": commission,
                            "frais": self.frais(montant)}
        self.soldes[session["compte"]]["pending" if en_attente else "available"] += montant - commission - self.frais(montant)
        session.update(status="complete", payment_status="paid", payment_intent=pi)
        return self.evenement("checkout.session.completed", {
            "id": session["id"], "payment_status": "paid", "payment_intent": pi, "metadata": session["metadata"]})

    def donner_sa_carte(self, fin: str = "4242") -> str:
        """Le prestataire donne sa carte sur la dernière page de Stripe ouverte. Renvoie le numéro de cette page."""
        session = self.sessions[list(self.sessions)[-1]]
        session["setup_intent"] = {"status": "succeeded", "payment_method": {"id": self._id("pm"), "card": {"brand": "visa", "last4": fin}}}
        return session["id"]

    def compte_verifie(self, compte: str) -> dict:
        """Stripe a vérifié l'identité et le RIB du prestataire."""
        self.comptes[compte].update(charges_enabled=True, payouts_enabled=True, details_submitted=True)
        return self.evenement("account.updated", self.comptes[compte])

    def delier(self, compte: str) -> dict:
        """Le prestataire coupe la liaison avec rafals, ou ferme son compte Stripe."""
        return self.evenement("account.application.deauthorized", {"id": "ca_zztest", "object": "application"}) | {"account": compte}

    @staticmethod
    def evenement(sorte: str, objet: dict) -> dict:
        return {"id": f"evt_zztest_{uuid4().hex[:8]}", "type": sorte, "data": {"object": objet}}

    def envoyer(self, client: TestClient, evenement: dict, *, secret: str | None = None):
        """Envoie le message à rafals comme Stripe : avec la signature calculée sur le secret partagé."""
        import hashlib
        import hmac
        import json
        import time

        corps = json.dumps(evenement).encode()
        horodatage = str(int(time.time()))
        signature = hmac.new((secret or self.SECRET).encode(), f"{horodatage}.".encode() + corps, hashlib.sha256).hexdigest()
        return client.post("/api/stripe/evenements", content=corps,
                           headers={"Stripe-Signature": f"t={horodatage},v1={signature}", "Content-Type": "application/json"})


@pytest.fixture(autouse=True)
def faux_stripe(monkeypatch: pytest.MonkeyPatch) -> FauxStripe:
    """Les tests n'appellent jamais le vrai Stripe ; les clés sont fausses (aucune vraie carte, aucun appel à internet)."""
    from app import config
    from app.services import stripe_api

    faux = FauxStripe()
    monkeypatch.setattr(config, "STRIPE_CLE_SECRETE", "sk_test_zztest")
    monkeypatch.setattr(config, "STRIPE_SECRET_WEBHOOK", FauxStripe.SECRET)
    monkeypatch.setattr(stripe_api, "appeler", faux.appeler)
    return faux


class FauxGuichet:
    """Le guichet de l'État simulé (API de l'INPI) : dépôt, signature, suivi, correction. `appels` garde chaque demande ;
    `panne = True` simule un guichet injoignable. Les méthodes du bas jouent le rôle de l'administration."""

    def __init__(self) -> None:
        self.appels: list[dict] = []
        self.panne = False
        self.dossiers: dict[str, dict] = {}

    def appeler(self, methode: str, chemin: str, donnees: dict | None = None) -> dict:
        from app.services.guichet import GuichetIndisponible

        self.appels.append({"methode": methode, "chemin": chemin, "donnees": donnees})
        if self.panne:
            raise GuichetIndisponible("guichet simulé en panne")
        morceaux = chemin.strip("/").split("/")
        if chemin == "/api/formalities" and methode == "POST":
            identifiant = str(uuid4().int % 10**9)  # unique d'un test à l'autre
            self.dossiers[identifiant] = {"id": int(identifiant), "liasseNumber": f"J{identifiant.zfill(11)}",
                                          "status": "SIGNATURE_PENDING", "content": (donnees or {}).get("content")}
            return self.dossiers[identifiant]
        if chemin == "/api/signatures":
            self.dossiers[(donnees or {})["formality"].rsplit("/", 1)[1]]["status"] = "VALIDATION_PENDING"
            return {"id": 1}
        if morceaux[:2] == ["api", "formalities"] and methode == "GET":
            return self.dossiers[morceaux[2]]
        if morceaux[:2] == ["api", "formalities"] and methode == "PUT":
            self.dossiers[morceaux[2]].update(status="SIGNATURE_PENDING", content=(donnees or {}).get("content"),
                                              regularizationObjects=[])
            return self.dossiers[morceaux[2]]
        raise AssertionError(f"Appel au guichet non prévu dans le faux guichet : {methode} {chemin}")

    # ---------- Ce que fait l'administration, pour les tests ----------

    def demander_correction(self, identifiant: str, observation: str, piece: str | None = "PJ_11") -> None:
        """Ex. « Fichier illisible » sur la carte d'identité (PJ_11)."""
        demande = {"type": "INVALID_ATTACHMENT" if piece else "ADDITIONAL_INFORMATION", "observation": observation,
                   "attachment": {"typeDocument": piece} if piece else None}
        self.dossiers[identifiant].update(status="AMENDMENT_PENDING", regularizationObjects=[demande])

    def valider(self, identifiant: str, siret: str) -> None:
        dossier = self.dossiers[identifiant]
        dossier.update(status="VALIDATED", siren=siret[:9])
        dossier["content"]["personnePhysique"]["etablissementPrincipal"]["descriptionEtablissement"]["siret"] = siret

    def rejeter(self, identifiant: str, observation: str) -> None:
        self.dossiers[identifiant].update(status="REJECTED", regularizationObjects=[{"type": "REJECT", "observation": observation}])

    def expirer(self, identifiant: str) -> None:
        self.dossiers[identifiant].update(status="EXPIRED", regularizationObjects=[])


@pytest.fixture(autouse=True)
def faux_guichet(monkeypatch: pytest.MonkeyPatch) -> FauxGuichet:
    """Les tests n'appellent jamais le vrai guichet de l'État ; les identifiants sont faux. Un test peut repasser en
    « démonstration » (aucun identifiant) : monkeypatch.setattr(config, "INPI_IDENTIFIANT", "")."""
    from app import config
    from app.services import guichet

    faux = FauxGuichet()
    monkeypatch.setattr(config, "INPI_IDENTIFIANT", "zztest")
    monkeypatch.setattr(config, "INPI_MOT_DE_PASSE", "zztest")
    monkeypatch.setattr(guichet, "appeler", faux.appeler)
    return faux


class FauxUrssaf:
    """L'URSSAF simulé : mandats, estimations, déclarations. Cotisations : 21,2 % du montant. `appels` garde chaque
    demande ; `panne = True` simule un URSSAF injoignable ; `refus = "…"` lui fait refuser la demande suivante."""

    def __init__(self) -> None:
        self.appels: list[dict] = []
        self.panne = False
        self.refus: str | None = None
        self._deja: dict[str, dict] = {}

    def appeler(self, methode: str, chemin: str, donnees: dict | None = None, *, cle_unique: str | None = None) -> dict:
        from app.services.urssaf import UrssafIndisponible, UrssafRefus

        self.appels.append({"methode": methode, "chemin": chemin, "donnees": donnees, "cle": cle_unique})
        if self.panne:
            raise UrssafIndisponible("URSSAF simulé en panne")
        if self.refus:
            raise UrssafRefus(self.refus)
        if cle_unique and cle_unique in self._deja:  # même demande refaite : pas déclarée deux fois
            return self._deja[cle_unique]
        if chemin in ("/mandats", "/mandats/annulation"):
            return {}
        if chemin in ("/estimations", "/declarations"):
            montant = sum((donnees or {})["chiffreAffaires"].values())
            reponse = {"montantCotisations": round(montant * 0.212, 2)}
            if chemin == "/declarations":
                reponse["reference"] = f"ZZTEST-{uuid4().hex[:8]}"
                if cle_unique:
                    self._deja[cle_unique] = reponse
            return reponse
        raise AssertionError(f"Appel à l'URSSAF non prévu dans le faux URSSAF : {methode} {chemin}")


@pytest.fixture(autouse=True)
def faux_urssaf(monkeypatch: pytest.MonkeyPatch) -> FauxUrssaf:
    """Les tests n'appellent jamais le vrai URSSAF ; les identifiants sont faux."""
    from app import config
    from app.services import urssaf

    faux = FauxUrssaf()
    monkeypatch.setattr(config, "URSSAF_IDENTIFIANT", "zztest")
    monkeypatch.setattr(config, "URSSAF_SECRET", "zztest")
    monkeypatch.setattr(urssaf, "appeler", faux.appeler)
    return faux
