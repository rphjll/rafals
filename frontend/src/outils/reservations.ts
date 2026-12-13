// Réservation directe (règles et MLD validés par Raphael le 26/11/2026 ; maquette .doc/ihm/maquette-reservation-directe.html) :
// types de la fenêtre [Réserver] et textes communs.

/** Ce que renvoie /api/prestataires/19/reservation?metier_id=2&duree=120 */
export interface Disponibilites {
  /** « ⚡ Immédiat » (vrai) ou « Sur demande » (faux) */
  immediat: boolean
  prix_heure_centimes: number
  /** Lot 18.4 : avec une réduction, le prix d'avant (barré) et son texte « −20 % · jusqu'au 31/12 » */
  prix_avant_reduction_centimes?: number | null
  reduction?: string | null
  /** Pour la durée choisie : 2 h × 55 € → 11 000 */
  prix_centimes: number
  lieux: ('chez_client' | 'chez_moi')[]
  modes_paiement: ('especes' | 'carte')[]
  /** Les 14 prochains jours et leurs heures de début libres (moments exacts) */
  jours: { jour: string; debuts: string[] }[]
}

export interface Reservee {
  rendez_vous_id: number
  statut: 'confirme' | 'en_attente'
  reponse_avant: string | null
  /** Par carte : la page de paiement de Stripe */
  adresse_paiement: string | null
  /** La conversation où la réservation est écrite (11/12/2026) ; par carte : null (écrite une fois payée) */
  conversation_id: number | null
}

/** Les durées proposées, en minutes (comme reglages.RESERVATION_DUREES_MINUTES du serveur) */
export const DUREES = [60, 90, 120, 180, 240]

/** 90 → « 1 h 30 » ; 120 → « 2 h » */
export function texteDuree(minutes: number): string {
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return m ? `${h} h ${String(m).padStart(2, '0')}` : `${h} h`
}

/** La phrase sous la pastille, ex. « Votre rendez-vous est confirmé dès que vous réservez. » */
export function phraseReservation(immediat: boolean, prenom: string): string {
  return immediat
    ? 'Votre rendez-vous est confirmé dès que vous réservez.'
    : `${prenom} accepte chaque réservation, en 24 h au plus.`
}
