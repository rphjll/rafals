# RM-ENTREPRISE-DOCUMENTS — « Mon entreprise » › Documents (lot 20.4)

> Demande de Raphael du 08/12/2026 (niveau 20). Règles écrites par Claude le 08/12/2026 (décisions de Claude marquées « choix de Claude »). Qui entre : `RM-ENTREPRISE.md` § E1.
> Code : `db/schema_v52.sql`, `backend/app/services/entreprise_documents.py`, `backend/app/routes/entreprise_documents.py`, écrans `frontend/src/components/entreprise/OngletDocuments.vue`, `DocumentCarte.vue`, `DocumentFenetre.vue`, textes `frontend/src/outils/entreprise_documents.ts`.

## À quoi il sert
Karim, plombier à Pessac, cherche son attestation d'assurance décennale pour un client qui la demande. Il ouvre « Mon entreprise › Documents », tape « décennale », la trouve, appuie sur [Télécharger]. Le même écran lui montre aussi ses devis et ses factures rafals, et les photos « avant / après » du chantier de Mme Dupont.

## D1. Qui y a accès
1. Seulement les prestataires qui ont **un SIRET vérifié et rafals prémium** (décision de Raphael du 08/12/2026, `RM-ENTREPRISE.md` § E1). Toutes les adresses passent par `routes/entreprise_acces.py` (`prestataire_entreprise`) ; sinon refus 403 avec un message qui dit quoi faire.
2. Un prestataire qui perd l'accès (retour au gratuit, SIRET refusé) **garde ses fichiers** : rien n'est effacé, il les retrouve s'il remplit à nouveau les deux conditions.
3. Chacun ne voit que ses documents. Le document d'un autre prestataire « n'existe pas » (404), même par son adresse directe.

## D2. Deux sortes de documents, une seule liste
4. **Automatiques** : ses factures (ventes, avoirs, factures de commission de rafals, et depuis le 10/12/2026 celles reçues comme client : « Facture reçue F-2026-0012 · Léa Martin », plus de Porte-monnaie pour lui) et ses devis (les siens, et ceux reçus comme client : « Devis reçu D-2026-0004 · Léa Martin »), déjà produits par rafals. **Rien n'est recopié** : ils sont lus dans les tables `facture` et `devis`.
   - Facture : « Facture F-2026-0003 · Julie Martin », s'ouvre en PDF (`/api/factures/{id}/pdf`, adresse existante).
   - Devis : « Devis D-2026-0002 · Marie D. ». Un devis n'a pas de PDF dans rafals : il s'ouvre dans le dossier « Devis » de ce même onglet (`/devis?onglet=recus` y mène).
   - Ils ne se renomment pas, ne se rangent pas et ne se suppriment pas ici (obligations de conservation des factures : `RM-FACTURES.md`).
5. **Déposés par lui** : ses propres fichiers (attestation d'assurance, Kbis, photos de chantier, tableau de prix…). Une ligne `document_pro` + le fichier dans le stockage (Garage sur le PC, OVH en ligne).
6. Ordre : le plus récent d'abord (date de dépôt, d'émission de la facture ou d'envoi du devis).

## D3. Formats acceptés (choix de Claude)
7. PDF, photos (JPG, PNG, WEBP), Word (.doc, .docx), Excel (.xls, .xlsx), LibreOffice (.odt, .ods).
8. Le format est **lu dans les premiers octets du fichier**, jamais sur la seule foi de son nom. Ex. un programme renommé « facture.pdf » est refusé ; une archive .zip est refusée ; une image SVG (qui peut contenir du code) est refusée.
9. Le fichier est gardé tel quel (pas de réduction des photos) : un document scanné doit rester lisible.

## D4. Limites de place (choix de Claude)
10. **10 Mo par fichier**, **200 fichiers** et **500 Mo en tout** par prestataire. Ex. Karim a 199 fichiers : il en ajoute un ; au 201ᵉ : « Vous avez atteint 200 documents : supprimez-en un pour en ajouter un autre. » Ex. il lui reste 3 Mo et il envoie une photo de 5 Mo : « Plus assez de place : il vous reste 3 Mo sur 500 Mo. »
11. Pourquoi ces chiffres : 10 Mo laissent passer un PDF scanné de plusieurs pages ou une photo de téléphone ; 500 Mo gardent des années de papiers pour quelques centimes par mois chez OVH.
12. Les devis et factures automatiques ne comptent pas dans la place (ils ne sont pas des fichiers stockés).
13. L'écran montre la place utilisée : « 12 fichiers · 34,5 Mo utilisés sur 500 Mo », avec une jauge (rouge quand c'est plein).

## D5. Nom et dossier
14. **Nom** : 1 à 120 caractères, espaces en trop retirés. Laissé vide à l'ajout : le nom du fichier sans son extension, « _ » remplacés par des espaces. Ex. « attestation_decennale.pdf » → « attestation decennale ».
15. **Dossier** : un des 4 proposés — **Administratif, Chantiers, Clients, Autre** — ou un dossier libre (1 à 40 caractères). Sans choix : « Autre ».
16. Un dossier tapé comme un dossier qui existe déjà, aux majuscules ou aux accents près, prend son écriture : « chantiers » → « Chantiers » ; « vehicule » après « Véhicule » → « Véhicule ». Un nouveau dossier prend une majuscule : « comptabilité » → « Comptabilité ».
17. Un dossier n'existe que tant qu'il contient un fichier (pas de dossier vide à gérer).

