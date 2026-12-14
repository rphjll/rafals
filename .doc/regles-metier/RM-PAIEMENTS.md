# Paiements et commission — Règles métier (sujet 12)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Rédigé au lot 5.0, à partir des réponses de Raphael. En cours d'écriture.
>
> ⚠️ **30/11/2026 : nouvelles règles souhaitées par Raphael, pas encore construites** → voir la dernière partie, « Paiement par carte sûr (niveau 17) ». Les règles ci-dessous décrivent ce que fait le code aujourd'hui ; elles sont gardées comme historique. Là où elles diffèrent, la dernière partie dit ce qui changera.

## Service de paiement (choix de Raphael le 02/10/2026)
- **Stripe Connect**, formule « Stripe gère la tarification » : chaque prestataire a son propre compte Stripe, relié à rafals. Stripe vérifie son identité.
- **rafals ne garde jamais l'argent des clients** : il va du client au compte Stripe du prestataire ; rafals ne reçoit que sa commission.
- **Aucun frais fixe pour rafals** (pas d'abonnement, rien à payer sans vente).
- **Frais de Stripe** sur chaque paiement par carte : 1,5 % + 0,25 € pour une carte européenne courante (2,8 % + 0,25 € pour une carte « premium »).
  - Exemple : un rendez-vous à 50 € → 0,75 € + 0,25 € = **1,00 €** de frais.
  - Exemple : un rendez-vous à 120 € → 1,80 € + 0,25 € = **2,05 €** de frais.
- Écartés : Mollie (tarif pour les plateformes non publié, sur devis) ; Stripe « rafals gère la tarification » (2 € par prestataire actif et par mois).
- Sources (lues le 02/10/2026) : https://stripe.com/fr/pricing, https://stripe.com/fr/connect/pricing, https://www.mollie.com/fr/pricing

## Commission de rafals (choix de Raphael le 02/10/2026)
- rafals garde **5 %** du prix de chaque rendez-vous payé par carte sur le site.
  - Exemple : Paul paie 50 € à Léa Martin → rafals garde 2,50 €, Stripe 1,00 €, Léa reçoit 46,50 €.
  - Exemple : 120 € → rafals garde 6,00 €, Stripe 2,05 €, le prestataire reçoit 111,95 €.
- **REMPLACÉ le 11/12/2026 : commission aussi sur les espèces (§ « Lot 19.5 »)** — Aucune commission sur les rendez-vous payés en espèces (choix de Raphael le 02/10/2026) : l'argent ne passe ni par Stripe ni par rafals.
  - Exemple : Paul paie 50 € en liquide à Léa Martin → Léa garde 50 €, rafals ne touche rien.

## La carte pour tous, même sans SIRET (demande de Raphael du 25/11/2026)
Demande mot pour mot : « que ca soit une entreprise une auto entreprise ou un prestataire ils puissent tous payer avec stripe enfin par carte quoi mais uniquement si ils créent ou associent leur conte stripe comme ca les payements ne passent pas par moi ».
- **Activer la carte ne demande plus de SIRET** : seulement la case du mandat de facturation, puis la page de Stripe (identité, RIB). Stripe décide seul s'il accepte le compte d'un particulier.
- **Même commission de 5 %** (choix de Raphael : « A. Oui, 5 % comme tout le monde »), et même facture mensuelle des commissions (R-…).
  - Exemple 1 : Emma, sans SIRET, compte Stripe relié, promenade à 15 € payée par carte → rafals garde 0,75 €, Stripe ses frais, Emma reçoit le reste.
  - Exemple 2 : Emma, sans SIRET, sans compte Stripe → espèces seulement, comme avant.
- **Sans SIRET vérifié, pas de facture de vente**, même payé par carte (choix de Claude : une facture demande un SIRET, règle déjà en place). Ex. Paul paie Emma 15 € par carte : aucune F-…, la commission compte quand même.
- Ce qui ne change pas : 100 € par proposition, 2 000 € par an, métiers interdits, pas de devis sans SIRET.

## Paiement par carte : quand le client paie (choix de Raphael le 02/10/2026)
- Le client paie **dès la réservation** : le prix complet est pris sur sa carte quand il réserve.
- Si le prestataire refuse le rendez-vous, ou si le client annule dans le délai permis (`RM-RENDEZ-VOUS.md`), il est **remboursé automatiquement**.
  - Exemple : Paul réserve le 02/10 un rendez-vous à 50 € pour le 15/10 → 50 € pris le 02/10.
  - Exemple : Léa refuse le rendez-vous le 03/10 → Paul est remboursé de 50 € le 03/10.
- Les frais de Stripe d'un paiement remboursé ne sont pas rendus par Stripe (1,00 € sur 50 €).

## Paiement par carte : quand le prestataire reçoit l'argent (choix de Raphael le 02/10/2026)
- L'argent attend chez Stripe jusqu'au rendez-vous ; il est versé au prestataire **une fois le rendez-vous passé** (Stripe le met sur son compte en banque quelques jours plus tard).
  - Exemple : Paul paie 50 € le 02/10 pour le 15/10 → Léa reçoit 46,50 € à partir du 15/10.
  - Exemple : Léa annule le 10/10 → l'argent n'a pas bougé, Paul est remboursé de 50 € le 10/10.
- Ainsi, rafals n'a jamais à avancer d'argent pour rembourser un client.

## Client absent (choix de Raphael le 02/10/2026)
- Le prestataire marque [Client absent] (`RM-RENDEZ-VOUS.md`) → **il garde l'argent**, comme si le client était venu : il a bloqué son horaire pour rien.
- L'argent attend chez Stripe pendant les **7 jours** laissés au client pour contester. Si l'administrateur donne raison au client (« ne compte pas »), le client est remboursé.
  - Exemple : Paul ne vient pas le 15/10 → sans contestation, Léa reçoit 46,50 € le 22/10.
  - Exemple : Paul conteste le 16/10, l'administrateur lui donne raison le 18/10 → Paul est remboursé de 50 € le 18/10, Léa ne touche rien.

## Délai avant le versement et prestataire absent (choix de Raphael le 02/10/2026)
- L'argent est versé au prestataire **48 heures après la fin du rendez-vous**, si personne n'a signalé d'absence (réglage).
- Le client clique [Prestataire absent] → il est **remboursé** ; si le prestataire conteste et que l'administrateur lui donne raison, le prestataire est payé.
  - Exemple : rendez-vous le 15/10 de 10 h à 11 h, rien de signalé → Léa reçoit 46,50 € le 17/10 à 11 h.
  - Exemple : Paul signale le 16/10 que Léa n'est pas venue → l'argent reste chez Stripe ; sans contestation de Léa au 23/10, Paul est remboursé de 50 €.
- **Rendez-vous payé par carte : le client a 48 heures** après la fin pour signaler l'absence du prestataire (choix de Raphael le 02/10/2026) ; ensuite : « Le délai de 48 heures pour signaler une absence est passé. » Pour les espèces, et pour [Client absent], les 7 jours de `RM-RENDEZ-VOUS.md` ne changent pas.
  - Exemple : rendez-vous par carte le 15/10 à 11 h → Paul peut signaler jusqu'au 17/10 à 11 h.
  - Exemple : même rendez-vous payé en espèces → Paul peut signaler jusqu'au 22/10.

## Frais de Stripe d'un remboursement (choix de Raphael le 02/10/2026)
Lors d'un remboursement, Stripe garde ses frais. **Celui qui annule les paie** ; rafals rend toujours ses 5 %.
- Le prestataire refuse, laisse expirer la demande (24 h), annule, ou est absent → le client est remboursé en entier ; les frais sont retirés du prochain versement du prestataire.
  - Exemple : Léa refuse la demande de Paul (50 €) → Paul récupère 50 € ; 1,00 € est retiré du prochain versement de Léa.
- Le client annule dans le délai permis → il est remboursé moins les frais.
  - Exemple : Paul annule son rendez-vous de 50 € dans le délai → il récupère 49,00 €.
- Absence contestée et donnée au client (« ne compte pas ») → comme une erreur du prestataire : remboursement entier, frais pour le prestataire.

## Prix à l'heure
Le client choisit le nombre d'heures en réservant et voit le total (`archives/RM-ANNONCES.md`) : ce total est payé à la réservation, comme un prix fixe.
- Exemple : Karim, 40 € de l'heure, Paul choisit 3 h → 120 € payés à la réservation ; rafals garde 6,00 €.
- Exemple : même annonce, 2 h → 80 € ; rafals garde 4,00 €.

## Mise en œuvre (lot 5.1, 02/10/2026)
- **Activer la carte** (prestataire) : ~~SIRET vérifié~~ (plus demandé depuis le 25/11/2026) + case « J'accepte que rafals fasse mes factures à ma place » (mandat de facturation, date gardée) → page de Stripe (identité, RIB). Ses annonces proposent « carte » seulement une fois que Stripe a tout vérifié.
- **30 minutes pour payer** (réglage, proposé dans le MLD 5.1 et validé par Raphael) : la réservation par carte attend son paiement ; le prestataire ne la voit pas encore et aucun mail ne part. Sans paiement au bout de 30 minutes, elle est annulée (« Paiement non terminé ») et l'horaire se libère.
  - Exemple : Paul réserve à 14 h 00 et ferme la page de Stripe → à 14 h 30, la réservation est annulée : « Rien n'a été pris sur votre carte. »
  - Exemple : un paiement qui arrive quand même après l'annulation est remboursé en entier.
- **Un rendez-vous déplacé garde son paiement** : rien à repayer.
- **Les frais retenus** sur le versement suivant se voient dans le mail du prestataire.
  - Exemple : « 45,50 € versés vers votre compte en banque (1,00 € de frais de remboursement retenus) ».
- **Panne de Stripe** : les remboursements et les versements sont réessayés toutes les 5 minutes, sans jamais être faits deux fois.
- **Sans clés Stripe** dans le fichier `.env`, le paiement par carte est simplement fermé : « Le paiement par carte n'est pas encore ouvert sur rafals. »
- **Devis (lot 5.3)** : les arrhes et le solde payés par carte sont versés sans attendre (voir `RM-DEVIS.md`). Un paiement remboursé après avoir été versé garde sa date de versement (`schema_v14.sql`, décision de Raphael du 03/10/2026). **→ Remplacé par la règle souhaitée du 30/11/2026 (partie suivante, § N4), pas encore construite.**

---

## Paiement par carte sûr (niveau 17) — analyse et règles souhaitées du 30/11/2026

> Écrit par Claude le 30/11/2026, à la demande de Raphael. **Rien n'est construit** : ni code, ni base, ni configuration n'ont changé. Sources : code relu (`backend/app/services/paiements.py`, `stripe_api.py`, `routes/paiements.py`, `services/factures.py`, `services/devis.py`, table `paiement`) et documentation officielle de Stripe (liens en fin de partie). Les chiffres de tarifs sont à revérifier sur stripe.com le jour de la mise en ligne.

### N1. Le principe, inchangé (décision de Raphael)
- Le client paie **directement sur le compte Stripe du prestataire** (« paiement direct », *direct charge*) ; chaque prestataire a son propre compte Stripe relié à rafals.
- rafals prélève **automatiquement** sa commission (aujourd'hui 5 %, `application_fee_amount`).
- L'argent **ne passe jamais** par le compte bancaire de rafals.
- Le prestataire reçoit son argent **après** la prestation.
- Le plus possible est **automatique** ; Raphael ne veut pas trancher lui-même les litiges complexes.
- Écarté par Raphael : tout système où l'argent transite d'abord par le compte de rafals (« paiement destination »).

### N2. Direction retenue : A + C
- **A** : essayer le système actuel avec Stripe en **mode test**, corriger ce qui ne va pas, ajouter contestations bancaires, versements échoués et outils d'administration.
- **C** : comparer Express, le tableau de bord complet et les « contrôles de plateforme » (résultat en N6).

### N3. Fin d'une prestation (règle définitive voulue par Raphael)
1. Le rendez-vous a lieu.
2. Le client a un bouton **[Prestation terminée]** pour confirmer que tout s'est bien passé.
3. Le versement au prestataire part **automatiquement 48 h après la fin prévue** du rendez-vous.
4. Il part **même si le client n'a jamais cliqué**.
5. Si un **problème ou une réclamation** est signalé **avant** le versement, celui-ci est **suspendu** le temps du traitement.
- Ex. 1 : coupe de cheveux mardi de 10 h à 11 h, 50 € → versement jeudi à 11 h, que Paul ait cliqué ou non.
- Ex. 2 : ménage samedi de 9 h à 12 h ; dimanche, Julie signale « la cuisine n'a pas été faite » → le versement de lundi 12 h n'a pas lieu tant que la réclamation est ouverte.
- Différence avec aujourd'hui : le code verse déjà 48 h après la fin s'il n'y a pas d'absence (`_que_faire`), mais il n'existe ni bouton [Prestation terminée], ni réclamation qui suspende (seule l'absence signalée suspend).
- Ce que le clic change, si le versement part de toute façon : **à décider** (question ouverte Q5 : verser plus tôt après le clic ? simple preuve en cas de contestation bancaire ?).

### N4. Arrhes et solde des devis (règle voulue par Raphael)
- Les arrhes **ne sont plus versées tout de suite** : elles restent sur le compte Stripe du prestataire jusqu'à la fin des travaux.
- Le solde reste aussi en attente.
- Arrhes et solde sont versés **ensemble, 48 h après la fin des travaux**, selon la même règle que N3 (bouton facultatif, versement automatique, suspension en cas de réclamation).
- Ex. : muret à 1 200 €, 30 % d'arrhes. Mme Dupont paie 360 € en acceptant le 02/10 ; Paul termine le 20/10 ; elle paie 840 € le 21/10 ; 1 200 € moins la commission sont versés le 22/10 à l'heure de fin.
- **Limite imposée par Stripe** (N7) : l'argent ne peut pas rester plus de **90 jours** sur le compte en versement manuel. Aujourd'hui un devis peut prévoir des travaux jusqu'à **2 ans** plus tard (borne de l'audit du 14/11/2026) : il faut donc une règle pour les travaux lointains (question ouverte Q4).
- À préciser (question ouverte Q6) : ce qu'est « la fin des travaux » (le clic [Travail terminé] du prestataire, ou la date de fin écrite dans le devis), et ce qui se passe si le client ne paie pas le solde.

