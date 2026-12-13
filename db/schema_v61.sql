-- rafals - schema_v61.sql (hors lot, 13/12/2026)
-- Paiement par carte : rafals garde le numero de la page de paiement de Stripe, pour demander a Stripe si le client a
-- paye AVANT d'annuler sa reservation (message de Stripe en retard ou perdu). Regles : RM-PAIEMENTS.md « Simulation ».
-- Ajout seulement : aucune donnee existante n'est modifiee (la rubrique reste vide pour les paiements d'avant).
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v62.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v61.sql

BEGIN;

ALTER TABLE paiement ADD COLUMN stripe_page text;
COMMENT ON COLUMN paiement.stripe_page IS 'Derniere page de paiement ouverte chez Stripe (cs_...). Vide avant le 13/12/2026.';

COMMIT;
