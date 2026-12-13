-- rafals - schema_v62.sql (hors lot, 13/12/2026)
-- Liaison des comptes Stripe : chaque paiement garde le compte Stripe qui a recu l'argent. Si le prestataire se delie puis
-- relie un autre compte, un remboursement ou un versement part toujours du bon compte. Regles : RM-PAIEMENTS.md N17.
-- Ajout seulement : aucune donnee existante n'est modifiee (la rubrique reste vide pour les paiements d'avant).
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v63.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v62.sql

BEGIN;

ALTER TABLE paiement ADD COLUMN stripe_compte text;
COMMENT ON COLUMN paiement.stripe_compte IS 'Compte Stripe du prestataire qui recoit ce paiement (acct_...). Vide avant le 13/12/2026 : celui de sa fiche.';

COMMIT;
