"""Envoi des mails. Sur le PC, ils arrivent dans Mailpit (http://localhost:8025) ; en ligne, ils partiront par Brevo
(.doc/technique/HEBERGEMENT.md § « Envoi des mails en ligne »)."""

import smtplib
from email.message import EmailMessage

from app import config

DOMAINES_DE_TEST = ("example.com", "example.org", "example.net")


def est_adresse_de_test(adresse: str) -> bool:
    """zztest.julie@example.com : oui ; julie.martin@gmail.com : non."""
    domaine = adresse.rsplit("@", 1)[-1].strip().lower()
    return any(domaine == d or domaine.endswith("." + d) for d in DOMAINES_DE_TEST)


def envoyer_mail(destinataire: str, sujet: str, texte: str) -> None:
    if destinataire.startswith("compte-ferme-"):  # adresse inventée à la fermeture d'un compte : rien à envoyer
        return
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
