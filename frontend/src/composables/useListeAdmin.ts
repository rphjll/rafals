// Une longue liste de l'administration, 50 lignes par page, avec une recherche (lot 19.17) : « Journal »,
// « Retours », « Réservations ». Le serveur renvoie { lignes, total, par_page }.
// Ex. useListeAdmin<LigneJournal>('/api/admin/journal') ; recherche « bloquer » puis charger(1).
import { computed, ref } from 'vue'
import { appelerServeur, messageErreur } from '../api'

export function useListeAdmin<T>(adresse: string) {
  const lignes = ref<T[]>([])
  const total = ref(0)
  const parPage = ref(50)
  const page = ref(1)
  const recherche = ref('')
  const erreur = ref('')
  const pages = computed(() => Math.max(1, Math.ceil(total.value / parPage.value)))

  async function charger(numero = 1) {
    erreur.value = ''
    try {
      const parametres = new URLSearchParams({ page: String(numero), recherche: recherche.value.trim() })
      const reponse = await appelerServeur<{ lignes: T[]; total: number; par_page: number }>(`${adresse}?${parametres}`)
      lignes.value = reponse.lignes as typeof lignes.value
      total.value = reponse.total
      parPage.value = reponse.par_page
      page.value = numero
    } catch (e) {
      erreur.value = messageErreur(e)
    }
  }

  return { lignes, total, page, pages, recherche, erreur, charger }
}
