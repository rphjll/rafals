# Règle métier — Clients et données personnelles (sujet 03)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Validé et formalisé le 28/09/2026 (phase 6 du démarrage).

## Objectif
Ce que rafals demande et garde sur les clients, qui peut le voir, et ce qui se passe quand un client ferme son compte (loi sur les données personnelles, RGPD).

## Principes
- Un seul compte par personne, client et/ou prestataire (voir `RM-COMPTES.md`).
- On ne demande et on ne garde que ce qui sert (règle du RGPD).

## Informations demandées (décidé le 28/09/2026)
- À l'inscription : prénom, nom, adresse mail, téléphone.
- L'adresse postale est demandée **seulement** au moment de réserver un service « chez le client », puis gardée pour les réservations suivantes (le client peut la modifier ou l'effacer).
- Exemple 1 : Mme Dupont réserve une coupe au salon de Léa → aucune adresse demandée.
- Exemple 2 : Mme Dupont réserve Karim pour une fuite → rafals demande « 8 allée des Pins, 33400 Talence » ; à sa réservation suivante chez Julie (ménage à domicile), l'adresse est déjà remplie.
**Pourquoi :** la loi demande de ne garder que les informations utiles.

## Avis d'un client qui ferme son compte : gardés sans son nom (décidé le 28/09/2026)
Quand un client ferme son compte, ses avis restent visibles, mais signés « Client ayant quitté rafals ». Plus rien ne permet de savoir qui les a écrits.
- Exemple : « ★★★★★ Mme Dupont : ponctuel et soigneux » sur la page de Karim devient « ★★★★★ Client ayant quitté rafals : ponctuel et soigneux ».
**Pourquoi :** Karim ne perd pas une note méritée à cause d'un départ qu'il ne contrôle pas.
**Cas limite tranché :** si le texte de l'avis contient lui-même le nom ou le téléphone du client, l'administrateur peut l'effacer du texte.

## Qui voit les informations d'un client (proposé par Claude, validé par Raphael le 28/09/2026)
- Le client voit et modifie toutes ses informations.
- Un prestataire voit le nom, le téléphone et (si besoin) l'adresse d'un client **seulement pour les rendez-vous pris avec lui**, et jusqu'à 3 mois après le dernier rendez-vous.
  - Ex. Mme Dupont réserve Karim le 16/10/2026 → Karim voit son téléphone et son adresse ; il ne les voit plus à partir du 16/01/2027 (sauf nouveau rendez-vous). Ses factures, elles, gardent le nom et l'adresse (obligation légale).
- L'administrateur voit tout, pour régler les problèmes.

## Télécharger ses données (proposé par Claude, validé par Raphael le 28/09/2026)
Un bouton « Télécharger mes données » donne au client un fichier avec tout ce que rafals sait sur lui (profil, rendez-vous, avis, factures). **Pourquoi :** c'est un droit prévu par la loi (droit d'accès).

## Fermer son compte (proposé par Claude, validé par Raphael le 28/09/2026)
- Le client clique « Fermer mon compte » et confirme. Son nom, son mail, son téléphone et son adresse sont effacés ; ses rendez-vous passés restent, sans son nom (pour les statistiques du prestataire).
- Exception légale : les **factures** gardent le nom et l'adresse du client pendant 10 ans (obligation comptable du prestataire).
- Refusé tant qu'il a un rendez-vous à venir : il doit d'abord l'annuler. Ex. Mme Dupont a un ménage prévu le 05/11 → « Annulez d'abord votre rendez-vous du 05/11 ».
- Si la personne est aussi prestataire en activité, elle doit d'abord arrêter son activité (voir `RM-PRESTATAIRES.md`).

## Comptes inactifs (proposé par Claude, validé par Raphael le 28/09/2026)
Un compte sans aucune connexion depuis 3 ans reçoit un mail « Votre compte sera fermé dans 30 jours sauf si vous vous connectez » ; sans réponse, il est fermé comme ci-dessus. **Pourquoi :** la loi interdit de garder des données personnelles sans limite de temps (3 ans est la durée conseillée par la CNIL, le gendarme français des données personnelles).
- Ex. dernière connexion le 10/01/2027 → mail le 10/01/2030 → fermeture le 09/02/2030.

