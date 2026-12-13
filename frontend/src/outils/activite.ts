import type { NomIcone } from './icones'

// Les fonctions rangées dans « Mon activité » (.doc/ihm/RM-MON-ACTIVITE-IHM.md) : la page en fait des tuiles.
// Liste validée par Raphael le 07/10/2026 ;
// « Messages » et « Mon profil » n'y sont pas : ce sont des onglets à part.

export type GroupeActivite = 'clients' | 'gerer' | 'connaitre' | 'demarches'

/** Qui voit la tuile : tout le monde, seulement un prestataire, ou seulement un compte sans profil de prestataire */
type Pour = 'tous' | 'prestataire' | 'client'

export interface FonctionActivite {
  cle: string
  groupe: GroupeActivite
  texte: string
  detail: string
  /** Icône de la grande maquette (outils/icones.ts) */
  icone: NomIcone
  pour: Pour
  /** Page ouverte par la tuile ; sans page : fonction pas encore construite, tuile « bientôt » */
  vers?: string | ((prestataireId: number) => string)
  /** Réservée à rafals prémium (RM-PAIEMENTS N15) : en gratuit, tuile avec 🔒 qui mène à « Ma formule » */
  premium?: boolean
}

export const GROUPES_ACTIVITE: { cle: GroupeActivite; titre: string; titreClient?: string }[] = [
  { cle: 'clients', titre: 'Trouver des clients' },
  { cle: 'gerer', titre: 'Gérer mon activité', titreClient: 'Mes services' },
  { cle: 'connaitre', titre: 'Me faire connaître' },
  { cle: 'demarches', titre: 'Mes démarches' },
]

export const FONCTIONS_ACTIVITE: FonctionActivite[] = [
  // « Demandes près de chez moi » retirée le 25/11/2026 (Raphael : « y'a deja l'onglet demandes ») ; le chiffre du haut reste
  // « Alertes » est dans « Paramètres › Notifications » depuis le 21/10/2026 (demande de Raphael)
  { cle: 'mise-en-avant', groupe: 'clients', texte: 'Être mis en avant', detail: 'Apparaître en premier dans les résultats', icone: 'fusee', pour: 'prestataire', premium: true },

  // « Mes demandes » a quitté Mon activité : elle est dans l'onglet « Demandes » (lot 14.2, grande maquette)
  // Pour un prestataire, cachée tant qu'il n'a reçu aucun avis comme client (25/11/2026 : « Mes avis » suffit) ; voir sansAvisRecus
  { cle: 'mes-avis-recus', groupe: 'gerer', texte: 'Mes avis reçus', detail: 'Ce que les prestataires disent de moi', icone: 'etoile', pour: 'tous', vers: '/mes-avis-recus' },
  // Un seul endroit pour les rendez-vous : le calendrier (la page « Rendez-vous » a été retirée le 07/10/2026)
  { cle: 'agenda-prestataire', groupe: 'gerer', texte: 'Mon agenda', detail: 'Mes rendez-vous, mes horaires, mes jours fermés', icone: 'agenda', pour: 'prestataire', vers: '/mon-agenda' },
  { cle: 'agenda-client', groupe: 'gerer', texte: 'Mon agenda', detail: 'Le calendrier de mes rendez-vous', icone: 'agenda', pour: 'client', vers: '/mon-agenda' },
  // « Devis » et « Factures » réunis le 25/11/2026, puis « Paiements » aussi le 26/11/2026 : une seule tuile « Porte-monnaie »
  { cle: 'entreprise', groupe: 'gerer', texte: 'Mon entreprise', detail: 'Mes chiffres, mes tâches, mes documents', icone: 'activite', pour: 'prestataire', vers: '/mon-entreprise', premium: true },
  { cle: 'porte-monnaie', groupe: 'gerer', texte: 'Porte-monnaie', detail: 'Mes paiements, mes devis et mes factures', icone: 'euro', pour: 'tous', vers: '/devis' },
  { cle: 'clients', groupe: 'gerer', texte: 'Mes clients', detail: 'Les personnes pour qui j’ai déjà travaillé', icone: 'clients', pour: 'prestataire', vers: '/mes-clients', premium: true },
  { cle: 'avis-client', groupe: 'gerer', texte: 'Mes avis', detail: 'À donner après un rendez-vous passé', icone: 'etoile', pour: 'client', vers: '/mon-agenda' },

  { cle: 'avis-prestataire', groupe: 'connaitre', texte: 'Mes avis', detail: 'Ce que mes clients disent de moi', icone: 'etoile', pour: 'prestataire', vers: (id) => `/prestataires/${id}#avis` },
  { cle: 'carte-visite', groupe: 'connaitre', texte: 'Ma carte de visite', detail: 'À imprimer, avec un carré à scanner', icone: 'carte', pour: 'prestataire', vers: '/ma-carte-de-visite', premium: true },
  { cle: 'site', groupe: 'connaitre', texte: 'Mon site', detail: 'Une page à mon nom, visible sur Google', icone: 'site', pour: 'prestataire', premium: true },

  { cle: 'urssaf', groupe: 'demarches', texte: 'Déclarer à l’URSSAF', detail: 'Mes déclarations et leurs rappels', icone: 'batiment', pour: 'prestataire', vers: '/demarches', premium: true },
  { cle: 'auto-entreprise', groupe: 'demarches', texte: 'Mon auto-entreprise', detail: 'La créer et suivre mon dossier', icone: 'bouclier', pour: 'prestataire', vers: '/creer-mon-auto-entreprise' },
]

