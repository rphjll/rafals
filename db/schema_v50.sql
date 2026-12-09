-- rafals - schema_v50.sql (lot 20.2, 08/12/2026)
-- Mon entreprise › Clients : les prospects et l'historique des echanges (regles : RM-ENTREPRISE-PROSPECTS.md).
-- Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee.
-- Ne jamais modifier ce fichier une fois execute : une correction = un numero libre suivant.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v50.sql
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d rafals_test_db' < db/schema_v50.sql

BEGIN;

-- Un prospect : une personne ajoutee a la main par le prestataire, sans compte rafals (ou pas encore relie a son compte).
-- etat             : 'a_contacter', 'en_discussion', 'devenu_client' ou 'perdu'
-- source           : d'ou il vient, en quelques mots (« bouche a oreille », « salon de l'habitat »)
-- client_compte_id : rempli quand ce prospect est aussi un client rafals du prestataire (une seule ligne affichee, pas de doublon)
-- Ex. 1 : Karim (prestataire 12), « Marc Durand », 06 12 34 56 78, Pessac, 'a_contacter', source « voisin de Mme Petit »
-- Ex. 2 : Karim, « Sophie Lambert », sophie.lambert@orange.fr, Talence, 'devenu_client', client_compte_id 41
CREATE TABLE prospect (
  id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id   bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  nom              text        NOT NULL,
  telephone        text,
  email            text,
  ville            text,
  etat             text        NOT NULL DEFAULT 'a_contacter',
  source           text,
  client_compte_id bigint      REFERENCES compte (id) ON DELETE RESTRICT,
  cree_le          timestamptz NOT NULL DEFAULT now(),
  modifie_le       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT prospect_etat_connu CHECK (etat IN ('a_contacter', 'en_discussion', 'devenu_client', 'perdu')),
  CONSTRAINT prospect_nom_rempli CHECK (length(btrim(nom)) BETWEEN 1 AND 80),
  CONSTRAINT prospect_source_courte CHECK (source IS NULL OR length(source) <= 40)
);
CREATE INDEX prospect_prestataire_id_idx ON prospect (prestataire_id);
CREATE INDEX prospect_client_compte_id_idx ON prospect (client_compte_id);
-- Un client rafals n'est relie qu'a un seul prospect du meme prestataire
CREATE UNIQUE INDEX prospect_un_par_client ON prospect (prestataire_id, client_compte_id) WHERE client_compte_id IS NOT NULL;
COMMENT ON TABLE prospect IS 'Personnes ajoutees a la main par un prestataire dans Mon entreprise › Clients (lot 20.2).';

-- Une note de l'historique des echanges, sur un prospect OU sur un client rafals (jamais les deux, jamais aucun).
-- Ex. 1 : Karim, prospect « Marc Durand », « Rappele, veut un devis pour la salle de bain », le 10/12/2026
-- Ex. 2 : Karim, client rafals n° 41 (Julie Martin), « Prefere etre appelee apres 18 h », le 11/12/2026
CREATE TABLE note_echange (
  id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id   bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  prospect_id      bigint      REFERENCES prospect (id) ON DELETE RESTRICT,
  client_compte_id bigint      REFERENCES compte (id) ON DELETE RESTRICT,
  texte            text        NOT NULL,
  cree_le          timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT note_echange_une_seule_cible CHECK (num_nonnulls(prospect_id, client_compte_id) = 1),
  CONSTRAINT note_echange_texte_rempli CHECK (length(btrim(texte)) BETWEEN 1 AND 1000)
);
CREATE INDEX note_echange_prestataire_id_idx ON note_echange (prestataire_id);
CREATE INDEX note_echange_prospect_id_idx ON note_echange (prospect_id);
CREATE INDEX note_echange_client_compte_id_idx ON note_echange (client_compte_id);
COMMENT ON TABLE note_echange IS 'Historique des echanges d''un prestataire avec un prospect ou un client rafals (lot 20.2).';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
