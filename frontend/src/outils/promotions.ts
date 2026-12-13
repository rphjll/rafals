// Réductions des prestataires (lot 18.4, RM-PROMOTIONS.md § 3) : types et textes, à un seul endroit.

export interface Reduction {
  id: number
  metier_id: number
  metier: string
  genre: 'pourcentage' | 'montant'
  valeur: number // 20 (%) ou 1000 (centimes)
  debut_le: string | null
  fin_le: string
  utilisations_max: number | null
  utilisations: number
  texte: string // « −20 % · jusqu'au 31/12 »
  commencee: boolean
}

/** « 3 réservations sur 20 » ; « 3 réservations » sans limite */
export function texteUtilisations(r: Reduction): string {
  const n = `${r.utilisations} réservation${r.utilisations > 1 ? 's' : ''}`
  return r.utilisations_max ? `${n} sur ${r.utilisations_max}` : n
}
