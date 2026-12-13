// La ville d'une personne, demandée une seule fois (12/12/2026) : celle choisie sur cet appareil, sinon celle de son
// adresse, sinon celle de son profil de prestataire. Ex. Julie a donné son adresse à Pessac : l'accueil et « Trouver »
// montrent Pessac sans rien lui redemander.
import { appelerServeur } from '../api'
import type { CommuneVisible, ProfilPrestataire } from '../outils/prestataires'
import { retenirVille, villeRetenue } from '../outils/recherche'
import type { CompteVisible } from './useCompte'

export async function trouverMaVille(compte: CompteVisible | null): Promise<CommuneVisible | null> {
  const retenue = villeRetenue()
  if (retenue || !compte) return retenue
  const adresse = await appelerServeur<{ commune: CommuneVisible } | null>('/api/moi/adresse').catch(() => null)
  const ville =
    adresse?.commune ??
    (compte.prestataire_id ? (await appelerServeur<ProfilPrestataire>('/api/moi/prestataire').catch(() => null))?.commune : null) ??
    null
  if (ville) retenirVille(ville)
  return ville
}
