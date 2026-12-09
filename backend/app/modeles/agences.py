"""Miroir exact de la table employe_agence (db/schema_v48.sql, lot 19.18). Aucun calcul ici."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class EmployeAgence(Base):
    __tablename__ = "employe_agence"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    invite_par_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    statut: Mapped[str] = mapped_column(Text, server_default="invite")
    invite_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    accepte_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