## Précisions prises au lot 2.6 (proposé par Claude, validé par Raphael le 29/09/2026)
- **Adresse** : une seule par compte ; rue de 3 à 120 caractères, complément facultatif ; le **code postal doit appartenir à la commune choisie** (ex. Talence + 33600 → refusé : 33600 est le code de Pessac).
- **Modifier ses informations** : prénom, nom, téléphone. Changer d'adresse mail demandera une nouvelle vérification : **plus tard**.
- **Télécharger mes données** : fichier `mes-donnees-rafals.json` (compte, adresse, appareils connectés, profil prestataire, accords déposés, fichiers déposés, propositions de métier, journal de ses actions), **sans aucun secret** (ni mot de passe ni jeton).
- **Fermer mon compte** : il faut **retaper son mot de passe**. Refusé si la personne est prestataire en activité (« Arrêtez d'abord votre activité… ») ou **seul administrateur** (« nommez-en un autre avant »). Le compte reste en base sans rien de personnel (« Compte fermé », adresse mail `compte-ferme-12@rafals.invalid`) ; un compte d'essai fermé garde sa marque (`compte-ferme-12@example.com`) pour que le nettoyage le retrouve.
- **Comptes inactifs** : un compte jamais connecté compte depuis son inscription. Tâche de fond **une fois par jour**. Pas de fermeture automatique d'un prestataire en activité ni du seul administrateur (il reste prévenu).
- Le refus « rendez-vous à venir » sera branché quand les rendez-vous existeront (niveau 4).

## Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Modifier ses informations | Le client | — |
| Voir le téléphone et l'adresse d'un client | Un prestataire | Rendez-vous avec lui, jusqu'à 3 mois après le dernier |
| Fermer son compte | Le client | Aucun rendez-vous à venir ; activité de prestataire arrêtée |
| Effacer un nom écrit dans un avis | Administrateur | — |

## Désactivation / clôture / suppression
- Désactiver : par l'administrateur (blocage, voir sujet 16).
- Clôturer : « Fermer mon compte » (définitif, données effacées sauf factures).
- Supprimer entièrement : interdit dès que le client a eu un rendez-vous ou une facture (on efface les données personnelles, on garde la trace sans nom).

## Valeurs figées
Le nom et l'adresse du client sont recopiés sur la facture au moment où elle est émise.

## Questions ouvertes
- (aucune)

## Références
- `GLOSSAIRE-METIER.md`, `RM-COMPTES.md`, `RM-PRESTATAIRES.md`

## Après l'audit du 14/11/2026 (corrections de Claude, à confirmer par Raphael)
- Fermer son compte ferme aussi ses demandes encore ouvertes. Plus aucun mail n'est envoyé à un compte fermé.

## Position de l'adresse (décidé par Raphael le 26/11/2026, `schema_v36.sql`)
- Quand le compte enregistre son adresse, rafals calcule sa position (latitude, longitude) avec le service d'adresses de l'État (Géoplateforme de l'IGN). Personne ne la tape. Ex. « 60 avenue de beutre, 33600 Pessac » → 44,80073 ; −0,674792.
- Elle sert seulement au repère d'un prestataire sur le plan de « Trouver » (`RM-RECHERCHE.md`). Elle est effacée avec l'adresse, et remplacée (ou vidée) quand l'adresse change.
- Le calcul se fait dans le navigateur (le serveur, sur le PC de Raphael, est bloqué par l'analyse HTTPS d'Avast) ; le serveur ne garde la position que si elle est à moins de 20 km du centre de la ville choisie. Adresse jamais refusée pour une position manquante.

## Décisions de Raphael du 03/12/2026 (documentation seulement, rien de construit)

### Coordonnées des clients — DÉCIDÉ, organisation À ÉTUDIER
- Un client n'affiche **jamais publiquement** ses coordonnées (DÉJÀ DÉVELOPPÉ : page publique d'un client = « Marie D. » + avis).
- Ses coordonnées ne sont données au prestataire **que si elles sont nécessaires** au déroulement de la prestation.
- Ce qui existe : nom complet, téléphone et adresse visibles par le prestataire **pour les rendez-vous pris avec lui, jusqu'à 3 mois après le dernier** (DÉJÀ DÉVELOPPÉ).
- Proposition de Claude (**à valider**) : adresse seulement si la prestation a lieu chez le client ; téléphone seulement pour un rendez-vous confirmé, de la confirmation jusqu'à 3 mois après (règle actuelle) ; e-mail jamais (rafals envoie lui-même les messages). Comme il n'y a plus de messagerie libre (`RM-MESSAGERIE.md`, 03/12/2026), le téléphone devient le seul moyen de discuter : à prévoir dans l'étude des messages préprogrammés.

### Fermeture des comptes — DÉCIDÉ
- **Un compte prestataire n'est jamais fermé automatiquement** après 3 ans d'inactivité ; seulement à sa demande.
  - Aujourd'hui (DÉJÀ DÉVELOPPÉ) : la tâche quotidienne ne ferme pas un prestataire **en activité** ; elle pourrait fermer un compte dont l'activité est en pause ou arrêtée. **Corrigé au lot 19.16 (08/12/2026)** : tout compte qui a un profil prestataire, quel que soit son état, n'est ni prévenu ni fermé automatiquement.
  - **À DÉCIDER** : la fermeture automatique après 3 ans **des comptes seulement clients** est-elle gardée ? (La décision du 03/12/2026 ne parle que des prestataires ; la règle des 3 ans venait de la CNIL.)
    - **TRANCHÉ par Raphael le 03/12/2026 : « Fermer après 3 ans »** pour les comptes **seulement clients** (règle actuelle gardée : mail à 3 ans, fermeture 30 jours après). Tout compte qui a un profil prestataire, même en pause ou arrêté, n'est **jamais** fermé automatiquement. Ex. M. Petit, client, sans connexion depuis janvier 2027 → mail en janvier 2030, fermé en février 2030 ; Karim, prestataire en pause depuis 2027 → jamais fermé automatiquement.
- La fermeture est **bloquée tant que quelque chose reste à régler**. Liste examinée par Claude :

| Cas bloquant | Existe déjà comme blocage ? | Vérification à faire |
|---|---|---|
| Rendez-vous confirmé à venir ou en cours | Oui (client et « Arrêter mon activité ») | — |
| Devis accepté, travaux non terminés, solde dû | Oui pour « accepté » et « terminé non payé » (`RM-DEVIS.md`) | Solde dû après la fin |
| Réclamation ou litige en cours | Non (réclamations pas construites) | Aucun dossier ouvert, ni chez le service externe |
| Paiement en attente (pas encore versé) | **Oui depuis le lot 19.16 (08/12/2026)** : paiement par carte « payé », ni versé ni remboursé, d'un rendez-vous ou d'un devis où le compte est client ou prestataire → « Un paiement par carte n'est pas encore terminé (versement au prestataire ou remboursement en cours, 48 h environ) : réessayez dans quelques jours. » | — |
| Remboursement à faire ou échoué | **Oui** (même contrôle : un remboursement en attente laisse le paiement « payé ») | Remboursement échoué : avec 17.5 |
| Contestation bancaire non résolue | Non (pas construit) | Aucune contestation ouverte (elles peuvent arriver ~120 jours après le paiement : à étudier) |
| Facture ou document encore à établir | Non | Tous les documents créés |
| Commission de rafals due | Non | Facture de commission du mois en cours établie et payée |
| Demandes publiées ouvertes | Fermées automatiquement à la fermeture (DÉJÀ DÉVELOPPÉ) | — |
| Seul administrateur | Oui | — |
| Entreprise avec agences (compte principal) | Non (pas construit) | Que deviennent les agences et les employés |
| Suspension « en attente de vérification » | Non | Fermer pendant une vérification : À DÉCIDER |

- Une fois tout réglé, la fermeture est autorisée. Les documents soumis à une **obligation légale de conservation** restent archivés (factures : 10 ans ; autres durées à vérifier).
- **Gardé** : « Télécharger mes données » (DÉJÀ DÉVELOPPÉ).
- **À VÉRIFIER** : durée légale de conservation des pièces d'identité (création d'entreprise) et des justificatifs de paiement hors Stripe.
