"""Miroir exact de la table document_pro (db/schema_v52.sql, lot 20.4). Aucun calcul ici.
prospect_id et tache_id sont des clés étrangères dans la base (tables prospect et tache des lots 20.2 et 20.3) ;
elles ne sont pas déclarées ici pour que ce modèle ne dépende pas de ceux des autres onglets."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class DocumentPro(Base):
    __tablename__ = "document_pro"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    nom: Mapped[str] = mapped_column(Text)
    dossier: Mapped[str] = mapped_column(Text)
    cle_stockage: Mapped[str] = mapped_column(Text)
    type_mime: Mapped[str] = mapped_column(Text)
    taille_octets: Mapped[int] = mapped_column(BigInteger)
    client_compte_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("compte.id"))
    prospect_id: Mapped[int | None] = mapped_column(BigInteger)
    tache_id: Mapped[int | None] = mapped_column(BigInteger)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
