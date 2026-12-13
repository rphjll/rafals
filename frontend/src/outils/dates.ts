// Affichage des dates à la française, à MON heure (le serveur envoie de l'UTC).
// Lot 18.5 : Paris pour presque tout le monde ; « Indian/Reunion » pour un compte de La Réunion, etc. (fixé à la connexion).

let fuseau = 'Europe/Paris'

/** Mon fuseau, ex. « Europe/Paris » ou « Indian/Reunion » */
export function monFuseau(): string {
  return fuseau
}

/** Appelé quand le compte est chargé (useCompte) : toutes les dates s'affichent ensuite à cette heure-là. */
export function fixerMonFuseau(code: string | null | undefined): void {
  fuseau = code || 'Europe/Paris'
}

/** Une heure écrite partout pareil : 9 et 0 → « 9 h » ; 9 et 5 → « 9 h 05 » */
export function texteHeure(heures: number | string, minutes: number | string): string {
  return Number(minutes) ? `${Number(heures)} h ${String(Number(minutes)).padStart(2, '0')}` : `${Number(heures)} h`
}

/** Ex. « 15 h » ou « 15 h 30 » à l'heure d'un fuseau donné */
export function heureDans(iso: string, code: string): string {
  const [h, m] = new Date(iso).toLocaleTimeString('fr-FR', { timeZone: code, hour: '2-digit', minute: '2-digit' }).split(':')
  return texteHeure(h!, m!)
}

/** Ex. « 2026-12-17 15:00 » : pour savoir si deux fuseaux affichent la même heure à ce moment-là */
function horloge(iso: string, code: string): string {
  return new Date(iso).toLocaleString('sv-SE', { timeZone: code })
}

/** L'heure de l'autre personne, seulement si elle diffère de la mienne : « 18 h », « jeudi 18/12 à 1 h », ou null */
export function heureDeLAutre(iso: string, code: string | null | undefined): string | null {
  if (!code || horloge(iso, code) === horloge(iso, fuseau)) return null
  const memeJour = horloge(iso, code).slice(0, 10) === horloge(iso, fuseau).slice(0, 10)
  if (memeJour) return heureDans(iso, code)
  const jour = new Date(iso).toLocaleDateString('fr-FR', { timeZone: code, weekday: 'long', day: '2-digit', month: '2-digit' })
  return `${jour} à ${heureDans(iso, code)}`
}

/** Ex. « 28/09/2026 » */
export function formaterDate(iso: string): string {
  // Une date seule (« 2010-05-04 ») n'a pas d'heure : on la lit telle quelle, sans fuseau
  if (/^\d{4}-\d{2}-\d{2}$/.test(iso)) {
    const [annee, mois, jour] = iso.split('-')
    return `${jour}/${mois}/${annee}`
  }
  return new Date(iso).toLocaleDateString('fr-FR', { timeZone: fuseau })
}

/** Ex. « 28/09/2026 à 18 h 40 » */
export function formaterDateHeure(iso: string): string {
  const moment = new Date(iso)
  const [heure, minute] = moment
    .toLocaleTimeString('fr-FR', { timeZone: fuseau, hour: '2-digit', minute: '2-digit' })
    .split(':')
  return `${formaterDate(iso)} à ${texteHeure(heure!, minute!)}`
}

/** Âge aujourd'hui pour une date de naissance « 2010-05-04 ». */
export function age(dateNaissance: string): number {
  const [annee, mois, jour] = dateNaissance.split('-').map(Number)
  const aujourdhui = new Date()
  const anniversairePasse =
    aujourdhui.getMonth() + 1 > mois || (aujourdhui.getMonth() + 1 === mois && aujourdhui.getDate() >= jour)
  return aujourdhui.getFullYear() - annee - (anniversairePasse ? 0 : 1)
}

/** Le jour d'aujourd'hui à mon heure, au format d'un champ date : « 2026-09-29 ». */
export function aujourdhuiIso(): string {
  return new Date().toLocaleDateString('fr-CA', { timeZone: fuseau })
}
