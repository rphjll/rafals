-- rafals - schema_v45.sql (lot 19.3, 08/12/2026)
-- Onglet « Notifications » du site : ce que rafals annonce a la personne (regles : RM-NOTIFICATIONS.md § 2 ;
-- decisions de Raphael du 03/12/2026). Structure choisie par Claude (plus de MLD a valider depuis le 04/12/2026).
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee.
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v46.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v45.sql

BEGIN;

-- Une notification. Elle reste apres lecture (lue_le rempli) ; la personne peut la supprimer (ligne effacee : c'est
-- son choix, comme un message qu'on jette). On ne peut pas y repondre.
-- Ex. Marie : « Rendez-vous annule », « Votre rendez-vous Coupe femme du mardi 15/12 a 10 h est annule : ce
-- prestataire n'est plus disponible sur rafals pour le moment. », lien '/mon-agenda', lue_le vide.
CREATE TABLE notification (
  id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  compte_id bigint      NOT NULL REFERENCES compte (id) ON DELETE RESTRICT,
  titre     text        NOT NULL,
  texte     text        NOT NULL,
  lien      text,
  cree_le   timestamptz NOT NULL DEFAULT now(),
  lue_le    timestamptz
);
CREATE INDEX notification_compte_id_idx ON notification (compte_id, lue_le, cree_le);
COMMENT ON TABLE notification IS 'Onglet Notifications (lot 19.3) : annonces de rafals a une personne ; non lues en gras et en premier.';

-- Droits du compte application rafals_app : donnes automatiquement (ALTER DEFAULT PRIVILEGES de schema_v1.sql).

COMMIT;
