// Diplômes attestés sur l'honneur par un prestataire sans SIRET (RM-METIERS-SANS-SIRET.md, 10/12/2026).
// Ex. Sarah, sans SIRET, coiffeuse : [Ajouter mon diplôme] (photo + case) → le cadenas de « Coiffeur » s'en va.
import { appelerServeur } from '../api'

export interface MetierADiplome {
  metier_id: number
  nom: string
  diplome_id: number | null // vide : cadenas, pas encore ajouté
  atteste_le: string | null
  bloque: boolean // retiré après 3 signalements de clients : il ne peut plus le redéposer
}

export interface MesDiplomes {
  attestation: string // texte de la case « J'atteste… »
  metiers: MetierADiplome[]
  qualification: string // SIRET vérifié : « J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers. »
  qualification_a_cocher: boolean
}

// Ce que devient un métier sans SIRET : libre (nom seul), petits travaux (« Plombier (petits dépannages) ») ou diplôme
export interface SansSiret {
  siret_obligatoire: boolean
  acces: 'libre' | 'petits_travaux' | 'diplome'
  nom_non_pro: string
}

export const ACCEPTE_DIPLOME = 'application/pdf,image/jpeg,image/png'

export function mesDiplomes(): Promise<MesDiplomes> {
  return appelerServeur<MesDiplomes>('/api/moi/prestataire/diplomes')
}

export function ajouterDiplome(metierId: number, fichier: File): Promise<MesDiplomes> {
  const donnees = new FormData()
  donnees.append('metier_id', String(metierId))
  donnees.append('atteste', 'true')
  donnees.append('fichier', fichier)
  return appelerServeur<MesDiplomes>('/api/moi/prestataire/diplomes', donnees)
}

export function cocherQualification(): Promise<MesDiplomes> {
  return appelerServeur<MesDiplomes>('/api/moi/prestataire/qualification', {})
}

export function retirerDiplome(diplomeId: number): Promise<MesDiplomes> {
  return appelerServeur<MesDiplomes>(`/api/moi/prestataire/diplomes/${diplomeId}/retirer`, {})
}

export function signalerDiplome(diplomeId: number): Promise<{ signale: boolean; retire: boolean }> {
  return appelerServeur(`/api/diplomes/${diplomeId}/signaler`, {})
}
