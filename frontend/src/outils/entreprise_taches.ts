// « Mon entreprise » › « À faire » (lot 20.3) : types, appels au serveur et textes des tâches.
// Le serveur range déjà chaque tâche (« groupe ») à l'heure de Paris : l'écran ne fait que l'afficher.
// Règles : .doc/regles-metier/RM-ENTREPRISE-TACHES.md
import { appelerServeur } from '../api'
import { aujourdhuiIso } from './dates'

export type Groupe = 'en_retard' | 'aujourd_hui' | 'cette_semaine' | 'plus_tard' | 'faites'
export type Priorite = 'normale' | 'urgente'
export type SorteLien = 'client' | 'prospect' | 'devis'

export interface Tache {
  id: number
  titre: string
  detail: string | null
  echeance: string // « 2026-12-10 »
  heure: string | null // « 09:30:00 »
  priorite: Priorite
  faite_le: string | null
  groupe: Groupe
  lien_sorte: SorteLien | null
  lien_id: number | null
  lien_texte: string | null
  cree_le: string
}

export interface ListeTaches {
  taches: Tache[]
  faites_cachees: number
  compteurs: { en_retard: number; aujourd_hui: number; a_venir: number }
}

export interface Choix {
  id: number
  texte: string
}

export interface ChoixDeLiens {
  clients: Choix[]
  prospects: Choix[]
  prospects_disponibles: boolean
  devis: Choix[]
}

export interface SaisieTache {
  titre: string
  echeance: string
  detail?: string | null
  heure?: string | null
  priorite?: Priorite
  client_compte_id?: number | null
  prospect_id?: number | null
  devis_id?: number | null
}

const ADRESSE = '/api/moi/entreprise/taches'

export const lireTaches = (toutesFaites = false) =>
  appelerServeur<ListeTaches>(toutesFaites ? `${ADRESSE}?toutes_faites=true` : ADRESSE)
export const lireChoix = () => appelerServeur<ChoixDeLiens>(`${ADRESSE}/choix`)
export const ajouterTache = (saisie: SaisieTache) => appelerServeur<Tache>(ADRESSE, saisie)
export const modifierTache = (id: number, saisie: SaisieTache) => appelerServeur<Tache>(`${ADRESSE}/${id}`, saisie, 'PUT')
export const cocherTache = (id: number, faite: boolean) => appelerServeur<Tache>(`${ADRESSE}/${id}/faite`, { faite })
export const retirerTache = (id: number) => appelerServeur<{ retiree: boolean }>(`${ADRESSE}/${id}/retirer`, {})

/** Les 5 rubriques de l'écran, dans l'ordre, avec leur titre et la couleur de leur pastille. */
export const GROUPES: { id: Groupe; titre: string; teinte: 'err' | 'accent' | 'ok' | 'neutre' }[] = [
  { id: 'en_retard', titre: 'En retard', teinte: 'err' },
  { id: 'aujourd_hui', titre: "Aujourd'hui", teinte: 'accent' },
  { id: 'cette_semaine', titre: 'Cette semaine', teinte: 'ok' },
  { id: 'plus_tard', titre: 'Plus tard', teinte: 'neutre' },
  { id: 'faites', titre: 'Faites', teinte: 'neutre' },
]

export const TEXTES_LIEN: Record<SorteLien, string> = { client: 'Client', prospect: 'Prospect', devis: 'Devis' }

/** Un jour au format d'un champ date, décalé de n jours depuis aujourd'hui (heure de Paris). Ex. dansJours(1) = demain. */
export function dansJours(jours: number): string {
  const [annee, mois, jour] = aujourdhuiIso().split('-').map(Number)
  const date = new Date(Date.UTC(annee, mois - 1, jour + jours))
  return date.toISOString().slice(0, 10)
}

/** Le lundi qui vient (jamais aujourd'hui). Ex. le mercredi 09/12/2026 → « 2026-12-14 ». */
export function lundiProchain(): string {
  const [annee, mois, jour] = aujourdhuiIso().split('-').map(Number)
  const jourSemaine = new Date(Date.UTC(annee, mois - 1, jour)).getUTCDay() // 0 = dimanche
  return dansJours(((8 - jourSemaine) % 7) || 7)
}

/** « 9 h 30 » ; « 14 h 00 ». */
export function texteHeure(heure: string): string {
  const [h, m] = heure.split(':')
  return `${Number(h)} h ${m}`
}

const JOURS = ['dim.', 'lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.']
const MOIS = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']

/** Le jour d'une tâche, en clair : « Aujourd'hui », « Demain », « Hier », sinon « jeu. 10 déc. » (+ l'année si autre). */
export function texteEcheance(tache: Pick<Tache, 'echeance' | 'heure'>): string {
  let jour: string
  if (tache.echeance === dansJours(0)) jour = "Aujourd'hui"
  else if (tache.echeance === dansJours(1)) jour = 'Demain'
  else if (tache.echeance === dansJours(-1)) jour = 'Hier'
  else {
    const [annee, mois, j] = tache.echeance.split('-').map(Number)
    const date = new Date(Date.UTC(annee, mois - 1, j))
    const anneeCourante = Number(aujourdhuiIso().slice(0, 4))
    jour = `${JOURS[date.getUTCDay()]} ${j} ${MOIS[mois - 1]}${annee !== anneeCourante ? ` ${annee}` : ''}`
  }
  return tache.heure ? `${jour} · ${texteHeure(tache.heure)}` : jour
}
