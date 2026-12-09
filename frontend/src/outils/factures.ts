// Factures : types et textes montrés, à un seul endroit (RM-FACTURES.md ; lot 5.6).

import { MOYENS_DIRECTS } from './devis'

export interface FactureVisible {
  id: number
  /** « F-2026-0001 » (prestataire), « R-2026-0001 » (commission de rafals) */
  numero: string
  sorte: 'vente' | 'avoir' | 'commission'
  emise_le: string
  objet: string
  vendeur: string
  acheteur: string
  /** Négatif pour un avoir */
  ttc_centimes: number
  moyen_paiement: 'carte' | 'especes' | 'cheque' | 'virement' | null
  avoir_de: string | null
}

export type MoyenDirect = keyof typeof MOYENS_DIRECTS

/** « carte », « espèces », « chèque », « virement » ; la commission est « à régler » (lot 19.5 : plus rien n'est prélevé au paiement) */
export function moyenLisible(f: FactureVisible): string {
  if (f.sorte === 'commission') return 'à régler'
  if (f.moyen_paiement === 'carte') return 'carte'
  return f.moyen_paiement ? MOYENS_DIRECTS[f.moyen_paiement] : ''
}

/** Ouvre le PDF d'une facture dans un nouvel onglet (on peut l'enregistrer ou l'imprimer) */
export function ouvrirPdf(factureId: number): void {
  window.open(`/api/factures/${factureId}/pdf`, '_blank', 'noopener')
}

/** Lot 19.6 : le document d'un rendez-vous confirmé, pour le client comme pour le prestataire. Avec SIRET : sa facture
 * (créée dès la confirmation, « À régler » tant que rien n'est payé) ; sinon le récapitulatif, qui n'est pas une facture.
 * Ex. coupe chez Léa (SIRET) → « Facture (PDF) » ; promenade avec Emma (sans SIRET) → « Récapitulatif (PDF) ». */
export function documentDuRendezVous(r: { id: number; statut: string; facture_id: number | null }): { texte: string; ouvrir: () => void } | null {
  if (r.facture_id) {
    const id = r.facture_id
    return { texte: 'Facture (PDF)', ouvrir: () => ouvrirPdf(id) }
  }
  if (r.statut !== 'confirme') return null
  return { texte: 'Récapitulatif (PDF)', ouvrir: () => window.open(`/api/rendez-vous/${r.id}/recapitulatif`, '_blank', 'noopener') }
}
