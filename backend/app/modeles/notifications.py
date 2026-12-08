"""Miroir exact des tables notification (db/schema_v45.sql, lot 19.3) et communication (db/schema_v46.sql, lot 19.4).
Aucun calcul ici."""

from datetime import datetime

from sqlalchemy import ARRAY, BigInteger, DateTime, ForeignKey, Identity, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Notification(Base):
    """Ex. Marie : « Rendez-vous annulé », « Votre rendez-vous Coupe femme du mardi 15/12… », lien « /mon-agenda »."""

    __tablename__ = "notification"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    titre: Mapped[str] = mapped_column(Text)
    texte: Mapped[str] = mapped_column(Text)
    lien: Mapped[str | None] = mapped_column(Text)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    lue_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Communication(Base):
    """Un message de l'administrateur. Ex. « prestataires », « les_deux », « Nouvelle fonction : les réductions »,
    412 envoyés, 3 échecs. comptes_ids rempli seulement pour « un » ou « plusieurs »."""

    __tablename__ = "communication"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    auteur_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    destinataires: Mapped[str] = mapped_column(Text)
    comptes_ids: Mapped[list[int] | None] = mapped_column(ARRAY(BigInteger))
    canal: Mapped[str] = mapped_column(Text)
    titre: Mapped[str] = mapped_column(Text)
    texte: Mapped[str] = mapped_column(Text)
    envoyes: Mapped[int] = mapped_column(Integer, server_default="0")
    echecs: Mapped[int] = mapped_column(Integer, server_default="0")
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
