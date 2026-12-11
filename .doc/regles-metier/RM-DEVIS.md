# Devis — Règles métier (sujet 10)

> ⚠️ **03/12/2026 : nouvelles décisions de Raphael** en fin de fichier (« Décisions de Raphael du 03/12/2026 »). Elles remplacent certaines règles ci-dessous, gardées comme historique et marquées « REMPLACÉ » là-bas. Documentation seulement : rien n'est construit.

> Rédigé au lot 5.0, à partir des réponses de Raphael. En cours d'écriture. Point de départ : `archives/RM-ANNONCES.md` § « Sur devis » (le client envoie une demande écrite, avec photos, et le prestataire répond par un devis).

## Sans annonces (décision de Raphael du 04/10/2026 ; porte d'entrée « profil » construite le 09/10/2026, lot 9.2)
Les annonces sont retirées (`RM-PRESTATAIRES.md` § « Sans annonces »). Après les lots 8.3 et 8.4, seule la **porte d'entrée** du devis change (choix de Claude, proposés avec le MLD `MLD-retrait-annonces.html`) :
- Le client clique **[Demander un devis]** sur le profil d'un prestataire avec SIRET vérifié, et choisit un de ses métiers.
  - Exemple : Mme Dupont ouvre le profil de Paul, maçon, choisit « Maçon » et écrit « Muret de 5 mètres au fond du jardin », avec 2 photos.
- Ou le prestataire répond à une **demande publiée** par un devis au lieu d'une proposition simple.
  - Exemple : M. Petit publie « Refaire ma salle de bain » ; Karim clique [Répondre], puis [Faire un devis] : 1 800 €, arrhes de 30 %.
