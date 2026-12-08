// Numéros de téléphone français (lot 19.15). Ex. « 0612345678 » → « 06 12 34 56 78 » ; un autre format reste tel quel.
export function formaterTelephone(numero: string): string {
  const chiffres = numero.replace(/[\s.-]/g, '')
  return /^0\d{9}$/.test(chiffres) ? chiffres.replace(/(\d{2})(?=\d)/g, '$1 ') : numero
}

// Pour un lien « tel: » qui ouvre l'appel sur un téléphone. Ex. « 06 12 34 56 78 » → « tel:0612345678 »
export function lienTelephone(numero: string): string {
  return `tel:${numero.replace(/[^\d+]/g, '')}`
}
