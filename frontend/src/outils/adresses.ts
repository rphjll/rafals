// Service d'adresses de l'État (Géoplateforme de l'IGN) : gratuit, sans clé (.doc/technique/API-EXTERNES.md § 3).
// Appelé depuis le navigateur : propositions d'adresses de « Publier une demande », position de l'adresse de « Mon compte ».
export const SERVICE_ADRESSES = 'https://data.geopf.fr/geocodage/search'

/** Une adresse proposée pendant la frappe. Ex. « 12 rue des Lil » → { libelle: « 12 Rue des Lilas 33600 Pessac »,
 *  rue: « 12 Rue des Lilas », codePostal: « 33600 », codeInsee: « 33318 », latitude: 44.79…, longitude: -0.64… } */
export interface AdresseProposee {
  id: number
  libelle: string
  rue: string | null // vide quand ce n'est qu'une ville
  codePostal: string
  codeInsee: string
  latitude: number
  longitude: number
}

/** Les 5 adresses les plus proches de ce qui est tapé (dès 3 lettres). `rueSeulement` : sans les villes seules
 *  (champ « Numéro et rue »). Service injoignable : aucune proposition, on peut toujours écrire à la main. */
export async function chercherAdresses(saisie: string, rueSeulement = false): Promise<AdresseProposee[]> {
  if (saisie.trim().length < 3) return []
  try {
    const reponse = await fetch(`${SERVICE_ADRESSES}?q=${encodeURIComponent(saisie)}&limit=5`)
    if (!reponse.ok) return []
    const { features } = (await reponse.json()) as {
      features: {
        geometry: { coordinates: [number, number] }
        properties: { label: string; name: string; postcode: string; citycode: string; type: string }
      }[]
    }
    return features
      .filter((f) => !rueSeulement || f.properties.type !== 'municipality')
      .map((f, rang) => ({
        id: rang,
        libelle: f.properties.label,
        rue: f.properties.type === 'municipality' ? null : f.properties.name,
        codePostal: f.properties.postcode,
        codeInsee: f.properties.citycode,
        longitude: f.geometry.coordinates[0],
        latitude: f.geometry.coordinates[1],
      }))
  } catch {
    return []
  }
}

/** Position d'une adresse, pour le repère du plan de « Trouver » (schema_v36, 26/11/2026).
 *  Ex. « 60 avenue de beutre », 33600, Pessac → { latitude: 44.79…, longitude: -0.65… }.
 *  null si le service ne la trouve pas, ne répond pas ou hésite (le serveur garde alors le centre de la ville). */
export async function positionDe(ligne: string, codePostal: string, ville: string): Promise<{ latitude: number; longitude: number } | null> {
  try {
    const q = encodeURIComponent(`${ligne} ${codePostal} ${ville}`)
    const reponse = await fetch(`${SERVICE_ADRESSES}?q=${q}&postcode=${encodeURIComponent(codePostal)}&limit=1`)
    if (!reponse.ok) return null
    const { features } = (await reponse.json()) as {
      features: { geometry: { coordinates: [number, number] }; properties: { score: number; type: string } }[]
    }
    const f = features[0]
    // Une ville seule ne donne pas l'emplacement de la maison ; un score bas = le service a deviné
    if (!f || f.properties.type === 'municipality' || f.properties.score < 0.5) return null
    return { latitude: f.geometry.coordinates[1], longitude: f.geometry.coordinates[0] }
  } catch {
    return null
  }
}
