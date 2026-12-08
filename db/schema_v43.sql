-- rafals - schema_v43.sql (lot 19.13, 08/12/2026)
-- Moderation par l'IA qui peut suspendre un compte : « En attente de verification », puis decision d'un administrateur
-- (regles : RM-IA.md § 2.1). Structure choisie par Claude (decision de Raphael du 04/12/2026 : plus de MLD a valider).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v44.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v43.sql

BEGIN;

-- Suspension d'un compte. Vide = compte normal.
-- 'verification' : suspendu par l'IA, en attente de la decision d'un administrateur.
-- 'confirmee'    : l'administrateur a confirme ; le compte reste suspendu.
-- Ex. Marc ecrit « je sais ou tu habites » a Karim le 08/12 a 21 h -> 'verification', 2026-12-08 21:00, 'Menace dans un message'.
ALTER TABLE compte ADD COLUMN suspension text;
ALTER TABLE compte ADD COLUMN suspension_le timestamptz;
ALTER TABLE compte ADD COLUMN suspension_motif text;
ALTER TABLE compte ADD CONSTRAINT compte_suspension_connue CHECK (suspension IN ('verification', 'confirmee'));
ALTER TABLE compte ADD CONSTRAINT compte_suspension_complete
  CHECK ((suspension IS NULL) = (suspension_le IS NULL) AND (suspension IS NULL) = (suspension_motif IS NULL));
COMMENT ON COLUMN compte.suspension IS 'verification (suspendu par l''IA, a verifier) ou confirmee (par un administrateur) ; vide = normal. RM-IA § 2.1.';

-- Textes refuses par le filtre (mots interdits ou IA), gardes pour compter la recidive et pour que l'administrateur
-- lise ce qui a ete ecrit avant de decider. Effaces des que l'administrateur a decide, et apres 24 h s'ils n'ont
-- mene a rien. Ex. Marc, « Votre message », « je sais ou tu habites », grave = vrai.
CREATE TABLE refus_texte (
  id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  compte_id bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  quoi      text        NOT NULL,
  texte     text        NOT NULL,
  grave     boolean     NOT NULL DEFAULT false,
  cree_le   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX refus_texte_compte_id_idx ON refus_texte (compte_id, cree_le);
COMMENT ON TABLE refus_texte IS 'Textes refuses pour injure ou menace (lot 19.13) : 3 en 24 h ou 1 menace = compte en attente de verification.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
