-- rafals - schema_v42.sql (hors lot, 08/12/2026)
-- rafals gratuit et rafals premium : chaque prestataire choisit sa formule (decision de Raphael du 08/12/2026, choix A ;
-- regles : RM-PAIEMENTS.md § N15). Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Ajouts seulement, sauf une mise a jour : les prestataires deja inscrits passent en premium, pour que rien ne
-- disparaisse de leurs ecrans (un nouveau prestataire commence en gratuit). Aucune ligne n'est effacee.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v43.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user), apres une copie de securite :
--   docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > db-sync/avant-schema_v42.sql
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v42.sql

BEGIN;

-- Formule du prestataire. Ex. Lea vient de s'inscrire : 'gratuit'. Karim a choisi le premium : 'premium'.
ALTER TABLE prestataire ADD COLUMN formule text NOT NULL DEFAULT 'gratuit';
ALTER TABLE prestataire ADD CONSTRAINT prestataire_formule_connue CHECK (formule IN ('gratuit', 'premium'));
COMMENT ON COLUMN prestataire.formule IS 'gratuit (aucune commission) ou premium (tout, avec la commission mensuelle) ; RM-PAIEMENTS N15.';

-- Retour au gratuit demande : il compte le 1er du mois suivant. Ex. Karim le demande le 20/04 -> 2027-05-01.
-- Vide = aucun changement prevu. Seulement pour un prestataire encore en premium.
ALTER TABLE prestataire ADD COLUMN retour_gratuit_le date;
ALTER TABLE prestataire ADD CONSTRAINT prestataire_retour_gratuit_si_premium
  CHECK (retour_gratuit_le IS NULL OR formule = 'premium');
COMMENT ON COLUMN prestataire.retour_gratuit_le IS 'Date (1er du mois) a laquelle ce prestataire premium repasse en gratuit ; vide = aucun changement.';

-- Les prestataires deja inscrits gardent tout ce qu'ils avaient.
UPDATE prestataire SET formule = 'premium';

COMMIT;
