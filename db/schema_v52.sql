-- rafals - schema_v52.sql (lot 20.4, 08/12/2026)
-- « Mon entreprise » > Documents : les fichiers que le prestataire depose lui-meme (regles : RM-ENTREPRISE-DOCUMENTS.md).
-- Ses devis et factures produits par rafals ne sont PAS recopies ici : ils sont lus dans leurs propres tables.
-- Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee.
-- Depend de schema_v50.sql (table prospect) et schema_v51.sql (table tache) : a executer apres eux.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v53.sql (ou le numero libre suivant).
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v52.sql

BEGIN;

-- Un fichier depose par le prestataire dans sa bibliotheque (PDF, photo, tableur...).
-- nom              : le nom montre, choisi par lui (au depart : le nom du fichier sans son extension)
-- dossier          : un rangement simple, propose (« Administratif », « Chantiers », « Clients », « Autre ») ou libre
-- cle_stockage     : le nom tire au hasard sous lequel le fichier est range dans Garage (ou le stockage d'OVH)
-- type_mime        : le format reconnu par rafals en lisant le debut du fichier (la liste est dans services/entreprise_documents.py)
-- client_compte_id : lien facultatif vers un de ses clients rafals ; prospect_id / tache_id : idem (lots 20.2 et 20.3)
-- Un lien efface (prospect, tache) laisse le document en place, sans lien (ON DELETE SET NULL).
-- Ex. 1 : Karim (prestataire 12), « Attestation decennale 2026 », 'Administratif', application/pdf, 245 Ko, aucun lien.
-- Ex. 2 : Karim, « Salle de bain avant travaux », 'Chantiers', image/jpeg, 2,1 Mo, client_compte_id 41 (Julie Martin), tache_id 7.
CREATE TABLE document_pro (
  id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id   bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  nom              text        NOT NULL,
  dossier          text        NOT NULL,
  cle_stockage     text        NOT NULL UNIQUE,
  type_mime        text        NOT NULL,
  taille_octets    bigint      NOT NULL,
  client_compte_id bigint      REFERENCES compte (id) ON DELETE SET NULL,
  prospect_id      bigint      REFERENCES prospect (id) ON DELETE SET NULL,
  tache_id         bigint      REFERENCES tache (id) ON DELETE SET NULL,
  cree_le          timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT document_pro_nom_rempli CHECK (length(btrim(nom)) BETWEEN 1 AND 120),
  CONSTRAINT document_pro_dossier_rempli CHECK (length(btrim(dossier)) BETWEEN 1 AND 40),
  CONSTRAINT document_pro_taille_positive CHECK (taille_octets > 0)
);
CREATE INDEX document_pro_prestataire_id_idx ON document_pro (prestataire_id);
CREATE INDEX document_pro_client_compte_id_idx ON document_pro (client_compte_id);
CREATE INDEX document_pro_prospect_id_idx ON document_pro (prospect_id);
CREATE INDEX document_pro_tache_id_idx ON document_pro (tache_id);
COMMENT ON TABLE document_pro IS 'Fichiers deposes par le prestataire dans « Mon entreprise » > Documents (lot 20.4) ; le fichier lui-meme est dans le stockage S3.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
