"""Envoi des mails. Sur le PC, ils arrivent dans Mailpit (http://localhost:8025) ; en ligne, ils partiront par Brevo
(.doc/technique/HEBERGEMENT.md § « Envoi des mails en ligne »)."""

import logging
import smtplib
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from email.message import EmailMessage

from app import config

journal_serveur = logging.getLogger("rafals")
_panne_toleree: ContextVar[bool] = ContextVar("panne_toleree", default=False)

DOMAINES_DE_TEST = ("example.com", "example.org", "example.net")


def est_adresse_de_test(adresse: str) -> bool:
    """zztest.julie@example.com : oui ; julie.martin@gmail.com : non."""
    domaine = adresse.rsplit("@", 1)[-1].strip().lower()
    return any(domaine == d or domaine.endswith("." + d) for d in DOMAINES_DE_TEST)


@contextmanager
def sans_bloquer() -> Iterator[None]:
    """Pendant ce travail, un mail qui ne part pas est noté dans le journal du serveur et n'arrête rien. Pour l'argent :
    ex. Paul a payé 50 €, le service de mails est en panne → son paiement et sa facture sont gardés quand même."""
    avant = _panne_toleree.set(True)
    try:
        yield
    finally:
        _panne_toleree.reset(avant)


def envoyer_mail(destinataire: str, sujet: str, texte: str) -> None:
    if destinataire.startswith("compte-ferme-"):  # adresse inventée à la fermeture d'un compte : rien à envoyer
        return
    try:
        _envoyer(destinataire, sujet, texte)
    except (OSError, smtplib.SMTPException):
        if not _panne_toleree.get():
            raise
        journal_serveur.exception("Mail non envoyé : %s", sujet)


def _envoyer(destinataire: str, sujet: str, texte: str) -> None:
    message = EmailMessage()
    message["From"] = config.MAIL_EXPEDITEUR
    message["To"] = destinataire
    message["Subject"] = sujet
    message.set_content(texte)
    if config.SMTP_UTILISATEUR and est_adresse_de_test(destinataire):
        # Brevo branché, mais adresse de test : le mail reste sur le PC, dans Mailpit
        with smtplib.SMTP(config.MAILPIT_HOTE, config.MAILPIT_PORT, timeout=10) as serveur:
            serveur.send_message(message)
        return
    with smtplib.SMTP(config.SMTP_HOTE, config.SMTP_PORT, timeout=10) as serveur:
        # Un vrai service d'envoi (Brevo) demande de se connecter, sur une liaison chiffrée ; Mailpit, non
        if config.SMTP_UTILISATEUR:
            serveur.starttls()
            serveur.login(config.SMTP_UTILISATEUR, config.SMTP_MOT_DE_PASSE)
        serveur.send_message(message)
