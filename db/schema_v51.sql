-- rafals - schema_v51.sql (lot 20.3, 08/12/2026)
-- « Mon entreprise » › « À faire » : les taches du prestataire (regles : RM-ENTREPRISE-TACHES.md).
-- Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee.
-- A executer APRES schema_v50.sql (lot 20.2) : le lien vers un prospect a besoin de la table prospect.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v52.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v51.sql

BEGIN;

-- Une tache que le prestataire se donne : un titre, un detail facultatif, un jour (et une heure facultative),
-- une priorite, et au plus UN lien : un client de rafals, un prospect ou un devis.
-- faite_le : vide tant que la tache n'est pas faite ; recochee « pas faite », elle redevient vide.
-- Si le client, le prospect ou le devis lie disparait, la tache reste et perd seulement son lien (SET NULL).
-- Ex. 1 : Paul, « Rappeler Mme Dupont pour le muret », echeance 10/12/2026, heure 9 h 00, 'urgente', client_compte_id = 41
-- Ex. 2 : Paul, « Acheter les parpaings », detail « 40 parpaings de 20 », echeance 12/12/2026, 'normale', devis_id = 7,
--         faite le 11/12/2026 a 17 h 05
CREATE TABLE tache (
  id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id   bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  titre            text        NOT NULL,
  detail           text,
  echeance         date        NOT NULL,
  heure            time,
  priorite         text        NOT NULL DEFAULT 'normale',
  faite_le         timestamptz,
  client_compte_id bigint      REFERENCES compte (id) ON DELETE SET NULL,
  prospect_id      bigint      REFERENCES prospect (id) ON DELETE SET NULL,
  devis_id         bigint      REFERENCES devis (id) ON DELETE SET NULL,
  cree_le          timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT tache_titre_longueur CHECK (char_length(btrim(titre)) BETWEEN 1 AND 120),
  CONSTRAINT tache_detail_longueur CHECK (detail IS NULL OR char_length(detail) <= 2000),
  CONSTRAINT tache_priorite_connue CHECK (priorite IN ('normale', 'urgente')),
  CONSTRAINT tache_un_seul_lien CHECK (num_nonnulls(client_compte_id, prospect_id, devis_id) <= 1)
);
CREATE INDEX tache_prestataire_id_idx ON tache (prestataire_id, faite_le, echeance);
CREATE INDEX tache_client_compte_id_idx ON tache (client_compte_id) WHERE client_compte_id IS NOT NULL;
CREATE INDEX tache_prospect_id_idx ON tache (prospect_id) WHERE prospect_id IS NOT NULL;
CREATE INDEX tache_devis_id_idx ON tache (devis_id) WHERE devis_id IS NOT NULL;
COMMENT ON TABLE tache IS 'Taches du prestataire (« Mon entreprise » › « À faire », lot 20.3) ; au plus un lien client, prospect ou devis.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
