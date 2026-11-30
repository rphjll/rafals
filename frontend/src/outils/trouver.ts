// « Trouver un prestataire » avec le plan (cahier des charges de Raphael du 26/11/2026, .doc/ihm/RM-TROUVER-IHM.md) :
// types, filtres, tri, et lecture / écriture de l'adresse de la page.
// Ex. /trouver?ville=12575&cat=menage-entretien&dist=10&type=pro&note=4&dispo=jour&tri=note&q=vitres
import type { LocationQuery } from 'vue-router'
import type { CommuneVisible } from './prestataires'
import type { CarteResultat } from './recherche'

export interface MetierDeLaCarte {
  id: number
  nom: string
  dossier_id: number
  /** Petit dessin : « maison-travaux », « animaux »… (outils/pictos.ts) */
  dossier_code: string
  prix_centimes: number | null
  /** Réservation directe possible pour ce métier (prix de l'heure + agenda) */
  reservable: boolean
}

/** Un prestataire de la liste et du plan. latitude/longitude : son épingle (décalée de 300 à 500 m pour un particulier). */
export interface CarteAutour extends CarteResultat {
  /** Au dixième, ex. 1.2 → « 1,2 km » */
  distance_km: number
  metiers: MetierDeLaCarte[]
  /** Particulier : position approximative (cercle de zone quand on zoome fort) */
  zone: boolean
  dispo_aujourdhui: boolean
  dispo_semaine: boolean
  inscrit_le: string
  /** Pastille « ⚡ Immédiat » (vrai) ou « Sur demande » (faux), si le métier montré est réservable */
  reservation_immediate: boolean
}

export interface PageAutour {
  ville: CommuneVisible & { latitude: number; longitude: number }
  resultats: CarteAutour[]
}

export interface Dossier {
  id: number
  code: string
  nom: string
}

export type TypePrestataire = '' | 'pro' | 'part'
export type Disponibilite = '' | 'jour' | 'semaine'
export type Tri = 'proche' | 'note' | 'avis' | 'recent'

export interface Filtres {
  /** Code du service choisi (pastille), vide = Tous */
  cat: string
  /** Rayon en km autour de la ville, 0 = pas de limite */
  dist: number
  type: TypePrestataire
  /** Note minimale, 0 = toutes */
  note: number
  dispo: Disponibilite
  tri: Tri
  /** Texte tapé : nom, métier ou ville */
  q: string
}

export const DISTANCES = [2, 5, 10, 20, 50]
export const NOTES = [3, 4, 4.5]
export const TYPES: { valeur: TypePrestataire; texte: string }[] = [
  { valeur: '', texte: 'Tous' },
  { valeur: 'pro', texte: 'Professionnels' },
  { valeur: 'part', texte: 'Particuliers' },
]
export const DISPOS: { valeur: Disponibilite; texte: string }[] = [
  { valeur: '', texte: 'Peu importe' },
  { valeur: 'jour', texte: 'Aujourd’hui' },
  { valeur: 'semaine', texte: 'Cette semaine' },
]
export const TRIS: { valeur: Tri; texte: string }[] = [
  { valeur: 'proche', texte: 'Plus proche' },
  { valeur: 'note', texte: 'Mieux noté' },
  { valeur: 'avis', texte: 'Plus d’avis' },
  { valeur: 'recent', texte: 'Plus récent' },
]

const VIDES: Filtres = { cat: '', dist: 0, type: '', note: 0, dispo: '', tri: 'proche', q: '' }

function texteDe(valeur: unknown): string {
  return typeof valeur === 'string' ? valeur : ''
}

/** L'adresse de la page → les filtres. Une valeur inconnue (lien abîmé) est ignorée. */
export function lireFiltres(query: LocationQuery): Filtres {
  const dist = Number(texteDe(query.dist))
  const note = Number(texteDe(query.note).replace(',', '.'))
  const type = texteDe(query.type)
  const dispo = texteDe(query.dispo)
  const tri = texteDe(query.tri)
  return {
    cat: texteDe(query.cat),
    dist: DISTANCES.includes(dist) ? dist : 0,
    type: type === 'pro' || type === 'part' ? type : '',
    note: NOTES.includes(note) ? note : 0,
    dispo: dispo === 'jour' || dispo === 'semaine' ? dispo : '',
    tri: TRIS.some((t) => t.valeur === tri) ? (tri as Tri) : 'proche',
    q: texteDe(query.q),
  }
}

/** Les filtres → l'adresse de la page (seulement ce qui n'est pas la valeur par défaut, pour des liens courts). */
export function ecrireFiltres(f: Filtres, ville: string): Record<string, string> {
  const query: Record<string, string> = { ville }
  if (f.cat) query.cat = f.cat
  if (f.dist) query.dist = String(f.dist)
  if (f.type) query.type = f.type
  if (f.note) query.note = String(f.note)
  if (f.dispo) query.dispo = f.dispo
  if (f.tri !== 'proche') query.tri = f.tri
  if (f.q.trim()) query.q = f.q.trim()
  return query
}

export function filtresVides(): Filtres {
  return { ...VIDES }
}

