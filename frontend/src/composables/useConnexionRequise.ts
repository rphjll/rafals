// Une page réservée à une personne connectée (Messages, Mon activité, Moi…) : sans compte, on mène à « Se connecter »,
// puis la connexion ramène ici. Regardé tout de suite (12/12/2026) : avant, un visiteur arrivé par la barre du bas
// restait devant une page blanche ou un chargement sans fin.
// Ex. /messages sans compte → /connexion?retour=/messages → connecté → /messages
import { watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCompte } from './useCompte'

/** L'adresse de la connexion, qui ramène ensuite à la page donnée */
export const versConnexion = (retour: string) => ({ path: '/connexion', query: retour && retour !== '/' ? { retour } : {} })

export function useConnexionRequise() {
  const route = useRoute()
  const routeur = useRouter()
  const { compte, chargementFait } = useCompte()
  const ici = route.fullPath
  watch(
    [chargementFait, compte],
    () => {
      if (chargementFait.value && !compte.value && routeur.currentRoute.value.path === route.path) routeur.replace(versConnexion(ici))
    },
    { immediate: true },
  )
}