### N5. État réel du code au 30/11/2026

| Partie | Existe dans le code | Testé automatiquement (faux Stripe, `tests/test_paiements.py`, 22 tests) | Jamais essayé avec le vrai Stripe | À développer |
|---|---|---|---|---|
| Relier son compte Stripe (`activer`) | Oui (tableau de bord complet) | Oui | **Oui** | Passage à Express (N6) |
| Paiement direct + 5 % (`_page_de_paiement`) | Oui | Oui | **Oui** | Ajustement selon Q1 |
| 30 min pour payer, annulation (`_abandonner`) | Oui | Oui | **Oui** | Demander à Stripe l'état du paiement avant d'annuler |
| Paiement arrivé après l'annulation → remboursé en entier (`marquer_paye`) | Oui | Oui (`test_paye_apres_l_annulation_rembourse_en_entier`) | **Oui** | — |
| Versement 48 h après la fin (`_verser`) | Oui | Oui | **Oui** | État « versement en cours » puis « versé » sur confirmation |
| Remboursements automatiques (`_rembourser`) | Oui (refus, expiration, annulations, absences, arrhes d'un devis annulé) | Oui | **Oui** | Suivre les remboursements refusés |
| Commission rendue au remboursement | Oui | Oui | **Oui** | — |
| Protection contre les doubles (clés uniques « Idempotency-Key », vérification de l'état) | Oui | Oui (panne réessayée) | **Oui** | Garder la trace des messages de Stripe déjà traités |
| Messages de Stripe vérifiés (signature, 5 min) | Oui : 3 sortes (`checkout.session.completed`, `checkout.session.expired`, `account.updated`) | Oui | **Oui** | Point de réception « Connect » ; nouvelles sortes (N8) |
| Bouton [Prestation terminée] | Non | — | — | Oui |
| Réclamation qui suspend le versement | Non (seule l'absence suspend ; « Signaler un problème » d'un devis ne bloque rien) | — | — | Oui |
| Arrhes gardées jusqu'à la fin | Non (versées tout de suite, `_regler_devis`) | — | — | Oui |
| Contestations bancaires | Non | — | — | Oui |
| Versements échoués | Non (marqué « versé » à la demande, jamais vérifié) | — | — | Oui |
| Remboursement manuel par l'administrateur | Non | — | — | Oui |
| Historique de chaque paiement | Partiel (`journal_action` : payé, remboursé, versé) | — | — | Écran + trace des messages de Stripe |

### N6. Express, tableau de bord complet ou contrôles de plateforme (démontré par la documentation de Stripe)

| | Tableau de bord **complet** (code actuel) | Complet + **contrôles de plateforme** | **Express** (réglages du compte : tableau de bord « express ») |
|---|---|---|---|
| Paiement direct possible | Oui | Oui | **Oui** (Stripe le permet ; il conseille « destination », écarté par Raphael) |
| rafals peut déclencher les versements | Non sans contrôles | Oui | **Oui** |
| **Le prestataire peut se verser lui-même** | Oui | **Oui** : « les comptes connectés peuvent toujours effectuer des versements manuels » | **Non** : le prestataire gère son RIB, la plateforme décide des versements |
| Frais de carte | Payés par le prestataire | Payés par le prestataire | **Payés par rafals** (réglage Express documenté : frais à la charge de la plateforme) ; récupérables en augmentant la commission prélevée |
| Frais de contestation (20 € en France) | Prestataire | Prestataire | **rafals** (récupérables) |
| Compte du prestataire en négatif (non remboursé) | Stripe | Stripe | **rafals** |
| Frais Connect payés par rafals | Aucun | Aucun (à confirmer) | ~**2 € par prestataire payé dans le mois** + **0,25 % + 0,10 € par versement** (tarif France, à revérifier) |
| Changer de type ensuite | — | — | **Impossible** pour un compte existant (0 compte au 30/11/2026 : aucun à migrer) |

**Conclusion** : seul Express garantit la règle N3 (« le prestataire reçoit son argent après la prestation »). Les contrôles de plateforme laissent le prestataire vider son compte Stripe avant la fin de la prestation. En contrepartie, avec Express, **rafals paie les frais et répond des pertes** : les contestations, les versements échoués et un niveau de garde raisonnable deviennent indispensables. À confirmer en mode test : Stripe accepte-t-il un compte Express avec les frais payés par le prestataire (combinaison non documentée ; Stripe refuse les combinaisons interdites à la création du compte).

### N7. Garder l'argent avant le versement : ce que permet Stripe
- Versement **manuel** (déjà le réglage du code) : Stripe garde l'argent sur le compte du prestataire jusqu'à ce que rafals le verse, **au plus 90 jours en France** (« tous les autres pays : 90 jours » ; Thaïlande 10 jours, États-Unis 2 ans).
- Stripe décrit exactement le cas de rafals comme l'usage normal : « attendre que le service soit terminé et confirmé avant de verser au prestataire ». Il déconseille de garder l'argent sans raison claire.
- Rendez-vous : versement 48 h après la fin → bien en dessous de 90 jours, **sauf** rendez-vous pris plus de ~85 jours à l'avance (une proposition peut aller jusqu'à 1 an : borne de l'audit du 14/11/2026).
- Arrhes de devis : dépassent 90 jours dès que les travaux finissent plus de ~85 jours après l'acceptation.
- Ce qui se passe au-delà de 90 jours : non précisé dans la documentation lue → **à vérifier en mode test** ; l'hypothèse prudente est un versement imposé par Stripe.
- Point juridique à garder en tête : l'argent reste sur le compte du prestataire, jamais chez rafals ; c'est ce qui permet à rafals de ne pas être un établissement de paiement.

### N8. Améliorations à construire (détail)
1. **Contestations bancaires** : écouter `charge.dispute.created`, `…updated`, `…closed` (sur les comptes des prestataires). Paiement passé « contesté », versement bloqué s'il n'est pas parti, prestataire et administrateur prévenus, **preuves envoyées à Stripe automatiquement** (proposition acceptée, rendez-vous confirmé, messages, absence ou non de réclamation, clic [Prestation terminée]). La banque tranche, pas rafals. Stripe ne rend pas tout seul la commission de rafals : à décider (Q2).
2. **Remboursements refusés ou échoués** : écouter `refund.failed` / `refund.updated` ; paiement « remboursement échoué », administrateur prévenu, nouvel essai ou autre moyen.
3. **Versements échoués** : écouter `payout.paid` et `payout.failed` (avec la raison). Un versement échoué désactive le RIB chez Stripe ; le prestataire est prévenu (mail + notification) de corriger son RIB, nouvel essai automatique ensuite. Aujourd'hui le paiement est noté « versé » dès la demande.
4. **Remboursement manuel** par l'administrateur : total ou partiel, motif obligatoire, au journal, client et prestataire prévenus ; protégé contre le double clic (clé unique).
5. **Suspension** d'un versement quand une réclamation est ouverte (N3, N4), levée quand elle est close.
6. **Notifications** : client, prestataire et administrateur, par mail et sur l'appareil, à chaque étape (payé, versé, suspendu, remboursé, contesté, versement échoué).
7. **Historique** complet par paiement : chaque étape, montant, numéro Stripe, auteur ; visible par l'administrateur (et en partie par le prestataire et le client).
8. **Doubles** : garder déjà les clés uniques ; en plus, noter le numéro de chaque message de Stripe traité pour ne jamais le traiter deux fois.
9. **Messages de Stripe** : déclarer le point de réception en **« Connect »** (sinon les paiements faits sur les comptes des prestataires ne sont jamais signalés) ; avant d'annuler une réservation non payée, **demander à Stripe** si le paiement a eu lieu (aujourd'hui, un message perdu = client débité, réservation annulée, jamais remboursé).
10. **Paiements arrivés après l'annulation** : déjà gérés (remboursement complet), à vérifier en mode test.

### N9. Changements nécessaires, fichier par fichier (rien n'est fait)
| Fichier | Changement |
|---|---|
| `backend/app/services/paiements.py` | `activer` : compte Express (réglages `controller`) ; `_page_de_paiement` : commission selon Q1 ; `_frais`, `net` : frais payés par rafals ; `_que_faire` : [Prestation terminée], réclamation qui suspend, garde des arrhes ; `_regler_devis` : plus de versement immédiat ; `_verser` : état « versement en cours » ; `recevoir` : contestations, versements, remboursements ; `_regler` : demander l'état à Stripe avant d'annuler ; nouvelle fonction de remboursement manuel ; limite des 90 jours. |
| `backend/app/services/stripe_api.py` | Inchangé pour l'essentiel ; éventuel secret du point de réception « Connect ». |
| `backend/app/routes/paiements.py` | Nouvelles adresses : [Prestation terminée], réclamation, remboursement manuel (administrateur), historique. |
| `backend/app/services/rendez_vous.py`, `services/devis.py`, `services/factures.py` | Bouton de fin, réclamation, avoir d'un remboursement manuel ou partiel. |
| `backend/app/reglages.py` | Délai de garde maximal (ex. 85 jours), réglages des contestations. |
| `backend/app/config.py`, `.env` | Clé de test Stripe ; secret du point de réception « Connect ». `docker-compose.yml` ne change pas. |
| Écrans (`frontend/src/…`) | Bouton [Prestation terminée], [Signaler un problème] sur un rendez-vous, onglets d'administration « Contestations », « Versements échoués », bouton « Rembourser », historique d'un paiement. |
| `backend/tests/test_paiements.py` + `tests/fiches/test_fiche_paiement.py` | Nouveaux cas (contestation, versement échoué, remboursement manuel, suspension, garde des arrhes). |
| Règles | Ce fichier, `RM-DEVIS.md` (arrhes), `RM-RENDEZ-VOUS.md` (fin et réclamation), `RM-ADMINISTRATION.md`. |

### N10. Conséquences sur la base (MLD à valider par Raphael avant tout SQL, puis `schema_v39.sql`)
- `paiement` : nouveaux états (ex. « suspendu », « versement en cours », « versement échoué », « contesté », « remboursement échoué ») → la règle `paiement_statut_connu` et `paiement_verse_coherent` changent ; rubriques possibles : numéro de la page de paiement Stripe (pour demander son état), numéro et dates de la contestation, raison d'un versement échoué.
- `rendez_vous` (et devis) : date du clic [Prestation terminée].
- **Réclamation** : sans doute une table à part (qui, quoi, quand, état, décision), car elle sert aux rendez-vous et aux devis.
- **Historique / messages de Stripe** : une table des messages reçus (numéro unique) ou l'usage du journal des actions existant.
- `prestataire` : type de compte Stripe (complet ou Express), pour les comptes déjà créés si un jour il y en a des deux sortes.
- Aucune donnée existante à transformer : 0 paiement, 0 compte Stripe au 30/11/2026.

### N11. Risques
- **Financiers** : avec Express, rafals paie les frais de carte, les frais Connect (~2 € par prestataire payé dans le mois) et les contestations non récupérables ; sur un petit paiement (15 €), les 5 % ne couvrent pas les frais (Q1). Contestations : 20 € chacune en France, possibles longtemps après le paiement (en général jusqu'à environ 120 jours selon la carte).
- **Techniques** : tout le code Stripe n'a tourné qu'avec un faux Stripe ; un point de réception mal déclaré fait perdre des paiements ; versements échoués aujourd'hui invisibles.
- **Juridiques** : arrhes (la loi peut obliger un professionnel qui annule à rendre le double) ; obligations d'une place de marché (information des clients, déclaration des revenus des prestataires) ; médiation de la consommation pour les litiges ; rafals doit être une entreprise pour passer Stripe en réel.

### N12. Décisions prises et questions ouvertes
**Prises par Raphael (30/11/2026)** : N1 (principe), N2 (A + C), N3 (fin d'une prestation), N4 (arrhes et solde gardés jusqu'à la fin).
**Ouvertes** :
- **Q1** Qui paie les frais de carte et Connect avec Express.
- **Q2** Qui supporte une contestation perdue (montant, 20 € de frais, commission).
- **Q3** Express ou contrôles de plateforme → la documentation montre que seul Express garantit N3 (N6) ; à confirmer par Raphael.
- **Q4** Rendez-vous et travaux au-delà de ~85 jours (limite de 90 jours).
- **Q5** Ce que change le clic [Prestation terminée] (versement plus tôt, ou simple preuve).
- **Q6** « Fin des travaux » d'un devis, et solde jamais payé.
- **Q7** Qui traite une réclamation (Raphael ne veut pas trancher les litiges complexes : délai, médiateur extérieur, remboursement automatique au-delà d'un délai…).

Sources (lues le 30/11/2026) : https://docs.stripe.com/connect/accounts · https://docs.stripe.com/connect/migrate-to-controller-properties · https://docs.stripe.com/connect/direct-charges-fee-payer-behavior · https://docs.stripe.com/connect/platform-controls-for-stripe-dashboard-accounts · https://docs.stripe.com/connect/manage-connected-account-payouts · https://docs.stripe.com/connect/manual-payouts · https://docs.stripe.com/connect/account-balances · https://docs.stripe.com/connect/disputes · https://docs.stripe.com/api/refunds · https://docs.stripe.com/api/webhook_endpoints/create · https://stripe.com/connect/pricing · https://stripe.com/fr/pricing · https://docs.stripe.com/disputes/how-disputes-work?locale=fr-FR

---

## N13. Décisions de Raphael du 30/11/2026 (2e série) — elles remplacent N3 à N12 là où elles diffèrent

> Écrit le 30/11/2026. **Rien n'est construit.** Légende : **DÉCIDÉ ET VALIDÉ** (par Raphael) · **À VÉRIFIER TECHNIQUEMENT** · **À VÉRIFIER JURIDIQUEMENT** · **À DÉCIDER PLUS TARD** · **DÉJÀ DÉVELOPPÉ** · **PRÉVU MAIS NON DÉVELOPPÉ**. Une recommandation de Claude est toujours écrite comme telle, jamais comme une décision.

### N13.1 Principe général — DÉCIDÉ ET VALIDÉ
- Stripe Connect est gardé ; le paiement est lié au **compte Stripe du prestataire** (paiement direct).
- rafals ne reçoit **jamais** les fonds sur son propre compte bancaire.
- Le prestataire reçoit son argent **après** la prestation, jamais au moment du paiement.
- La part de rafals est prélevée **automatiquement**. Le plus possible est automatique.
- **Aucune configuration Stripe Connect n'est encore choisie** (N13.9) : À DÉCIDER PLUS TARD, après les essais en mode test.

### N13.2 5 % de frais au total, payés par le client, frais Stripe compris — DÉCIDÉ ET VALIDÉ
- Le client paie le prix de la prestation **plus 5 %**. Ex. prestation à 100 € → le client paie **105 €**.
- Les frais de Stripe sont **dans** ces 5 €. rafals garde **ce qui reste** de l'enveloppe : sa part **varie** selon les frais réels de chaque paiement.
- rafals ne paie pas les frais de Stripe **en plus** ; on n'ajoute **jamais** les frais de Stripe par-dessus les 5 %.
- Calcul exact et transparent pour le client et le prestataire.
- Si les frais réels dépassent l'enveloppe : le signaler à Raphael et proposer des solutions **avant** de changer la règle.

**Contradiction avec les anciennes règles (signalée)** : jusqu'ici, « rafals garde 5 % du prix » était pris **chez le prestataire** (ex. 50 € payés, le prestataire reçoit environ 46,50 €), et le code fait cela (`commission()` dans `services/paiements.py`, `application_fee_amount`). **Règle retenue désormais : N13.2** (le prestataire reçoit le prix entier, le client paie 5 % en plus). Les formules A, B, C de la question Q1 (N12) sont **remplacées**. Le code n'est pas encore changé : PRÉVU MAIS NON DÉVELOPPÉ.

**Les frais officiels de Stripe** (lus le 30/11/2026 sur https://stripe.com/fr/pricing et https://stripe.com/fr/connect/pricing ; non contractuels, à relire avant la mise en ligne) :

| Ligne | Tarif affiché |
|---|---|
| Carte EEE standard | 1,5 % + 0,25 € |
| Carte EEE premium | 2,8 % + 0,25 € |
| Carte du Royaume-Uni | 2,5 % + 0,25 € |
| Carte internationale | 3,15 % + 0,25 € |
| Conversion de devise (cartes britanniques et internationales) | + 2 % |
| Litige reçu | 20,00 € |
| Réponse à un litige | 20,00 € (rendus si gagné) |
| Connect, « Stripe gère les tarifs » | aucun frais pour la plateforme |
| Connect, « Vous gérez les tarifs » | 2 € par compte actif par mois + 0,25 % + 0,10 € par versement |
| Versement instantané (les deux formules) | 1 % du montant |

**Ce qui reste à rafals sur l'enveloppe de 5 %** (calcul de Claude ; frais de carte sur le total payé ; un versement par paiement ; hors 2 € par mois et hors litiges) :

| Prestation | Total payé | Enveloppe | Carte EEE standard seule | Carte EEE standard + versement | Carte EEE premium + versement | Carte internationale + conversion + versement |
|---|---|---|---|---|---|---|
| 15 € | 15,75 € | 0,75 € | reste 0,26 € | reste **0,12 €** | reste **−0,08 €** | reste **−0,40 €** |
| 50 € | 52,50 € | 2,50 € | reste 1,46 € | reste **1,23 €** | reste **0,55 €** | reste **−0,68 €** |
| 100 € | 105,00 € | 5,00 € | reste 3,17 € | reste **2,82 €** | reste **1,46 €** | reste **−1,01 €** |

**L'enveloppe est dépassée** dans 3 cas : (1) cartes internationales avec conversion de devise ; (2) cartes premium sur les petits montants ; (3) les **2 € par prestataire et par mois** de la formule « vous gérez » (ex. un prestataire avec un seul paiement de 50 € dans le mois : 1,23 − 2 = **−0,77 €** pour rafals), et chaque litige (20 €). **Signalé à Raphael le 30/11/2026 ; règle non modifiée.** Solutions possibles (À DÉCIDER PLUS TARD, aucune choisie) :
- un minimum de frais pour les petits montants (ex. 5 % avec au moins 0,99 €) ;
- accepter une perte sur les cas rares (cartes hors Europe) ;
- refuser ou limiter les cartes hors Europe (à vérifier : possible avec les règles de Stripe Radar) ;
- regrouper les versements d'un même jour pour un prestataire (moins de frais de versement), sans retarder la règle des 48 h ;
- une configuration sans frais Connect, si elle garde la maîtrise des versements (N13.9).

**Comment faire un calcul exact** (À VÉRIFIER TECHNIQUEMENT en mode test) :
- si la plateforme paie les frais de Stripe (configuration de type Express) : commission prélevée = 5 €, Stripe facture ses frais à rafals → rafals garde exactement 5 € moins les frais réels ;
- si le prestataire paie les frais (tableau de bord complet) : les frais ne sont connus qu'après le paiement (type de carte) ; il faudrait prélever 5 € puis rendre au prestataire la part de commission égale aux frais réels (remboursement partiel de commission, possible dans l'API de Stripe : à essayer).

**À VÉRIFIER JURIDIQUEMENT — point important** : l'article L112-12 du Code monétaire et financier interdit au bénéficiaire d'un paiement de demander des frais **pour l'utilisation d'un moyen de paiement donné** (interdiction du « surcoût carte »). Si les 5 % ne sont demandés **que** quand le client paie par carte (rien en espèces), ils risquent d'être vus comme un surcoût carte interdit. Options possibles, sans choix : (a) des frais de service de rafals identiques **quel que soit** le moyen de paiement (espèces comprises : À PRÉCISER comment les percevoir) ; (b) des frais présentés comme le prix du service de mise en relation et de garantie de paiement, à faire valider ; (c) revenir à une commission prélevée chez le prestataire. Le client doit connaître le montant total **avant** de payer (article L112-13). À montrer à un juriste.

**À PRÉCISER** : les 5 % s'appliquent-ils aussi aux arrhes et au solde des devis (proposition de Claude : oui, à confirmer) ; sont-ils rendus au client en cas de remboursement total, et en cas de remboursement partiel ; que se passe-t-il pour les espèces (voir le point juridique).

### N13.3 Contestation bancaire perdue — DÉCIDÉ SUR LE PRINCIPE
- Le **prestataire** supporte le montant du paiement contesté (sous réserve de faisabilité technique et juridique).
- rafals **rend sa part** de commission sur ce paiement (Stripe ne la rend pas tout seul : remboursement de commission à faire par rafals).
- Les **frais de contestation** (20 € par litige reçu selon la page de tarifs française, plus 20 € si l'on répond, rendus si gagné) : **À DÉCIDER PLUS TARD**, après vérification auprès de Stripe de qui les paie dans la configuration retenue (la documentation de Stripe indique : frais payés par la plateforme si elle paie les frais de Stripe, sinon par le compte du prestataire).
- Contestations répétées : le compte du prestataire **peut être suspendu après examen** (seuil À DÉCIDER PLUS TARD).
- À VÉRIFIER TECHNIQUEMENT : en paiement direct, Stripe reprend **d'abord** le montant sur le solde du prestataire ; si le solde ne suffit pas, la responsabilité finale dépend de qui « répond des comptes négatifs » (Stripe ou la plateforme) selon la configuration. Avec une configuration de type Express, c'est la plateforme. Rien n'est certain tant que la configuration n'est pas choisie et essayée.
- À VÉRIFIER JURIDIQUEMENT : la possibilité de reprendre la somme sur les paiements suivants du prestataire (conditions à écrire dans les conditions générales des prestataires).

### N13.4 Versement après un rendez-vous — DÉCIDÉ ET VALIDÉ (remplace N3 et la question Q5)
- Le client peut cliquer **[Prestation terminée]** : le clic **enregistre une confirmation** (preuve), il **ne déclenche pas** de versement anticipé.
- Versement automatique **48 h après l'heure de fin prévue** du rendez-vous (DÉJÀ DÉVELOPPÉ pour cette partie : `_que_faire`, `VERSEMENT_APRES_FIN`).
- Une **réclamation** signalée avant le versement le **suspend** pendant le traitement (PRÉVU MAIS NON DÉVELOPPÉ ; voir `RM-RECLAMATIONS.md`).
- L'absence de clic ne bloque jamais le versement.
- À VÉRIFIER TECHNIQUEMENT : rendez-vous payé plus de ~85 jours à l'avance (limite de garde, N13.8).

### N13.5 Fin des travaux d'un devis — DÉCIDÉ ET VALIDÉ (remplace N4 sur ce point et la question Q6)
1. Le prestataire clique **[Travaux terminés]** (aujourd'hui « [Travail terminé] », DÉJÀ DÉVELOPPÉ).
2. Le client reçoit une notification (DÉJÀ DÉVELOPPÉ par mail ; notification sur l'appareil à vérifier).
3. Le client peut confirmer **[Prestation terminée]** (trace seulement, pas de versement anticipé) — PRÉVU MAIS NON DÉVELOPPÉ.
4. Ou **signaler un problème** (DÉJÀ DÉVELOPPÉ : « Signaler un problème » d'un devis ; il ne suspend aucun versement aujourd'hui) → devient une réclamation qui suspend — PRÉVU MAIS NON DÉVELOPPÉ.
5. Sans action du client : versement automatique **48 h après la date de fin prévue dans le devis**, sauf réclamation — PRÉVU MAIS NON DÉVELOPPÉ.
- **À PRÉCISER** (contradiction possible) : le versement part 48 h après la **date de fin prévue**, alors que l'étape 1 est le clic du prestataire. Que faire si les travaux prennent du retard et que le prestataire n'a pas cliqué à la date prévue (verser quand même, ou attendre le clic) ? Et s'il clique **avant** la date prévue ?

### N13.6 Arrhes et solde — DÉCIDÉ SUR LE PRINCIPE (remplace « versés sans attendre », lot 5.3)
- Arrhes et solde restent sur le compte Stripe du prestataire jusqu'à la fin des travaux, puis sont versés **ensemble** selon la règle des 48 h (N13.5) ; réclamation = suspension.
- **Confronté aux limites de Stripe (N13.8)** : impossible tel quel pour des arrhes payées plus de ~85 jours avant la fin des travaux.
- Contradiction avec `RM-DEVIS.md` (« arrhes versées sans attendre, pour acheter les matériaux ») : **règle retenue désormais : N13.6.** Conséquence pour le prestataire : il avance l'achat des matériaux.

### N13.7 Client qui ne paie jamais le solde — DÉCIDÉ ET VALIDÉ
- Rappels automatiques (DÉJÀ DÉVELOPPÉ : 3 et 10 jours après, `DEVIS_RELANCES_SOLDE`) ; délais définitifs À DÉCIDER PLUS TARD.
- Le solde reste dû ; le prestataire ne reçoit pas le solde tant qu'il n'est pas payé.
- Les arrhes ne sont **pas versées** tant que le problème n'est pas résolu.
- Problème complexe → dossier transmis à un **professionnel externe** (`RM-RECLAMATIONS.md`) ; Raphael n'intervient pas.
- À VÉRIFIER JURIDIQUEMENT : conséquences contractuelles du non-paiement, sort définitif des arrhes.
- À VÉRIFIER TECHNIQUEMENT : arrhes bloquées plus de 90 jours si le litige dure (N13.8).

### N13.8 Garder l'argent avant le versement — À VÉRIFIER / DÉCISION TECHNIQUE À PRENDRE
- **Source officielle trouvée** (consultée le 30/11/2026) : en versement **manuel**, Stripe garde l'argent sur le compte du prestataire jusqu'à ce que la plateforme le verse, et il faut le verser dans un délai qui dépend du pays : **Thaïlande 10 jours, États-Unis 2 ans, tous les autres pays 90 jours** (https://docs.stripe.com/connect/manual-payouts ; même tableau dans https://docs.stripe.com/connect/account-balances). La France entre dans « tous les autres pays ».
- Stripe y décrit le cas de rafals comme l'usage normal (attendre que le service soit terminé et confirmé) et déconseille de garder l'argent sans raison claire.
- **Non trouvé** : ce qui se passe au-delà de 90 jours (versement imposé ? blocage ?) ; si le délai diffère selon le type de compte ; si l'outre-mer suit la même règle que la métropole. **À VÉRIFIER** (mode test, support Stripe).
- Aujourd'hui : une proposition peut aller jusqu'à **1 an** à l'avance, un devis prévoir des travaux jusqu'à **2 ans** (bornes de l'audit du 14/11/2026). Ces cas dépassent 90 jours.

Solutions possibles (aucune choisie) :

| Solution | Avantage | Limite | Pour le client | Pour le prestataire |
|---|---|---|---|---|
| 1. Payer les arrhes par carte **plus tard** (ex. 30 jours avant le début des travaux) | Reste sous 90 jours | Le client peut ne pas payer à ce moment-là | Paie plus tard | Pas d'argent garanti avant |
| 2. Paiement **par étapes** (une partie à chaque étape terminée) | Chaque partie reste peu de temps en attente | Plus de paiements, plus de frais fixes (0,25 €) | Paie plusieurs fois | Reçoit au fil des étapes |
| 3. **Carte enregistrée**, prélevée plus tard automatiquement | Une seule action du client | Carte expirée ou refusée ; authentification forte possible ; à vérifier en paiement direct | Rien à refaire | Risque de prélèvement refusé |
| 4. **Plafond** : carte seulement si la fin est dans les 85 jours, sinon paiement « en direct » | Simple | Pas de garantie rafals pour les longs travaux | Moins de choix | Encaisse lui-même |
| 5. **Versement forcé** à 85 jours, client prévenu | Respecte Stripe | Le prestataire est payé avant la fin | Perd la garantie au-delà | Payé plus tôt |

### N13.9 Configuration Stripe Connect — AUCUNE CHOISIE (À DÉCIDER PLUS TARD)
D'après la documentation officielle (consultée le 30/11/2026 ; sources en fin de partie) :

| | Tableau de bord **complet** (code actuel) | Complet + **contrôles de plateforme** | **Express** | **Aucun tableau de bord** (ancien « Custom ») |
|---|---|---|---|---|
| Paiement direct | Oui | Oui | Oui (Stripe conseille plutôt « destination », écarté par Raphael) | Oui |
| rafals déclenche les versements | Non | Oui | Oui | Oui |
| Le prestataire peut se verser lui-même | Oui | **Oui** (« les comptes connectés peuvent toujours effectuer des versements manuels ») | Non (il gère son RIB) | Non |
| Suspendre un versement en cas de réclamation | Non garanti | Non garanti (il peut se verser) | Oui | Oui |
| Rembourser depuis rafals | Oui | Oui | Oui | Oui |
| Frais de carte payés par | Prestataire | Prestataire | rafals (réglage Express documenté) | rafals |
| Comptes négatifs non récupérés | Stripe | Stripe | rafals | rafals |
| Frais Connect | Aucun | Aucun (à confirmer) | 2 €/compte actif/mois + 0,25 % + 0,10 € par versement | Idem, et rafals construit tout l'espace du prestataire |
| Changer ensuite | — | — | Impossible pour un compte existant (0 compte au 30/11/2026) | Idem |

**Recommandation de Claude (pas une décision)** : seule une configuration où le prestataire n'a pas la main sur ses versements (Express, ou aucun tableau de bord) garantit « argent après la prestation » et la suspension en cas de réclamation ; Express demande beaucoup moins de travail que « aucun tableau de bord ». Mais Express n'est **pas prouvé obligatoire** : à confirmer en mode test (combinaisons de réglages acceptées par Stripe, frais réels, comportement des versements manuels).

### N13.10 Ce que deviennent les questions de N12

| Question | État au 30/11/2026 |
|---|---|
| Q1 Frais de carte et Connect | **Remplacée** par N13.2 (5 % au total, payés par le client) ; dépassements signalés |
| Q2 Contestation perdue | **Décidée sur le principe** (N13.3) ; frais de 20 € à décider |
| Q3 Express ou contrôles de plateforme | **Ouverte** (N13.9) |
| Q4 Rendez-vous et travaux au-delà de ~85 jours | **Ouverte** (N13.8) |
| Q5 Effet du clic [Prestation terminée] | **Décidée** : trace seulement (N13.4) |
| Q6 Fin des travaux, solde impayé | **Décidée** (N13.5, N13.7), avec 2 points À PRÉCISER |
| Q7 Qui traite une réclamation | **Décidée** : règles automatiques simples, puis professionnel externe (`RM-RECLAMATIONS.md`) |

### N13.11 Déjà développé / prévu
- **DÉJÀ DÉVELOPPÉ** (testé avec un faux Stripe seulement, jamais avec le vrai) : paiement direct + commission prélevée chez le prestataire, 30 min pour payer, versement 48 h après la fin, remboursements automatiques, paiement arrivé après annulation remboursé, clés uniques contre les doubles, relances du solde, [Travail terminé], « Signaler un problème » d'un devis.
- **PRÉVU MAIS NON DÉVELOPPÉ** : 5 % payés par le client (N13.2), [Prestation terminée], réclamations et suspension, arrhes et solde gardés, contestations bancaires, remboursements et versements échoués, remboursement manuel, historique visible, configuration Stripe choisie.

Sources ajoutées le 30/11/2026 : https://stripe.com/fr/pricing · https://stripe.com/fr/connect/pricing · https://docs.stripe.com/connect/disputes · https://docs.stripe.com/connect/account-balances · https://www.legifrance.gouv.fr/codes/id/LEGIARTI000035405951/2018-01-13 (article L112-12 du Code monétaire et financier) · https://www.inc-conso.fr/content/comment-payer-avec-sa-carte-bancaire-0

---

## N14. Décisions de Raphael du 03/12/2026 — nouveau modèle économique (remplace N13.2 et la commission prise à chaque paiement)

> Écrit le 03/12/2026. **Documentation seulement : rien n'est construit.** Légende : **DÉCIDÉ** · **DÉJÀ DÉVELOPPÉ** · **PRÉVU** · **À VÉRIFIER (technique / juridique)** · **À DÉCIDER** · **REMPLACÉ**.

### N14.1 Ce qui est remplacé
| Ancienne règle | Où | Remplacée par |
|---|---|---|
| Commission de 5 % prélevée à chaque paiement par carte (`application_fee_amount`) | § « Commission de rafals » (02/10/2026), code `COMMISSION_POURCENT = 5` | Commission **facturée au prestataire une fois par mois** (N14.2) |
| « Aucune commission sur les espèces » | idem | Commission aussi sur les paiements **hors Stripe**, avec justificatif (N14.3) |
| **5 % de frais payés par le client**, frais Stripe compris (ex. 100 € → 105 €) | N13.2 (30/11/2026) | **ABANDONNÉ** : le client ne paie **aucun supplément** à rafals |
| Arrhes « versées sans attendre » | § Mise en œuvre, `RM-DEVIS.md` | Déjà remplacé le 30/11/2026 (N13.6), confirmé le 03/12/2026 |
- Conséquence heureuse : le risque juridique du « surcoût carte » (N13.2, article L112-12) **disparaît**, puisque le client ne paie plus rien en plus selon le moyen de paiement.

### N14.2 Commission — DÉCIDÉ sur le principe
- Le client **choisit son moyen de paiement** (carte, espèces, chèque, virement…).
- Pour recevoir un paiement par carte, le prestataire doit avoir un **compte Stripe** relié (DÉJÀ DÉVELOPPÉ).
- rafals **facture sa commission au prestataire une fois par mois**.
- **Taux : À DÉCIDER.**
- **Mode de règlement : À DÉCIDER** — prélèvement automatique ou facture à payer.
- La facture mensuelle de commission existe déjà dans le code (R-2026-0001…, le 1er du mois, seulement sur les paiements par carte, et seulement si l'identité de rafals est remplie dans `.env`) : PARTIELLEMENT DÉVELOPPÉ.
- Exemple 1 (taux fictif de 5 %, pour l'illustration seulement) : en novembre, Léa encaisse 800 € par carte et 200 € en espèces → facture du 01/12 : commission sur 1 000 €.
- Exemple 2 : Karim n'a rien encaissé en novembre → pas de facture.
- **Contradiction signalée (À DÉCIDER)** : N13.1 (30/11/2026) disait « la part de rafals est prélevée automatiquement » sur chaque paiement. Facturer une fois par mois veut dire que, sur un paiement par carte, rafals **ne prend plus rien au moment du paiement** (ou prend une avance ?). Deux possibilités : (a) aucune commission au paiement, tout est facturé le mois suivant ; (b) prélèvement automatique au paiement par carte + facture mensuelle récapitulative (ce que fait le code aujourd'hui), et facture à payer seulement pour les paiements hors Stripe.

- **REMPLACÉ le 11/12/2026 (commission prise à chaque paiement, voir § « Lot 19.5 »)** — TRANCHÉ par Raphael le 03/12/2026 : « Tout en fin de mois » (possibilité (a)). Rien n'est pris au moment du paiement par carte : le prestataire reçoit le prix entier ; la commission (carte + hors carte) est facturée en une fois le 1er du mois suivant. Ex. (taux fictif 5 %) : Paul paie 100 € par carte à Léa le 10/12, Léa reçoit 50 € en espèces le 15/12 → Léa reçoit 100 € sur son compte, puis le 01/01 une facture de 7,50 € à payer. **REMPLACE** le prélèvement à chaque paiement (`application_fee_amount`, code actuel). Risque signalé : une facture impayée ; que faire dans ce cas : À DÉCIDER (avec le mode de règlement, prélèvement ou facture). Conséquence pour Stripe (N14.6) : une formule où rafals paie les frais de carte lui coûterait sans rien encaisser au paiement.

### N14.3 Paiements hors Stripe (espèces, chèque, virement) — DÉCIDÉ sur le principe
- Le prestataire **fournit un justificatif** pour déclarer le paiement ; il sert à calculer la commission mensuelle.
- Ce qui existe : le bouton [Payé…] (espèces, chèque, virement) crée une facture pour un prestataire avec SIRET (DÉJÀ DÉVELOPPÉ) ; aucun justificatif n'est demandé.
- **À DÉCIDER** : forme du justificatif (photo du chèque ? reçu signé ? simple déclaration ?) ; que faire si le prestataire ne déclare rien (rafals ne peut pas vérifier un paiement en espèces).
- **À VÉRIFIER JURIDIQUEMENT** : règles des paiements hors Stripe (plafond légal des espèces entre un professionnel et un particulier, preuve, commission sur une somme que rafals n'a pas vue).

### N14.4 Versements — DÉCIDÉ (confirme N13.4 et N13.5)
- **Rendez-vous** : [Prestation terminée] du client = confirmation, **pas de versement anticipé** ; versement automatique **48 h après la fin prévue**, sauf réclamation signalée avant le versement. Versement 48 h : DÉJÀ DÉVELOPPÉ (faux Stripe seulement) ; bouton et suspension : PRÉVU.
- **Devis** : arrhes et solde restent sur le compte Stripe du prestataire jusqu'à la fin des travaux ; versés **ensemble 48 h après la fin**, sauf réclamation ; le prestataire clique [Travaux terminés] ; le client est averti et confirme ou signale un problème ; sans action du client, versement 48 h après la **date de fin prévue**, sauf réclamation. PRÉVU.
- **Solde jamais payé** : rappels automatiques ; solde dû ; pas de versement tant qu'il n'est pas payé ; arrhes non versées tant que ce n'est pas résolu ; cas complexe → service humain externe. PRÉVU (rappels DÉJÀ DÉVELOPPÉS).
- **Retards de travaux** : réglés entre client et prestataire ; rafals ne s'en mêle pas, **sous réserve de validation juridique**.
- Toujours **À PRÉCISER** (N13.5) : travaux en retard sans clic à la date prévue ; clic avant la date prévue.

### N14.5 Contestations bancaires (opposition du client à sa banque) — DÉCIDÉ sur le principe
- Contestation perdue : le prestataire supporte le montant (**sous réserve de faisabilité juridique et technique**) ; rafals **restitue sa part de commission** ; frais de contestation **À VÉRIFIER auprès de Stripe** ; contestations répétées → suspension possible **après examen**.
- Vérifié le 03/12/2026 sur https://docs.stripe.com/connect/disputes : en paiement direct, « Stripe tente toujours de débiter les montants contestés du solde du compte connecté » ; si ce n'est pas possible, « la responsabilité finale dépend de qui, de Stripe ou de la plateforme, est responsable des soldes négatifs ». Les frais de litige sont payés par la plateforme seulement si elle est désignée comme payeuse des frais (`controller.fees.payer = application`), sinon par le compte du prestataire. « Stripe ne rembourse pas automatiquement la commission de la plateforme » : la restitution est à faire par rafals.
- Avec une commission **facturée chaque mois**, « restituer sa part » veut dire : un avoir sur la facture de commission (proposition de Claude, À DÉCIDER).

### N14.6 Stripe Connect — AUCUNE FORMULE CHOISIE (comparaison mise à jour le 03/12/2026)
Vérifié sur https://docs.stripe.com/connect/accounts et https://docs.stripe.com/connect/manual-payouts (03/12/2026). La page « accounts » précise qu'elle décrit les types **hérités** et renvoie vers un « guide de plateforme interactive » pour les nouvelles plateformes (Accounts v2) : à relire avant de construire.

| Point demandé par Raphael | Tableau de bord complet (« Standard », code actuel) | Express | Aucun tableau de bord (« Custom ») |
|---|---|---|---|
| Contrôle des versements par rafals | Avec les « contrôles de plateforme » seulement ; le prestataire peut encore se verser lui-même (lu le 30/11/2026) | Oui : la plateforme fixe le calendrier | Oui : la plateforme gère calendrier et compte bancaire |
| Suspendre un versement (réclamation) | Non garanti | Oui | Oui |
| Remboursements | Possibles depuis rafals | Possibles ; la plateforme « gère les litiges et les remboursements » | Possibles |
| Contestations (paiement direct) | Compte du prestataire | « Plateforme » (tableau Stripe) | « Plateforme » |
| Soldes négatifs | Dépend du réglage ; la page ne tranche pas par type | idem | idem |
| Frais | Pas de frais Connect pour rafals | Frais supplémentaires (2 €/compte actif/mois + 0,25 % + 0,10 € par versement, tarif lu le 30/11/2026) | Idem + tout l'espace du prestataire à construire |
| Garde des fonds (travaux longs) | 90 jours au plus | 90 jours au plus | 90 jours au plus |

- **Nouveau point lié au modèle du 03/12/2026** : si rafals ne prélève plus de commission au moment du paiement (N14.2 a), une formule où **la plateforme paie les frais de carte** (cas documenté d'Express) ferait payer à rafals les frais de chaque paiement **sans rien encaisser avant la facture du mois suivant**, et avec le risque que le prestataire ne paie pas sa facture. À peser dans le choix.
- **Garde des fonds** : confirmé le 03/12/2026 sur la page officielle : « Vous devez verser les fonds dans le délai indiqué » : Thaïlande 10 jours, États-Unis 2 ans, **tous les autres pays 90 jours** (la France n'est pas citée, elle relève de « tous les autres pays » : déduction). **Ce qui se passe à 90 jours n'est pas décrit** sur cette page ; aucune différence par type de compte n'y figure. **À VÉRIFIER** auprès du support Stripe ou en mode test. Solutions pour les travaux longs : N13.8 (aucune choisie).
- **Responsabilités de rafals** (à confirmer par un juriste) : avec Express ou Custom, rafals répond des litiges et des pertes ; avec le tableau de bord complet, c'est surtout le prestataire, mais rafals ne contrôle pas les versements.
- **Recommandation de Claude (pas une décision)** : décider d'abord N14.2 (commission au paiement ou seulement en fin de mois), puis essayer Express et le tableau de bord complet avec contrôles en **mode test** avant de choisir.

### N14.7 Questions ouvertes (paiements)
1. Formule Stripe Connect. 2. Taux de commission. 3. Règlement de la commission (prélèvement ou facture). 4. Commission au paiement ou seulement en fin de mois (contradiction N14.2). 5. Justificatif hors Stripe et prestataire qui ne déclare pas. 6. Garde au-delà de 90 jours. 7. Frais de contestation. 8. Seuil de suspension après contestations répétées. 9. Règles juridiques des paiements hors Stripe et des contestations.

## N15. Décision de Raphael du 08/12/2026 — rafals gratuit et rafals prémium

> Écrit le 08/12/2026. **Documentation seulement : rien n'est construit.** Demande de Raphael, mot pour mot : « au début de rafals je publie un truc entièrement gratuit. avec pas beaucoup de fonctionnalités mais le minimum pour pouvoir que les prestataires etc fasse leur travaux […] rafals prénium ou dedans y'aura tout mais le rafals prénium sera gratuit mais la commition sera appliqé dessus ». Puis choix **« A »** : chaque prestataire choisit.

### N15.1 Les deux formules — DÉCIDÉ
- **rafals gratuit** : ouvert à tous dès le lancement. Le minimum pour travailler. **Aucune commission**, sur aucun paiement. Le client paie le prestataire directement (espèces, chèque, virement) ; pas de paiement par carte sur le site.
- **rafals prémium** : **aucun abonnement à payer**, toutes les fonctions sont ouvertes. La **commission de N14** s'applique (facturée une fois par mois, taux à décider).
- **Chaque prestataire choisit sa formule** (choix A du 08/12/2026). Les deux formules existent en même temps sur le site. Un client n'a pas de formule : il voit les fonctions du prestataire qu'il contacte.
- Au lancement, seul rafals gratuit est ouvert. Le prémium sort plus tard (date à décider).
- Exemple 1 (taux fictif de 5 %) : Léa est en gratuit, elle encaisse 300 € en espèces en janvier → aucune facture de rafals.
- Exemple 2 (taux fictif de 5 %) : Karim est en prémium, il encaisse 800 € par carte et 200 € en espèces en janvier → facture du 01/02 de 50 € (N14.2 et N14.3 : la commission porte aussi sur les paiements hors carte).

### N15.2 Ce qui est dans rafals gratuit — DÉCIDÉ sur le principe (liste proposée par Claude le 08/12/2026)
Comptes (inscription, connexion, mot de passe oublié, confirmation de l'e-mail, code sur un appareil nouveau, Mon compte, fermeture) · choix des métiers, profil avec photo, zone, SIRET facultatif et limites sans SIRET · page Trouver et page publique du prestataire · demandes des clients et propositions, demandes près de chez moi · messagerie · Mon agenda, réserver, accepter ou refuser, annuler, absences · avis (laisser, répondre, signaler) · notifications · mention « à régler directement au prestataire » · administration (comptes, métiers, signalements, modération par l'IA, suspension) · métier trouvé par l'IA · pages légales (conditions d'utilisation, mentions légales, confidentialité).

### N15.3 Ce qui s'ajoute dans rafals prémium — DÉCIDÉ sur le principe
Paiement par carte (Stripe), arrhes, versement après la prestation, réclamations, remboursements · devis, relance d'un devis, factures, document créé à l'accord · Mon activité (chiffres), Mes clients, chiffre d'affaires à déclarer, barre de TVA, rappels URSSAF · guide, création de l'auto-entreprise, déclaration à l'URSSAF · site vitrine, carte de visite, mise en avant, réductions · réservation directe ⚡ Immédiat, abonnements à un prestataire, alertes, refaire la même demande · agent personnel IA, recommandations · plusieurs établissements ou agences · services à la personne, avance immédiate · bloquer un client, notation du client, pastilles de comportement.

### N15.4 Comment ce sera construit — DÉCISION TECHNIQUE DE CLAUDE
- **Rien n'est effacé du code.** Chaque prestataire aura une formule (`gratuit` ou `premium`) ; le serveur refuse une fonction prémium à un prestataire en gratuit, et les écrans la cachent (même principe que les cadenas « sans SIRET »).
- Un interrupteur général dans les réglages dit si le prémium est ouvert ; au lancement il est fermé.
- Changer de formule prend effet **le 1er du mois suivant**, pour que la facture mensuelle de commission (N14.2) porte sur un mois entier dans une seule formule. Ex. : Karim passe en prémium le 12/03 → prémium à partir du 01/04.

### N15.5 Questions ouvertes
1. Date de sortie du prémium : **pas encore connue** (Raphael, 08/12/2026 : « date de sortie jsp »). 2. Taux de commission (déjà N14.7).
3. ~~Paiement par carte dès la sortie du site, ou seulement avec la mise à jour du prémium ?~~ **TRANCHÉ par Raphael le 11/12/2026 (« oui » à « carte dès la sortie »)** : la carte est ouverte dès la sortie, dans le gratuit (0 %). Conséquence : la sortie attend la micro-entreprise de rafals (SIRET), l'accord de Stripe et l'essai complet avec les clés de test (lot 17.3). Sortie en gratuit seul (`PREMIUM_OUVERT=false` en ligne) ; le prémium arrive dans une mise à jour, après « Être mis en avant » et « Mon site ».

### N15.6 Revenir en gratuit — DÉCIDÉ (Raphael, 08/12/2026 : « oui il pourras revenir »)
- Un prestataire prémium peut revenir en gratuit ; comme tout changement de formule, cela compte **le 1er du mois suivant** (N15.4).
- Le mois où il était encore en prémium reste facturé normalement (N14.2).
- Ses devis et factures déjà faits sont **gardés et lisibles** (une facture doit être conservée), mais il ne peut plus en créer (décision de Claude).
- Exemple 1 : Karim demande le gratuit le 20/04 → prémium jusqu'au 30/04, facture de commission d'avril le 01/05, gratuit à partir du 01/05.
- Exemple 2 : Karim, en gratuit depuis le 01/05, ouvre sa facture n° 12 de mars → il la voit et la télécharge, mais le bouton [Faire un devis] a un cadenas.

### N15.7 Mise en place du 08/12/2026 — CONSTRUIT, À VÉRIFIER par Raphael
- **Changement de Raphael du 08/12/2026, mot pour mot** : « le payement doit etre dans le gratuit facturation automatique enfin tout ce qu'il y a dans argent ». **Passent dans rafals gratuit** : paiement par carte, arrhes, versement après la prestation, réclamations, remboursements, devis, relance d'un devis, factures automatiques, document créé à l'accord. N15.2 et N15.3 sont complétés par ce point.
- **Décisions de Claude en construisant** (à relire) :
  - passer en prémium compte **tout de suite** (N15.4 disait « le 1er du mois suivant » : un bouton qui ne fait rien avant un mois semblait cassé) ; revenir au gratuit compte toujours le 1er du mois suivant (N15.6) ;
  - restent **dans le gratuit** car ce sont des fonctions du client ou indispensables pour trouver du travail : abonnements à un prestataire, alertes des nouvelles demandes, refaire la même demande, notation du client, guide et création de l'auto-entreprise ;
  - **cadenas prémium construits** : Mes clients, encaissé hors rafals et barre de TVA, carte de visite, déclarer à l'URSSAF, « ⚡ Réservation immédiate » ; tuiles « Être mis en avant » et « Mon site » (pas encore construites) avec 🔒 ;
  - les prestataires déjà inscrits sont passés en prémium (`schema_v42.sql`) pour que rien ne disparaisse ; un nouveau commence en gratuit ;
  - interrupteur `PREMIUM_OUVERT` dans `.env` : `false` par défaut (lancement : tout le monde en gratuit), `true` sur le PC pour essayer.
- **TRANCHÉ par Raphael le 08/12/2026, mot pour mot** : « Dans le gratuit, il n'y a plus de commission. Donc, oui, il n'y a plus les 5%. Genre, moi, je ne touche plus rien dans le gratuit. Et dans le payant, par contre, à ce moment-là, là, je toucherai les 5%. » **CONSTRUIT** : `paiements.commission()` renvoie 0 en gratuit (rien n'est envoyé à Stripe pour rafals) et 5 % en prémium ; les frais de Stripe restent au prestataire dans les deux cas. Ex. Léa, gratuit, payée 50 € par carte : rafals 0 €, Stripe 1,00 €, Léa 49,00 €. Karim, prémium, payé 50 € : rafals 2,50 €, Stripe 1,00 €, Karim 46,50 €. Écrans : exemple de « Paiement par carte » et phrase de la fenêtre de proposition selon la formule ; colonne « Pour rafals » dans les paiements.
- **Idée de Raphael du même jour, construite (N15.8)** : quand le prestataire met son prix, écrire ce qu'il recevra après les 5 % (prémium). Ex. prix 105,00 € → « vous recevrez 99,75 € » ; pour recevoir 100,00 €, il faut mettre 105,26 €.

### N15.8 Suite du 08/12/2026 — CONSTRUIT, À VÉRIFIER par Raphael
- **Créer son auto-entreprise avec rafals : prémium seulement** (Raphael, mot pour mot : « mon auto entreprise on peut la créer que avec l'abonnement prenium enfin le prenuim quoi »). Remplace la décision de Claude de N15.7 qui la laissait dans le gratuit. Restent ouverts à tous : le guide « Je préfère le faire moi-même » et « J'ai déjà un SIRET » ; un dossier déjà envoyé se suit toujours. Sans profil de prestataire : il faut d'abord proposer ses services, puis passer en prémium.
- **« Vous recevrez … » sous les prix** (Raphael : « oui ») : en prémium seulement. Ex. 105,00 € → « Vous recevrez 99,75 € (5 % pour rafals) » ; 105,26 € → 100,00 €. Même arrondi que le serveur.
- **Tableau comparatif** dans « Paramètres › Ma formule » (Raphael : « je veux que y'ai les comparatifs […] entre les forfais et tout ») : une ligne par fonction, colonnes Gratuit / Prémium avec ✓, — ou un texte (0 € / 0 € d'abonnement, 0 % / 5 % de commission, « Bientôt »), colonne de sa formule surlignée. Liste dans `frontend/src/outils/formules.ts`.

## Lot 19.5 — Commission prise à chaque paiement, facture une fois par mois (CORRIGÉ le 11/12/2026, À VÉRIFIER par Raphael)

**Décision de Raphael du 11/12/2026, mot pour mot** : « que je touche la commission à chaque transaction. Donc à chaque fois que quelqu'un paye, je touche l'argent. Mais c'est la facture qui se fait par mois, pas la commission. Et […] la facture, du coup, elle liste tout ce que j'ai gagné pendant le mois. […] Ça le prélève automatiquement à chaque transaction. Du coup, ben, elle est forcément payée. » Elle **remplace** « Tout en fin de mois » (N14.2, 03/12/2026) et la version du 09/12/2026 gardée plus bas.
- **À chaque paiement par carte** (prémium), Stripe verse tout de suite sa part à rafals (`application_fee_amount`). Ex. coupe à 50,00 € : rafals 2,50 €, Stripe 1,00 €, Léa 46,50 €.
- **Remboursement** : rafals rend sa commission ; le paiement n'est pas sur la facture du mois.
- **Le 1er du mois**, une facture R-… par prestataire : **une ligne par paiement** du mois passé, total, « Commission prélevée automatiquement : rien à régler. » Ex. « 05/12 — Coiffeur, sur 50,00 € : 2,50 € » ; « 12/12 — Maçon, devis D-2026-0002 (solde), sur 100,00 € : 5,00 € ». Plusieurs pages si elle est longue. Toujours rien tant que rafals n'a pas son nom, son SIRET et son adresse dans `.env` (la commission, elle, est prise quand même).
- **Espèces, chèque, virement : commission aussi**, dès que la réservation ou le devis est passé par rafals. Raphael, 11/12/2026, mot pour mot : « la facture est faite automatiquement par rafale s'il est passé par le site. Et il doit payer sa commission. Et si il le fait au black, genre sans passer par rafale […] de toute façon je pourrais rien faire ».
  - **Payée tout de suite, sur la carte bancaire du prestataire** (CORRIGÉ le 11/12/2026, Raphael, mot pour mot : « je voulais que quand il paye en espèces, juste, il y a une facture qui se crée, et avec la commission de rafale, et il doit payer la commission de rafale sur le moment. Genre direct », puis « A, automatiquement, fait tout »). Le prestataire enregistre sa carte **une seule fois**, sur la page de Stripe, en passant en prémium ; rafals ne voit jamais le numéro, seulement « Visa •••• 4242 ». Une carte par compte, commune à ses agences.
  - Ex. 1 : Paul donne 50 € en espèces à Léa, elle clique [Payé…] → la facture de Paul se crée et 2,50 € partent aussitôt de la carte de Léa. Ex. 2 : devis de 1 190 € payé par chèque → 59,50 €.
  - **Moins de 0,50 €** (minimum de Stripe, soit moins de 10 € en espèces) : ajouté à la commission suivante. Ex. 8 € → 0,40 € en attente ; puis 50 € → 2,90 € en une fois.
  - **Frais de Stripe** sur ce prélèvement : payés par rafals (environ 0,30 € sur 2,50 €).
  - **Carte refusée** : le paiement du client reste noté ; un mail au prestataire, un nouvel essai 3 jours après (décision de Claude) ; une nouvelle carte est débitée tout de suite.
  - **Pas encore de carte** : la commission reste due ; elle est prise dès que la carte est enregistrée, ou reprise sur le paiement par carte d'un client. Ex. Marie paie 100 € par carte → rafals prend 5,00 € + 2,50 €.
  - **Jamais deux fois** : le prélèvement est enregistré avant d'être demandé à Stripe, avec une clé unique ; une panne est reprise 5 minutes plus tard.
  - **Quand elle est due** (décisions de Claude) : dès [Payé…] ; sinon toute seule 7 jours après la fin du rendez-vous (on ne peut alors plus signaler d'absence). Devis en direct : dès [Payé…], sinon 7 jours après [Travaux terminés], ou 30 jours après la fin prévue si personne n'a cliqué. Ne rien cliquer ne permet donc pas d'y échapper.
  - **Pas de commission** : rendez-vous annulé, absence signalée (sauf si l'administrateur décide qu'elle ne compte pas), problème de devis pas encore traité, devis annulé, rafals gratuit (0 %, figé ce jour-là : jamais réclamé plus tard).
  - Reprise sur le paiement par carte d'un client : **jamais plus de la moitié** pour rafals (décision de Claude) ; le reste attend le suivant. Ex. 50 € dus, paiement de 40 € → rafals prend 20 € (2 € + 18 €), 32 € restent dus.
  - Paiement par carte abandonné ou remboursé : ce qui avait été repris redevient dû.
  - **Rien avant le 12/12/2026** : aucun rendez-vous passé n'est réclamé.
  - Facture du mois : « 08/12 — Coiffeur, en direct, sur 50,00 € : 2,50 € », dans le mois où la commission devient due.
  - **Carte jamais enregistrée : TRANCHÉ par Raphael le 11/12/2026 (« B »)** : il a le prémium quand même, rien n'est bloqué ; il voit « Reste à payer : 60,00 € ». Ex. Karim ferme la page de Stripe sans donner sa carte → prémium ouvert, sa commission reste en attente jusqu'à ce qu'il l'enregistre ou qu'un client le paie par carte. Même chose si sa carte est toujours refusée.
  - Base : `db/schema_v59.sql` (table `commission_directe` ; `paiement.commission_directe_centimes`), `db/schema_v60.sql` (tables `carte_commission`, `prelevement_commission`). Code : `services/commission_directe.py`, `services/prelevements.py`. Tests : `test_commission_directe.py`, `test_prelevements.py` (Stripe simulé ; à essayer avec les clés de test de Stripe).
- **Taux** : toujours 5 % ; Raphael veut le baisser (« on va plutôt diminuer à 2 ou 3, on verra ») : **À DÉCIDER**. À changer : `COMMISSION_POURCENT` (serveur et `outils/prix.ts`) et les textes « 5 % » des écrans.
- La facture de commission n'est jamais « à régler » : la commission est prise au paiement (carte), ou sur la carte du prestataire (en direct).

### Version du 09/12/2026 — REMPLACÉE le 11/12/2026

Met en œuvre N14.2 (« Tout en fin de mois ») et N14.3, avec le taux de N15 (0 % en gratuit, 5 % en prémium).

| Avant | Après (lot 19.5) |
|---|---|
| 5 % pris par Stripe au moment du paiement par carte (`application_fee_amount`) | **Rien n'est pris au paiement** : le prestataire reçoit le prix moins les seuls frais de Stripe |
| Facture R-… du 1er du mois : seulement les paiements par carte | Facture R-… du 1er du mois : **carte + réglé en direct** (espèces, chèque, virement) |
| Remboursement : rafals rend ses 5 % à Stripe | Rien à rendre ; un paiement remboursé **sort** de la facture du mois |

- **Carte** : la commission est calculée et gardée sur le paiement au moment où il est créé (`commission_centimes`, 0 en gratuit) ; la facture additionne celles des paiements payés ou versés du mois passé (un paiement remboursé ne compte pas).
- **En direct** : chaque facture de vente faite par [Payé…] (rendez-vous ou devis réglé en espèces, chèque ou virement) compte. Taux selon la formule du prestataire **le jour de cette facture**. Ex. prémium : devis de 1 190,00 € payé par chèque → 59,50 €.
- **Justificatif (décision de Claude, mode « tout seul »)** : la déclaration [Payé…] elle-même suffit (elle crée déjà une facture de vente au nom du prestataire, avec le moyen de paiement). Pas de photo demandée : plus simple, et rafals ne pourrait pas vérifier une photo d'espèces. Un prestataire sans SIRET n'a pas de facture de vente pour un rendez-vous réglé en direct : rien à facturer pour lui.
- **Règlement (décision de Claude)** : la facture de commission est une **facture à régler** (écran : « rafals · à régler »). Le moyen de la régler (virement à rafals, prélèvement) n'est pas encore construit : à décider avec la mise en ligne (lot 19.19). Que faire d'une facture impayée : **À DÉCIDER par Raphael**.
- **Exemple 1** : en novembre, Léa (prémium) encaisse 50 € par carte et 1 190 € par chèque → facture du 01/12 « Commissions de novembre 2026 » : « Commission de 5 % sur 1 paiement par carte » 2,50 € + « Commission de 5 % sur 1 paiement réglé en direct (espèces, chèque, virement) » 59,50 € = 62,00 €.
- **Exemple 2** : Karim est en gratuit → commission 0 → pas de facture.
- Écrans : Porte-monnaie › Paiements, colonne « Commission » (au lieu de « Pour rafals »), « Pour vous » = prix − frais de Stripe ; Paramètres › Paiement par carte : « Coupe à 50 € : Stripe 1,00 € de frais, vous recevez 49,00 € ; le 1er du mois, rafals vous facture 2,50 € (5 %) ».
- Code : `services/factures.py` `facturer_les_commissions`, `services/paiements.py` (`_page_de_paiement`, `net`, `_rembourser`). Tests : `test_factures.py::test_commission_aussi_sur_ce_qui_est_paye_en_direct`, `test_paiements.py`.

## N16. Quand créer le compte Stripe de rafals — DÉCIDÉ (Raphael, 13/12/2026 : « A »)

- **La carte est ouverte dès la sortie du site, à 0 %** (confirme N15.5, point 3). Raphael active son compte Stripe juste avant la sortie ; en attendant, un compte en mode test suffit.
- **Pourquoi pas plus tard** : le compte Stripe d'un prestataire se relie à celui de rafals ; sans lui, rien à relier. Et chaque prestataire doit donner son accord lui-même sur la page de Stripe : impossible de les relier tous d'un coup.
- **Quand le prémium ouvrira** : les prestataires déjà reliés n'ont rien à relier de nouveau ; la commission s'ajoute à chaque paiement par carte (`application_fee_amount`) de ceux qui ont choisi le prémium. Pour les paiements en direct, ils enregistrent leur carte une fois (lot 19.5).
- **Rappel** : en gratuit, 0 % pour rafals sur tous les moyens de paiement, facture faite normalement ; les frais de carte de Stripe restent payés par le prestataire.
- Ex. 1 : Karim se relie à la sortie, reçoit 100 € par carte en gratuit → rafals 0 €. Ex. 2 : il passe en prémium des mois après (5 %) → 100 € par carte, rafals 5 €, sans nouvelle page à remplir.
- **À demander à Stripe** : le SIRET de rafals est-il obligatoire pour activer le compte ? (pas trouvé dans leur documentation)

## N17. Relier le compte Stripe d'un prestataire — CONSTRUIT le 13/12/2026, 🔎 à vérifier par Raphael

Demande de Raphael, mot pour mot : « dès qu'un prestataire […] veut mettre dans sa fiche qu'il paye par carte tu mets un déroulé […] quand il crée le compte, ça s'associe automatiquement ». Raphael n'a pas encore de compte Stripe : tout est prêt, rien n'est ouvert.

- **Relié dès la création** : au clic sur [Activer le paiement par carte], rafals crée le compte Stripe du prestataire, déjà relié, et l'enregistre **avant** d'ouvrir la page de Stripe. S'il ferme la page, le compte n'est pas perdu : [Continuer chez Stripe].
- **Une seule page pour les deux cas.** Pas de compte : il donne son identité et son RIB. Déjà un compte : il se connecte avec, et Stripe **propose** de reprendre ses informations ; un compte à part est ajouté pour rafals, l'ancien ne change pas (« networked onboarding », https://docs.stripe.com/connect/networked-onboarding).
- **Pourquoi pas relier son ancien compte lui-même (« OAuth »)** : Stripe le déconseille aux nouvelles plateformes ; et les versements manuels de rafals (48 h) bloqueraient aussi l'argent de ses autres ventes.
- **Étapes vues à l'écran** : à activer · à finir · vérification · document demandé · refusé par Stripe · activé.
- **Page de Stripe expirée** (elle ne sert qu'une fois) : une nouvelle s'ouvre toute seule.
- **Liaison coupée** chez Stripe, ou compte fermé (message `account.application.deauthorized`) : plus de carte, un mail au prestataire, il peut en relier un autre.
- **Chaque paiement garde le compte qui l'a reçu** (`paiement.stripe_compte`, `schema_v62.sql`) : Ex. Léa change de compte le 10/01 ; Paul, qui a payé le 08/01, est remboursé par l'ancien compte. Si aucun compte n'est connu, rafals n'appelle pas Stripe (sinon l'argent partirait du compte de rafals).
- **Pour ouvrir, le jour venu** : 1. compte Stripe de rafals, type « plateforme » ; 2. `STRIPE_CLE_SECRETE` et `STRIPE_SECRET_WEBHOOK` dans `.env` ; 3. adresse `/api/stripe/evenements` déclarée chez Stripe pour les « comptes connectés » avec `checkout.session.completed`, `checkout.session.expired`, `account.updated`, `account.application.deauthorized`, et pour le compte de rafals avec les deux `checkout.session.*` (carte des commissions). Les comptes créés en mode test ne passent pas en mode réel.
- **À vérifier avec le vrai Stripe (lot 17.3)** : la reprise des informations d'un compte existant, et les versements manuels acceptés sur ces comptes.
- Code : `services/paiements.py` (`relier`, `page_de_stripe`, `etape`, `_delier`, `_compte_de`), `CartePaiementCarte.vue`, tests `test_liaison_stripe.py` (14).

## N18. Les 5 % ne sont écrits qu'en prémium — CONSTRUIT le 13/12/2026, 🔎 à vérifier par Raphael

Demande de Raphael, mot pour mot : « quand il y a un compte gratuit, il ne faut pas qu'il y ait écrit ce rafale vous prendra 5%. […] quand il passe en premium, c'est que là il y a écrit le 5% ».

- **Prémium fermé** (`PREMIUM_OUVERT=false` dans `.env`, au lancement) : tout le monde est en gratuit, même un compte enregistré en prémium. « 5 % » n'est écrit nulle part ; dans « Ma formule », la colonne Prémium dit « Bientôt », sans prix ni partie « Le prix ».
- **Prémium ouvert, compte gratuit** : pas de 5 % dans son travail (prix, carte, factures, paiements). Seule exception, « Ma formule », qui compare les deux : il doit connaître le prix avant de choisir.
- **Compte prémium** : les 5 % sont écrits partout où il en paie.
- **Anciens paiements faits en prémium** : la vue « Commission de rafals » et la colonne « Pour rafals » restent s'il y a eu une commission ; sinon elles n'apparaissent pas.
- Ex. 1 : Emma, gratuit, coupe à 50 € par carte → « rafals ne garde rien, Stripe 1,00 € de frais, vous recevez 49,00 € ». Ex. 2 : Karim, prémium → « rafals garde 2,50 € (5 %)… 46,50 € ».

## N19. Prémium fermé : aucun cadenas prémium — CONSTRUIT le 13/12/2026, 🔎 à vérifier par Raphael

Demande de Raphael, mot pour mot : « quand c false je ne doit pas voir les onglets avec le cadenas et par contre dans ma formule garde comme c'est avec le bientot sur premium ».

- **Prémium fermé** (`PREMIUM_OUVERT=false`) : ce qui est réservé au prémium est caché, au lieu d'avoir un cadenas.
  - **Mon activité** : les tuiles prémium disparaissent (Être mis en avant, Mes clients, Ma carte de visite, Mon site, Déclarer à l'URSSAF ou Mes encaissements). Un groupe vide disparaît aussi.
  - **Mon agenda › Réglages** : la ligne « Quand un client réserve » disparaît ; les réservations sont « Sur demande ». Le choix déjà enregistré n'est pas touché : il revient à l'ouverture du prémium.
  - **Mon auto-entreprise** : « … arrive bientôt », sans cadenas ; le guide et « J'ai déjà un SIRET » restent.
  - **Mon entreprise, Mes clients, la fiche d'un client, Ma carte de visite, Déclarer à l'URSSAF / Mes encaissements** (par leur adresse ou un ancien lien seulement) : « Cet espace ouvre bientôt. » [Revenir à Mon activité] (complété le 14/12/2026).
  - **Serveur** : une fonction prémium est refusée avec « Cette fonction ouvre bientôt. », sans renvoyer vers « Ma formule ».
  - **Rappels URSSAF par mail** : aucun tant que le prémium est fermé ; le choix « chaque mois / trimestre » est gardé et reprend à l'ouverture.
  - **Anciennes commissions** : la colonne « Pour rafals » reste dans Porte-monnaie › Paiements s'il y en a eu (N18 ; Raphael, « oui » le 14/12/2026).
  - **Ma formule** : inchangée, colonne Prémium « Bientôt ».
- **Prémium ouvert, compte gratuit** : les cadenas reviennent (N15).
- **Mails sur le seuil de TVA** : « Le détail est dans « Mon activité », sous « Encaissé en 2026 » » n'est écrit qu'à un compte prémium, le seul à voir cette carte. La TVA s'active toujours toute seule au seuil, pour tous.
- Les autres cadenas (diplôme, SIRET, accord des parents) n'ont rien à voir avec le prémium et restent.
- Ex. 1 : Karim, fermé → « Mon agenda », « Porte-monnaie », « Mes avis ». Ex. 2 : Karim, ouvert et gratuit → les mêmes, plus 5 tuiles avec 🔒.

## Simulation du 13/12/2026 : paiements par carte (🔎 à vérifier par Raphael)

Demande mot pour mot : « tu vas simuler un payement par carte enfin meme plusieurs pour voir si il peut y avoir un probleme par exemple une facture non automatique qui ne s'envoie pas ». Faux Stripe, base de test (`tests/test_paiements_simulation.py`, 12 tests).

**Ce qui marchait déjà** : 8 clients, 8 prix de 10,00 € à 499,99 € → 8 factures qui se suivent, 5 % de commission, comptes justes au centime, tout versé ; solde d'un devis de 1 190 € ; même message de Stripe reçu deux fois de suite.

**Règles ajoutées (8 problèmes corrigés)** :
1. **La facture est envoyée au client par mail** (avant : créée, mais jamais annoncée). Lien vers « Factures ». Ex. « rafals : votre facture F-2026-0012 ». Depuis le choix de Raphael du 13/12/2026, aussi en espèces, chèque et virement, au clic [Payé…].
2. **Facture qui plante** : le paiement est gardé, la facture est refaite toutes les 5 minutes (30 jours au plus). Jamais pour un prestataire dont le SIRET a été vérifié après le paiement (il a un reçu).
3. **Mail en panne** : le paiement et la facture sont gardés ; ce mail-là est perdu (noté dans le journal du serveur).
4. **Message de Stripe en retard ou perdu** : avant d'annuler au bout de 30 minutes, rafals demande à Stripe si c'est payé. Ex. Paul paie 50 € pendant que le serveur est éteint 1 h → son rendez-vous est confirmé (avant : annulé). Stripe ne répond pas → nouvel essai 5 minutes après, pendant 24 h au plus.
5. **Pas payé** : la page est fermée chez Stripe, on ne peut plus y payer après l'annulation.
6. **Payé deux fois** (ancienne page, puis nouvelle) : le second paiement est rendu en entier, avec un mail. Ex. solde de 1 190 € payé deux fois → 1 190 € rendus.
7. **Deux messages à la même seconde** : un seul est traité (avant : 4 mails de confirmation). Une ancienne page qui se ferme n'annule plus la nouvelle.
8. **Carte seulement** sur la page de Stripe : un prélèvement bancaire arrive des jours après, la réservation serait déjà annulée.

Sans clé de Stripe, le serveur ne lui demande plus rien.

**Pas corrigé, à faire avec le vrai Stripe en mode test** (déjà prévu, § N8) : contestation du client auprès de sa banque ; versement refusé par la banque du prestataire (rafals affiche « versé » quand même) ; remboursement fait par le prestataire directement chez Stripe (rafals ne le sait pas, pas d'avoir).

Base : `db/schema_v61.sql` (`paiement.stripe_page`, vide pour les paiements d'avant).
