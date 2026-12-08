// La personne connectée, partagée par toutes les pages (null = personne n'est connecté).
import { ref } from 'vue'
import { appelerServeur } from '../api'
import { attendreAvantNouveauLien } from '../outils/attenteLien'
import { couperAvantDeconnexion } from './useNotifications'

export interface CompteVisible {
  id: number
  email: string
  prenom: string
  nom: string
  telephone: string | null
  date_naissance: string | null
  email_verifie: boolean
  est_administrateur: boolean
  accord_parental_necessaire: boolean
  peut_reserver_ou_publier: boolean
  prestataire_id: number | null
  double_authentification: boolean // code par e-mail sur un appareil nouveau (lot 19.8)
  email_secours: string | null // adresse de secours confirmée (lot 19.9)
  photo_id: number | null // photo de profil d'un prestataire (rond de l'en-tête, 08/12/2026) ; change quand la photo change
  suspension: string | null // compte suspendu (lot 19.13) : le message du bandeau en haut de chaque page ; vide = normal
}

/** Mot de passe bon, appareil nouveau : l'écran demande le code reçu par e-mail (lot 19.8). */
export interface CodeDemande {
  code_demande: true
  attente: string
  email_masque: string // ex. j•••@gmail.com
}

const compte = ref<CompteVisible | null>(null)
const chargementFait = ref(false)

export function useCompte() {
  async function chargerCompte() {
    try {
      compte.value = await appelerServeur<CompteVisible>('/api/moi')
    } catch {
      compte.value = null
    } finally {
      chargementFait.value = true
    }
  }

  /** Renvoie null si la personne est connectée, ou la demande de code si l'appareil est nouveau. */
  async function seConnecter(email: string, motDePasse: string): Promise<CodeDemande | null> {
    const reponse = await appelerServeur<CompteVisible | CodeDemande>('/api/connexion', { email, mot_de_passe: motDePasse })
    if ('code_demande' in reponse) return reponse
    compte.value = reponse
    return null
  }

  async function confirmerCode(attente: string, code: string) {
    compte.value = await appelerServeur<CompteVisible>('/api/connexion/code', { attente, code })
  }

  async function seDeconnecter() {
    await couperAvantDeconnexion() // cet appareil ne reçoit plus rien pour ce compte (RM-APPLICATION.md)
    await appelerServeur('/api/deconnexion', {})
    compte.value = null
  }

  /** Renvoie le lien de vérification d'adresse ; renvoie le message du serveur à afficher. */
  async function renvoyerLienVerification(email: string): Promise<string> {
    const attente = attendreAvantNouveauLien('verification') // 30 s entre deux liens (lot 19.7)
    if (attente) return attente
    return (await appelerServeur<{ message: string }>('/api/comptes/verification/renvoi', { email })).message
  }

  return { compte, chargementFait, chargerCompte, seConnecter, confirmerCode, seDeconnecter, renvoyerLienVerification }
}
