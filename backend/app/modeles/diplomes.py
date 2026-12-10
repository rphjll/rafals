"""Miroir exact des tables diplome et signalement_diplome (db/schema_v54.sql). Aucun calcul ici."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Diplome(Base):
    __tablename__ = "diplome"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    metier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("metier.id"))
    fichier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("fichier.id"))
    atteste_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    retire_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SignalementDiplome(Base):
    __tablename__ = "signalement_diplome"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    diplome_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("diplome.id"))
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
