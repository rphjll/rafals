"""Miroir exact des tables prospect et note_echange (db/schema_v50.sql, lot 20.2). Aucun calcul ici."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Prospect(Base):
    __tablename__ = "prospect"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    nom: Mapped[str] = mapped_column(Text)
    telephone: Mapped[str | None] = mapped_column(Text)
    email: Mapped[str | None] = mapped_column(Text)
    ville: Mapped[str | None] = mapped_column(Text)
    etat: Mapped[str] = mapped_column(Text, server_default="a_contacter")
    source: Mapped[str | None] = mapped_column(Text)
    client_compte_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("compte.id"))
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    modifie_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class NoteEchange(Base):
    __tablename__ = "note_echange"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    prospect_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("prospect.id"))
    client_compte_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("compte.id"))
    texte: Mapped[str] = mapped_column(Text)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
