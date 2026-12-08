-- rafals - schema_v47.sql (lot 19.2, 08/12/2026)
-- Messagerie sans texte libre : messages tout faits (regles : RM-MESSAGERIE.md « Lot 19.2 »).
-- Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee (les anciens messages libres restent lisibles).
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v48.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v47.sql

BEGIN;

-- Nouveau genre 'tout_fait' : un message choisi dans la liste de rafals (question, reponse ou simple mot).
-- code         : lequel (ex. 'contact', 'donner_telephone', 'merci') ; la liste est dans services/messages_tout_faits.py
-- repond_a_id  : pour une reponse, la question a laquelle elle repond (une seule reponse par question)
-- coordonnee   : le telephone ou l'e-mail donne en reponse a 'contact' (affiche 3 mois, puis cache)
-- Ex. 1 : Mme Dupont, 'tout_fait', code 'contact', texte « Pouvez-vous me donner votre contact pour que l'on puisse communiquer ? »
-- Ex. 2 : Lea, 'tout_fait', code 'donner_telephone', repond_a_id = la question, coordonnee '0612345678'
ALTER TABLE message DROP CONSTRAINT message_genre_connu;
ALTER TABLE message ADD CONSTRAINT message_genre_connu CHECK (genre IN ('texte', 'information', 'tout_fait'));
ALTER TABLE message ADD COLUMN code text;
ALTER TABLE message ADD COLUMN repond_a_id bigint REFERENCES message (id) ON DELETE CASCADE;
ALTER TABLE message ADD COLUMN coordonnee text;
ALTER TABLE message ADD CONSTRAINT message_code_si_tout_fait CHECK ((genre = 'tout_fait') = (code IS NOT NULL));
ALTER TABLE message ADD CONSTRAINT message_reponse_tout_faite CHECK (repond_a_id IS NULL OR genre = 'tout_fait');
CREATE UNIQUE INDEX message_une_reponse_par_question ON message (repond_a_id) WHERE repond_a_id IS NOT NULL;

COMMIT;
