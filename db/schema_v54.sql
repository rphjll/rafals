-- rafals - schema_v54.sql (hors lot, 10/12/2026)
-- Tous les metiers ouverts sans SIRET (idee de Raphael du 09-10/12/2026, « B » pour les diplomes, « oui construit le »).
-- Regles : RM-METIERS-SANS-SIRET.md. Structure choisie par Claude.
-- Ajouts seulement. Les metiers existants recoivent leur acces par le chargeur (scripts/charger_metiers.py, d'apres
-- backend/app/donnees/metiers.json), lance juste apres ce fichier ; copie de securite : db-sync/avant-schema_v54-metier.sql.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v55.sql (ou le numero libre suivant).
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v54.sql

BEGIN;

-- Ce qu'un prestataire SANS SIRET verifie peut faire de ce metier :
--   'libre'          : il l'exerce (ex. Promeneur de chiens)
--   'petits_travaux' : il l'exerce, montre « Plombier (petits depannages) · Non pro » (texte dans precision_non_pro)
--   'diplome'        : cadenas tant qu'il n'a pas atteste un diplome (ex. Coiffeur, Infirmier)
ALTER TABLE metier ADD COLUMN acces_sans_siret text NOT NULL DEFAULT 'diplome'
    CHECK (acces_sans_siret IN ('libre', 'petits_travaux', 'diplome'));
ALTER TABLE metier ADD COLUMN precision_non_pro text;

-- Un diplome atteste sur l'honneur par un prestataire sans SIRET, pour un de ses metiers « diplome ».
-- Pas de verification par l'administrateur (decision de Raphael du 10/12/2026, choix B) : la photo est gardee.
-- retire_le : rempli au 3e signalement « faux diplome » de 3 clients differents (le cadenas revient), ou s'il le retire.
-- Ex. 1 : Sarah (prestataire 52), Coiffeur / Coiffeuse, photo de son CAP (fichier 310), atteste le 10/12/2026.
-- Ex. 2 : Tom (prestataire 60), Coach sportif, atteste le 02/12/2026, retire le 09/12/2026 apres 3 signalements.
CREATE TABLE diplome (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  metier_id      bigint      NOT NULL REFERENCES metier (id) ON DELETE RESTRICT,
  fichier_id     bigint      NOT NULL REFERENCES fichier (id) ON DELETE RESTRICT,
  atteste_le     timestamptz NOT NULL DEFAULT now(),
  retire_le      timestamptz
);
CREATE UNIQUE INDEX diplome_un_en_cours_idx ON diplome (prestataire_id, metier_id) WHERE retire_le IS NULL;
CREATE INDEX diplome_metier_id_idx ON diplome (metier_id);
CREATE INDEX diplome_fichier_id_idx ON diplome (fichier_id);
COMMENT ON TABLE diplome IS 'Diplome atteste sur l''honneur par un prestataire sans SIRET (RM-METIERS-SANS-SIRET.md, 10/12/2026).';

-- « Signaler un faux diplome », par un client qui a eu un rendez-vous avec ce prestataire ; un seul par client et par diplome.
-- Ex. : Marie (compte 41) signale le diplome 7 le 11/12/2026.
CREATE TABLE signalement_diplome (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  diplome_id bigint      NOT NULL REFERENCES diplome (id) ON DELETE RESTRICT,
  compte_id  bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  cree_le    timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT signalement_diplome_un_par_client UNIQUE (diplome_id, compte_id)
);
CREATE INDEX signalement_diplome_compte_id_idx ON signalement_diplome (compte_id);

-- La case cochee par le client avant un rendez-vous avec un prestataire sans SIRET : « J'ai compris que … n'est pas un
-- professionnel… ». Vide pour un professionnel. Ex. rendez-vous 812, Marie a coche le 10/12/2026 a 18 h 04.
ALTER TABLE rendez_vous ADD COLUMN risques_acceptes_le timestamptz;

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
