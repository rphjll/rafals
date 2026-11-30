// S'abonner à un prestataire ou se désabonner (.doc/regles-metier/RM-ABONNEMENTS.md), partagé par [S'abonner]
// (page publique) et le cœur des cartes et des bulles de « Trouver » (26/11/2026). Pas connecté : connexion, puis
// retour sur la page. Renvoie le nouvel état, ou null si rien n'a changé (pas connecté, erreur).
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import { type EtatAbonnement, cheminAbonnement } from '../outils/abonnements'
import { useCompte } from './useCompte'
import { useMessage } from './useMessage'

export function useAbonnement() {
  const route = useRoute()
  const routeur = useRouter()
  const { compte } = useCompte()
  const { afficherMessage } = useMessage()
  const occupe = ref(false)

  async function basculer(prestataireId: number, nom: string, abonne: boolean): Promise<EtatAbonnement | null> {
    if (!compte.value) {
      afficherMessage(`Connectez-vous pour suivre ${nom} : vous reviendrez ici.`)
      routeur.push({ path: '/connexion', query: { retour: route.fullPath } })
      return null
    }
    occupe.value = true
    try {
      const etat = await appelerServeur<EtatAbonnement>(cheminAbonnement(prestataireId, abonne), {})
      afficherMessage(etat.abonne ? `Vous suivez ${nom}` : `Vous ne suivez plus ${nom}`)
      return etat
    } catch (e) {
      afficherMessage(messageErreur(e), 'erreur')
      return null
    } finally {
      occupe.value = false
    }
  }

  return { basculer, occupe }
}
