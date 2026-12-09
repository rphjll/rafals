-- rafals - schema_v48.sql (lot 19.18, 08/12/2026)
-- Entreprises a plusieurs agences et leurs employes (regles : RM-PRESTATAIRES.md « Lot 19.18 »).
-- Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Aucune ligne n'est modifiee ni effacee : deux contraintes d'unicite deviennent de simples index, et des ajouts.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v49.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v48.sql

BEGIN;

-- 1. Un compte peut avoir plusieurs fiches de prestataire : une par agence (chacune son SIRET, sa page, ses avis,
--    son agenda). Ex. Lea : « Coiffure Lea Pessac » (prestataire 12) et « Coiffure Lea Talence » (prestataire 57).
ALTER TABLE prestataire DROP CONSTRAINT prestataire_un_par_compte;
CREATE INDEX prestataire_compte_id_idx ON prestataire (compte_id);

-- 2. Un compte Stripe peut etre commun a plusieurs agences (choix de l'entreprise).
ALTER TABLE prestataire DROP CONSTRAINT prestataire_stripe_compte_unique;
CREATE INDEX prestataire_stripe_compte_idx ON prestataire (stripe_compte);

-- 3. L'agence que le responsable gere en ce moment (« Je gere : Talence »). Vide = sa premiere agence.
ALTER TABLE compte ADD COLUMN agence_active_id bigint REFERENCES prestataire (id) ON DELETE SET NULL;

-- 4. Employes d'une agence : un compte rafals invite par le responsable, qui accepte.
-- Ex. 1 : Sarah (compte 88) invitee a « Coiffure Lea Talence » (57) le 08/12/2026, statut 'invite'.
-- Ex. 2 : la meme, apres [Accepter] : statut 'actif', accepte_le 09/12/2026.
CREATE TABLE employe_agence (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id bigint      NOT NULL REFERENCES prestataire (id) ON DELETE CASCADE,
  compte_id      bigint      NOT NULL REFERENCES compte (id) ON DELETE CASCADE,
  invite_par_id  bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  statut         text        NOT NULL DEFAULT 'invite',
  invite_le      timestamptz NOT NULL DEFAULT now(),
  accepte_le     timestamptz,
  CONSTRAINT employe_agence_statut_connu CHECK (statut IN ('invite', 'actif')),
  CONSTRAINT employe_agence_accepte_si_actif CHECK ((statut = 'actif') = (accepte_le IS NOT NULL)),
  CONSTRAINT employe_agence_une_fois UNIQUE (prestataire_id, compte_id)
);
CREATE INDEX employe_agence_compte_id_idx ON employe_agence (compte_id);
CREATE INDEX employe_agence_invite_par_id_idx ON employe_agence (invite_par_id);
COMMENT ON TABLE employe_agence IS 'Employes d''une agence (lot 19.18) : voient l''agenda de l''agence et y ferment des creneaux.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
