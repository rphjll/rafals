-- schema_v55 (10/12/2026) : case « J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers. »
-- Pour un prestataire avec SIRET vérifié qui exerce un métier qui demande un SIRET (choix C de Raphael, RM-METIERS-SANS-SIRET.md).
-- Ajout seulement : aucune donnée existante n'est modifiée.
BEGIN;
ALTER TABLE prestataire ADD COLUMN qualification_attestee_le timestamptz;
COMMENT ON COLUMN prestataire.qualification_attestee_le IS
  'Date où le prestataire (SIRET vérifié) a coché « J''ai le diplôme ou l''expérience qu''il faut pour faire mes métiers. »';
COMMIT;
