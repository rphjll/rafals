-- rafals - schema_v53.sql (hors lot, 10/12/2026)
-- Societe ou auto-entreprise (demande de Raphael du 10/12/2026 : « A fait exactement ca oui »).
-- Regles : RM-PRESTATAIRES.md § « Societe ou auto-entreprise ». Structure choisie par Claude.
-- Ajouts seulement : aucune ligne n'est modifiee ni effacee (les colonnes nouvelles sont vides au depart).
-- Ne jamais modifier ce fichier une fois execute : une correction = schema_v54.sql (ou le numero libre suivant).
--
-- Execution (une seule fois par base, par le compte administrateur rafals_user) :
--   docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/schema_v53.sql

BEGIN;

-- forme_entreprise : ce que dit le repertoire de l'Etat au moment ou le SIRET est verifie
--   'individuelle' : entrepreneur individuel (auto-entreprise / micro-entreprise), code « 1000 » de l'Etat
--   'societe'      : toute autre forme (SARL, SAS, EURL, SASU, association...)
--   'inconnue'     : demande faite, l'Etat n'a pas repondu sur ce point (ex. SIRET de demonstration)
--   vide           : pas encore demande ; traite comme 'individuelle' (le site fait comme avant)
ALTER TABLE prestataire ADD COLUMN forme_entreprise text
    CHECK (forme_entreprise IN ('individuelle', 'societe', 'inconnue'));

-- tva_choisie_le : le jour ou une societe a repondu a « Votre societe facture-t-elle la TVA ? » ; vide = pas encore repondu
ALTER TABLE prestataire ADD COLUMN tva_choisie_le timestamptz;

COMMIT;
