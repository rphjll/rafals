// 30 secondes entre deux liens envoyés par mail (lot 19.7, décision de Raphael du 03/12/2026 ; RM-COMPTES.md).
// Le serveur ignore déjà une demande trop rapprochée sans rien dire ; ici, on prévient la personne au lieu de faire
// semblant d'envoyer. Un seul endroit pour les deux sortes de liens (vérification de l'adresse, mot de passe oublié).

const ATTENTE_MS = 30_000
const derniersEnvois: Record<string, number> = {}

/** Phrase à montrer si le dernier envoi de ce genre date de moins de 30 s, sinon null (et l'envoi est noté).
 * Ex. 2e clic sur [Renvoyer le lien] 10 s après le 1er → « Patientez encore 20 secondes avant de demander un nouveau lien. » */
export function attendreAvantNouveauLien(sorte: 'verification' | 'mot_de_passe'): string | null {
  const reste = (derniersEnvois[sorte] ?? 0) + ATTENTE_MS - Date.now()
  if (reste > 0) {
    const secondes = Math.ceil(reste / 1000)
    return `Patientez encore ${secondes} seconde${secondes > 1 ? 's' : ''} avant de demander un nouveau lien.`
  }
  derniersEnvois[sorte] = Date.now()
  return null
}
