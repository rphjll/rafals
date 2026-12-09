# Mon entreprise › Concurrents — Règles métier

> Lot 20.5 (08/12/2026). Demande de Raphael : un comparatif automatique avec les autres prestataires rafals du même métier, près de chez soi. Détails tranchés par Claude (Raphael : « fais tout »). Code : `backend/app/services/entreprise_concurrents.py`, adresse `GET /api/moi/entreprise/concurrents?rayon_km=20`, écran `frontend/src/components/entreprise/OngletConcurrents.vue`. Tests : `backend/tests/test_entreprise_concurrents.py`.

## Qui y a accès
- Comme tout « Mon entreprise » (décision de Raphael du 08/12/2026, `RM-ENTREPRISE.md`) : le prestataire connecté qui a un **SIRET vérifié ET rafals prémium**. Sinon refus (403) avec la phrase qui dit quoi faire. Contrôle commun : `backend/app/routes/entreprise_acces.py`.
  - Ex. 1 : Karim, SIRET vérifié, prémium → il voit ses concurrents.
  - Ex. 2 : Julie, prémium mais SIRET « à vérifier » → « « Mon entreprise » est réservé aux prestataires dont le SIRET est vérifié… ».
- Les **concurrents comparés**, eux, sont tous les prestataires visibles sur rafals, en gratuit comme en prémium, avec ou sans SIRET.

## Ce qui est comparé
Pour **chacun de ses métiers exercés** (principal d'abord, puis secondaires non arrêtés), un bloc :
1. Le **nombre de concurrents** dans la zone, dont combien en « ⚡ Immédiat ».
2. Les **prix de l'heure** : le plus bas, celui **du milieu** (la médiane : la moitié demandent ce prix ou moins) et le plus haut ; et sa place (« 2 moins chers que vous, 2 plus chers »).
3. La **note moyenne** des concurrents notés (tous leurs avis visibles additionnés, divisés par le nombre d'avis), et sa propre note.
4. Un **petit graphique** : combien de concurrents par tranche de prix (tranches de 5, 10, 20 ou 50 €, 8 au plus), sa tranche en orange avec un repère « Vous ».
5. Un **conseil d'une phrase**, tiré des chiffres seulement (voir plus bas).
6. Les **5 concurrents les plus proches** (nom affiché, ville, distance, note, prix, ⚡), chacun ouvrant sa page publique `/prestataires/:id` ; « et N autres plus loin ».

Ex. Karim, vitrier à Strasbourg, 55 €/h ; à moins de 20 km : 45, 50, 60 et 70 €/h → « À moins de 20 km : 45 à 70 €/h, la moitié demandent 55 € ou moins ; vous êtes à 55 €. 2 moins chers que vous, 2 plus chers. » et « Votre prix est dans la moyenne de votre zone. »

## La zone
- Distance **à vol d'oiseau entre le centre de sa ville et le centre de la ville du concurrent** (les villes sont publiques ; jamais une adresse).
- Rayon au choix : **10, 20 (au départ) ou 50 km**. Un autre nombre est refusé : « Choisissez un rayon de 10, 20 ou 50 km. »
  - Ex. 1 : Strasbourg → Haguenau (≈ 30 km) : absent à 20 km, présent à 50 km.
  - Ex. 2 : Strasbourg → Colmar (≈ 60 km) : jamais compté.
- Choix de Claude : la zone d'intervention du concurrent (son « jusqu'à 15 km ») n'est pas regardée : on compare des voisins, pas des clients.

## Qui compte comme concurrent (mêmes règles que « Trouver »)
- Activité **active** : un prestataire en pause, arrêté, bloqué ou suspendu par la modération n'apparaît pas (comme sa page publique).
- Compte **pas fermé**.
- Il **montre ce métier** dans « Trouver » : métier exercé (pas arrêté) et pas un métier à SIRET s'il n'a pas de SIRET.
- Jamais lui-même.
- Les données d'essai ne sont pas retirées à part : aucune règle de « Trouver » ne les cache (elles sont nettoyées par `nettoyer-donnees-test.bat`).

## Seuil de 3 : ne jamais dévoiler une personne par une moyenne
- **Moins de 3 prix** affichés dans la zone pour ce métier → aucun chiffre de prix (ni plus bas, ni milieu, ni plus haut, ni place, ni graphique) ; phrase : « Pas assez de prestataires dans votre zone pour comparer les prix. Essayez un rayon plus grand. » (sans la 2e phrase à 50 km).
- **Moins de 3 concurrents notés** → pas de note moyenne (« — »).
- La courte liste reste montrée : chaque nom, prix et note y est déjà public dans « Trouver ».
  - Ex. 1 : 2 vitriers autour de Karim → la liste des 2, aucun chiffre.
  - Ex. 2 : un 3e vitrier avec un prix → les chiffres apparaissent.
- Un concurrent **sans prix** compte dans le nombre de concurrents, pas dans les prix.

## Le conseil (une phrase, dans cet ordre)
| Situation | Phrase |
|---|---|
| Aucun concurrent | « Aucun autre prestataire rafals de ce métier à moins de 20 km : vous êtes seul ici pour l'instant. » |
| Moins de 3 prix | « Pas assez de prestataires dans votre zone pour comparer les prix. Essayez un rayon plus grand. » |
| Il n'a pas mis de prix | « Indiquez votre prix de l'heure dans « Mon profil » pour vous situer : ici, la moitié demandent 55 € ou moins. » |
| Plus bas que tous | « Vous êtes le moins cher de votre zone. » |
| Plus haut que tous | « Vous êtes le plus cher de votre zone. » |
| Au moins 3 sur 4 sont plus chers | « Votre prix est parmi les plus bas de votre zone. » |
| Au moins 3 sur 4 sont moins chers | « Votre prix est parmi les plus hauts de votre zone. » |
| Sinon | « Votre prix est dans la moyenne de votre zone. » |

## Ce qui n'est jamais montré
Adresse, rue, téléphone, e-mail (même s'il les affiche sur sa page), vrai nom, chiffre d'affaires, nombre de rendez-vous, avis un par un. Rien n'est pris sur d'autres sites.

## Sans table
Tout se calcule à chaque ouverture de l'onglet (aucune donnée gardée). « Délai / disponibilité » : seule l'info publique « ⚡ Immédiat » est reprise ; la disponibilité de la semaine (lue dans l'agenda) n'est pas calculée ici, trop lente pour tous les concurrents.
