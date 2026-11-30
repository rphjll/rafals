-- rafals - schema_v36.sql (hors lot, 26/11/2026)
-- La position exacte (a 10 m pres) de l'adresse d'un compte : le repere du prestataire sur le plan de « Trouver ».
-- Traduction du MLD valide par Raphael le 26/11/2026 (« oui » ; .doc/mld/MLD-position-adresse.html).
-- AJOUTS SEULEMENT : rien n'est supprime. Ne jamais modifier ce fichier une fois execute : une correction = schema_v37.sql.
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v36.sql

BEGIN;

-- Position calculee par le serveur (service d'adresses de l'Etat) a chaque enregistrement de l'adresse ;
-- vide si l'adresse n'a pas ete trouvee. Ex. « 60 avenue de beutre, Pessac » -> 44.7953 ; -0.6567
ALTER TABLE adresse
  ADD COLUMN latitude double precision
    CONSTRAINT adresse_latitude_limites CHECK (latitude BETWEEN -90 AND 90),
  ADD COLUMN longitude double precision
    CONSTRAINT adresse_longitude_limites CHECK (longitude BETWEEN -180 AND 180),
  -- Les deux ensemble, ou aucune des deux
  ADD CONSTRAINT adresse_position_complete CHECK ((latitude IS NULL) = (longitude IS NULL));

COMMIT;
