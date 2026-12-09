"""Miroir exact de la table tache (db/schema_v51.sql, lot 20.3). Aucun calcul ici : voir services/entreprise_taches.py."""

from datetime import date, datetime, time

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Identity, Text, Time, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Tache(Base):
    __tablename__ = "tache"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    titre: Mapped[str] = mapped_column(Text)
    detail: Mapped[str | None] = mapped_column(Text)
    echeance: Mapped[date] = mapped_column(Date)
    heure: Mapped[time | None] = mapped_column(Time)
    priorite: Mapped[str] = mapped_column(Text, server_default="normale")
    faite_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    client_compte_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("compte.id"))
    # Pas de ForeignKey écrite ici : le modèle de la table prospect appartient au lot 20.2 (la base garde le lien)
    prospect_id: Mapped[int | None] = mapped_column(BigInteger)
    devis_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("devis.id"))
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
