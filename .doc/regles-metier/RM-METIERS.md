# Règle métier — Métiers et catégories (sujet 04)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Validé et formalisé le 28/09/2026 (phase 6 du démarrage).

## Objectif
La grande liste des métiers de rafals, rangée dans des catégories (« dossiers »), et la façon dont clients et prestataires y trouvent un métier.

## Principes
- Chaque Annonce est rangée sous un Métier (annonces retirées le 04/10/2026, pas encore construit : ce seront les demandes, les propositions et les rendez-vous qui porteront un métier ; partout dans ce fichier, « annonce » se lira alors « demande ou rendez-vous », voir `RM-PRESTATAIRES.md` § « Sans annonces ») ; chaque prestataire a un métier principal et peut avoir des métiers secondaires (voir `RM-PRESTATAIRES.md`).
- Recherche d'un métier : en ouvrant une catégorie, ou en tapant les premières lettres (voir `GLOSSAIRE-METIER.md`).

## Source de la liste : triée (décidé le 28/09/2026)
Claude construit la liste à partir des 110 métiers et 10 catégories de vitrine-express (`vitrine-express/vitrine-express/js/metiers.js`), et la complète avec le répertoire officiel des métiers de France Travail, en ne gardant que les métiers qu'un **particulier** peut réserver. Raphael relit la liste avant qu'elle entre dans rafals.
- Exemple 1 : « Professeur de guitare » (absent de vitrine-express, présent dans la liste officielle, sert des particuliers) → ajouté, catégorie « Sport & loisirs ».
- Exemple 2 : « Contrôleur aérien » → écarté (ne sert pas des particuliers).
**Pourquoi :** Mme Dupont ne doit pas se perdre dans des milliers de métiers qui ne la concernent pas.

## Métier manquant : le prestataire le propose (décidé le 28/09/2026)
Un prestataire qui ne trouve pas son métier clique « Mon métier n'est pas dans la liste » et écrit son nom. La demande arrive dans l'écran « Administration » : l'administrateur l'accepte (et la range dans une catégorie), ou la remplace par un métier existant. En attendant, le prestataire utilise le métier « Autre ».
- Exemple 1 : Nadia propose « Cerf-voliste » le 02/11 → Raphael l'accepte le 03/11 dans « Sport & loisirs » → les annonces de Nadia passent de « Autre » à « Cerf-voliste ».
- Exemple 2 : Tom propose « Plombier chauffagiste » → Raphael répond « Plombier » (existe déjà) et ajoute « chauffagiste » aux mots-clés de « Plombier ».
**Pourquoi :** la liste s'enrichit avec les vrais besoins, sans laisser entrer des doublons ou des fautes.

## Mots-clés (proposé par Claude, validé par Raphael le 28/09/2026)
Chaque métier a des mots-clés, comme dans vitrine-express : la recherche les trouve, sans tenir compte des accents.
- Exemple 1 : taper « kine » trouve « Kinésithérapeute ».
- Exemple 2 : taper « electricien » (sans accent) trouve « Électricien ».

## Une seule catégorie par métier (proposé par Claude, validé par Raphael le 28/09/2026)
Chaque métier est rangé dans une seule catégorie ; les mots-clés servent à le retrouver par d'autres chemins.
- Exemple : « Photographe » est dans « Événements » ; taper « photo » le trouve aussi.

## Précisions prises au lot 2.1 (proposé par Claude, validé par Raphael le 28/09/2026 avec la liste)
- **Liste de départ : 14 dossiers, 126 métiers**, dans `backend/app/donnees/metiers.json` (chargée avec `charger-metiers.bat`, relançable sans doublon). Le 14e dossier « Autre » contient le seul métier « Autre ».
- **15/11/2026, accord de Raphael** : « Coiffeur / Coiffeuse à domicile » (n° 39) est fusionné dans « Coiffeur / Coiffeuse » (n° 38) : ses mots-clés passent au n° 38, le n° 39 est désactivé (gardé dans la base) et retiré de `metiers.json`. Se déplacer ou non se règle dans le profil (« chez le client / chez moi / les deux »). Même chose, le même jour, pour « Mécanicien à domicile » (n° 101) fusionné dans « Mécanicien » (n° 100). « Sophrologue » (n° 46) passe de « Beauté & bien-être » à « Santé », à côté de Naturopathe (la création d'auto-entreprise le renvoie donc vers le site de l'État au lieu de le déclarer artisan). « Aide aux devoirs » et « Soutien scolaire » restent séparés (primaire et collège d'un côté, cours de lycée et examens de l'autre). Les codes désactivés restent dans les listes de `reglages.py` (un ancien profil qui les garde doit toujours fournir son diplôme).
- **Écartés de vitrine-express** : restaurants et commerces (vente d'objets), lieux (salle d'escalade, location de salle…), quelques professions réglementées ou agences. Liste et raisons dans le fichier. Raphael peut les repêcher.
- **Recherche** : dès la 1re lettre, au début du nom, d'un mot du nom ou d'un mot-clé, sans accents. Ordre : nom qui commence par le texte, puis mot du nom, puis mot-clé ; ensuite alphabétique. 10 résultats au maximum.
  - Ex. « fuite » → Couvreur / Zingueur, Plombier (mots-clés) ; « eben » → Menuisier / Ébéniste.
