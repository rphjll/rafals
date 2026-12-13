// « Mon entreprise › Tableau de bord » (lot 20.1) : types de la réponse du serveur et petits textes, à un seul endroit.
// Règles : .doc/regles-metier/RM-ENTREPRISE-TABLEAU.md ; adresse : GET /api/moi/entreprise/tableau.

import { monFuseau, texteHeure } from './dates'

export interface Somme {
  nombre: number
  montant_centimes: number
}

export interface MoisDuTableau {
  cle: string // « 2026-11 »
  libelle: string // « nov. »
  libelle_long: string // « novembre 2026 »
  encaisse_centimes: number
  ailleurs_centimes: number
  rendez_vous: number
}

export interface Avertissement {
  niveau: 'att' | 'ok' | 'neutre'
  texte: string
  lien: string
}

export interface Evenement {
  quand: string
  sorte: 'facture' | 'avoir' | 'devis' | 'rendez_vous' | 'avis'
  texte: string
  montant_centimes: number | null
  lien: string
}

export interface TableauDeBord {
  mois_en_cours: string
  mois_precedent: string
  encaisse_mois_centimes: number
  encaisse_mois_precedent_centimes: number
  evolution_pour_cent: number | null
  encaisse_annee_centimes: number
  annee: number
  ailleurs_annee_centimes: number
  devis_en_attente: Somme
  a_encaisser: Somme
  versements_a_venir: Somme
  prochain_rendez_vous: { id: number; debut: string; titre: string; client: string } | null
  rendez_vous_semaine: number
  rendez_vous_a_confirmer: number
  note_moyenne_dixiemes: number | null
  nombre_avis: number
  demandes_pres: number
  mois: MoisDuTableau[]
  devis: { en_attente: number; acceptes: number; refuses: number; sans_suite: number }
  a_savoir: Avertissement[]
  recent: Evenement[]
}

/** Une barre ou une part d'un graphique : son nom, sa couleur (variable de la charte) et ses valeurs. */
export interface Serie {
  cle: string
  nom: string
  couleur: string // ex. « var(--primaire) »
  valeurs: number[]
}

/** 124 000 centimes → « 1 240 € » (sans centimes, pour les axes et les grands chiffres arrondis). */
export function eurosRonds(centimes: number): string {
  const signe = centimes < 0 ? '−' : ''
  return `${signe}${String(Math.round(Math.abs(centimes) / 100)).replace(/\B(?=(\d{3})+$)/g, ' ')} €`
}

/** Ex. +18 → « +18 % » ; −50 → « −50 % » ; 0 → « = » */
export function texteEvolution(pourCent: number): string {
  if (pourCent === 0) return '='
  return `${pourCent > 0 ? '+' : '−'}${Math.abs(pourCent)} %`
}

/** 46 → « 4,6 » */
export function note(dixiemes: number): string {
  return (dixiemes / 10).toFixed(1).replace('.', ',')
}

/** « 3 devis », « 1 rendez-vous » : le pluriel simple (les mots en -s, -x ou -z ne changent pas). */
export function pluriel(nombre: number, mot: string): string {
  return `${nombre} ${nombre > 1 && !/[sxz]$/.test(mot) ? `${mot}s` : mot}`
}

/** Le haut de l'axe, arrondi à un chiffre « rond » : 1 380 → 1 500 ; 92 → 100 ; 0 → 1. */
export function hautDeLAxe(maximum: number): number {
  if (maximum <= 0) return 1
  const puissance = 10 ** Math.floor(Math.log10(maximum))
  const pas = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((p) => p * puissance >= maximum) ?? 10
  return pas * puissance
}

/** « à l'instant », « il y a 12 min », « il y a 3 h », « hier », « il y a 4 jours », puis « 07/11 ». */
export function depuis(iso: string, maintenant: Date = new Date()): string {
  const minutes = Math.floor((maintenant.getTime() - new Date(iso).getTime()) / 60000)
  if (minutes < 1) return "à l'instant"
  if (minutes < 60) return `il y a ${minutes} min`
  if (minutes < 24 * 60) return `il y a ${Math.floor(minutes / 60)} h`
  const jours = Math.floor(minutes / (24 * 60))
  if (jours === 1) return 'hier'
  if (jours < 7) return `il y a ${jours} jours`
  return new Date(iso).toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', timeZone: monFuseau() })
}

/** « mardi 14/12 à 10 h 00 » (heure de Paris) */
export function jourEtHeure(iso: string): string {
  const moment = new Date(iso)
  const jour = moment.toLocaleDateString('fr-FR', { weekday: 'long', day: '2-digit', month: '2-digit', timeZone: monFuseau() })
  const [heure, minute] = moment.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', timeZone: monFuseau() }).split(':')
  return `${jour} à ${texteHeure(heure!, minute!)}`
}

/** Icône de chaque sorte de ligne de « Activité récente » (tracés : outils/icones.ts). */
export const ICONE_EVENEMENT = {
  facture: 'euro',
  avoir: 'retour',
  devis: 'devis',
  rendez_vous: 'agenda',
  avis: 'etoile',
} as const
