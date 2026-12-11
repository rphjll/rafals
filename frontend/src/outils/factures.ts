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

/** « carte », « espèces », « chèque », « virement » ; la commission est « prise automatiquement » (prise sur les paiements par carte) */
export function moyenLisible(f: FactureVisible): string {
  if (f.sorte === 'commission') return 'prise automatiquement'
  if (f.moyen_paiement === 'carte') return 'carte'
  return f.moyen_paiement ? MOYENS_DIRECTS[f.moyen_paiement] : ''
}

/** Ouvre le PDF d'une facture dans un nouvel onglet (on peut l'enregistrer ou l'imprimer) */
export function ouvrirPdf(factureId: number): void {
  window.open(`/api/factures/${factureId}/pdf`, '_blank', 'noopener')
}

/** Le rendez-vous est-il payé (par carte sur rafals, ou noté [Payé…] en espèces, chèque, virement) ? */
export function rendezVousPaye(r: { paiement: { statut: string } | null; paye_direct_le: string | null }): boolean {
  return !!r.paye_direct_le || (!!r.paiement && (r.paiement.statut === 'paye' || r.paiement.statut === 'verse'))
}

/** Lot 19.6 : le document d'un rendez-vous confirmé, pour le client comme pour le prestataire. Avec SIRET : sa facture
 * (créée dès la confirmation, « À régler » tant que rien n'est payé) ; sans SIRET : le « Reçu de paiement » (10/12/2026,
 * Raphael : « met le nom recu de payement »), seulement une fois payé, qui n'est pas une facture (ni TVA, ni numéro).
 * Ex. coupe chez Léa (SIRET) → « Facture (PDF) » ; promenade payée à Emma (sans SIRET) → « Reçu de paiement (PDF) ». */
export function documentDuRendezVous(r: {
  id: number; statut: string; facture_id: number | null; paiement: { statut: string } | null; paye_direct_le: string | null
}): { texte: string; ouvrir: () => void } | null {
  if (r.facture_id) {
    const id = r.facture_id
    return { texte: 'Facture (PDF)', ouvrir: () => ouvrirPdf(id) }
  }
  if (r.statut !== 'confirme' || !rendezVousPaye(r)) return null
  return { texte: 'Reçu de paiement (PDF)', ouvrir: () => ouvrirRecu(r.id) }
}

/** Un reçu de paiement (prestataire sans SIRET) : GET /api/moi/prestataire/recus */
export interface RecuVisible {
  rendez_vous_id: number
  client: string
  service: string
  montant_centimes: number
  paye_le: string | null
  moyen: string
}

/** Ouvre le PDF du reçu de paiement d'un rendez-vous dans un nouvel onglet */
export function ouvrirRecu(rendezVousId: number): void {
  window.open(`/api/rendez-vous/${rendezVousId}/recu`, '_blank', 'noopener')
}

/** Le message après [Payé…] : « la facture F-2026-0012 est créée », ou le reçu pour un prestataire sans SIRET */
export function messagePaye(r: { facture_numero: string | null }): string {
  return r.facture_numero ? `Paiement noté : la facture ${r.facture_numero} est créée.` : 'Paiement noté : le reçu de paiement est prêt.'
}
