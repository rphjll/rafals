// Ce que le fil des réponses (FilReponses.vue) partage avec chaque réponse affichée, à n'importe quelle profondeur.
import type { ComputedRef, InjectionKey } from 'vue'
import type { ReponseAvis } from '../../outils/avis'

export interface ContexteFil {
  /** parent → ses réponses (clé 0 : réponses directes à l'avis) */
  arbre: ComputedRef<Map<number, ReponseAvis[]>>
  /** mon compte, pour montrer [Modifier] [Supprimer] sur mes réponses */
  monId: ComputedRef<number | null>
  /** connecté avec une adresse vérifiée */
  peutEcrire: ComputedRef<boolean>
  repondre: (parentId: number | null, texte: string) => Promise<void>
  modifier: (id: number, texte: string) => Promise<void>
  supprimer: (id: number) => Promise<void>
}

export const CLE_FIL: InjectionKey<ContexteFil> = Symbol('fil des réponses')

/** Les petits liens du fil : [Répondre] [Modifier] [Supprimer] [Afficher plus] */
export const CLASSE_LIEN = 'self-start inline-flex min-h-[38px] items-center text-[14px] font-semibold text-primaire hover:underline'
