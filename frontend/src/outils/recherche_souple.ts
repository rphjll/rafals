// Recherche qui pardonne les petites fautes (10/12/2026, Raphael : « si une personne met devie avec un e bah ça soit
// compté ou juli sans e »). Sans accents ni majuscules ; chaque mot tapé doit retrouver un mot du texte, exactement
// ou à peu de lettres près : 1 lettre de différence pour un mot de 4 à 6 lettres, 2 au-delà ; les mots de 1 à 3
// lettres doivent être écrits juste (sinon presque tout correspondrait).
// Ex. « devie » trouve « Devis D-2026-0002 » ; « juli » et « jullie » trouvent « Julie Martin » ; « facure » trouve
// « Facture F-2026-0003 » ; « decenale » trouve « Attestation décennale » ; « zzz » ne trouve rien.

/** « Décennale » → « decennale » */
export function simplifier(texte: string): string {
  return texte.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

const mots = (texte: string) => simplifier(texte).split(/[^a-z0-9]+/).filter(Boolean)

/** Lettres de différence permises pour un mot tapé de cette longueur */
function tolerance(longueur: number): number {
  if (longueur <= 3) return 0
  return longueur <= 6 ? 1 : 2
}

/** Nombre de lettres à changer, ajouter, enlever ou inverser (« ei » ↔ « ie ») pour passer de a à b */
function ecart(a: string, b: string, plafond: number): number {
  if (Math.abs(a.length - b.length) > plafond) return plafond + 1
  let avant = Array.from({ length: b.length + 1 }, (_, j) => j)
  let precedent: number[] = []
  for (let i = 1; i <= a.length; i++) {
    const ligne = [i]
    let meilleur = i
    for (let j = 1; j <= b.length; j++) {
      const cout = a[i - 1] === b[j - 1] ? 0 : 1
      let v = Math.min(avant[j] + 1, ligne[j - 1] + 1, avant[j - 1] + cout)
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, precedent[j - 2] + 1)
      ligne.push(v)
      meilleur = Math.min(meilleur, v)
    }
    if (meilleur > plafond) return plafond + 1
    precedent = avant
    avant = ligne
  }
  return avant[b.length]
}

/** Un mot tapé retrouve-t-il ce mot du texte ? (début de mot accepté : « attest » trouve « attestation ») */
function motProche(tape: string, mot: string): boolean {
  if (mot.includes(tape)) return true
  const permis = tolerance(tape.length)
  if (!permis) return false
  if (ecart(tape, mot, permis) <= permis) return true
  // Début du mot, à une lettre près de longueur : « decenal » contre « decennale »
  for (const n of [tape.length - 1, tape.length, tape.length + 1]) {
    if (n > 0 && n < mot.length && ecart(tape, mot.slice(0, n), permis) <= permis) return true
  }
  return false
}

/** Le texte correspond-il à la recherche ? Recherche vide : oui. Tous les mots tapés doivent être retrouvés. */
export function correspondSouple(texte: string, recherche: string): boolean {
  const tapes = mots(recherche)
  if (!tapes.length) return true
  const dansLeTexte = mots(texte)
  return tapes.every((tape) => dansLeTexte.some((mot) => motProche(tape, mot)))
}
