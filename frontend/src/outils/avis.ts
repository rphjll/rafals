// Avis : types de ce que renvoie le serveur, à un seul endroit (RM-AVIS.md).

/** Une réponse du fil sous un avis (lot 19.10). Supprimée : auteur et texte vides, « Réponse supprimée ». */
export interface ReponseAvis {
  id: number
  parent_id: number | null
  auteur_id: number | null
  /** « Karim B. » */
  auteur: string
  /** une des deux personnes de l'avis : « prestataire » ou « client » */
  role: 'prestataire' | 'client' | null
  texte: string
  cree_le: string
  modifiee: boolean
  supprimee: boolean
}

/** Ce que voit tout le monde : « ★★★★★ Marie D., octobre 2026 : … » et le fil des réponses.
 * Avis supprimé qui a des réponses : supprime = vrai, note 0, texte vide (« Avis supprimé »). */
export interface AvisPublic {
  id: number
  note: number
  texte: string
  auteur: string
  mois: string
  supprime: boolean
  reponses: ReponseAvis[]
}

/** Ce que voient son auteur et le prestataire concerné */
export interface AvisDetaille extends AvisPublic {
  rendez_vous_id: number
  modifiable_jusqu_au: string
  retire: boolean
  cache_motif: string | null
}

/** 4 → « ★★★★☆ » */
export function etoiles(note: number): string {
  const entiere = Math.round(note)
  return '★'.repeat(entiere) + '☆'.repeat(5 - entiere)
}

export const AVIS_TEXTE_MIN = 10
export const AVIS_TEXTE_MAX = 1000
export const REPONSE_TEXTE_MAX = 1000
/** Réponses montrées d'abord à chaque niveau du fil, puis [Afficher plus] */
export const REPONSES_AFFICHEES = 2

/** Le fil rangé en arbre : parent → ses réponses, dans l'ordre d'écriture. La clé 0 = réponses directes à l'avis. */
export function enfantsParParent(reponses: ReponseAvis[]): Map<number, ReponseAvis[]> {
  const arbre = new Map<number, ReponseAvis[]>()
  for (const r of reponses) {
    const cle = r.parent_id ?? 0
    arbre.set(cle, [...(arbre.get(cle) ?? []), r])
  }
  return arbre
}

/** « prestataire » → « Prestataire » ; « client » → « Client » (petite étiquette à côté du nom) */
export function libelleRole(role: ReponseAvis['role']): string {
  return role === 'prestataire' ? 'Prestataire' : role === 'client' ? 'Client' : ''
}

// ---------- Avis d'un prestataire sur un client (RM-AVIS.md § « Notation dans les deux sens ») ----------

export const AVIS_CLIENT_TEXTE_MAX = 500

export interface AvisClientPublic {
  id: number
  note: number
  texte: string
  /** « Karim Benali » ; avis supprimé : vide */
  auteur: string
  mois: string
  supprime: boolean
  reponses: ReponseAvis[]
}

/** Un avis que j'ai reçu comme client (« Mes avis reçus ») */
export interface AvisClientRecu extends AvisClientPublic {
  rendez_vous_id: number
  titre: string
  modifiable_jusqu_au: string
  retire: boolean
  cache_motif: string | null
}

/** La page publique d'un client : « Marie D. », jamais le nom complet */
export interface ClientPublic {
  id: number
  nom: string
  membre_depuis: string
  note: number | null
  nombre_avis: number
  /** Lot 19.11 : ex. « Annule rarement » */
  pastilles: string[]
  avis: AvisClientPublic[]
}

/** « 4,8 ★ · 6 avis » ; sans avis : « Aucun avis pour l'instant » */
export function texteNote(note: number | null, nombre: number): string {
  if (!nombre || note === null) return 'Aucun avis pour l’instant'
  return `${note.toFixed(1).replace('.', ',')} ★ · ${nombre} avis`
}
