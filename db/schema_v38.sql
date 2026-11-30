-- rafals - schema_v38.sql (hors lot, 26/11/2026)
-- Supprimer un message envoye : clic droit (ordinateur) ou appui long (telephone) > Supprimer.
-- Traduction du MLD valide par Raphael le 26/11/2026 (« oui » ; .doc/mld/MLD-supprimer-message.html).
-- Rien n'est supprime, aucune ligne n'est modifiee. Ne jamais modifier ce fichier une fois execute : une correction = schema_v39.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v38.sql

BEGIN;

-- Vide = message visible ; rempli = supprime par son auteur a ce moment-la.
-- Le texte et les photos restent dans la base, caches : seul l'administrateur les lit, et seulement si la conversation est signalee.
ALTER TABLE message ADD COLUMN supprime_le timestamptz;

COMMENT ON COLUMN message.supprime_le IS 'Vide = visible ; rempli = supprime par son auteur (les deux voient « Message supprime » ; texte garde pour un signalement).';

COMMIT;
