// Un champ obligatoire oublié ou mal rempli (12/12/2026) : une phrase de rafals sous le champ, à la place de la bulle
// du navigateur (elle s'ouvrait cachée sous l'en-tête). Branché une seule fois, dans main.ts, pour tous les formulaires.
// Ex. « Remplissez ce champ. » ; « Écrivez une adresse e-mail complète, ex. julie@gmail.com. »
import { useMessage } from '../composables/useMessage'

type Champ = HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement

function phrase(champ: Champ): string {
  const v = champ.validity
  if (v.valueMissing) {
    if (champ.type === 'checkbox') return 'Cochez cette case pour continuer.'
    if (champ instanceof HTMLSelectElement || champ.type === 'radio') return 'Faites un choix.'
    return champ.type === 'date' ? 'Choisissez une date.' : 'Remplissez ce champ.'
  }
  if (v.typeMismatch && champ.type === 'email') return 'Écrivez une adresse e-mail complète, ex. julie@gmail.com.'
  if (v.tooShort && 'minLength' in champ) return `Écrivez au moins ${champ.minLength} caractères.`
  return 'Vérifiez ce champ.'
}

export function surveillerLesChampsOublies() {
  let premierVu = false // un envoi peut signaler plusieurs champs : on descend au premier seulement
  document.addEventListener(
    'invalid',
    (evenement) => {
      const champ = evenement.target as Champ
      evenement.preventDefault()
      const cadre = champ.closest<HTMLElement>('.champ') ?? champ.closest<HTMLElement>('label')
      if (cadre) {
        cadre.dataset.oubli = phrase(champ)
        const effacer = () => delete cadre.dataset.oubli
        champ.addEventListener('input', effacer, { once: true })
        champ.addEventListener('change', effacer, { once: true })
      }
      if (premierVu) return
      premierVu = true
      setTimeout(() => (premierVu = false))
      champ.scrollIntoView({ block: 'center', behavior: 'smooth' })
      champ.focus({ preventScroll: true })
      // La phrase est aussi lue à voix haute par un lecteur d'écran (message du bas de l'écran)
      useMessage().afficherMessage(phrase(champ), 'erreur')
    },
    true,
  )
}
