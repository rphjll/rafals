// Type d'appareil (demande de Raphael du 08/12/2026) : l'icône des « Appareils connectés » ressemble à l'écran utilisé.
// Ex. iPhone → mobile ; iPad ou tablette Android → tablette ; PC ou Mac → ordinateur.
import type { NomIcone } from './icones'

export type TypeAppareil = 'telephone' | 'tablette' | 'ordinateur'

export const ICONE_APPAREIL: Record<TypeAppareil, NomIcone> = { telephone: 'mobile', tablette: 'tablette', ordinateur: 'ordinateur' }

/** L'appareil qu'on tient en main. Un iPad récent se présente comme un Mac : on le reconnaît à son écran tactile. */
export function appareilActuel(): TypeAppareil {
  const ua = navigator.userAgent
  const ipadDeguise = /Macintosh/.test(ua) && navigator.maxTouchPoints > 1
  if (/iPad|Tablet/.test(ua) || ipadDeguise || (/Android/.test(ua) && !/Mobile/.test(ua))) return 'tablette'
  return /Mobi|iPhone|Android/.test(ua) ? 'telephone' : 'ordinateur'
}
