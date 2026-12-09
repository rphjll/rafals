# RM-ENTREPRISE-TABLEAU — « Mon entreprise › Tableau de bord » (lot 20.1)

> Écrit par Claude le 08/12/2026, **à vérifier par Raphael**. Demande de Raphael : un tableau de bord « visuellement impressionnant, digne des meilleurs logiciels SaaS », mais « simple et beau ».
> Code : `backend/app/services/entreprise_tableau.py`, `backend/app/routes/entreprise_tableau.py` (adresse `GET /api/moi/entreprise/tableau`), écran `frontend/src/components/entreprise/OngletTableauDeBord.vue`, tests `backend/tests/test_entreprise_tableau.py`.

## 1. Qui le voit
- Comme tout « Mon entreprise » : un prestataire au **SIRET vérifié** et en **rafals prémium** (décision de Raphael du 08/12/2026, contrôle commun `routes/entreprise_acces.py`). Sinon : 403 avec la phrase qui dit quoi faire ; 404 pour un compte sans profil de prestataire ; 401 sans connexion.
- Chacun ne voit que ses propres chiffres.

## 2. Principe
- **Rien n'est enregistré, aucune table nouvelle** : tout se calcule à l'ouverture, à partir des factures, devis, paiements par carte, rendez-vous, avis et demandes qui existent déjà.
- **Rien en double** : chaque chiffre renvoie à la page qui le détaille (Porte-monnaie `/devis`, Mon agenda, Mes avis reçus, Demandes, Mon activité) ; les onglets « Clients » et « À faire » s'ouvrent par les raccourcis du bandeau.
- Montants en centimes côté serveur ; jours, mois et semaines à l'heure de Paris.

## 3. D'où vient chaque chiffre
| À l'écran | Calcul | Clic |
|---|---|---|
| **Encaissé en décembre** (bandeau) | Factures de vente moins avoirs émises ce mois-ci (même calcul que « Mon activité » et la déclaration URSSAF : hors taxe si le prestataire facture la TVA). | — |
| **↗ +18 % comparé à la même période de novembre (du 1er au 8)** | Comparé au mois d'avant **à la même date** (du 1er au même jour), pas au mois entier : le 8 décembre, comparer 8 jours à 30 jours ferait toujours une baisse. Rien le mois d'avant → pas de pourcentage. | — |
| En 2026 / Hors rafals en 2026 | Factures de l'année ; encaissé hors de rafals ajouté dans « Mon activité ». | — |
| Par carte, bientôt versé | Paiements par carte reçus (`paye`), pas encore versés : ce que le prestataire recevra (moins la commission et les frais de Stripe). | — |
| **Devis en attente** | Devis envoyés sans réponse (`envoye`, `autre_date`) ; montant TTC total. | `/devis?onglet=recus` |
| **À encaisser** | Rendez-vous passés, confirmés, à payer en direct, sans absence signalée et pas encore notés « Payé » (leur prix) + devis « travaux terminés » dont le client n'a pas réglé le solde (le solde si payé par carte, le total si réglé en direct). | `/mon-agenda` (ou Porte-monnaie si rien) |
| **Prochain rendez-vous** | Le premier rendez-vous confirmé à venir ; nom du client abrégé (« Marie D. »). Pastille « 2 cette semaine » : jusqu'à dimanche minuit. | `/mon-agenda` |
| **Mes avis** | Moyenne des avis ni retirés ni cachés, sur 5, à une décimale. | `/mes-avis-recus` |
| **Évolution de mon activité** | 12 derniers mois, le mois en cours à droite. « Encaissé » : vert = factures de rafals, orange = encaissé hors rafals (empilés ; orange seulement s'il y en a). « Rendez-vous » : rendez-vous confirmés dont le jour tombe dans le mois. | survol = valeur exacte |
| **Mes devis** | Devis envoyés ces 12 derniers mois : acceptés (`accepte`, `termine`, `paye`), en attente, refusés, expirés ou annulés. Taux d'acceptation = acceptés ÷ devis qui ont eu une réponse (ceux en attente ne comptent pas encore). | `/devis?onglet=recus` |
| **À savoir** | Dans cet ordre : demandes de rendez-vous à confirmer ; rendez-vous passés à noter comme payés ; devis terminés pas réglés ; devis qui expirent d'ici 3 jours ; seuil de TVA à 80 % ou plus (si le prestataire ne facture pas déjà la TVA) ; argent par carte bientôt versé ; demandes de clients près de chez lui. Vide : « Tout est à jour ». | lien de chaque ligne |
| **Activité récente** | Les 8 derniers faits datés, toutes sortes mêlées : facture émise, avoir, devis envoyé / accepté / refusé, nouveau rendez-vous, rendez-vous annulé par le client, nouvel avis. | lien de chaque ligne |

Une réservation par carte dont le paiement n'est pas terminé n'est comptée nulle part : le prestataire ne la voit pas non plus dans son agenda.

## 4. Exemples
- **Exemple 1** — Karim, le 08/12/2026 : factures de 600 € le 03/12 et 640 € le 07/12 → « 1 240,00 € » ; du 1er au 8 novembre il avait 1 050 € → « ↗ +18 % comparé à la même période de novembre (du 1er au 8) ». 3 devis envoyés sans réponse (200 €, 160 €, 200 €) → « 3 · 560,00 € si tous sont acceptés ».
- **Exemple 2** — Léa : rendez-vous de 50 € hier, payé en espèces mais pas encore noté → carte « À encaisser 50,00 € » et ligne « 1 rendez-vous passé à noter comme payé » ; elle clique [Payé] dans son agenda → la carte retombe à 0 €, « Encaissé » passe à 50,00 € et « Facture F-2026-0004 · Julie Martin · 50,00 € » arrive en tête de l'activité récente.
- **Exemple 3** — Paul : 10 devis cette année, 6 acceptés, 2 refusés, 1 expiré, 1 en attente → taux « 67 % acceptés » (6 sur 9 réponses).

## 5. Décisions de Claude (08/12/2026, à relire)
1. Comparaison « à la même date » du mois d'avant (voir tableau).
2. Pas de « facture impayée » : dans rafals une facture n'est faite qu'une fois payée. La carte s'appelle donc « À encaisser » (ce que les clients doivent encore).
3. « Encaissé » ne compte que les factures de rafals ; l'encaissé hors rafals est montré à côté (2e couleur, ligne « Hors rafals »), jamais mélangé dans le grand chiffre.
4. Graphiques faits main en SVG (aucune bibliothèque) : couleurs de la charte (vert sauge, orange ; couleurs d'état pour les devis), une légende dès qu'il y a 2 couleurs, un tableau caché pour les lecteurs d'écran, animations coupées si l'appareil demande moins d'animations.
5. Les demandes près de chez moi, la TVA et les versements à venir sont dans « À savoir » plutôt qu'en cartes, pour garder 4 cartes seulement (« simple et beau »).

## 6. Questions ouvertes
- Aucune bloquante. Idée possible plus tard : choisir la période (3 mois, 12 mois, l'année).