/** Sans accents ni majuscules : « Électricien » et « electricien » se trouvent pareil */
export function simplifier(texte: string): string {
  return texte.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

/** Garde les cartes qui passent tous les filtres, puis les trie. Ex. cat « animaux » + note 4 → les gardiens d'animaux notés 4 ★ ou plus. */
export function filtrerEtTrier(cartes: CarteAutour[], f: Filtres, dossiers: Dossier[]): CarteAutour[] {
  const dossier = dossiers.find((d) => d.code === f.cat)
  const mots = simplifier(f.q.trim()).split(/\s+/).filter(Boolean)
  const gardees = cartes.filter((c) => {
    if (dossier && !c.metiers.some((m) => m.dossier_id === dossier.id)) return false
    if (f.dist && c.distance_km > f.dist) return false
    if (f.type === 'pro' && !c.siret_verifie) return false
    if (f.type === 'part' && c.siret_verifie) return false
    if (f.note && (c.note === null || c.note < f.note)) return false
    if (f.dispo === 'jour' && !c.dispo_aujourdhui) return false
    if (f.dispo === 'semaine' && !c.dispo_semaine) return false
    if (mots.length) {
      const texte = simplifier(`${c.nom_affiche} ${c.ville} ${c.metiers.map((m) => m.nom).join(' ')}`)
      if (!mots.every((mot) => texte.includes(mot))) return false
    }
    return true
  })
  const cle: Record<Tri, (a: CarteAutour, b: CarteAutour) => number> = {
    proche: (a, b) => a.distance_km - b.distance_km,
    note: (a, b) => (b.note ?? 0) - (a.note ?? 0) || b.nombre_avis - a.nombre_avis || a.distance_km - b.distance_km,
    avis: (a, b) => b.nombre_avis - a.nombre_avis || a.distance_km - b.distance_km,
    recent: (a, b) => b.inscrit_le.localeCompare(a.inscrit_le),
  }
  return gardees.sort(cle[f.tri])
}

/** Le métier montré (carte de la liste et étiquette du plan), demande de Raphael du 26/11/2026 :
 *  1) celui que vise la recherche tapée, même secondaire (« plomb » → Plombier, chez un électricien qui est aussi plombier) ;
 *  2) sinon celui du service choisi (pastille) ; 3) sinon son métier principal. */
export function metierMontre(c: CarteAutour, f: Filtres, dossiers: Dossier[]): MetierDeLaCarte {
  const mots = simplifier(f.q.trim()).split(/\s+/).filter((mot) => mot.length >= 2)
  if (mots.length) {
    const vise = c.metiers.find((m) => mots.every((mot) => simplifier(m.nom).includes(mot)))
      ?? c.metiers.find((m) => mots.some((mot) => simplifier(m.nom).includes(mot)))
    if (vise) return vise
  }
  const dossier = dossiers.find((d) => d.code === f.cat)
  return (dossier && c.metiers.find((m) => m.dossier_id === dossier.id)) || c.metiers[0]
}

/** « à partir de 25 €/h » : le plus petit prix de l'heure des métiers montrés (ceux du service choisi s'il y en a un) */
export function prixMinimum(c: CarteAutour, f: Filtres, dossiers: Dossier[]): number | null {
  const dossier = dossiers.find((d) => d.code === f.cat)
  const prix = c.metiers.filter((m) => !dossier || m.dossier_id === dossier.id).map((m) => m.prix_centimes).filter((p): p is number => p !== null)
  return prix.length ? Math.min(...prix) : null
}

/** 1.2 → « 1,2 km » ; 0 → « moins de 100 m » (jamais au mètre près) */
export function kilometres(km: number): string {
  return km < 0.1 ? 'moins de 100 m' : `${km.toLocaleString('fr-FR', { maximumFractionDigits: 1 })} km`
}

/** Les étiquettes des filtres actifs, avec ce qu'il faut remettre à zéro pour chacun */
export function etiquettesActives(f: Filtres, dossiers: Dossier[]): { cle: keyof Filtres; texte: string }[] {
  const liste: { cle: keyof Filtres; texte: string }[] = []
  if (f.cat) liste.push({ cle: 'cat', texte: dossiers.find((d) => d.code === f.cat)?.nom ?? f.cat })
  if (f.dist) liste.push({ cle: 'dist', texte: `${f.dist} km` })
  if (f.type) liste.push({ cle: 'type', texte: TYPES.find((t) => t.valeur === f.type)!.texte })
  if (f.note) liste.push({ cle: 'note', texte: `${f.note.toLocaleString('fr-FR')} ★ et plus` })
  if (f.dispo) liste.push({ cle: 'dispo', texte: `Disponible ${f.dispo === 'jour' ? 'aujourd’hui' : 'cette semaine'}` })
  if (f.tri !== 'proche') liste.push({ cle: 'tri', texte: `Tri : ${TRIS.find((t) => t.valeur === f.tri)!.texte.toLowerCase()}` })
  if (f.q.trim()) liste.push({ cle: 'q', texte: `« ${f.q.trim()} »` })
  return liste
}

/** L'utilisateur a demandé moins d'animations (réglage de l'ordinateur ou du téléphone) */
export function moinsDAnimations(): boolean {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
}
