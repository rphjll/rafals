"""Miroir exact des tables compte, session, jeton_mail, appareil_reconnu, code_connexion (db/schema_v2.sql, v3, v6, v32, v39, v40, v43), refus_texte (v43).
Aucun calcul ici."""

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Identity, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Compte(Base):
    __tablename__ = "compte"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    email: Mapped[str] = mapped_column(Text)
    mot_de_passe_hache: Mapped[str] = mapped_column(Text)
    prenom: Mapped[str] = mapped_column(Text)
    nom: Mapped[str] = mapped_column(Text)
    telephone: Mapped[str | None] = mapped_column(Text)  # facultatif dans la base depuis schema_v6 (effacé à la fermeture)
    date_naissance: Mapped[date | None] = mapped_column(Date)  # idem
    email_verifie_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    echecs_connexion: Mapped[int] = mapped_column(Integer, server_default="0")
    bloque_jusqu_au: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    derniere_connexion_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    est_administrateur: Mapped[bool] = mapped_column(Boolean, server_default="false")  # schema_v3
    ferme_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # schema_v6
    avis_recus_vus_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # schema_v27
    inactivite_prevenue_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # schema_v6
    # Les 3 cases de « Paramètres », pour tous ses abonnements (schema_v32)
    abo_notif_creneau: Mapped[bool] = mapped_column(Boolean, server_default="true")
    abo_notif_nouveaute: Mapped[bool] = mapped_column(Boolean, server_default="true")
    abo_notif_retour: Mapped[bool] = mapped_column(Boolean, server_default="true")
    double_authentification: Mapped[bool] = mapped_column(Boolean, server_default="true")  # schema_v39
    email_secours: Mapped[str | None] = mapped_column(Text)  # schema_v40, confirmée par lien
    # schema_v43 (lot 19.13) : "verification" (suspendu par l'IA) ou "confirmee" (par un administrateur) ; vide = normal
    suspension: Mapped[str | None] = mapped_column(Text)
    suspension_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    suspension_motif: Mapped[str | None] = mapped_column(Text)
    agence_active_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("prestataire.id"))  # schema_v48 (lot 19.18)


class SessionConnexion(Base):
    """Table « session » (nommée ainsi en Python pour ne pas se confondre avec la session SQLAlchemy)."""

    __tablename__ = "session"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    jeton_hache: Mapped[str] = mapped_column(Text)
    appareil: Mapped[str | None] = mapped_column(Text)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expire_le: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fermee_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class JetonMail(Base):
    __tablename__ = "jeton_mail"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    usage: Mapped[str] = mapped_column(Text)
    jeton_hache: Mapped[str] = mapped_column(Text)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expire_le: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    utilise_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    nouvel_email: Mapped[str | None] = mapped_column(Text)  # schema_v39, seulement pour « changer_email »


class AppareilReconnu(Base):
    """schema_v39 : navigateur déjà connecté à ce compte (cookie rafals_appareil)."""

    __tablename__ = "appareil_reconnu"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    jeton_hache: Mapped[str] = mapped_column(Text)
    appareil: Mapped[str | None] = mapped_column(Text)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    vu_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CodeConnexion(Base):
    """schema_v39 : code à 6 chiffres envoyé par e-mail sur un appareil nouveau."""

    __tablename__ = "code_connexion"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    jeton_hache: Mapped[str] = mapped_column(Text)
    code_hache: Mapped[str] = mapped_column(Text)
    appareil: Mapped[str | None] = mapped_column(Text)
    essais: Mapped[int] = mapped_column(Integer, server_default="0")
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expire_le: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    utilise_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RefusTexte(Base):
    """Un texte refusé par le filtre (schema_v43). Ex. Marc, « Votre message », « je sais où tu habites », grave."""

    __tablename__ = "refus_texte"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    quoi: Mapped[str] = mapped_column(Text)
    texte: Mapped[str] = mapped_column(Text)
    grave: Mapped[bool] = mapped_column(Boolean, server_default="false")
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
