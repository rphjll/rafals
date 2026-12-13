// Libellés et couleurs des états du prestataire : un seul endroit pour « Mon activité » et l'Administration.

export type BadgeEtat = 'ok' | 'attente' | 'erreur' | 'neutre'

/** 5 métiers secondaires au plus (RM-PRESTATAIRES.md) */
export const SECONDAIRES_MAX = 5
type Etat = BadgeEtat

export interface CommuneVisible {
  id: number
  nom: string
  codes_postaux: string[]
  departement: string
  /** Centre de la ville, envoyé par le serveur (plan de « Trouver », 26/11/2026) */
  latitude?: number
  longitude?: number
}

/** Un métier du profil ; fin_le = dernier jour prévu (« 2026-11-15 »), vide = pas de fin prévue. */
export interface MetierExerce {
  id: number
  nom: string
  fin_le: string | null
  /** Prix de l'heure en centimes (schema_v35), ex. 4500 = 45 € ; null tant qu'il n'est pas donné */
  prix_centimes: number | null
}

/** Où ont lieu les services d'un prestataire (RM-PRESTATAIRES § « Sans annonces ») */
export type LieuService = 'chez_client' | 'chez_moi' | 'les_deux'
export const LIEUX_SERVICE: { valeur: LieuService; texte: string; detail: string }[] = [
  { valeur: 'chez_client', texte: 'Chez le client', detail: 'Je me déplace' },
  { valeur: 'chez_moi', texte: 'Chez moi', detail: 'Le client vient à mon adresse' },
  { valeur: 'les_deux', texte: 'Les deux', detail: 'Au choix, à chaque proposition' },
]
/** Ce que lit un client sur la page d'un prestataire, ex. « Part de Pessac, se déplace jusqu'à 15 km » */
export function lieuPourUnClient(p: { lieu: LieuService; ville: string; distance_km: number }): string {
  const seDeplace = `se déplace jusqu'à ${p.distance_km} km`
  if (p.lieu === 'chez_moi') return `Vous reçoit à ${p.ville} (adresse donnée après un rendez-vous)`
  if (p.lieu === 'les_deux') return `Part de ${p.ville}, ${seDeplace}, ou vous reçoit à ${p.ville}`
  return `Part de ${p.ville}, ${seDeplace}`
}

export interface ProfilPrestataire {
  id: number
  nom_affiche: string
  presentation: string | null
  metier_principal: MetierExerce
  /** Le métier secondaire qui deviendra principal après la date de fin du principal */
  metier_principal_suivant: { id: number; nom: string } | null
  metiers_secondaires: MetierExerce[]
  /** Métiers dont la date de fin est passée (ex. Chauffagiste, arrêté depuis le 31/08) : ils peuvent être repris */
  metiers_arretes: MetierExerce[]
  commune: CommuneVisible
  distance_km: number
  lieu: LieuService
  siret: string | null
  siret_statut: 'absent' | 'a_verifier' | 'verifie' | 'refuse'
  /** Case « Je facture la TVA » (lot 5.4) */
  facture_tva: boolean
  statut: 'actif' | 'en_pause' | 'bloque' | 'arrete'
  a_une_photo: boolean
  /** Rangs des photos de son travail, ex. [1, 2, 3] */
  photos: number[]
  /** rafals gratuit ou prémium (RM-PAIEMENTS N15) : formule du jour */
  formule: 'gratuit' | 'premium'
  /** Vrai si les fonctions prémium sont ouvertes pour lui aujourd'hui */
  premium: boolean
  /** Faux au lancement : personne ne peut encore choisir le prémium */
  premium_ouvert: boolean
  /** Retour au gratuit prévu (1er du mois), ex. « 2027-05-01 » ; null = aucun */
  retour_gratuit_le: string | null
  /** Ses métiers sans aucun horaire dans son agenda : absents de Trouver (11/12/2026), ex. [{ id: 3, nom: 'Plombier' }] */
  metiers_sans_horaires: { id: number; nom: string }[]
}

export function badgeSiret(statut: string): { etat: Etat; texte: string } {
  return (
    {
      verifie: { etat: 'ok' as Etat, texte: 'SIRET vérifié' },
      a_verifier: { etat: 'attente' as Etat, texte: 'SIRET à vérifier' },
      refuse: { etat: 'erreur' as Etat, texte: 'SIRET refusé' },
    }[statut] ?? { etat: 'attente', texte: 'Sans SIRET' }
  )
}

export function badgeStatut(statut: string): { etat: Etat; texte: string } {
  return (
    {
      actif: { etat: 'ok' as Etat, texte: 'Actif' },
      en_pause: { etat: 'neutre' as Etat, texte: 'En pause' },
      bloque: { etat: 'erreur' as Etat, texte: 'Bloqué' },
    }[statut] ?? { etat: 'neutre', texte: 'Arrêté' }
  )
}

/** « 44306184100047 » → « 443 061 841 00047 » */
export function siretLisible(siret: string | null): string {
  return siret ? siret.replace(/^(\d{3})(\d{3})(\d{3})(\d{5})$/, '$1 $2 $3 $4') : ''
}

// ---------- Les cadenas d'un prestataire sans SIRET (demande de Raphael du 15/10/2026) ----------
// Ce qu'il ne peut pas faire reste visible, avec un cadenas et la raison, au lieu de disparaître.

export const VERROU_SIRET = {
  // (« carte » retiré le 25/11/2026 : la carte s'ouvre aussi sans SIRET, avec un compte Stripe relié)
  carteInactive: 'Activez d’abord le paiement par carte dans « Mon profil › Mon activité ».',
  facture: 'Une facture demande un SIRET vérifié : créez votre auto-entreprise depuis « Mes démarches ».',
  urssaf: 'Déclarer à l’URSSAF concerne les auto-entrepreneurs : il faut un SIRET vérifié.',
  // Société (SARL, SAS…), 10/12/2026 : même phrase que le serveur (services/demarches.py, SOCIETE_URSSAF)
  urssafSociete: 'Votre société déclare à l’URSSAF par votre comptable ou votre logiciel de paie : rafals ne peut pas le faire à votre place.',
  devisClient: 'Ce prestataire n’a pas de SIRET vérifié : il ne fait pas de devis. Écrivez-lui pour vous mettre d’accord.',
} as const

// ---------- rafals gratuit et rafals prémium (RM-PAIEMENTS N15, 08/12/2026) ----------
// Une fonction prémium reste visible chez un prestataire en gratuit, avec un cadenas, et mène à « Ma formule ».

/** Le formulaire du profil, ouvert sur le SIRET (12/12/2026) */
export const VERS_AJOUTER_SIRET = '/profil?modifier=siret'

/** La page où le prestataire choisit sa formule */
export const ADRESSE_FORMULE = '/parametres?onglet=formule'

// ---------- Inviter ses clients (demande de Raphael du 11/12/2026, RM-PRESTATAIRES.md) ----------

/** Le message tout prêt que le prestataire envoie à ses clients (components/prestataire/InviterClients.vue).
 * Ex. messageInvitation('Léa', 'https://rafals.fr/prestataires/12?invitation=1') */
export function messageInvitation(prenom: string, lien: string): string {
  return `Bonjour, vous pouvez maintenant réserver vos rendez-vous avec moi sur rafals, et y laisser un avis après : ${lien}\n${prenom}`
}