- **Moyens de paiement** : le prestataire les choisit en écrivant le devis (avant, ils venaient de l'annonce).
- Tout le reste ne change pas : lignes, arrhes, acceptation, jours de travaux, facture.
- **Préparé le 08/10/2026 (lot 9.1, `db/schema_v25.sql`)** : une demande de devis porte maintenant son métier (recopié de l'annonce, ex. demande n° 5 → « Plombier ») et peut porter la demande publiée dont elle vient ; l'annonce n'y est plus obligatoire. Les deux nouvelles portes d'entrée ci-dessus sont au lot 9.2.

**Construit le 09/10/2026 (lot 9.2)** : [Demander un devis] sur la page d'un prestataire au SIRET vérifié, avec le choix du métier s'il en a plusieurs. Le titre d'une demande de devis est le nom du métier (ex. « Maçon »).
- Refus : pas de SIRET vérifié ; métier que le prestataire n'exerce pas ; devis demandé à soi-même.
- **Moyens de paiement d'un devis (choix de Claude, différent de la ligne ci-dessus)** : « carte » si le prestataire a un SIRET vérifié et le paiement par carte activé, « en direct » toujours. Le choix par le prestataire en écrivant le devis demanderait une rubrique nouvelle dans la base (MLD à valider par Raphael).
- **Devis sur une demande publiée** (demande de Raphael du 25/11/2026, construit le même jour) : sous [Faire une proposition], le petit lien « ou un devis », pour les gros travaux. Seulement si le prestataire peut faire une proposition sur cette demande (métier, rayon, pas complète) **et** a un SIRET vérifié, et une seule fois par demande. Ex. Anne P. publie « Ballon d'eau chaude qui fuit » ; Karim, plombier au SIRET vérifié, envoie le devis de 450 €. En une seule fois : le devis est contrôlé (lignes, total, dates libres), puis la réponse à la demande est faite (elle compte dans les 10 réponses, ouvre la conversation et prévient le client), puis une demande de devis est créée au nom du client avec `demande_id` rempli, le titre et la description de la demande, et l'adresse de la demande (sauf si le client vient chez le prestataire). Ensuite tout suit les règles d'un devis normal. Si un contrôle échoue, rien n'est gardé et aucun mail ne part.

## Plus d'arrhes (choix B de Raphael du 11/12/2026)
Question de Raphael : « les arrhes est ce que c vrm utile pour mon site ? » ; réponse « B » : on les retire.
- Un **nouveau** devis n'a plus d'arrhes : le champ « Arrhes (%) » n'existe plus dans « Faire un devis », et le serveur met 0 % même s'il en reçoit. Par carte, le devis est accepté tout de suite, sans rien payer ; le client paie **tout** à la fin, après [Travail terminé]. En direct : rien ne change.
  - Exemple 1 : Karim envoie un devis de 1 800 € pour une salle de bain ; M. Petit l'accepte par carte → accepté aussitôt, 0 € payé ; à la fin, [Payer 1 800 €].
  - Exemple 2 : M. Petit annule avant les travaux → il n'a rien payé, Karim ne garde rien.
- Les devis envoyés **avant** le 11/12/2026 avec des arrhes gardent les règles ci-dessous (arrhes payées en acceptant, facture d'arrhes, arrhes gardées ou rendues à l'annulation), jusqu'à leur fin : leurs paiements et leurs factures existent déjà et ne s'effacent pas. Ex. les devis de démonstration de Karim (n° 20 attend encore son solde).
- Tests : `test_nouveau_devis_par_carte_sans_arrhes` ; les tests des arrhes vérifient un devis d'avant (`devis_d_avant`).

## Paiement d'un devis accepté : arrhes, puis solde (choix de Raphael le 02/10/2026)
- Le prestataire fixe des **arrhes** dans son devis (un pourcentage du total). Elles sont payées par carte **dès que le client accepte** le devis, et versées au prestataire sans attendre, pour qu'il puisse acheter ses matériaux.
- Le **reste (le solde)** est payé quand le prestataire déclare le travail terminé.
- rafals garde 5 % de chaque paiement (`RM-PAIEMENTS.md`).
  - Exemple : devis de Paul, maçon, 1 200 € avec 30 % d'arrhes → Mme Dupont paie 360 € en acceptant (rafals garde 18 €), puis 840 € à la fin (rafals garde 42 €).
  - Exemple : devis de 400 € avec 50 % d'arrhes → 200 € en acceptant, 200 € à la fin.
- **Le solde, le client le paie lui-même** après avoir vérifié le travail (choix de Raphael le 02/10/2026) : quand le prestataire clique [Travail terminé], le client reçoit un mail « Paul a terminé. [Payer 840 €] ». S'il n'est pas d'accord, il clique [Signaler un problème] et l'administrateur regarde. rafals relance un client qui tarde.
  - Exemple : Paul clique [Travail terminé] le 20/10 → Mme Dupont vérifie le muret et paie 840 € le 21/10.
  - Exemple : le muret penche → Mme Dupont clique [Signaler un problème] : « Le muret penche de 5 cm » → l'administrateur regarde.

## Durée de validité (choix de Raphael le 02/10/2026)
- Le prestataire choisit la date « Valable jusqu'au », **remplie d'avance à 30 jours** (réglage). Après cette date, le devis est « expiré » : le client ne peut plus l'accepter et doit en redemander un.
  - Exemple : devis envoyé le 02/10 → « Valable jusqu'au 01/11 » ; Paul peut mettre le 17/10 si le prix des matériaux bouge.
  - Exemple : Mme Dupont ouvre le devis le 05/11 → « Ce devis a expiré le 01/11 : demandez-en un nouveau. »

## Contenu : des lignes détaillées (choix de Raphael le 02/10/2026)
- Le devis est fait de **lignes** : libellé, quantité, prix à l'unité ; rafals calcule chaque ligne et le total (la loi demande un devis détaillé pour la plupart des travaux).
  - Exemple : « Parpaings — 40 × 3,50 € = 140,00 € » ; « Main-d'œuvre — 16 h × 45,00 € = 720,00 € ».
  - Exemple : « Déplacement — 1 × 30,00 € = 30,00 € ».

## TVA (choix de Raphael le 02/10/2026, vaut aussi pour les factures)
- ~~Le prestataire coche ou non « Je facture la TVA » dans son profil.~~ **Depuis le 17/10/2026** (demande de Raphael) : la TVA est désactivée au départ et s'active toute seule quand la barre de « Mon activité » est pleine (`RM-MON-ACTIVITE.md` § « La barre de la TVA »). « Non coché » = TVA désactivée, « Coché » = TVA activée.
- Non coché : une seule somme, avec la mention « TVA non applicable, art. 293 B du CGI ».
  - Exemple : Léa, coiffeuse auto-entrepreneuse → « Coupe et brushing — 50,00 € » + la mention.
- Coché : un taux par ligne (5,5 %, 10 % ou 20 %), et rafals affiche le total hors taxe (HT), la TVA et le total toutes taxes comprises (TTC).
  - Exemple : société de Paul → 1 000,00 € HT + 100,00 € de TVA à 10 % = 1 100,00 € TTC.
- Le client paie toujours le TTC ; les 5 % de rafals se calculent sur ce que paie le client (1 100 € → 55 €).

## Réservé aux prestataires avec un SIRET (choix de Raphael le 02/10/2026)
- Un devis est un document d'entreprise : seul un prestataire avec un SIRET vérifié peut publier une annonce « sur devis » et envoyer des devis. Pour les autres, le choix « sur devis » est grisé : « Réservé aux prestataires avec un SIRET. »
  - Exemple : Tom, 17 ans, sans SIRET → « Tonte — 20 € de l'heure » (espèces) possible, « Taille de haie — sur devis » impossible.
  - Exemple : Paul, maçon avec SIRET → « Muret de jardin — sur devis » possible.

## Modes de paiement d'un devis (choix de Raphael le 02/10/2026)
- Si l'annonce accepte les espèces, le client choisit en acceptant le devis : « Par carte sur rafals » (arrhes puis solde, rafals garde 5 %) ou « En direct avec le prestataire » (espèces, chèque… ; l'argent ne passe pas par rafals, sa commission est reprise sur un paiement par carte suivant, RM-PAIEMENTS « Lot 19.5 » ; le prestataire clique [Payé] quand il a reçu l'argent).
  - Exemple : Mme Dupont choisit la carte → 360 € en acceptant, 840 € à la fin.
  - Exemple : M. Leroy choisit « En direct » et paie Paul par chèque → Paul clique [Payé] ; rafals ne touche rien.
- Si l'annonce n'accepte que la carte, seul « Par carte sur rafals » est proposé.

## Date des travaux : le prestataire la propose dans le devis (décidé le 02/10/2026)
Réponses de Raphael, mot pour mot : « dans le calendrié de reservation », puis « paul et apres ils voient si tout est bon et si mme dupont refuse pour la date ils se mettent ok pour changer la date ».
- En écrivant le devis, le prestataire choisit les jours des travaux dans son calendrier de réservation (seulement des jours libres).
- Le client peut accepter le devis, ou cliquer [Demander une autre date] avec un message ; le prestataire change alors les dates et le devis revient au client (le reste du devis ne change pas).
- Les jours sont bloqués dans l'agenda quand le client accepte ; si le devis est refusé ou expire, rien n'est bloqué.
  - Exemple : Paul propose « du lundi 19/10 au mardi 20/10 » → Mme Dupont accepte → le 19 et le 20 sont bloqués dans l'agenda de Paul.
  - Exemple : Mme Dupont écrit « Je suis absente cette semaine-là, plutôt fin octobre » → Paul propose « du 26/10 au 27/10 » → elle accepte.

## Annulation d'un devis accepté (choix de Raphael le 02/10/2026)
- **Le client annule** → le prestataire **garde les arrhes**, et le client ne doit rien de plus.
  - Exemple : Mme Dupont annule le 10/10 → Paul garde 360 € ; les 19 et 20/10 se libèrent dans son agenda.
- **Le prestataire annule** → le client est **remboursé des arrhes**, repris sur les prochains versements du prestataire (frais de Stripe à sa charge, `RM-PAIEMENTS.md`).
  - Exemple : Paul annule le 15/10 → Mme Dupont récupère 360 €.
- **Le mot affiché : « arrhes », toujours expliqué** (décidé le 02/10/2026). Réponse de Raphael, mot pour mot : « bah un truc facile a comprendre ». En droit français, une somme que le client perd s'il annule s'appelle des « arrhes » (un « acompte » l'engagerait à payer tout le prix) ; pour qu'elle soit facile à comprendre, chaque fois qu'elle s'affiche, une explication l'accompagne.
  - Exemple sur le devis : « Arrhes : 360 € — payées maintenant, gardées par Paul si vous annulez. »
  - Exemple sur le bouton : [Accepter et payer 360 € d'arrhes].

## Le parcours d'un devis (résumé des choix ci-dessus)
1. Le client envoie une **demande écrite** depuis une annonce « sur devis » (texte, photos) — `archives/RM-ANNONCES.md`.
2. Le prestataire répond par un **devis** : lignes, TVA, arrhes en %, dates des travaux, « Valable jusqu'au ». Numéros par prestataire : D-2026-0001, D-2026-0002…
3. Le client **accepte** (et paie les arrhes s'il paie par carte), **refuse**, ou **demande une autre date**.
4. Le prestataire clique **[Travail terminé]** → le client paie le solde (ou le prestataire clique [Payé] s'il a été payé en direct).
- **États d'un devis** : envoyé → accepté → terminé → payé ; ou refusé, expiré, annulé (par le client ou le prestataire). Un devis n'est jamais effacé.
- Exemple : D-2026-0002 de Paul (1 200 €, arrhes 30 %) : envoyé le 02/10, accepté le 03/10 (360 €), terminé le 20/10, payé le 21/10 (840 €).
- Exemple : D-2026-0003 de Paul, envoyé le 02/10, sans réponse → expiré le 01/11.

## Mise en œuvre (lot 5.3, 03/10/2026 ; MLD `MLD-lot-5.3-devis.html` validé avec 5 choix)
- **Le prestataire peut décliner une demande** (motif facultatif, envoyé au client). Ex. « Je ne fais pas ce genre de travaux ».
- **Un seul devis par demande** ; refusé ou expiré : le client fait une nouvelle demande.
- **Les jours des travaux sont bloqués** dans l'agenda dès l'acceptation (« Travaux D-2026-0002 ») ; on ne peut pas les débloquer à la main (« pour les libérer, annulez le devis ») ; une annulation les libère. Un devis ne peut proposer que des jours libres (ni rendez-vous, ni congés).
- **« En direct »** : pas d'arrhes par rafals ; le prestataire clique [Payé] (espèces, chèque ou virement) quand il a tout reçu.
- **Au plus 5 photos par demande et 20 lignes par devis** ; demande de 10 à 2000 caractères.
- **Arrhes par carte** : le devis n'est accepté qu'une fois les arrhes payées (30 minutes pour payer, puis on peut recommencer) ; payées trop tard (devis refusé ou expiré entre-temps) : remboursées en entier.
- **Arrhes et solde** partent vers le prestataire sans attendre (pas de délai de 48 h : le client a vérifié le travail avant de payer le solde). Si le prestataire annule après avoir reçu les arrhes, Stripe les reprend sur son compte pour les rendre au client.
- **Rappels du solde** (choix de Claude, réglage) : 3 jours puis 10 jours après [Travail terminé], si le client n'a pas payé.
  - Exemple : travaux déclarés terminés le 20/10 → rappels les 23/10 et 30/10.
- **Numéros** : D-2026-0001, D-2026-0002… par prestataire et par année ; le taux de TVA (ou la mention 293 B) est figé dans le devis à l'envoi.
- Le client voit le téléphone du prestataire une fois le devis accepté.

## Relance d'un devis sans réponse (lot 10.3 ; décidé par Raphael le 07/10/2026 : « Prévenir Julie tout seul » ; construit le 12/10/2026)
Un devis envoyé auquel le client n'a pas répondu au bout de **3 jours** : rafals lui envoie **un seul mail**, tout seul. Le prestataire n'a rien à faire.
- Exemple 1 : Karim envoie le devis D-2026-0003 (120 €) à Julie le lundi 12/10 à 9 h. Jeudi 15/10 vers 9 h, Julie reçoit « Karim Benali attend votre réponse au devis D-2026-0003 » : « … Il est valable jusqu'au 11/11/2026 : acceptez-le ou refusez-le dans « Devis ». »
- Exemple 2 : Julie accepte le devis le mardi : aucun mail de relance.
- Pas de relance pour un devis déjà accepté, refusé, expiré, ou dont la date « Valable jusqu'au » est passée. Jamais de 2e relance.
- Précisé par Claude (à relire) : le délai est un réglage (`DEVIS_RELANCE_SANS_REPONSE`, 3 jours) ; **aucune rubrique n'a été ajoutée à la base** : la tâche de fond passe toutes les heures et n'envoie le mail que dans l'heure qui suit les 3 jours, comme pour le rappel du solde. Si le serveur est arrêté pendant cette heure-là, la relance ne part pas.

## Après l'audit du 14/11/2026 (corrections de Claude, à confirmer par Raphael)
- Total d'un devis : 1 000 000 € au plus. Travaux : début dans les 2 ans, durée d'1 an au plus.
- Un devis ne peut pas être accepté si le prestataire est en pause, bloqué ou arrêté.
- Un prestataire ne peut pas arrêter son activité, et un client ne peut pas fermer son compte, tant qu'un devis est « accepté » ou « terminé » (pas encore payé).
- Devis annulé par le client : « Vous gardez les arrhes » n'est écrit que si des arrhes ont été payées par carte.

## Décisions de Raphael du 30/11/2026 (pas encore construites)
> Détail complet : `RM-PAIEMENTS.md` § N13.5 à N13.8 ; réclamations : `RM-RECLAMATIONS.md`. **Rien n'est construit.**
- **Fin des travaux — DÉCIDÉ ET VALIDÉ** : (1) le prestataire clique [Travaux terminés] (aujourd'hui [Travail terminé], DÉJÀ DÉVELOPPÉ) ; (2) le client est prévenu ; (3) il peut confirmer [Prestation terminée] (trace seulement, aucun versement anticipé) ; (4) ou faire une réclamation ; (5) sans action, versement automatique **48 h après la date de fin prévue dans le devis**, sauf réclamation. PRÉVU MAIS NON DÉVELOPPÉ.
  - **À PRÉCISER** : travaux en retard sans clic du prestataire à la date prévue ; clic avant la date prévue.
- **Arrhes et solde gardés — DÉCIDÉ SUR LE PRINCIPE** : ils restent sur le compte Stripe du prestataire et sont versés **ensemble** 48 h après la fin des travaux ; réclamation = suspension. **Remplace** « arrhes versées sans attendre, pour acheter les matériaux » (§ « Paiement d'un devis accepté », 02/10/2026) : contradiction signalée, **règle retenue : celle du 30/11/2026**. Le prestataire avance donc ses matériaux.
  - **À VÉRIFIER TECHNIQUEMENT** : Stripe ne garde l'argent en versement manuel que **90 jours au plus** (tous pays hors États-Unis et Thaïlande, documentation consultée le 30/11/2026) ; un devis peut aujourd'hui prévoir des travaux jusqu'à 2 ans plus tard. Solutions possibles listées dans `RM-PAIEMENTS.md` § N13.8 ; **aucune choisie**.
- **Solde jamais payé — DÉCIDÉ ET VALIDÉ** : rappels automatiques (DÉJÀ DÉVELOPPÉ : 3 et 10 jours ; délais définitifs À DÉCIDER PLUS TARD) ; le solde reste dû ; le prestataire ne reçoit pas le solde non payé ; **les arrhes ne sont pas versées** tant que le problème n'est pas résolu ; problème complexe → professionnel externe (`RM-RECLAMATIONS.md`), sans intervention de Raphael.
  - **À VÉRIFIER JURIDIQUEMENT** : conséquences contractuelles du non-paiement ; sort définitif des arrhes ; règle légale des arrhes quand un professionnel annule (restitution au double possible).
- **« Signaler un problème »** (DÉJÀ DÉVELOPPÉ, sans effet sur l'argent) devient une **réclamation qui suspend le versement** : PRÉVU MAIS NON DÉVELOPPÉ.
- **5 % payés par le client** sur les arrhes et le solde : **À PRÉCISER** (`RM-PAIEMENTS.md` § N13.2).

## Décisions de Raphael du 03/12/2026 (documentation seulement, rien de construit)
- **Confirmé** : arrhes et solde gardés sur le compte Stripe du prestataire jusqu'à la fin des travaux, versés ensemble 48 h après la fin, sauf réclamation ; [Travaux terminés] → client averti → il confirme ou signale un problème → sans action, versement 48 h après la date de fin prévue (`RM-PAIEMENTS.md` § N14.4). PRÉVU.
- **Solde jamais payé** : rappels, solde dû, pas de versement, arrhes non versées tant que non résolu, cas complexe → service humain externe. PRÉVU (rappels DÉJÀ DÉVELOPPÉS).
- **Retards de travaux** : réglés entre client et prestataire, rafals ne s'en mêle pas, **sous réserve de validation juridique**.
- **[Faire une réclamation]** depuis un devis : remplace à terme « Signaler un problème » sans effet sur l'argent (`RM-RECLAMATIONS.md`, 03/12/2026).
- **Commission** : facturée au prestataire chaque mois, taux à décider ; plus de « 5 % payés par le client » (`RM-PAIEMENTS.md` § N14). **REMPLACE** la ligne « 5 % payés par le client sur les arrhes et le solde » du 30/11/2026.
- **Réductions** sur un devis : À ÉTUDIER (`RM-PROMOTIONS.md`).
- **Garde au-delà de 90 jours** chez Stripe pour les travaux longs : toujours À VÉRIFIER (`RM-PAIEMENTS.md` § N14.6).
- **Entreprise à plusieurs agences** : une facture par agence (`RM-PRESTATAIRES.md`, 03/12/2026).