/** SIRET vérifié ET prémium : « Mon entreprise » est là, et ce qu'elle contient déjà disparaît. Il manque l'un des deux :
 * pas de « Mon entreprise » du tout, et le Porte-monnaie est là (Raphael, 13/12/2026 ; avant : une tuile avec un cadenas).
 * Déjà dans « Mon entreprise » : cachées à qui l'ouvre (SIRET vérifié + prémium, Raphael le 10/12/2026 : « enlève moi
 * les doubles onglet »). Ex. Karim (SIRET, prémium) ne voit plus « Porte-monnaie » ni « Mes clients » ; Emma (sans SIRET)
 * et Léa (SIRET, gratuit) les gardent. */
const DANS_MON_ENTREPRISE = ['porte-monnaie', 'clients']

/** Les fonctions que ce compte voit (prestataireId : null pour un compte sans profil de prestataire) */
export function fonctionsPour(prestataireId: number | null, sansAvisRecus = false, aMonEntreprise = false): FonctionActivite[] {
  return FONCTIONS_ACTIVITE.filter((f) => f.pour === 'tous' || (f.pour === 'prestataire') === (prestataireId !== null))
    .filter((f) => !(f.cle === 'mes-avis-recus' && prestataireId !== null && sansAvisRecus))
    .filter((f) => (aMonEntreprise ? !DANS_MON_ENTREPRISE.includes(f.cle) : f.cle !== 'entreprise'))
}

/** L'adresse ouverte par une fonction, ou null si elle n'est pas encore construite */
export function adresseDe(fonction: FonctionActivite, prestataireId: number | null): string | null {
  if (typeof fonction.vers === 'function') return prestataireId === null ? null : fonction.vers(prestataireId)
  return fonction.vers ?? null
}

// ---------- Les chiffres du haut de la page (RM-MON-ACTIVITE.md, lot 10.1) ----------

export interface ChiffresPrestataire {
  demandes_pres: number
  rendez_vous_semaine: number
  devis_en_attente: number
  encaisse_mois_centimes: number
  encaisse_annee_centimes: number
  annee: number
  /** Encaissé hors de rafals cette année : compté dans la barre de la TVA */
  ailleurs_annee_centimes: number
  /** null : la TVA est activée, pas de barre */
  seuil_tva_centimes: number | null
  reste_avant_seuil_centimes: number | null
  /** SARL, SAS… reconnue par l'État (10/12/2026) : pas de déclaration URSSAF par rafals */
  societe: boolean
  /** Société qui n'a pas encore dit si elle facture la TVA : la question s'affiche à la place de la barre */
  tva_a_choisir: boolean
}

/** Un montant encaissé hors de rafals (« Mon activité », sous la barre de la TVA) */
export interface EncaisseAilleurs {
  id: number
  montant_centimes: number
  encaisse_le: string
}

export interface ChiffresClient {
  demandes_en_ligne: number
  conversations_a_lire: number
  rendez_vous_a_venir: number
}

/** Ce que renvoie /api/moi/activite : un seul des deux est rempli */
export interface ActiviteChiffree {
  prestataire: ChiffresPrestataire | null
  client: ChiffresClient | null
}

/** Un chiffre affiché : « 3 » + « demandes près de chez vous », et la page qui le détaille */
export interface ChiffreAffiche {
  valeur: string
  texte: string
  vers: string
}

const accorde = (nombre: number, singulier: string, pluriel: string) => (nombre > 1 ? pluriel : singulier)

const sansZero = (liste: ChiffreAffiche[], nombres: number[]) => liste.filter((_, i) => nombres[i] > 0)

