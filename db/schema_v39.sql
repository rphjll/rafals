-- rafals - schema_v39.sql (lot 19.8, 05/12/2026)
-- Double authentification par code e-mail sur un appareil nouveau, changer son e-mail une fois connecte.
-- Structure choisie par Claude (decision de Raphael du 04/12/2026 : plus de MLD a valider) ; regles : RM-COMPTES.md.
-- Ajouts seulement : rien n'est supprime ; la seule ligne qui change de valeur est la regle « usage » de jeton_mail
-- (elle accepte une valeur de plus). Ne jamais modifier ce fichier une fois execute : une correction = schema_v40.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v39.sql

BEGIN;

-- Activee par defaut pour tous, y compris les comptes deja crees (decision de Raphael du 03/12/2026).
ALTER TABLE compte ADD COLUMN double_authentification boolean NOT NULL DEFAULT true;
COMMENT ON COLUMN compte.double_authentification IS 'Vrai = code par e-mail demande a la connexion sur un appareil nouveau (Parametres).';

-- Un navigateur ou la personne s'est deja connectee (cookie rafals_appareil, garde 1 an).
-- Ex. Julie, Chrome sur Android, reconnu depuis le 05/12/2026 : pas de code la prochaine fois sur ce telephone.
CREATE TABLE appareil_reconnu (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  compte_id   bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  jeton_hache text        NOT NULL,
  appareil    text,
  cree_le     timestamptz NOT NULL DEFAULT now(),
  vu_le       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT appareil_reconnu_jeton_unique UNIQUE (jeton_hache)
);
CREATE INDEX appareil_reconnu_compte_id_idx ON appareil_reconnu (compte_id);
COMMENT ON TABLE appareil_reconnu IS 'Navigateur deja connecte a ce compte : pas de code de connexion demande pendant 1 an.';

-- Code a 6 chiffres envoye par e-mail apres le bon mot de passe, sur un appareil nouveau.
-- jeton_hache = le ticket d'attente garde par l'ecran entre le mot de passe et le code ; code_hache = le code brouille.
CREATE TABLE code_connexion (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  compte_id   bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  jeton_hache text        NOT NULL,
  code_hache  text        NOT NULL,
  appareil    text,
  essais      integer     NOT NULL DEFAULT 0,
  cree_le     timestamptz NOT NULL DEFAULT now(),
  expire_le   timestamptz NOT NULL,
  utilise_le  timestamptz,
  CONSTRAINT code_connexion_jeton_unique UNIQUE (jeton_hache),
  CONSTRAINT code_connexion_essais_positifs CHECK (essais >= 0)
);
CREATE INDEX code_connexion_compte_id_idx ON code_connexion (compte_id);
COMMENT ON TABLE code_connexion IS 'Code de connexion envoye par e-mail (10 minutes, 5 essais, une seule fois).';

-- Changer son adresse e-mail une fois connecte : le lien part a la nouvelle adresse, qui est gardee ici en attendant.
ALTER TABLE jeton_mail ADD COLUMN nouvel_email text;
ALTER TABLE jeton_mail DROP CONSTRAINT jeton_mail_usage_connu;
ALTER TABLE jeton_mail ADD CONSTRAINT jeton_mail_usage_connu CHECK (usage IN ('verification', 'mot_de_passe', 'changer_email'));
ALTER TABLE jeton_mail ADD CONSTRAINT jeton_mail_nouvel_email_si_changement
  CHECK ((usage = 'changer_email') = (nouvel_email IS NOT NULL));
COMMENT ON COLUMN jeton_mail.nouvel_email IS 'Rempli seulement pour « changer_email » : la nouvelle adresse a confirmer.';

COMMIT;
