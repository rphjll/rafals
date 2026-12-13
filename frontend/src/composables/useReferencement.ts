// Titre et résumé d'une page publique, pour Google et pour l'aperçu d'un lien partagé (demande de Raphael du
// 11/12/2026, « être trouvé sur Google » ; RM-RECHERCHE.md, « Référencement »).
// Ex. page de Karim : onglet « Karim Benali, Électricien à Pessac | rafals » ; sous le titre dans Google :
// « Électricien à Pessac. ★ 4,8 (12 avis). Réservez ou posez une question à Karim sur rafals. »
// Une page qui ne s'en sert pas (pages privées) a le titre court écrit dans router.ts (ex. « Mon agenda | rafals »)
// et le résumé général de rafals.
import { getCurrentInstance, onUnmounted, watchEffect } from 'vue'

export interface InfosPage {
  titre: string
  description: string
  image?: string // adresse d'une image, ex. /api/prestataires/12/photo
  donnees?: Record<string, unknown> // « données structurées » lues par Google (schema.org), ex. la note et le nombre d'avis
}

export const PAGE_PAR_DEFAUT: InfosPage = {
  titre: 'rafals : prestataires de confiance près de chez vous',
  description:
    'Plombier, ménage, jardinage, coiffure, cours… Trouvez un prestataire près de chez vous avec ses vrais avis, et réservez en ligne gratuitement.',
}
const LONGUEUR_RESUME = 160 // Google coupe au-delà

let proprietaire: number | null = null // la page qui a posé le titre actuel
let titreDeLaPage = PAGE_PAR_DEFAUT.titre // celui de router.ts, pour la page ouverte

/** Appelé par router.ts à chaque changement de page (12/12/2026) : le titre de l'onglet du navigateur suit la page */
export function nommerLaPage(titre?: string) {
  titreDeLaPage = titre ? `${titre} | rafals` : PAGE_PAR_DEFAUT.titre
  appliquer({ ...PAGE_PAR_DEFAUT, titre: titreDeLaPage })
}

function meta(attribut: 'name' | 'property', cle: string, valeur: string | null) {
  let balise = document.head.querySelector<HTMLMetaElement>(`meta[${attribut}="${cle}"]`)
  if (valeur === null) return balise?.remove()
  if (!balise) {
    balise = document.createElement('meta')
    balise.setAttribute(attribut, cle)
    document.head.appendChild(balise)
  }
  balise.content = valeur
}

function lien(rel: string, adresse: string) {
  let balise = document.head.querySelector<HTMLLinkElement>(`link[rel="${rel}"]`)
  if (!balise) {
    balise = document.createElement('link')
    balise.rel = rel
    document.head.appendChild(balise)
  }
  balise.href = adresse
}

/** Coupe un résumé trop long au dernier mot entier : « … » */
export function resumeCourt(texte: string): string {
  const net = texte.replace(/\s+/g, ' ').trim()
  if (net.length <= LONGUEUR_RESUME) return net
  return `${net.slice(0, LONGUEUR_RESUME - 1).replace(/\s+\S*$/, '')}…`
}

export function appliquer(infos: InfosPage) {
  const adresse = window.location.origin + window.location.pathname // sans « ?onglet=… » : une seule adresse par page
  const description = resumeCourt(infos.description)
  document.title = infos.titre
  meta('name', 'description', description)
  meta('property', 'og:title', infos.titre)
  meta('property', 'og:description', description)
  meta('property', 'og:url', adresse)
  meta('property', 'og:image', infos.image ? new URL(infos.image, window.location.origin).href : null)
  lien('canonical', adresse)
  document.getElementById('donnees-page')?.remove()
  if (infos.donnees) {
    const script = document.createElement('script')
    script.id = 'donnees-page'
    script.type = 'application/ld+json'
    script.textContent = JSON.stringify({ '@context': 'https://schema.org', ...infos.donnees })
    document.head.appendChild(script)
  }
}

/** À appeler dans une page publique. `source` rend null tant que la page n'est pas chargée (rien ne change alors). */
export function useReferencement(source: () => InfosPage | null) {
  const moi = getCurrentInstance()?.uid ?? -1
  watchEffect(() => {
    const infos = source()
    if (!infos) return
    proprietaire = moi
    appliquer(infos)
  })
  // En quittant la page, on remet le titre de la page ouverte, sauf si la page suivante a déjà posé le sien
  onUnmounted(() => {
    if (proprietaire !== moi) return
    proprietaire = null
    appliquer({ ...PAGE_PAR_DEFAUT, titre: titreDeLaPage })
  })
}