/** Les chiffres dans l'ordre de l'écran (sur l'accueil : sans ceux à zéro, « cacherZeros ») ; « montant » écrit une somme (« 640,00 € »), « mois » est le mois en cours (« octobre ») */
export function chiffresAffiches(activite: ActiviteChiffree, montant: (centimes: number) => string, mois: string, cacherZeros = false): ChiffreAffiche[] {
  const p = activite.prestataire
  if (p) {
    const liste = [
      { valeur: String(p.demandes_pres), texte: accorde(p.demandes_pres, 'demande près de chez vous', 'demandes près de chez vous'), vers: '/demandes' },
      { valeur: String(p.rendez_vous_semaine), texte: 'rendez-vous d’ici dimanche', vers: '/mon-agenda?onglet=rendez-vous' },
      { valeur: String(p.devis_en_attente), texte: 'devis en attente de réponse', vers: '/devis' },
      { valeur: montant(p.encaisse_mois_centimes), texte: `encaissés en ${mois}`, vers: '/devis' },
    ]
    return cacherZeros ? sansZero(liste, [p.demandes_pres, p.rendez_vous_semaine, p.devis_en_attente, p.encaisse_mois_centimes]) : liste
  }
  const c = activite.client
  if (!c) return []
  const liste = [
    { valeur: String(c.demandes_en_ligne), texte: accorde(c.demandes_en_ligne, 'demande en ligne', 'demandes en ligne'), vers: '/demandes?onglet=miennes' },
    { valeur: String(c.conversations_a_lire), texte: accorde(c.conversations_a_lire, 'conversation à lire', 'conversations à lire'), vers: '/messages' },
    { valeur: String(c.rendez_vous_a_venir), texte: 'rendez-vous à venir', vers: '/mon-agenda' },
  ]
  return cacherZeros ? sansZero(liste, [c.demandes_en_ligne, c.conversations_a_lire, c.rendez_vous_a_venir]) : liste
}

// ---------- Mes clients (RM-MON-ACTIVITE.md § « Mes clients », lot 10.2) ----------

/** Un client du prestataire, tel que le serveur le renvoie (/api/moi/prestataire/clients) */
export interface ClientDuPrestataire {
  client_id: number
  /** « Julie Martin » tant que les coordonnées sont visibles, sinon « Julie M. » */
  nom: string
  telephone: string | null
  rendez_vous: number
  devis: number
  devis_en_attente: number
  paye_centimes: number
  prochain_rendez_vous: string | null
  dernier_rendez_vous: string | null
  /** faux pour un compte fermé */
  peut_ecrire: boolean
}

/** « 2 rendez-vous · 1 devis (1 en attente) · 85,00 € payés » */
export function resumeClient(client: ClientDuPrestataire, montant: (centimes: number) => string): string {
  const morceaux: string[] = []
  if (client.rendez_vous) morceaux.push(`${client.rendez_vous} rendez-vous`)
  if (client.devis) morceaux.push(`${client.devis} devis${client.devis_en_attente ? ` (${client.devis_en_attente} en attente)` : ''}`)
  morceaux.push(`${montant(client.paye_centimes)} ${client.paye_centimes >= 200 ? 'payés' : 'payé'}`)
  return morceaux.join(' · ')
}

/** Le détail d'un client et son profil (/api/moi/prestataire/clients/12) */
export interface FicheClient extends ClientDuPrestataire {
  /** L'adresse de son dernier rendez-vous chez lui, tant que les coordonnées sont visibles */
  adresse: string | null
  inscrit_le: string
  /** Ses rendez-vous confirmés avec moi, le plus récent d'abord */
  les_rendez_vous: { id: number; debut: string; titre: string; prix_centimes: number | null; a_venir: boolean }[]
  /** Mes devis pour lui, le plus récent d'abord */
  les_devis: { numero: string; total_centimes: number; statut: string; envoye_le: string }[]
  /** Ses demandes encore en ligne */
  demandes: { id: number; titre: string; ville: string }[]
}

const ETATS_DEVIS: Record<string, string> = {
  envoye: 'en attente de réponse',
  autre_date: 'autre date demandée',
  accepte: 'accepté',
  termine: 'travaux terminés',
  paye: 'payé',
  refuse: 'refusé',
  expire: 'expiré',
}

/** « envoye » → « en attente de réponse » ; un état inconnu est montré tel quel, sans les tirets bas */
export function etatDevis(statut: string): string {
  return ETATS_DEVIS[statut] ?? statut.replaceAll('_', ' ')
}
