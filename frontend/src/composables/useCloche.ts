// Nombre de notifications non lues (sous-onglet « Notifications » de « Messages », lots 19.3 et 19.2) : ajouté au compteur de « Messages ».
// Relue toutes les minutes, et après chaque action sur la page « Notifications ». Même façon que useNonLus (useNotifications.ts, lui, règle les notifications sur le téléphone).
import { ref } from 'vue'
import { appelerServeur } from '../api'
import { useCompte } from './useCompte'

const nonLues = ref(0)
let minuteur: ReturnType<typeof setInterval> | undefined

async function actualiserNotifications() {
  const { compte } = useCompte()
  if (!compte.value) {
    nonLues.value = 0
    return
  }
  try {
    nonLues.value = (await appelerServeur<{ non_lues: number }>('/api/moi/notifications/non-lues')).non_lues
  } catch {
    // serveur injoignable : on garde le dernier nombre connu
  }
}

export function useCloche() {
  if (minuteur === undefined) minuteur = setInterval(() => document.visibilityState === 'visible' && actualiserNotifications(), 60000)
  return { nonLues, actualiserNotifications }
}
