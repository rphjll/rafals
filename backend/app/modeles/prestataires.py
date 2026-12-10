"""Miroir exact des tables commune, prestataire, metier_secondaire (db/schema_v5.sql, v7, v8, v9, v12, v13, v17, v16)
et photo_prestataire (db/schema_v24.sql), prestataire.lieu (db/schema_v25.sql), encaisse_ailleurs (db/schema_v30.sql),
formule et retour_gratuit_le (db/schema_v42.sql). Aucun calcul ici."""

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Float, ForeignKey, Identity, Integer, Text, func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.modeles.base import Base


class Commune(Base):
    __tablename__ = "commune"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    code_insee: Mapped[str] = mapped_column(Text)
    nom: Mapped[str] = mapped_column(Text)
    codes_postaux: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default="{}")
    departement: Mapped[str] = mapped_column(Text)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)


class Prestataire(Base):
    __tablename__ = "prestataire"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    compte_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compte.id"))
    metier_principal_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("metier.id"))
    commune_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("commune.id"))
    photo_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("fichier.id"))
    nom_affiche: Mapped[str] = mapped_column(Text)
    presentation: Mapped[str | None] = mapped_column(Text)
    distance_km: Mapped[int] = mapped_column(Integer)
    siret: Mapped[str | None] = mapped_column(Text)
    siret_statut: Mapped[str] = mapped_column(Text, server_default="absent")
    siret_verifie_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    statut: Mapped[str] = mapped_column(Text, server_default="actif")
    statut_change_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    metier_principal_fin_le: Mapped[date | None] = mapped_column(Date)
    metier_principal_suivant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("metier.id"))
    agenda_pas_minutes: Mapped[int] = mapped_column(Integer, server_default="15")
    agenda_pause_minutes: Mapped[int] = mapped_column(Integer, server_default="0")
    reservation_delai_min_minutes: Mapped[int] = mapped_column(Integer, server_default="120")
    reservation_delai_max_mois: Mapped[int] = mapped_column(Integer, server_default="2")
    confirmation_automatique: Mapped[bool] = mapped_column(Boolean, server_default="true")
    annulation_delai_heures: Mapped[int] = mapped_column(Integer, server_default="24")
    stripe_compte: Mapped[str | None] = mapped_column(Text)
    stripe_pret: Mapped[bool] = mapped_column(Boolean, server_default="false")
    mandat_facturation_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    facture_tva: Mapped[bool] = mapped_column(Boolean, server_default="false")
    # Société ou auto-entreprise (schema_v53) : « individuelle », « societe », « inconnue », vide = pas encore demandé
    forme_entreprise: Mapped[str | None] = mapped_column(Text)
    tva_choisie_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # réponse d'une société sur la TVA
    # schema_v55 : case « J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers. » (SIRET vérifié)
    qualification_attestee_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    declaration_periodicite: Mapped[str | None] = mapped_column(Text)
    rendez_vous_bloque_autres_metiers: Mapped[bool] = mapped_column(Boolean, server_default="true")
    activite_occasionnelle_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # schema_v26
    # Alertes des nouvelles demandes (schema_v27, RM-ALERTES)
    alerte_mail: Mapped[str] = mapped_column(Text, server_default="chaque_demande")
    demandes_vues_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    alertes_mail_jour: Mapped[date | None] = mapped_column(Date)
    alertes_mail_nombre: Mapped[int] = mapped_column(Integer, server_default="0")
    resume_envoye_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lieu: Mapped[str] = mapped_column(Text, server_default="chez_client")
    # Ma carte de visite (schema_v33) : couleur parmi 6 toutes prêtes, petite phrase de 40 caractères au plus
    carte_couleur: Mapped[str] = mapped_column(Text, server_default="vert")
    carte_phrase: Mapped[str | None] = mapped_column(Text)
    metier_principal_prix_centimes: Mapped[int | None] = mapped_column(Integer)  # schema_v35
    # rafals gratuit ou prémium (schema_v42, RM-PAIEMENTS N15)
    formule: Mapped[str] = mapped_column(Text, server_default="gratuit")
    retour_gratuit_le: Mapped[date | None] = mapped_column(Date)
    # Coordonnées sur la page publique, au choix du prestataire (schema_v44, lot 19.15)
    montrer_telephone: Mapped[bool] = mapped_column(Boolean, server_default="false")
    montrer_email: Mapped[bool] = mapped_column(Boolean, server_default="false")


class MetierSecondaire(Base):
    __tablename__ = "metier_secondaire"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    metier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("metier.id"))
    fin_le: Mapped[date | None] = mapped_column(Date)
    prix_centimes: Mapped[int | None] = mapped_column(Integer)  # schema_v35


class PhotoPrestataire(Base):
    __tablename__ = "photo_prestataire"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    fichier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("fichier.id"))
    ordre: Mapped[int] = mapped_column(Integer)


class AlerteCoupee(Base):
    """« Ne pas me prévenir » pour un métier (schema_v27). Pas de ligne = prévenu."""

    __tablename__ = "alerte_coupee"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    metier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("metier.id"))
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EncaisseAilleurs(Base):
    """Un montant encaissé en dehors de rafals, ajouté à la barre de TVA de « Mon activité » (schema_v30)."""

    __tablename__ = "encaisse_ailleurs"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prestataire_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("prestataire.id"))
    montant_centimes: Mapped[int] = mapped_column(Integer)
    encaisse_le: Mapped[date] = mapped_column(Date)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
