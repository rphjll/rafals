// Mon entreprise › Clients (lot 20.2) : types, états et textes de la liste unique clients rafals + prospects.
// Règles : .doc/regles-metier/RM-ENTREPRISE-PROSPECTS.md. Adresses : /api/moi/entreprise/prospects et /notes.

export const ADRESSE_PROSPECTS = '/api/moi/entreprise/prospects'
export const ADRESSE_NOTES = '/api/moi/entreprise/notes'

export type EtatProspect = 'a_contacter' | 'en_discussion' | 'devenu_client' | 'perdu'

/** Une ligne de la liste : un client rafals, un prospect, ou les deux réunis (client_id ET prospect_id remplis) */
export interface Personne {
  cle: string
  client_id: number | null
  prospect_id: number | null
  nom: string
  telephone: string | null
  email: string | null
  ville: string | null
  etat: EtatProspect
  source: string | null
  rendez_vous: number
  devis: number
  paye_centimes: number
  prochain_rendez_vous: string | null
  peut_ecrire: boolean
  notes: number
  derniere_note: string | null
  derniere_note_le: string | null
  vu_le: string
}

/** Le petit graphique de l'onglet : nouveaux clients et clients revenus, mois par mois sur 12 mois. */
export interface EvolutionClients {
  total: number
  nouveaux_mois: number
  nouveaux_mois_precedent: number
  fideles: number // venus au moins 2 fois
  mois: { cle: string; libelle: string; libelle_long: string; nouveaux: number; revenus: number }[]
}

export const ADRESSE_EVOLUTION_CLIENTS = '/api/moi/entreprise/clients/evolution'

export interface ProspectSaisi {
  nom: string
  telephone: string | null
  email: string | null
  ville: string | null
  etat: EtatProspect
  source: string | null
}

export interface NoteEchange {
  id: number
  prospect_id: number | null
  client_id: number | null
  texte: string
  cree_le: string
}

/** Libellé et couleur de pastille (AppBadge) de chaque état. Ex. « En discussion » en orange. */
export const ETATS: Record<EtatProspect, { texte: string; badge: 'ok' | 'attente' | 'erreur' | 'neutre' | 'accent' }> = {
  a_contacter: { texte: 'À contacter', badge: 'accent' },
  en_discussion: { texte: 'En discussion', badge: 'attente' },
  devenu_client: { texte: 'Client', badge: 'ok' },
  perdu: { texte: 'Perdu', badge: 'neutre' },
}

export const OPTIONS_ETAT: { valeur: EtatProspect; texte: string }[] = [
  { valeur: 'a_contacter', texte: 'À contacter' },
  { valeur: 'en_discussion', texte: 'En discussion' },
  { valeur: 'devenu_client', texte: 'Devenu client' },
  { valeur: 'perdu', texte: 'Perdu' },
]

export type Filtre = 'tous' | EtatProspect

export const FILTRES: { valeur: Filtre; texte: string }[] = [
  { valeur: 'tous', texte: 'Tous' },
  { valeur: 'a_contacter', texte: 'À contacter' },
  { valeur: 'en_discussion', texte: 'En discussion' },
  { valeur: 'devenu_client', texte: 'Clients' },
  { valeur: 'perdu', texte: 'Perdus' },
]

/** Sans accents ni majuscules, pour chercher « helene » et trouver « Hélène ». */
function simple(texte: string): string {
  return texte.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

/** Recherche sur le nom, la ville, la source, l'e-mail et le téléphone (chiffres seuls : « 0612 » trouve « 06 12 … »). */
export function correspond(personne: Personne, recherche: string): boolean {
  const mot = simple(recherche.trim())
  if (!mot) return true
  const chiffres = mot.replace(/\D/g, '')
  const textes = [personne.nom, personne.ville, personne.source, personne.email].filter(Boolean).map((t) => simple(t!))
  if (textes.some((t) => t.includes(mot))) return true
  return chiffres.length >= 3 && (personne.telephone ?? '').replace(/\D/g, '').includes(chiffres)
}

/** Ex. « Client rafals · 2 rendez-vous · 1 devis », ou « Ajouté à la main · bouche-à-oreille » */
export function origine(personne: Personne): string {
  if (personne.client_id !== null) {
    const morceaux = ['Client rafals']
    if (personne.rendez_vous) morceaux.push(`${personne.rendez_vous} rendez-vous`)
    if (personne.devis) morceaux.push(`${personne.devis} devis`)
    return morceaux.join(' · ')
  }
  return personne.source ? `Ajouté à la main · ${personne.source}` : 'Ajouté à la main'
}

/** Ce que l'écran envoie pour l'historique d'une ligne : les deux identifiants pour une ligne réunie. */
export function parametresNotes(personne: Personne): string {
  const morceaux: string[] = []
  if (personne.prospect_id !== null) morceaux.push(`prospect_id=${personne.prospect_id}`)
  if (personne.client_id !== null) morceaux.push(`client_id=${personne.client_id}`)
  return morceaux.join('&')
}

/** La cible d'une nouvelle note : le client rafals s'il y en a un, sinon le prospect. */
export function cibleNote(personne: Personne): { prospect_id: number | null; client_id: number | null } {
  return personne.client_id !== null ? { prospect_id: null, client_id: personne.client_id } : { prospect_id: personne.prospect_id, client_id: null }
}
