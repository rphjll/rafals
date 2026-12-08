# Onglet « Notifications » et communications de l'administrateur — Règles métier (sujet 30)

> Créé le 03/12/2026 à partir des décisions de Raphael du même jour. **Construit au lot 19.3 (08/12/2026) : § 2 et § 3 ; au lot 19.4 (08/12/2026) : § 4.**
> **REMPLACE** la décision du 04/10/2026 « enlève l'onglet notification » (`RM-ALERTES.md`) : il y aura désormais un onglet « Notifications » dans le site.
> Légende : **DÉJÀ DÉVELOPPÉ** · **PRÉVU** · **À DÉCIDER** · **REMPLACÉ**.

## 0. Ce qui existe aujourd'hui
- E-mails (Mailpit sur le PC) et notifications sur l'appareil (Web Push) : DÉJÀ DÉVELOPPÉ (à vérifier à l'écran).
- Compteurs rouges sur certains onglets : PARTIELLEMENT DÉVELOPPÉ.
- **Aucune liste de notifications dans le site** (vérifié dans le code par l'audit du 30/11/2026).

## 1. Deux onglets : « Messagerie » et « Notifications » — PRÉVU
- **Messagerie** : les étapes d'une demande et d'une réservation (`RM-MESSAGERIE.md`, nouvelle règle du 03/12/2026).
- **Notifications** : tout ce que rafals annonce à la personne (communications de l'administrateur, suspension d'un prestataire, compte « En attente de vérification », retour traité, etc.).

## 2. Onglet « Notifications » côté utilisateur — CONSTRUIT au lot 19.3 (08/12/2026)
1. Les notifications **restent** dans l'onglet même après lecture.
2. **Non lues en gras et en premier** ; ensuite les lues, de la plus récente à la plus ancienne.
3. **Pastille** avec le nombre de non lues.
4. Bouton **[Tout marquer comme lu]**.
5. Supprimer une notification ; **[Tout supprimer]** avec confirmation.
6. **On ne peut pas répondre** à une notification.
- Exemple 1 : Marie a 3 non lues (en gras, en haut) et 12 lues dessous ; la pastille affiche « 3 » ; [Tout marquer comme lu] → « 0 ».
- Exemple 2 : Karim clique [Tout supprimer] → « Supprimer vos 15 notifications ? » [Oui] / [Annuler].
- ~~À DÉCIDER~~ **Tranché par Claude (08/12/2026, « tout faire sans question »)** : y vont les annonces de rafals qui ne sont pas une étape d'une demande ou d'une réservation : compte en attente de vérification, suspendu, suspension levée ; rendez-vous annulé parce que le prestataire est suspendu ou bloqué ; décisions de l'administrateur sur un signalement (profil bloqué, demande cachée, avertissement). Les étapes (nouvelle demande, proposition, réservation…) restent dans la Messagerie, les e-mails et le téléphone. Chaque notification part aussi sur le téléphone si la personne l'a activé (Web Push). **Conservation** : jusqu'à ce que la personne la supprime (pas d'effacement automatique). Table `notification` (`schema_v45.sql`) ; visibles dans « Télécharger mes données ».
- Accès : ~~une cloche dans l'en-tête~~ **sous-onglet « Notifications » de « Messages »** (Raphael, 08/12/2026 : « je veux que ca soit un sous onglet de la messagerie ») ; le compteur de « Messages » additionne conversations et notifications non lues. Le menu principal garde ses 5 entrées.

