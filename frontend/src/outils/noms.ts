// Les initiales et la couleur du rond d'une personne sans photo.

/** « Karim Benali » → « KB », « Marie D. » → « MD » (le marqueur des données de test « ZZTEST » est ignoré) */
export function initialesDe(nom: string): string {
  return nom
    .replace(/^ZZTEST\s+/, '')
    .split(/\s+/)
    .slice(0, 2)
    .map((mot) => mot[0]?.toUpperCase() ?? '')
    .join('')
}

/** La lettre du rond d'une personne sans photo : la première de son nom, sans la marque d'essai. Ex. « ZZTEST Lucas Morel » → « L » */
export function initialeDe(nom: string): string {
  return nom.replace(/^ZZTEST\s+/, '').trim()[0]?.toUpperCase() ?? '?'
}

/** Couleur pleine du rond d'une personne (grande maquette) : une des 10 couleurs --av1 à --av10 de style.css,
 * toujours la même pour une même personne. Seul le premier mot compte (12/12/2026) : « Julie », « Julie M. » et
 * « Julie Martin » ont la même couleur, alors que le nom n'est pas écrit pareil d'une page à l'autre. */
export function couleurDe(nom: string): string {
  let somme = 0
  for (const lettre of nom.replace(/^ZZTEST\s+/, '').trim().split(/\s+/)[0] ?? '') somme = (somme * 31 + lettre.charCodeAt(0)) % 997
  return `var(--av${(somme % 10) + 1})`
}
