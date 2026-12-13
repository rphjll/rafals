-- rafals - schema_v57.sql (hors lot, 11/12/2026)
-- Accord des parents signe EN LIGNE (demande de Raphael du 11/12/2026 : « A », un bouton pour le parent, « une petite
-- autorisation », « si tout est valide c'est bon »). Regles : RM-COMPTES.md « Accord des parents en ligne ».
-- Le mineur donne l'adresse mail d'un parent ; le parent recoit un lien, lit l'autorisation, donne son nom, dit s'il est
-- pere, mere ou tuteur, coche et signe. Accepte aussitot, sans administrateur. L'ancien depot d'un fichier reste possible.
-- Ajouts et assouplissements seulement : aucune donnee existante n'est modifiee (0 accord en base le 11/12/2026).
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v58.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v57.sql

BEGIN;

ALTER TABLE accord_parental ALTER COLUMN fichier_id DROP NOT NULL;
ALTER TABLE accord_parental
  ADD COLUMN email_parent    text,
  ADD COLUMN jeton_hache     text,
  ADD COLUMN jeton_expire_le timestamptz,
  ADD COLUMN nom_parent      text,
  ADD COLUMN lien_parent     text,
  ADD COLUMN signe_le        timestamptz;

ALTER TABLE accord_parental
  ADD CONSTRAINT accord_jeton_unique UNIQUE (jeton_hache),
  -- Un fichier depose OU une demande envoyee a un parent
  ADD CONSTRAINT accord_fichier_ou_parent CHECK ((fichier_id IS NULL) <> (email_parent IS NULL)),
  ADD CONSTRAINT accord_jeton_si_parent CHECK ((email_parent IS NULL) = (jeton_hache IS NULL AND jeton_expire_le IS NULL)),
  ADD CONSTRAINT accord_lien_connu CHECK (lien_parent IN ('pere', 'mere', 'tuteur')),
  -- Signe en ligne <=> nom et lien du parent remplis
  ADD CONSTRAINT accord_signature_complete CHECK ((signe_le IS NULL) = (nom_parent IS NULL AND lien_parent IS NULL));

-- Une decision vient d'un administrateur (fichier) ou du parent lui-meme (en ligne) : decide_par_id vide dans ce cas
ALTER TABLE accord_parental DROP CONSTRAINT accord_decision_coherente;
ALTER TABLE accord_parental ADD CONSTRAINT accord_decision_coherente CHECK (
  (statut = 'en_attente') = (decide_le IS NULL)
  AND (decide_par_id IS NULL OR decide_le IS NOT NULL)
  AND (decide_le IS NULL OR decide_par_id IS NOT NULL OR email_parent IS NOT NULL));

COMMENT ON COLUMN accord_parental.email_parent IS 'Adresse du parent a qui le lien de signature est envoye (accord en ligne).';
COMMENT ON COLUMN accord_parental.jeton_hache IS 'Lien secret du mail au parent, brouille ; le clair ne part que dans le mail.';
COMMENT ON COLUMN accord_parental.nom_parent IS 'Prenom et nom ecrits par le parent en signant, ex. Sophie Martin.';
COMMENT ON COLUMN accord_parental.lien_parent IS 'pere, mere ou tuteur (tuteur legal).';
COMMENT ON COLUMN accord_parental.signe_le IS 'Moment ou le parent a accepte ou refuse en ligne.';
COMMENT ON TABLE accord_parental IS 'Accord des parents d''un mineur : fichier verifie par un administrateur, ou signe en ligne par le parent.';
COMMIT;
