-- rafals - schema_v46.sql (lot 19.4, 08/12/2026)
-- Communications de l'administrateur (regles : RM-NOTIFICATIONS.md § 4 ; decisions de Raphael du 03/12/2026).
-- Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v47.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v46.sql

BEGIN;

-- Un message de l'administrateur, envoye tout de suite. Les notifications creees vont dans la table notification ;
-- ici reste l'historique : a qui, par quel canal, quoi, et le resultat technique (envoyes, echecs).
-- Ex. 03/12/2026, Raphael, 'prestataires', 'les_deux', « Nouvelle fonction : les reductions », 412 envoyes, 3 echecs.
-- Ex. 'plusieurs', comptes_ids {41,42}, 'notification', « Maintenance dimanche 8 h - 9 h », 2 envoyes, 0 echec.
CREATE TABLE communication (
  id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  auteur_id    bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  destinataires text       NOT NULL,
  comptes_ids  bigint[],
  canal        text        NOT NULL,
  titre        text        NOT NULL,
  texte        text        NOT NULL,
  envoyes      integer     NOT NULL DEFAULT 0,
  echecs       integer     NOT NULL DEFAULT 0,
  cree_le      timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT communication_destinataires_connus CHECK (destinataires IN ('un', 'plusieurs', 'clients', 'prestataires')),
  CONSTRAINT communication_canal_connu CHECK (canal IN ('notification', 'email', 'les_deux')),
  CONSTRAINT communication_liste_si_choisis CHECK ((destinataires IN ('un', 'plusieurs')) = (comptes_ids IS NOT NULL))
);
CREATE INDEX communication_auteur_id_idx ON communication (auteur_id);
COMMENT ON TABLE communication IS 'Historique des messages de l''administrateur aux utilisateurs (lot 19.4) ; on ne peut pas y repondre.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
