// Sommes d'argent : écriture et lecture, à un seul endroit.

/** 5000 → « 50 € » ; 4550 → « 45,50 € » (espace insécable : le « € » ne passe jamais seul à la ligne) */
export function euros(centimes: number): string {
  const valeur = centimes / 100
  return `${Number.isInteger(valeur) ? valeur : valeur.toFixed(2).replace('.', ',')}\u00a0€`
}

/** « 45,50 » ou « 45.5 » → 4550 ; texte vide ou illisible → null */
export function versCentimes(texte: string): number | null {
  const nombre = Number(texte.replace(',', '.').replace(/\s|€/g, ''))
  return texte.trim() && Number.isFinite(nombre) ? Math.round(nombre * 100) : null
}

/** Une somme remise dans un champ à modifier : 4550 → « 45,5 » ; 4000 → « 40 » ; vide ou 0 → « » */
export function versSaisie(centimes: number | null | undefined): string {
  return centimes ? String(centimes / 100).replace('.', ',') : ''
}

// ---------- Ce que le prestataire reçoit en rafals prémium (RM-PAIEMENTS N15, demande de Raphael du 08/12/2026) ----------

/** Part de rafals en prémium (même valeur que COMMISSION_POURCENT dans backend/app/reglages.py) */
export const COMMISSION_POURCENT = 5

/** Arrondie au centime comme le serveur : 10 500 → 9 975 (105 € → 99,75 €) ; 5 000 → 4 750 */
export function apresCommission(centimes: number): number {
  return centimes - Math.floor((centimes * COMMISSION_POURCENT + 50) / 100)
}
