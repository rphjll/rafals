-- rafals - schema_v58.sql (lot 18.4, 11/12/2026)
-- Reductions des prestataires (RM-PROMOTIONS.md § 3 ; Raphael du 11/12/2026 : « oui » a deux sortes de reductions,
-- un pourcentage pour la premiere fois ou un montant sur une periode).
-- Une reduction est liee a un metier du prestataire : pourcentage (ex. -20 %) ou montant (ex. -10,00 EUR), date de fin
-- obligatoire, date de debut et nombre d'utilisations facultatifs, « premiere fois seulement » au choix.
-- Elle s'applique a la reservation directe (prix de l'heure x duree) ; le rendez-vous garde le prix d'avant et la
-- reduction utilisee (facture, reçu, nombre d'utilisations).
-- Ajouts seulement : aucune donnee existante n'est modifiee.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v59.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v58.sql

BEGIN;

CREATE TABLE promotion (
  id                bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id    bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  metier_id         bigint      NOT NULL REFERENCES metier (id) ON DELETE RESTRICT,
  genre             text        NOT NULL,
  valeur            integer     NOT NULL,
  premiere_fois     boolean     NOT NULL DEFAULT false,
  debut_le          date,
  fin_le            date        NOT NULL,
  utilisations_max  integer,
  cree_le           timestamptz NOT NULL DEFAULT now(),
  arretee_le        timestamptz,
  CONSTRAINT promotion_genre_connu CHECK (genre IN ('pourcentage', 'montant')),
  -- Pourcentage : de 5 a 90 ; montant : de 1,00 EUR a 1 000,00 EUR (en centimes)
  CONSTRAINT promotion_valeur_permise CHECK (
    (genre = 'pourcentage' AND valeur BETWEEN 5 AND 90) OR (genre = 'montant' AND valeur BETWEEN 100 AND 100000)),
  CONSTRAINT promotion_dates_ordre CHECK (debut_le IS NULL OR debut_le <= fin_le),
  CONSTRAINT promotion_utilisations_positives CHECK (utilisations_max IS NULL OR utilisations_max >= 1)
);

-- Une seule reduction en cours (non arretee) par metier et par prestataire (regle 1)
CREATE UNIQUE INDEX promotion_une_par_metier ON promotion (prestataire_id, metier_id) WHERE arretee_le IS NULL;

ALTER TABLE rendez_vous
  ADD COLUMN promotion_id                 bigint REFERENCES promotion (id) ON DELETE RESTRICT,
  ADD COLUMN prix_avant_reduction_centimes integer,
  ADD CONSTRAINT rendez_vous_reduction_complete CHECK ((promotion_id IS NULL) = (prix_avant_reduction_centimes IS NULL));

CREATE INDEX rendez_vous_promotion ON rendez_vous (promotion_id) WHERE promotion_id IS NOT NULL;

COMMENT ON TABLE promotion IS 'Reduction offerte par un prestataire sur un de ses metiers (lot 18.4). Ex. -20 % premiere fois, jusqu''au 31/12/2026.';
COMMENT ON COLUMN promotion.valeur IS 'Pourcentage (ex. 20) ou montant en centimes (ex. 1000 = 10,00 EUR) selon genre.';
COMMENT ON COLUMN promotion.premiere_fois IS 'Vrai : seulement pour un client qui n''a jamais eu de rendez-vous avec ce prestataire.';
COMMENT ON COLUMN promotion.arretee_le IS 'Arretee par le prestataire, ou remplacee par une nouvelle reduction sur le meme metier.';
COMMENT ON COLUMN rendez_vous.promotion_id IS 'Reduction appliquee a cette reservation (lot 18.4).';
COMMENT ON COLUMN rendez_vous.prix_avant_reduction_centimes IS 'Prix sans la reduction ; prix_centimes est le prix reduit paye.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