- **Proposer un métier qui existe déjà** est refusé avec son nom (« Ce métier existe déjà dans la liste : « Plombier ». »).
- **Décision de l'administrateur** : accepter (choisir le dossier : le métier est créé), remplacer par un métier existant (le nom proposé devient un de ses mots-clés), ou refuser.
- Chaque proposition, décision, création ou modification de métier est écrite au journal des actions.

## Pas de suppression, même pour un métier jamais utilisé (décidé par Raphael le 28/09/2026)
Un métier ne se supprime jamais : on le **désactive** (bouton [Désactiver] dans Administration › Métiers ; réversible avec [Réactiver]). Il disparaît alors pour tout le monde, et de la liste d'administration tant que « Montrer les désactivés » n'est pas coché.
**Pourquoi :** règle la plus simple et la plus sûre ; un métier créé par erreur se désactive.

## Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Proposer un métier | Prestataire | — |
| Accepter / refuser une proposition | Administrateur | — |
| Ajouter, renommer, désactiver un métier ou une catégorie | Administrateur | — |

## Désactivation / clôture / suppression
- Désactiver un métier (réversible) : il n'apparaît plus dans les choix pour les nouvelles annonces ; les annonces existantes le gardent.
- Supprimer un métier : interdit dès qu'une annonce l'a utilisé.

## Valeurs figées
Aucune.

## Questions ouvertes
- (aucune)

## Références
- `GLOSSAIRE-METIER.md`, `RM-PRESTATAIRES.md`, `PRESENTATION.md` (vitrine-express)

## Note du 30/11/2026 : « Location de matériel de fête »
- **DÉCIDÉ ET VALIDÉ** (Raphael, 30/11/2026) : la présence du métier « Location de matériel de fête » dans le catalogue est **une erreur** : rafals ne fait ni location de matériel, ni vente d'objets.
- **Rien n'a été retiré** (tâche de documentation seulement). Correction future : PRÉVU MAIS NON DÉVELOPPÉ (désactiver le métier sans l'effacer, retirer de `backend/app/donnees/metiers.json`, vérifier avant s'il a des prestataires ou des demandes, avec l'accord de Raphael).

## Décisions de Raphael du 03/12/2026 (documentation seulement)
- **Métiers proches** : la séparation stricte des métiers est à réexaminer pour la page publique « Demandes » ; aucune liste d'équivalences n'est décidée (étude et options : `RM-DEMANDES.md`, 03/12/2026, § 5).
- **« Location de matériel de fête »** : erreur du catalogue à retirer **plus tard** ; **rien n'est supprimé maintenant** (confirmé le 03/12/2026).
- **Détection du métier par IA** : gardée ; si l'IA n'est pas sûre, elle ne choisit pas au hasard (`RM-IA.md` § 2.3).

## Retrait de « Location matériel de fête / Photobooth » (lot 18.3, 11/12/2026) — FAIT, À VÉRIFIER
- Raphael : « Fais le 18.3 ». Comptage avant : 0 prestataire, 0 métier secondaire, 0 demande, 0 demande de devis, 0 horaire, 0 ouverture, 0 dossier de création.
- Le métier (n° 91, code `location-fete`) est **désactivé, pas effacé** (`db/schema_v56.sql`, appliqué à `rafals_db` et `rafals_test_db` ; copie de sécurité `db-sync/avant-schema_v56-metier.sql`). Il n'apparaît plus dans la recherche de métier, le catalogue ni la création de profil.
- Retiré aussi de `backend/app/donnees/metiers.json` (le chargeur ne le recrée donc pas ; il ne réactive jamais un métier désactivé).
