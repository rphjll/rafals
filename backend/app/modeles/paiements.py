"""Miroir exact des tables paiement (db/schema_v12.sql, v13, v59, v61, v62), commission_directe (v59), carte_commission et prelevement_commission (v60). Aucun calcul ici."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Paiement(Base):
    __tablename__ = "paiement"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    rendez_vous_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("rendez_vous.id"))
    devis_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("devis.id"))
    sorte: Mapped[str] = mapped_column(Text, server_default="rendez_vous")
    montant_centimes: Mapped[int] = mapped_column(Integer)
    commission_centimes: Mapped[int] = mapped_column(Integer)
    commission_directe_centimes: Mapped[int] = mapped_column(Integer, server_default="0")  # schema_v59
    statut: Mapped[str] = mapped_column(Text, server_default="a_payer")
    stripe_paiement: Mapped[str | None] = mapped_column(Text)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    paye_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    frais_stripe_centimes: Mapped[int | None] = mapped_column(Integer)
    verse_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    stripe_versement: Mapped[str | None] = mapped_column(Text)
    rembourse_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rembourse_centimes: Mapped[int | None] = mapped_column(Integer)
    stripe_remboursement: Mapped[str | None] = mapped_column(Text)
    stripe_page: Mapped[str | None] = mapped_column(Text)  # schema_v61
    stripe_compte: Mapped[str | None] = mapped_column(Text)  # schema_v62


class CommissionDirecte(Base):
    __tablename__ = "commission_directe"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    rendez_vous_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("rendez_vous.id"))
    devis_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("devis.id"))
    montant_centimes: Mapped[int] = mapped_column(Integer)
    commission_centimes: Mapped[int] = mapped_column(Integer)
    due_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CarteCommission(Base):
    __tablename__ = "carte_commission"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    stripe_client: Mapped[str] = mapped_column(Text)
    stripe_carte: Mapped[str | None] = mapped_column(Text)
    libelle: Mapped[str | None] = mapped_column(Text)
    enregistree_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    refusee_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PrelevementCommission(Base):
    __tablename__ = "prelevement_commission"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    montant_centimes: Mapped[int] = mapped_column(Integer)
    statut: Mapped[str] = mapped_column(Text, server_default="en_cours")
    stripe_carte: Mapped[str] = mapped_column(Text)
    stripe_paiement: Mapped[str | None] = mapped_column(Text)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    regle_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
