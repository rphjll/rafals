# Réclamations et litiges — Règles métier (sujet 27)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Créé le 30/11/2026 à partir des décisions de Raphael du même jour. **Rien n'est construit.**
> Légende : **DÉCIDÉ ET VALIDÉ** · **À VÉRIFIER TECHNIQUEMENT** · **À VÉRIFIER JURIDIQUEMENT** · **À DÉCIDER PLUS TARD** · **DÉJÀ DÉVELOPPÉ** · **PRÉVU MAIS NON DÉVELOPPÉ**.
> Liens : `RM-PAIEMENTS.md` (§ N13 : suspension des versements, contestations bancaires), `RM-RENDEZ-VOUS.md`, `RM-DEVIS.md`, `RM-ADMINISTRATION.md`.

## Ce qui existe déjà (DÉJÀ DÉVELOPPÉ, avant cette règle)
- **Absences** : [N'est pas venu] / [Client absent], contestation sous 7 jours, l'administrateur tranche ; remboursement automatique par carte selon la décision (`RM-RENDEZ-VOUS.md`, lot 4.5).
- **Devis** : [Signaler un problème] après [Travail terminé] ; l'administrateur marque le problème « traité » ; **aucun remboursement ni suspension** n'en découle (`services/devis.py`, `signaler_probleme`, `traiter_probleme`).
- **Règle ancienne** (`RM-ADMINISTRATION.md`, § Litiges, 03/10/2026) : « rafals met en relation mais ne décide pas d'un remboursement à la place des deux personnes ». **Remplacée** par cette règle-ci pour les réclamations (contradiction signalée le 30/11/2026 ; règle retenue : celle de ce fichier).

## Pourquoi
Raphael (30/11/2026) : il ne veut pas gérer personnellement les litiges complexes. Les cas simples sont traités par des règles automatiques ; les cas complexes partent chez un professionnel externe.

## 1. Réclamations simples — DÉCIDÉ ET VALIDÉ, PRÉVU MAIS NON DÉVELOPPÉ
- Un bouton **[Faire une réclamation]** depuis une **réservation** (rendez-vous) ou un **dossier de devis**.
  - Ex. 1 : Julie, ménage du samedi : « La cuisine n'a pas été faite ».
  - Ex. 2 : Mme Dupont, muret : « Le muret penche de 5 cm ».
- Si la réclamation arrive **avant le versement**, le versement est **suspendu** pendant le traitement (`RM-PAIEMENTS.md` § N13.4 à N13.7).
- **Les deux parties sont informées** de chaque étape (mail, et notification sur l'appareil si activée).
- **Chaque étape importante est tracée** (qui, quoi, quand ; journal des actions).
- **Le prestataire peut donner sa version** et **contester** la réclamation.
- Les cas simples peuvent être traités **automatiquement**, selon des règles **précises et écrites** (liste À DÉCIDER PLUS TARD).
  - Pistes de Claude (pas des décisions) : le prestataire accepte la réclamation et propose lui-même un remboursement total ou partiel → appliqué automatiquement ; le client retire sa réclamation → versement reprend ; aucune réponse du prestataire dans un délai fixé → À DÉCIDER.
- **L'IA ne décide jamais seule** qu'un client ou un prestataire ment.
- **L'IA ne décide jamais seule** d'un remboursement.
  - Elle peut seulement aider (proposition de Claude, À DÉCIDER) : résumer le dossier, filtrer les textes injurieux (déjà le cas pour les messages), ranger les pièces.

## 2. Litiges complexes — DÉCIDÉ ET VALIDÉ, PRÉVU MAIS NON DÉVELOPPÉ
- Quand un dossier demande une vraie intervention humaine, il est **transmis à un professionnel ou un service externe spécialisé** dans la gestion des litiges.
- Ce professionnel **prend en charge le dossier jusqu'à sa résolution**.
- **Raphael n'intervient pas personnellement** dans ces dossiers.
- Le client et le prestataire sont **informés du suivi**.
- **Aucun partenaire n'est choisi** : ni nom, ni contrat, ni prix. **À PRÉCISER** : qui, comment le dossier lui est transmis, qui le paie, quels délais, comment sa décision s'applique au paiement (remboursement, versement).
- À VÉRIFIER JURIDIQUEMENT : obligations de **médiation de la consommation** (un professionnel qui vend à des particuliers doit proposer un médiateur ; à vérifier pour les prestataires et pour rafals) ; valeur de la décision du service externe ; mention dans les conditions générales.

## 3. Ce qui reste à préciser (À DÉCIDER PLUS TARD)
- Délai pour faire une réclamation (avant le versement, 48 h après la fin ? plus tard ?).
- Délai de réponse du prestataire, et ce qui se passe sans réponse.
- Liste exacte des cas « simples » et de leurs règles automatiques.
- Remboursement partiel : qui le calcule, plafond.
- Quand un dossier devient « complexe » (critères).
- Rapport avec la contestation bancaire (le client peut aussi faire opposition à sa banque : `RM-PAIEMENTS.md` § N13.3).
- Données gardées (pièces, photos, messages) et durée de conservation (RGPD).
- Limite de 90 jours de garde de l'argent chez Stripe si un dossier dure longtemps (`RM-PAIEMENTS.md` § N13.8).

## Qui peut faire quoi (prévu)
| Action | Client | Prestataire | Administrateur | IA | Service externe |
|---|---|---|---|---|---|
| Faire une réclamation | Oui | — | — | Non | — |
| Donner sa version, contester | — | Oui | — | Non | — |
| Proposer un remboursement | — | Oui | — | Non | Oui |
| Décider d'un remboursement | — | Oui (s'il l'accepte) | Selon règles à écrire | **Jamais seule** | Oui (litiges complexes) |
| Transmettre au service externe | — | — | Automatique selon critères (À DÉCIDER) | Non | — |

## Décisions de Raphael du 03/12/2026 (complètent et corrigent ce qui précède ; rien de construit)

> Légende : **DÉCIDÉ** · **PRÉVU** · **À DÉCIDER** · **REMPLACÉ**.

### Parcours « Faire une réclamation » — DÉCIDÉ
- Bouton depuis une **réservation** ou une **prestation** (rendez-vous ou devis).
- Cas **simples** : règles précises et automatiques. Cas **complexes** : **service humain externe spécialisé**.
- Le prestataire peut **toujours donner sa version et contester**.
- Les deux parties sont **informées de chaque étape** ; toutes les étapes sont **tracées**.
- L'IA ne décide jamais seule qu'une personne ment, ni d'un remboursement.
- **L'administrateur de rafals ne décide pas lui-même des remboursements dans les litiges complexes.**
- Les règles exactes de remboursement restent **À ÉTUDIER**.

### Absences — DÉCIDÉ (nouveau dans ce fichier)
- Le client ou le prestataire signale l'absence de l'autre ; contestation possible ; cas simples automatiques ; cas complexes au service externe ; **Raphael ne tranche pas**.
- **Supprimée** : la sanction automatique d'un client après 3 absences en 6 mois (`RM-RENDEZ-VOUS.md`, 03/12/2026).
- **REMPLACÉ** : « l'administrateur tranche » une absence contestée (30/09/2026, DÉJÀ DÉVELOPPÉ dans le code).

### Correction d'une contradiction du 30/11/2026
- Le tableau « Qui peut faire quoi » plus haut et le lot 17.6 parlaient d'un **remboursement manuel par l'administrateur**. Avec la décision du 03/12/2026, l'administrateur **ne décide pas** des remboursements dans les litiges complexes.
- Lecture proposée par Claude (**À DÉCIDER**) : l'outil de remboursement manuel peut rester, mais seulement pour **appliquer** une décision déjà prise (règle automatique, accord du prestataire, décision du service externe), jamais pour trancher. Chaque usage est tracé avec sa source.

### Ce qui reste à décider (liste complète)
1. Délai pour faire une réclamation (avant le versement de 48 h ? après ?).
2. Délai de réponse du prestataire, et ce qui se passe sans réponse.
3. Liste des cas simples et de leurs règles automatiques (pistes de Claude au § 1 et dans `RM-RENDEZ-VOUS.md`).
4. Critères de passage au service externe.
5. Choix du service externe (nom, contrat, prix, qui le paie, délais), transmission du dossier, application de sa décision au paiement.
6. Remboursement partiel : qui calcule, plafond.
7. Données gardées et durée (RGPD).
8. Lien avec la contestation bancaire et avec la limite de 90 jours de Stripe.
9. **À VÉRIFIER JURIDIQUEMENT** : médiation de la consommation, valeur de la décision du service externe, retards de travaux laissés aux deux parties, faisabilité des règles de remboursement.
