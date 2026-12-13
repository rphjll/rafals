-- rafals - schema_v56.sql (lot 18.3, 11/12/2026)
-- Retirer « Location materiel de fete / Photobooth » du catalogue (erreur : rafals ne fait ni location ni vente d'objets).
-- Decision de Raphael du 30/11/2026, retrait demande le 11/12/2026 (« Fais le 18.3 »). Regles : RM-METIERS.md.
-- Le metier est DESACTIVE, pas efface : il n'apparait plus nulle part (recherche, catalogue, creation de profil).
-- Comptage du 11/12/2026 sur rafals_db : 0 prestataire, 0 metier secondaire, 0 demande, 0 demande de devis,
-- 0 horaire, 0 ouverture, 0 dossier de creation. Copie de securite : db-sync/avant-schema_v56-metier.sql.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v57.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v56.sql

BEGIN;
UPDATE metier SET est_active = false WHERE code = 'location-fete';
COMMIT;
