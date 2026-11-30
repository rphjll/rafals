<script setup lang="ts">
// Les champs d'une adresse : numéro et rue, ville, code postal. Le code postal vient de la ville choisie ; une liste
// apparaît seulement si la ville en a plusieurs (ex. Marseille). Utilisé par CarteAdresse (client, local) et par le
// dossier de création d'auto-entreprise (domicile, local). Emplacement libre entre la rue et la ville (ex. « Complément »).
// Lot 16.4 (26/11/2026) : pendant la frappe de la rue, la liste officielle et gratuite des adresses de l'État propose
// l'adresse entière (« 12 rue des Lil… » → « 12 Rue des Lilas 33600 Pessac ») ; la choisir remplit aussi la ville et le
// code postal. On peut toujours écrire la rue à la main, sans choisir.
import { computed, watch } from 'vue'
import { appelerServeur } from '../api'
import { type AdresseProposee, chercherAdresses } from '../outils/adresses'
import type { CommuneVisible } from '../outils/prestataires'
import AppChoixCommune from './AppChoixCommune.vue'
import AppRecherche from './ui/AppRecherche.vue'
import AppSelection from './ui/AppSelection.vue'

const ligne = defineModel<string>('ligne', { default: '' })
const commune = defineModel<CommuneVisible | null>('commune', { default: null })
const codePostal = defineModel<string>('codePostal', { default: '' })

const codesPostaux = computed(() => commune.value?.codes_postaux ?? [])
// Ville changée : on garde le code postal s'il est à elle, sinon on prend son seul code, sinon on laisse choisir
watch(
  commune,
  (nouvelle) => {
    const codes = nouvelle?.codes_postaux ?? []
    if (!codes.includes(codePostal.value)) codePostal.value = codes.length === 1 ? (codes[0] ?? '') : ''
  },
  { immediate: true },
)
// La liste déroulante travaille avec des numéros : 0 = premier code postal de la ville
const rangCodePostal = computed({
  get: () => (codesPostaux.value.includes(codePostal.value) ? codesPostaux.value.indexOf(codePostal.value) : null),
  set: (rang) => (codePostal.value = rang === null ? '' : (codesPostaux.value[rang] ?? '')),
})

// Les propositions de la rue : la ville est ajoutée à la recherche si elle est déjà choisie (résultats plus justes)
const chercherRue = (saisie: string) => chercherAdresses(commune.value ? `${saisie} ${commune.value.nom}` : saisie, true)

async function choisirAdresse(adresse: AdresseProposee) {
  ligne.value = adresse.rue ?? ligne.value
  const ville = await appelerServeur<CommuneVisible>(
    `/api/communes/de-l-adresse?code_insee=${encodeURIComponent(adresse.codeInsee)}&code_postal=${encodeURIComponent(adresse.codePostal)}`,
  ).catch(() => null)
  if (!ville) return // ville inconnue de rafals : la rue est remplie, la ville se choisit à la main
  codePostal.value = adresse.codePostal
  commune.value = ville
}
</script>

<template>
  <AppRecherche
    v-model:texte="ligne"
    etiquette="Numéro et rue"
    obligatoire
    garder-texte
    autocomplete="address-line1"
    placeholder="ex. 8 allée des Pins"
    :chercher="chercherRue"
    :libelle="(a: AdresseProposee) => a.libelle"
    :cle="(a: AdresseProposee) => a.id"
    @choisir="choisirAdresse"
  />
  <slot />
  <AppChoixCommune v-model="commune" obligatoire />
  <AppSelection
    v-if="codesPostaux.length > 1"
    v-model="rangCodePostal"
    etiquette="Code postal"
    obligatoire
    :options="codesPostaux.map((code, rang) => ({ valeur: rang, texte: code }))"
  />
</template>
