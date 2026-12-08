-- rafals - schema_v44.sql (lot 19.15, 08/12/2026)
-- Coordonnees publiques au choix du prestataire (regle : RM-PRESTATAIRES.md § « Coordonnees publiques du prestataire » ;
-- decision de Raphael du 03/12/2026 : « rien sans son accord »). Structure choisie par Claude (plus de MLD a valider).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee (les deux cases commencent decochees pour tout le monde).
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v45.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v44.sql

BEGIN;

-- Ex. Karim coche « Afficher mon telephone », laisse « Afficher mon e-mail » decoche -> true, false :
-- sa page publique montre « 06 12 34 56 78 », pas son e-mail.
ALTER TABLE prestataire ADD COLUMN montrer_telephone boolean NOT NULL DEFAULT false;
ALTER TABLE prestataire ADD COLUMN montrer_email boolean NOT NULL DEFAULT false;
COMMENT ON COLUMN prestataire.montrer_telephone IS 'Telephone du compte affiche sur la page publique (choix du prestataire, lot 19.15).';
COMMENT ON COLUMN prestataire.montrer_email IS 'E-mail du compte affiche sur la page publique (choix du prestataire, lot 19.15).';

COMMIT;
