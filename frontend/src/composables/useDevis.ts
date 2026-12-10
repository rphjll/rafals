// Les devis du compte connecté, lus au même endroit pour le « Porte-monnaie » (/devis) et le dossier « Devis » de « Mon entreprise › Documents »
// (10/12/2026 : plus de Porte-monnaie pour un prestataire avec SIRET vérifié et prémium, ses devis sont dans Mon entreprise).
// mesDemandes : ce qu'il a demandé comme client ; recues : ce que ses clients lui demandent (prestataire seulement).
import { computed, ref } from 'vue'
import { appelerServeur, messageErreur } from '../api'
import { type DemandeVisible, aFaire } from '../outils/devis'
import type { ProfilPrestataire } from '../outils/prestataires'

export function useDevis() {
  const mesDemandes = ref<DemandeVisible[] | null>(null)
  const recues = ref<DemandeVisible[]>([])
  const profil = ref<ProfilPrestataire | null>(null)
  const erreur = ref('')

  async function charger(estPrestataire: boolean) {
    erreur.value = ''
    try {
      mesDemandes.value = await appelerServeur<DemandeVisible[]>('/api/moi/devis')
      if (estPrestataire) {
        ;[recues.value, profil.value] = await Promise.all([
          appelerServeur<DemandeVisible[]>('/api/moi/prestataire/devis'),
          appelerServeur<ProfilPrestataire>('/api/moi/prestataire'),
        ])
      }
    } catch (e) {
      erreur.value = messageErreur(e)
    }
  }

  // Compteurs orange : ce qui attend une action
  const compteurs = computed(() => ({
    demandes: (mesDemandes.value ?? []).filter((d) => aFaire(d, 'client')).length,
    recus: recues.value.filter((d) => aFaire(d, 'prestataire')).length,
  }))

  return { mesDemandes, recues, profil, erreur, charger, compteurs }
}
