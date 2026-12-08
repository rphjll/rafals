-- rafals - schema_v40.sql (lot 19.9, 08/12/2026)
-- Adresse e-mail de secours : seul moyen de recuperer son compte sans acces a son adresse principale
-- (decision de Raphael du 08/12/2026 : « Seulement e-mail de secours » ; sans elle, le compte n'est pas recuperable).
-- Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026) ; regles : RM-COMPTES.md.
-- Ajouts seulement : aucune ligne ne change. Ne jamais modifier ce fichier une fois execute : une correction = schema_v41.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v40.sql

BEGIN;

-- Vide = pas d'adresse de secours. Remplie seulement apres le clic sur le lien envoye a cette adresse.
-- Ex. compte julie@orange.fr, secours julie.m@gmail.com : « mot de passe oublie » et le code de connexion partent aux deux.
ALTER TABLE compte ADD COLUMN email_secours text;
COMMENT ON COLUMN compte.email_secours IS 'Adresse de secours confirmee (lien clique) ; recoit aussi le lien « mot de passe oublie » et le code de connexion.';
CREATE UNIQUE INDEX compte_email_secours_unique ON compte (email_secours) WHERE email_secours IS NOT NULL;

-- Le lien de confirmation part a l'adresse de secours, gardee dans jeton_mail.nouvel_email en attendant le clic.
ALTER TABLE jeton_mail DROP CONSTRAINT jeton_mail_usage_connu;
ALTER TABLE jeton_mail ADD CONSTRAINT jeton_mail_usage_connu
  CHECK (usage IN ('verification', 'mot_de_passe', 'changer_email', 'email_secours'));
ALTER TABLE jeton_mail DROP CONSTRAINT jeton_mail_nouvel_email_si_changement;
ALTER TABLE jeton_mail ADD CONSTRAINT jeton_mail_nouvel_email_si_changement
  CHECK ((usage IN ('changer_email', 'email_secours')) = (nouvel_email IS NOT NULL));

COMMIT;
