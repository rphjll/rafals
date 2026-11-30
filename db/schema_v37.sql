-- rafals - schema_v37.sql (hors lot, 26/11/2026)
-- La reservation directe : un rendez-vous peut naitre sans proposition (bouton [Reserver] sur la fiche du prestataire).
-- Traduction du MLD valide par Raphael le 26/11/2026 (« oui » ; .doc/mld/MLD-reservation-directe.html).
-- Rien n'est supprime. Ne jamais modifier ce fichier une fois execute : une correction = schema_v38.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v37.sql

BEGIN;

-- Vide = reservation directe ; rempli = rendez-vous ne d'une proposition dans les messages (comme avant).
-- La contrainte d'unicite reste : une proposition donne au plus un rendez-vous.
ALTER TABLE rendez_vous ALTER COLUMN proposition_id DROP NOT NULL;

-- « Immediat » ou « Sur demande » : personne ne l'avait vraiment choisi (reglage cache et sans effet depuis octobre).
-- Tout le monde part sur « Sur demande » ; chacun choisira dans « Mon agenda > Reglages ».
UPDATE prestataire SET confirmation_automatique = false;

COMMIT;
