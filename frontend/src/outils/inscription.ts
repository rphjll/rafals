// Parcours « je suis prestataire » (11/12/2026, .doc/ihm/RM-INSCRIPTION-IHM.md) : Accueil [Proposer mes services]
// → inscription → lien du mail → le formulaire « Proposer mes services » s'ouvre tout seul.
// Le navigateur retient l'envie de proposer ses services entre l'inscription et le clic sur le lien du mail.
// Ex. Léa, coiffeuse, s'inscrit sur son ordinateur, clique le lien du mail : « Créer mon profil de prestataire ».

const CLE = 'rafals-veut-proposer'
export const VERS_PROPOSER = '/profil?proposer=1'
export const VERS_INSCRIPTION_PRESTATAIRE = '/inscription?pour=prestataire'

export function retenirEnvieDeProposer() {
  try {
    localStorage.setItem(CLE, '1')
  } catch {
    // navigation privée : le lien du mail mènera simplement à l'accueil
  }
}

export function veutProposer(): boolean {
  try {
    return localStorage.getItem(CLE) === '1'
  } catch {
    return false
  }
}

/** Une fois le profil de prestataire créé */
export function oublierEnvieDeProposer() {
  try {
    localStorage.removeItem(CLE)
  } catch {
    // rien à faire
  }
}