## D6. Liens facultatifs
18. Un document déposé peut être relié à **un de ses clients rafals** (ceux de « Mes clients » : un rendez-vous confirmé ou un devis avec lui), **un de ses prospects** (lot 20.2) et/ou **une de ses tâches** (lot 20.3). Les trois peuvent être posés ensemble. Ex. la photo « Salle de bain avant travaux » : cliente Mme Dupont + tâche « Chantier Dupont ».
19. Un lien vers le client, le prospect ou la tâche d'un autre prestataire est refusé (404).
20. Un lien déjà posé reste accepté à la modification même si le client n'est plus dans « Mes clients » (ex. son seul rendez-vous a été annulé depuis).
21. Prospect ou tâche supprimé : le document reste, sans ce lien (`ON DELETE SET NULL`).
22. Les autres onglets lisent les documents joints : `GET /api/moi/entreprise/documents?tache_id=7` (ou `prospect_id=3`, `client_compte_id=41`).
   - Tâche ou prospect : seulement les documents déposés reliés.
   - Client : les documents déposés reliés **plus** ses devis et factures.

## D7. Actions
23. **Ajouter** : bouton [Ajouter un document], ou glisser un fichier sur l'onglet. Fenêtre : fichier, nom (facultatif), dossier, liens.
24. **Ouvrir** : clic sur la carte. PDF et photo s'ouvrent dans un nouvel onglet ; un devis s'ouvre dans une grande fenêtre, avec ses boutons (modifier, relancer, accepter, payer…), comme dans l'ancien Porte-monnaie (10/12/2026).
25. **Télécharger** : un document déposé s'enregistre sous son nom (« Attestation décennale 2026.pdf ») ; une facture s'ouvre en PDF.
26. **Ranger** : changer le nom, le dossier, les liens. Le fichier lui-même ne change pas (pour un autre fichier : supprimer puis ajouter).
27. **Supprimer** : après la fenêtre de confirmation de rafals. La ligne est effacée, puis **le fichier est effacé du stockage**. Si le stockage ne répond pas à ce moment, la suppression est faite quand même et l'incident est noté dans le journal du serveur.

## D8. Recherche et filtres (écran)
28. Recherche par nom, sans tenir compte des majuscules ni des accents ; elle cherche aussi dans le dossier, le client, le prospect et la tâche. Ex. « decennale » trouve « Attestation décennale 2026 » ; « dupont » trouve les photos reliées à Mme Dupont. **Depuis le 10/12/2026, les petites fautes sont pardonnées** (Raphael : « si une personne met devie avec un e bah ça soit compté ou juli sans e ») : chaque mot tapé doit retrouver un mot du document, exactement, en début de mot, ou à 1 lettre près (mot de 4 à 6 lettres) ou 2 lettres près (7 lettres et plus) ; un mot de 1 à 3 lettres doit être juste. Ex. « devie » → « Devis D-2026-0002 » ; « juli », « jullie » → « Julie Martin » ; « facure » → « Facture F-2026-0003 » ; « zzz » → rien. Code : `outils/recherche_souple.ts` (`correspondSouple`). La même barre filtre aussi le dossier « Paiements » (service, client).
29. Filtre par sorte : Tout · Mes fichiers · Factures · Devis (avec le nombre de chacun). Filtre par dossier : seulement les dossiers qui contiennent un fichier.
30. Plus de 24 cartes : numéros de page (`AppPages`).

## D9. Adresses (serveur)
| Adresse | Rôle |
|---|---|
| `GET /api/moi/entreprise/documents` | La bibliothèque (filtres `client_compte_id`, `prospect_id`, `tache_id`) |
| `GET /api/moi/entreprise/documents/reperes` | Place utilisée et limites, dossiers à proposer, clients / prospects / tâches qu'on peut relier |
| `POST /api/moi/entreprise/documents` | Ajouter (formulaire avec fichier : `fichier`, `nom`, `dossier`, `client_compte_id`, `prospect_id`, `tache_id`) |
| `PUT /api/moi/entreprise/documents/{id}` | Ranger (nom, dossier, liens) |
| `POST /api/moi/entreprise/documents/{id}/supprimer` | Supprimer (ligne + fichier) |
| `GET /api/moi/entreprise/documents/{id}/fichier` | Le fichier ; `?telecharger=true` pour l'enregistrer sous son nom |

## D10. Structure (choix de Claude, `db/schema_v52.sql`)
Table `document_pro` : `id`, `prestataire_id` (le prestataire ne peut pas être effacé tant qu'il a un document), `nom`, `dossier`, `cle_stockage` (unique), `type_mime`, `taille_octets`, `client_compte_id`, `prospect_id`, `tache_id` (facultatifs ; effacés → `NULL`), `cree_le`.
- Ex. 1 : Karim (prestataire 12), « Attestation décennale 2026 », Administratif, `application/pdf`, 245 Ko, aucun lien.
- Ex. 2 : Karim, « Salle de bain avant travaux », Chantiers, `image/jpeg`, 2,1 Mo, client 41 (Julie Martin), tâche 7.
- La liste des formats n'est pas bloquée par la base : elle est dans `services/entreprise_documents.py` (ajouter un format ne demande pas de nouveau schéma).

## D11. Données de test et données personnelles
31. `nettoyer-donnees-test.bat` efface les documents des comptes d'essai et leurs fichiers dans le stockage.
32. **À faire (hors de ce lot, fichiers d'autres lots)** : « Télécharger mes données » et la fermeture du compte (`services/clients.py`) ne traitent pas encore ces documents.
