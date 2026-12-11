-- rafals - schema_v59.sql (lot 19.5, 11/12/2026)
-- Commission de rafals sur ce qui est paye EN DIRECT (especes, cheque, virement), demande de Raphael du 11/12/2026 :
-- « la facture est faite automatiquement par rafale s'il est passe par le site. Et il doit payer sa commission. »
-- L'argent ne passe pas par rafals : la commission est notee ici, puis reprise sur les paiements par carte suivants.
-- Regles : RM-PAIEMENTS.md « Lot 19.5 ». Ajouts seulement : aucune donnee existante n'est modifiee.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v60.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v59.sql

BEGIN;

CREATE TABLE commission_directe (
  id                  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  prestataire_id      bigint      NOT NULL REFERENCES prestataire (id) ON DELETE RESTRICT,
  rendez_vous_id      bigint      REFERENCES rendez_vous (id) ON DELETE RESTRICT,
  devis_id            bigint      REFERENCES devis (id) ON DELETE RESTRICT,
  montant_centimes    integer     NOT NULL,
  commission_centimes integer     NOT NULL,
  due_le              timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT commission_directe_un_seul_sujet CHECK ((rendez_vous_id IS NULL) <> (devis_id IS NULL)),
  CONSTRAINT commission_directe_une_par_rendez_vous UNIQUE (rendez_vous_id),
  CONSTRAINT commission_directe_une_par_devis UNIQUE (devis_id),
  CONSTRAINT commission_directe_montant_positif CHECK (montant_centimes > 0),
  CONSTRAINT commission_directe_valide CHECK (commission_centimes >= 0 AND commission_centimes <= montant_centimes)
);
CREATE INDEX commission_directe_prestataire ON commission_directe (prestataire_id);
COMMENT ON TABLE commission_directe IS 'Commission due a rafals sur un rendez-vous ou un devis paye en direct. Sommes en centimes.';
COMMENT ON COLUMN commission_directe.commission_centimes IS 'Figee le jour ou elle est due ; 0 en rafals gratuit (la ligne evite de la reclamer plus tard).';

ALTER TABLE paiement ADD COLUMN commission_directe_centimes integer NOT NULL DEFAULT 0;
ALTER TABLE paiement ADD CONSTRAINT paiement_commission_directe_valide
  CHECK (commission_directe_centimes >= 0 AND commission_centimes + commission_directe_centimes <= montant_centimes);
COMMENT ON COLUMN paiement.commission_directe_centimes IS 'Part reprise sur ce paiement par carte pour les commissions dues sur les paiements en direct.';

COMMIT;
