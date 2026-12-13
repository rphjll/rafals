"""Miroir exact de la table promotion (db/schema_v58.sql, lot 18.4). Aucun calcul ici."""

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Identity, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Promotion(Base):
    __tablename__ = "promotion"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    metier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("metier.id"))
    genre: Mapped[str] = mapped_column(Text)  # pourcentage ou montant
    valeur: Mapped[int] = mapped_column(Integer)  # ex. 20 (%) ou 1000 (10,00 €)
    premiere_fois: Mapped[bool] = mapped_column(Boolean, server_default="false")
    debut_le: Mapped[date | None] = mapped_column(Date)
    fin_le: Mapped[date] = mapped_column(Date)
    utilisations_max: Mapped[int | None] = mapped_column(Integer)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    arretee_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