## 3. Prestataire suspendu ou banni — PRÉVU
- Si un prestataire est suspendu ou banni (par l'administrateur **ou** par l'IA), **tous les clients ayant un rendez-vous confirmé avec lui** sont prévenus **dans l'onglet Notifications** (pas dans une conversation).
- La personne suspendue voit **« En attente de vérification »** et reçoit e-mail + notification (`RM-IA.md` § 2.1).
- **Aujourd'hui** : bloquer un prestataire **annule** ses rendez-vous à venir et envoie un e-mail à chaque client (DÉJÀ DÉVELOPPÉ). **À DÉCIDER** : une suspension « en attente de vérification » annule-t-elle aussi les rendez-vous, ou les met-elle en attente ?
- **TRANCHÉ par Raphael le 03/12/2026 : « Annulés tout de suite »**. Dès la suspension (par l'IA ou l'administrateur), tous les rendez-vous à venir du prestataire sont annulés, comme pour un blocage aujourd'hui ; chaque client est prévenu dans l'onglet Notifications et remboursé s'il a payé par carte. Si la vérification donne raison au prestataire, il est débloqué mais ses rendez-vous annulés ne reviennent pas. Ex. Karim suspendu lundi avec 3 rendez-vous dans la semaine, dont un payé par carte → les 3 sont annulés, le client qui a payé par carte est remboursé.
- **Construit au lot 19.13 (08/12/2026) pour la suspension par l'IA** : rendez-vous à venir annulés tout de suite (même annulation qu'un blocage), chaque client prévenu par e-mail ; la personne suspendue reçoit un e-mail et voit le bandeau « En attente de vérification » sur chaque page.
- **Complété au lot 19.3** : chaque client reçoit aussi la notification « Rendez-vous annulé » (« Votre rendez-vous « Coupe femme » du mardi 15/12/2026 à 10 h 00 est annulé : ce prestataire n'est plus disponible sur rafals pour le moment. »), pour une suspension (IA ou administrateur) comme pour un blocage ; la personne suspendue reçoit « Compte en attente de vérification » ou « Compte suspendu », puis « Compte de nouveau actif » si c'est levé ; le tout aussi sur le téléphone si activé.

## 4. Communications de l'administrateur — CONSTRUIT au lot 19.4 (08/12/2026)
**Choix de Claude** (Raphael : « tout faire sans question ») : « tous les clients » = **tous les comptes ouverts** (tout compte peut réserver) ; « tous les prestataires » = comptes ouverts avec un profil de prestataire pas arrêté ; « un » / « plusieurs » : l'administrateur tape les adresses e-mail (adresse inconnue → refus qui la nomme) ; envoi **tout de suite** (pas de file d'attente, donc pas d'état « En attente ») ; une confirmation avant l'envoi ; la notification part aussi sur le téléphone si activé ; l'e-mail est une **information de service** et finit par « Vous recevez ce message d'information parce que vous avez un compte rafals. Il n'est pas possible d'y répondre. » (Raphael n'a pas besoin d'avocat, 25/11 : **pas d'envoi publicitaire** par ce moyen) ; retirer un message de l'historique ne retire pas les notifications déjà reçues. Table `communication` (`schema_v46.sql`). Écran : Administration › « Communications ».
### 4.1 Destinataires
Un utilisateur ; plusieurs ; **tous les clients** ; **tous les prestataires**.
- ~~À DÉCIDER~~ : tous les comptes ouverts (choix de Claude, lot 19.4).

### 4.2 Canal, à chaque envoi
Notification rafals seulement ; e-mail seulement ; les deux.
- Les utilisateurs **ne peuvent pas répondre**.
- **À VÉRIFIER JURIDIQUEMENT** : un e-mail envoyé à tous est-il une communication de service (permise) ou de la prospection (accord préalable nécessaire) ? Lien de désinscription ? → En attendant : réservé aux informations de service, sans lien de désinscription (choix de Claude, lot 19.4).

### 4.3 Historique (administrateur)
- Messages envoyés, destinataires, date, **statut technique** : « Envoyé », « Échec de l'envoi », « En attente ».
- Supprimer un message de l'historique ; **[Tout supprimer]** avec confirmation obligatoire.
- **Pas de suivi « Lu »** demandé.
- Exemple : « 03/12/2026 · Tous les prestataires · Notification + e-mail · « Nouvelle fonction : les réductions » · Envoyé (412), Échec (3) ».

## 5. Changement de la base
Table `notification` : `schema_v45.sql` (lot 19.3 ; structure choisie par Claude, plus de MLD à valider depuis le 04/12/2026). Table des communications : au lot 19.4.

## Références
`RM-ALERTES.md`, `RM-MESSAGERIE.md`, `RM-ADMINISTRATION.md`, `RM-IA.md`, `RM-APPLICATION.md`.
