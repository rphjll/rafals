-- rafals - schema_v60.sql (lot 19.5, 11/12/2026)
-- Commission des paiements en direct prise TOUT DE SUITE sur la carte du prestataire (Raphael, 11/12/2026 : « il doit
-- payer la commission de rafale sur le moment », puis « A, automatiquement »). Le prestataire enregistre sa carte une
-- fois chez Stripe ; rafals ne voit jamais le numero. Regles : RM-PAIEMENTS.md « Lot 19.5 ».
-- Ajouts seulement : aucune donnee existante n'est modifiee.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v61.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v60.sql

BEGIN;

CREATE TABLE carte_commission (
  id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  compte_id      bigint NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  stripe_client  text   NOT NULL,
  stripe_carte   text,
  libelle        text,
  enregistree_le timestamptz,
  refusee_le     timestamptz,
  CONSTRAINT carte_commission_une_par_compte UNIQUE (compte_id),
  CONSTRAINT carte_commission_stripe_client_unique UNIQUE (stripe_client),
  CONSTRAINT carte_commission_complete CHECK ((stripe_carte IS NULL) = (libelle IS NULL) AND (stripe_carte IS NULL) = (enregistree_le IS NULL))
);
COMMENT ON TABLE carte_commission IS 'Carte du prestataire pour payer ses commissions a rafals ; une par compte, commune a ses agences.';
COMMENT ON COLUMN carte_commission.stripe_carte IS 'Reference de la carte chez Stripe (pm_...), jamais le numero. Vide tant qu''il n''a pas fini.';
COMMENT ON COLUMN carte_commission.libelle IS 'Ex. « Visa •••• 4242 ».';

CREATE TABLE prelevement_commission (
  id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id   bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  montant_centimes integer     NOT NULL,
  statut           text        NOT NULL DEFAULT 'en_cours',
  stripe_carte     text        NOT NULL,
  stripe_paiement  text,
  cree_le          timestamptz NOT NULL DEFAULT now(),
  regle_le         timestamptz,
  CONSTRAINT prelevement_commission_statut_connu CHECK (statut IN ('en_cours', 'reussi', 'refuse')),
  CONSTRAINT prelevement_commission_montant_positif CHECK (montant_centimes > 0),
  CONSTRAINT prelevement_commission_stripe_unique UNIQUE (stripe_paiement),
  CONSTRAINT prelevement_commission_reussi_coherent CHECK ((statut = 'reussi') = (regle_le IS NOT NULL)
                                                           AND (statut <> 'reussi' OR stripe_paiement IS NOT NULL))
);
-- Jamais deux prelevements en meme temps pour le meme prestataire
CREATE UNIQUE INDEX prelevement_commission_un_en_cours ON prelevement_commission (prestataire_id) WHERE statut = 'en_cours';
CREATE INDEX prelevement_commission_prestataire ON prelevement_commission (prestataire_id);
COMMENT ON TABLE prelevement_commission IS 'Commission prise par rafals sur la carte du prestataire. Jamais efface. Sommes en centimes.';

COMMIT;
