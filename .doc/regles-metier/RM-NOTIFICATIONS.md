# Onglet « Notifications » et communications de l'administrateur — Règles métier (sujet 30)

> Créé le 03/12/2026 à partir des décisions de Raphael du même jour. **Rien n'est construit.**
> **REMPLACE** la décision du 04/10/2026 « enlève l'onglet notification » (`RM-ALERTES.md`) : il y aura désormais un onglet « Notifications » dans le site.
> Légende : **DÉJÀ DÉVELOPPÉ** · **PRÉVU** · **À DÉCIDER** · **REMPLACÉ**.

## 0. Ce qui existe aujourd'hui
- E-mails (Mailpit sur le PC) et notifications sur l'appareil (Web Push) : DÉJÀ DÉVELOPPÉ (à vérifier à l'écran).
- Compteurs rouges sur certains onglets : PARTIELLEMENT DÉVELOPPÉ.
- **Aucune liste de notifications dans le site** (vérifié dans le code par l'audit du 30/11/2026).

## 1. Deux onglets : « Messagerie » et « Notifications » — PRÉVU
- **Messagerie** : les étapes d'une demande et d'une réservation (`RM-MESSAGERIE.md`, nouvelle règle du 03/12/2026).
- **Notifications** : tout ce que rafals annonce à la personne (communications de l'administrateur, suspension d'un prestataire, compte « En attente de vérification », retour traité, etc.).

## 2. Onglet « Notifications » côté utilisateur — PRÉVU
1. Les notifications **restent** dans l'onglet même après lecture.
2. **Non lues en gras et en premier** ; ensuite les lues, de la plus récente à la plus ancienne.
3. **Pastille** avec le nombre de non lues.
4. Bouton **[Tout marquer comme lu]**.
5. Supprimer une notification ; **[Tout supprimer]** avec confirmation.
6. **On ne peut pas répondre** à une notification.
- Exemple 1 : Marie a 3 non lues (en gras, en haut) et 12 lues dessous ; la pastille affiche « 3 » ; [Tout marquer comme lu] → « 0 ».
- Exemple 2 : Karim clique [Tout supprimer] → « Supprimer vos 15 notifications ? » [Oui] / [Annuler].
- **À DÉCIDER** : quelles notifications existantes (nouvelle demande, proposition…) vont aussi dans cet onglet, et lesquelles restent seulement en e-mail / téléphone ; durée de conservation.

## 3. Prestataire suspendu ou banni — PRÉVU
- Si un prestataire est suspendu ou banni (par l'administrateur **ou** par l'IA), **tous les clients ayant un rendez-vous confirmé avec lui** sont prévenus **dans l'onglet Notifications** (pas dans une conversation).
- La personne suspendue voit **« En attente de vérification »** et reçoit e-mail + notification (`RM-IA.md` § 2.1).
- **Aujourd'hui** : bloquer un prestataire **annule** ses rendez-vous à venir et envoie un e-mail à chaque client (DÉJÀ DÉVELOPPÉ). **À DÉCIDER** : une suspension « en attente de vérification » annule-t-elle aussi les rendez-vous, ou les met-elle en attente ?
- **TRANCHÉ par Raphael le 03/12/2026 : « Annulés tout de suite »**. Dès la suspension (par l'IA ou l'administrateur), tous les rendez-vous à venir du prestataire sont annulés, comme pour un blocage aujourd'hui ; chaque client est prévenu dans l'onglet Notifications et remboursé s'il a payé par carte. Si la vérification donne raison au prestataire, il est débloqué mais ses rendez-vous annulés ne reviennent pas. Ex. Karim suspendu lundi avec 3 rendez-vous dans la semaine, dont un payé par carte → les 3 sont annulés, le client qui a payé par carte est remboursé.
- **Construit au lot 19.13 (08/12/2026) pour la suspension par l'IA** : rendez-vous à venir annulés tout de suite (même annulation qu'un blocage), chaque client prévenu **par e-mail** (l'onglet Notifications viendra au lot 19.3) ; la personne suspendue reçoit un e-mail et voit le bandeau « En attente de vérification » sur chaque page (pas encore de Web Push).

## 4. Communications de l'administrateur — PRÉVU
### 4.1 Destinataires
Un utilisateur ; plusieurs ; **tous les clients** ; **tous les prestataires**.
- **À DÉCIDER** : « tous les clients » = tous les comptes (tout compte est client) ou les comptes qui ne sont pas prestataires ?

### 4.2 Canal, à chaque envoi
Notification rafals seulement ; e-mail seulement ; les deux.
- Les utilisateurs **ne peuvent pas répondre**.
- **À VÉRIFIER JURIDIQUEMENT** : un e-mail envoyé à tous est-il une communication de service (permise) ou de la prospection (accord préalable nécessaire) ? Lien de désinscription ?

### 4.3 Historique (administrateur)
- Messages envoyés, destinataires, date, **statut technique** : « Envoyé », « Échec de l'envoi », « En attente ».
- Supprimer un message de l'historique ; **[Tout supprimer]** avec confirmation obligatoire.
- **Pas de suivi « Lu »** demandé.
- Exemple : « 03/12/2026 · Tous les prestataires · Notification + e-mail · « Nouvelle fonction : les réductions » · Envoyé (412), Échec (3) ».

## 5. Changement de la base
Nouvelle(s) table(s) (notification, communication) : **MLD à valider par Raphael** avant tout SQL.

## Références
`RM-ALERTES.md`, `RM-MESSAGERIE.md`, `RM-ADMINISTRATION.md`, `RM-IA.md`, `RM-APPLICATION.md`.
