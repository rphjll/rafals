-- rafals - schema_v41.sql (lot 19.10, 08/12/2026)
-- Avis : reponses en fils, comme sur un reseau social (decisions de Raphael du 03/12/2026 et du 08/12/2026 : sans limite
-- de profondeur). Structure choisie par Claude (decision de Raphael du 04/12/2026 : plus de MLD a valider) ; regles : RM-AVIS.md.
-- Ajouts seulement : rien n'est supprime ni modifie. Les anciennes reponses uniques (avis.reponse, avis_client.reponse)
-- sont RECOPIEES dans la nouvelle table ; les anciennes colonnes restent telles quelles (historique, plus lues par le code).
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v42.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user), apres une copie de securite :
--   docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > db-sync/avant-schema_v41.sql
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v41.sql

BEGIN;

-- Une reponse sous un avis : sur un prestataire (avis_id) OU sur un client (avis_client_id), jamais les deux.
-- parent_id vide = reponse directe a l'avis ; rempli = reponse a une autre reponse (fil sans limite de profondeur).
-- Ex. avis de Thomas B. sur Karim -> Karim repond (parent vide) -> Thomas repond a Karim (parent = la reponse de Karim).
CREATE TABLE reponse_avis (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  avis_id        bigint      REFERENCES avis (id) ON DELETE RESTRICT,
  avis_client_id bigint      REFERENCES avis_client (id) ON DELETE RESTRICT,
  parent_id      bigint      REFERENCES reponse_avis (id) ON DELETE RESTRICT,
  auteur_id      bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  texte          text        NOT NULL,
  cree_le        timestamptz NOT NULL DEFAULT now(),
  modifie_le     timestamptz NOT NULL DEFAULT now(),
  supprime_le    timestamptz,
  CONSTRAINT reponse_avis_un_seul_avis CHECK ((avis_id IS NULL) <> (avis_client_id IS NULL)),
  CONSTRAINT reponse_avis_pas_sa_propre_reponse CHECK (parent_id IS NULL OR parent_id <> id)
);
CREATE INDEX reponse_avis_avis_id_idx ON reponse_avis (avis_id);
CREATE INDEX reponse_avis_avis_client_id_idx ON reponse_avis (avis_client_id);
CREATE INDEX reponse_avis_parent_id_idx ON reponse_avis (parent_id);
CREATE INDEX reponse_avis_auteur_id_idx ON reponse_avis (auteur_id);
COMMENT ON TABLE reponse_avis IS 'Reponses en fils sous un avis (lot 19.10) : tout compte verifie peut repondre ; supprimee = « Reponse supprimee » si elle a des reponses.';

-- Recopie des reponses uniques d'avant (une par avis au plus) : meme texte, meme date, meme auteur.
INSERT INTO reponse_avis (avis_id, auteur_id, texte, cree_le, modifie_le)
SELECT a.id, p.compte_id, a.reponse, COALESCE(a.repondu_le, a.cree_le), COALESCE(a.repondu_le, a.cree_le)
FROM avis a JOIN prestataire p ON p.id = a.prestataire_id
WHERE a.reponse IS NOT NULL;

INSERT INTO reponse_avis (avis_client_id, auteur_id, texte, cree_le, modifie_le)
SELECT a.id, a.client_id, a.reponse, COALESCE(a.repondu_le, a.cree_le), COALESCE(a.repondu_le, a.cree_le)
FROM avis_client a
WHERE a.reponse IS NOT NULL;

COMMENT ON COLUMN avis.reponse IS 'Ancienne reponse unique (avant le lot 19.10), recopiee dans reponse_avis ; plus lue par le code.';
COMMENT ON COLUMN avis_client.reponse IS 'Ancienne reponse unique (avant le lot 19.10), recopiee dans reponse_avis ; plus lue par le code.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
