// « Mon entreprise › Concurrents » (lot 20.5) : types de /api/moi/entreprise/concurrents et petits calculs d'affichage.
// Règles : .doc/regles-metier/RM-ENTREPRISE-CONCURRENTS.md

export interface ConcurrentVisible {
  prestataire_id: number
  nom_affiche: string
  a_une_photo: boolean
  ville: string
  distance_km: number
  prix_centimes: number | null
  note: number | null
  nombre_avis: number
  siret_verifie: boolean
  reservation_immediate: boolean
}

export interface PrixVisibles {
  plus_bas: number
  median: number
  plus_haut: number
  /** Tous les prix de l'heure de la zone (sans le sien), du plus bas au plus haut */
  tous: number[]
}

export interface ComparatifVisible {
  metier_id: number
  metier: string
  principal: boolean
  mon_prix_centimes: number | null
  nombre_concurrents: number
  nombre_avec_prix: number
  /** null : moins de 3 prix dans la zone, aucun chiffre montré */
  prix: PrixVisibles | null
  moins_chers: number
  plus_chers: number
  note_moyenne: number | null
  nombre_notes: number
  immediats: number
  concurrents: ConcurrentVisible[]
  conseil: string
}

export interface ComparaisonVisible {
  rayon_km: number
  rayons_km: number[]
  seuil: number
  ville: string
  ma_page_visible: boolean
  ma_note: number | null
  mon_nombre_avis: number
  metiers: ComparatifVisible[]
}

/** 5500 → « 55 € » ; 5550 → « 55,50 € » (prix de l'heure, sans centimes inutiles) */
export function euros(centimes: number): string {
  const entier = centimes % 100 === 0
  return `${(centimes / 100).toLocaleString('fr-FR', { minimumFractionDigits: entier ? 0 : 2, maximumFractionDigits: 2 })} €`
}

/** 5500 → « 55 €/h » */
export function parHeure(centimes: number): string {
  return `${euros(centimes)}/h`
}

/** 4.6 → « 4,6 » */
export function note(n: number): string {
  return n.toFixed(1).replace('.', ',')
}

/** « Vitriers à moins de 20 km : 45 à 70 €/h, la moitié sont sous 55 € ; vous êtes à 55 €. » */
export function resume(c: ComparatifVisible, rayon: number): string {
  if (!c.prix) return ''
  const debut = `À moins de ${rayon} km : ${euros(c.prix.plus_bas)} à ${parHeure(c.prix.plus_haut)}, la moitié demandent ${euros(c.prix.median)} ou moins`
  return c.mon_prix_centimes === null ? `${debut}.` : `${debut} ; vous êtes à ${euros(c.mon_prix_centimes)}.`
}

/** Sa place, en mots : « 2 moins chers que vous, 2 plus chers » */
export function place(c: ComparatifVisible): string {
  if (!c.prix || c.mon_prix_centimes === null) return ''
  const egaux = c.nombre_avec_prix - c.moins_chers - c.plus_chers
  const morceaux = [`${c.moins_chers} moins cher${c.moins_chers > 1 ? 's' : ''} que vous`, `${c.plus_chers} plus cher${c.plus_chers > 1 ? 's' : ''}`]
  if (egaux) morceaux.push(`${egaux} au même prix`)
  return morceaux.join(', ')
}

export interface Tranche {
  /** En centimes, borne basse comprise, borne haute exclue (« de 50 à 55 € ») */
  de: number
  a: number
  nombre: number
  /** Son propre prix tombe dans cette tranche */
  moi: boolean
}

/** Les prix rangés en tranches de 5, 10, 20 ou 50 € (au plus 8 tranches), pour le petit graphique.
 *  Ex. 45, 50, 60, 70 et son prix 55 → tranches de 5 € de 45 à 75 € : [1, 1, 1, 1, 0, 1] avec « vous » dans 55-60. */
export function tranches(prix: number[], monPrix: number | null): Tranche[] {
  if (!prix.length) return []
  const valeurs = monPrix === null ? prix : [...prix, monPrix]
  const bas = Math.min(...valeurs)
  const haut = Math.max(...valeurs)
  const pas = [500, 1000, 2000, 5000, 10000, 20000].find((p) => Math.floor(haut / p) - Math.floor(bas / p) + 1 <= 8) ?? 50000
  const debut = Math.floor(bas / pas) * pas
  const nombre = Math.floor(haut / pas) - Math.floor(bas / pas) + 1
  return Array.from({ length: nombre }, (_, i) => {
    const de = debut + i * pas
    const a = de + pas
    return { de, a, nombre: prix.filter((p) => p >= de && p < a).length, moi: monPrix !== null && monPrix >= de && monPrix < a }
  })
}
