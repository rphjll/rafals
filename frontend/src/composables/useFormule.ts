// rafals gratuit ou prémium du prestataire connecté (RM-PAIEMENTS N15, 08/12/2026), partagé par toutes les pages :
// Mon activité, Paramètres, l'agenda, le profil… lisent le même profil au lieu de le redemander chacun.
import { computed, ref } from 'vue'
import { appelerServeur } from '../api'
import type { ProfilPrestataire } from '../outils/prestataires'

const profil = ref<ProfilPrestataire | null>(null)
let compteCharge: number | null = null

export function useFormule() {
  /** À appeler avec l'identifiant du compte connecté (null : personne, ou pas de profil de prestataire). */
  async function chargerFormule(prestataireId: number | null, forcer = false) {
    if (prestataireId === null) {
      profil.value = null
      compteCharge = null
      return
    }
    if (!forcer && compteCharge === prestataireId && profil.value) return
    // Autre compte qu'avant : on oublie l'ancienne formule plutôt que de l'afficher le temps de la réponse (11/12/2026)
    if (compteCharge !== prestataireId) profil.value = null
    try {
      profil.value = await appelerServeur<ProfilPrestataire>('/api/moi/prestataire')
      compteCharge = prestataireId
    } catch {
      profil.value = null
    }
  }

  /** « premium » : tout de suite ; « gratuit » : le 1er du mois suivant (le serveur renvoie la date). */
  async function choisirFormule(formule: 'gratuit' | 'premium') {
    profil.value = await appelerServeur<ProfilPrestataire>('/api/moi/prestataire/formule', { formule })
  }

  return {
    profilFormule: profil,
    premium: computed(() => profil.value?.premium ?? false),
    /** Prémium pas encore ouvert (PREMIUM_OUVERT=false) : aucun 🔒 Prémium nulle part, sauf « Ma formule » (RM-PAIEMENTS N19) */
    premiumFerme: computed(() => profil.value !== null && !profil.value.premium_ouvert),
    /** La réponse du serveur est arrivée : avant, « premium » vaut false par défaut, il ne faut donc rien verrouiller (11/12/2026) */
    formuleConnue: computed(() => profil.value !== null),
    /** SIRET vérifié ET prémium : « Mon entreprise » s'ouvre, le Porte-monnaie et « Mes clients » disparaissent (10/12/2026) */
    aMonEntreprise: computed(() => profil.value?.siret_statut === 'verifie' && (profil.value?.premium ?? false)),
    chargerFormule,
    choisirFormule,
  }
}
