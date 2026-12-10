// « Mon entreprise » > Documents (lot 20.4) : types, adresses et textes montrés, à un seul endroit.
// Règles : .doc/regles-metier/RM-ENTREPRISE-DOCUMENTS.md ; fiche écran : .doc/ihm/RM-MON-ENTREPRISE-IHM.md.
// Les autres onglets affichent les documents joints avec documentsJoints({ tache_id: 7 }) (ou prospect_id, client_compte_id).

import { appelerServeur } from '../api'

export const ADRESSE_DOCUMENTS = '/api/moi/entreprise/documents'

export type SorteDocument = 'depose' | 'facture' | 'devis'

export interface DocumentVisible {
  /** « depose-12 », « facture-5 », « devis-3 » : unique dans la liste */
  cle: string
  sorte: SorteDocument
  id: number
  nom: string
  /** Seulement pour un document déposé : « Administratif », « Chantiers »… */
  dossier: string | null
  type_mime: string | null
  /** « PDF », « JPG », « Word », « Devis » */
  format: string
  /** Inconnue pour une facture ou un devis (fabriqués à la demande) */
  taille_octets: number | null
  cree_le: string
  /** Le fichier ; pour un devis, la page « Devis et factures » */
  lien: string
  client_compte_id: number | null
  client_nom: string | null
  prospect_id: number | null
  prospect_nom: string | null
  tache_id: number | null
  tache_nom: string | null
}

export interface Choix {
  id: number
  nom: string
}

export interface Reperes {
  nombre: number
  nombre_max: number
  octets: number
  octets_max: number
  taille_max_fichier: number
  formats: string
  dossiers: string[]
  clients: Choix[]
  prospects: Choix[]
  taches: Choix[]
}

/** Ce qu'on peut changer sur un document déposé (le fichier lui-même ne change pas) */
export interface Rangement {
  nom: string
  dossier: string
  client_compte_id: number | null
  prospect_id: number | null
  tache_id: number | null
}

/** Ce que le sélecteur de fichiers propose (le serveur vérifie de toute façon le contenu) */
export const FICHIERS_ACCEPTES = '.pdf,.jpg,.jpeg,.png,.webp,.doc,.docx,.xls,.xlsx,.odt,.ods'

/** Les dossiers du haut de « Documents ». « Devis » et « Paiements » (10/12/2026, Raphael : « tu me met les trucs comme
 * ça dans document […] des espèces de sous-dossiers ») ouvrent l'ancien contenu du Porte-monnaie à la place des cartes :
 * Devis = répondre aux demandes et écrire ses devis (Reçus / Demandés) ; Paiements = ce qui est encaissé, bloqué, versé. */
export type Rayon = 'tous' | SorteDocument | 'paiements'
export const SORTES: { valeur: Rayon; texte: string }[] = [
  { valeur: 'tous', texte: 'Tout' },
  { valeur: 'depose', texte: 'Mes fichiers' },
  { valeur: 'facture', texte: 'Factures' },
  { valeur: 'devis', texte: 'Devis' },
  { valeur: 'paiements', texte: 'Paiements' },
]
/** Ces dossiers montrent un écran à eux, pas la grille de cartes */
export const RAYONS_ECRAN: Rayon[] = ['devis', 'paiements']

/** Pour les autres onglets : les documents joints à une tâche, un prospect ou un client. Ex. documentsJoints({ tache_id: 7 }) */
export function documentsJoints(filtre: { tache_id?: number; prospect_id?: number; client_compte_id?: number }) {
  const parametres = new URLSearchParams(Object.entries(filtre).map(([cle, valeur]) => [cle, String(valeur)]))
  return appelerServeur<DocumentVisible[]>(`${ADRESSE_DOCUMENTS}?${parametres}`)
}

/** Ex. 245 760 → « 240 Ko » ; 2 202 009 → « 2,1 Mo » ; 524 288 000 → « 500 Mo » */
export function tailleLisible(octets: number): string {
  if (octets < 1024 * 1024) return `${Math.max(1, Math.round(octets / 1024))} Ko`
  const mo = octets / (1024 * 1024)
  return `${mo >= 100 ? Math.round(mo) : mo.toFixed(1).replace('.', ',').replace(',0', '')} Mo`
}

export function estImage(document: DocumentVisible): boolean {
  return document.type_mime?.startsWith('image/') ?? false
}

/** Couleur de la vignette selon le format : PDF rose, Word bleu, Excel vert, photo jaune, facture violette, devis orange */
export function teinte(document: DocumentVisible): string {
  if (document.sorte === 'devis') return 'bg-teinte-orange text-teinte-orange-texte'
  if (document.sorte === 'facture') return 'bg-teinte-violet text-teinte-violet-texte'
  const type = document.type_mime ?? ''
  if (type === 'application/pdf') return 'bg-teinte-rose text-teinte-rose-texte'
  if (type.startsWith('image/')) return 'bg-teinte-jaune text-teinte-jaune-texte'
  if (type.includes('word') || type.includes('text')) return 'bg-teinte-bleu text-teinte-bleu-texte'
  return 'bg-teinte-vert text-teinte-vert-texte'
}

/** Le petit dessin de la vignette (icônes de outils/icones.ts) */
export function icone(document: DocumentVisible): 'devis' | 'euro' | 'photo' {
  if (document.sorte === 'facture') return 'euro'
  if (estImage(document)) return 'photo'
  return 'devis'
}

/** Ce qui est écrit sous le nom. Ex. « PDF · 240 Ko · 08/12/2026 » ; « Facture rafals · 08/12/2026 » */
export function detail(document: DocumentVisible, date: string): string {
  const morceaux = [document.sorte === 'facture' ? 'Facture rafals' : document.sorte === 'devis' ? 'Devis rafals' : document.format]
  if (document.taille_octets !== null) morceaux.push(tailleLisible(document.taille_octets))
  morceaux.push(date)
  return morceaux.join(' · ')
}

/** Recherche sans tenir compte des majuscules ni des accents : « decennale » trouve « Attestation décennale » */
export function simplifier(texte: string): string {
  return texte.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

/** Le formulaire d'envoi d'un fichier (les liens vides ne partent pas) */
export function formulaireDepot(fichier: File, rangement: Rangement): FormData {
  const donnees = new FormData()
  donnees.append('fichier', fichier)
  if (rangement.nom.trim()) donnees.append('nom', rangement.nom.trim())
  donnees.append('dossier', rangement.dossier)
  for (const cle of ['client_compte_id', 'prospect_id', 'tache_id'] as const) {
    const valeur = rangement[cle]
    if (valeur !== null) donnees.append(cle, String(valeur))
  }
  return donnees
}
