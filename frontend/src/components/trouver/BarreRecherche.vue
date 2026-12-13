<script setup lang="ts">
// Barre « Nom, métier ou ville… » de « Trouver » (cahier des charges du 26/11/2026, § 2) : filtre la liste pendant
// qu'on tape, après un petit délai (250 ms) pour que rien ne clignote ; propose des métiers (« plomb » → Plombier) ;
// une croix efface. Flèches haut / bas pour parcourir les propositions, Entrée pour choisir, Échap pour les fermer.
import { onBeforeUnmount, ref, watch } from 'vue'
import { appelerServeur } from '../../api'

const props = defineProps<{ modelValue: string }>()
const emit = defineEmits<{ 'update:modelValue': [texte: string] }>()

const texte = ref(props.modelValue)
const propositions = ref<{ id: number; nom: string; categorie: string }[]>([])
const ouverte = ref(false)
const rang = ref(-1)
let minuteur: number | undefined
let derniere = 0
let enAttente = false // un texte tapé n'est pas encore parti : ne pas l'écraser par l'ancien

watch(() => props.modelValue, (v) => {
  if (v !== texte.value && !enAttente) texte.value = v // ex. « Tout effacer » ou le bouton Retour
})

function taper() {
  window.clearTimeout(minuteur)
  enAttente = true
  minuteur = window.setTimeout(async () => {
    enAttente = false
    emit('update:modelValue', texte.value)
    const saisie = texte.value.trim()
    if (saisie.length < 2) {
      propositions.value = []
      return
    }
    const numero = ++derniere
    try {
      const trouves = await appelerServeur<{ id: number; nom: string; categorie: string }[]>(`/api/metiers/recherche?q=${encodeURIComponent(saisie)}`)
      if (numero !== derniere) return // une réponse plus récente est déjà là
      propositions.value = trouves.filter((m) => m.nom.toLowerCase() !== saisie.toLowerCase()).slice(0, 5)
      rang.value = -1
      ouverte.value = true
    } catch {
      propositions.value = []
    }
  }, 250)
}

function choisir(nom: string) {
  texte.value = nom
  propositions.value = []
  ouverte.value = false
  window.clearTimeout(minuteur)
  enAttente = false
  emit('update:modelValue', nom)
}

function effacer() {
  choisir('')
}

function touche(e: KeyboardEvent) {
  if (!ouverte.value || !propositions.value.length) return
  if (e.key === 'ArrowDown') rang.value = (rang.value + 1) % propositions.value.length
  else if (e.key === 'ArrowUp') rang.value = (rang.value - 1 + propositions.value.length) % propositions.value.length
  else if (e.key === 'Enter' && rang.value >= 0) choisir(propositions.value[rang.value].nom)
  else if (e.key === 'Escape') ouverte.value = false
  else return
  e.preventDefault()
}

onBeforeUnmount(() => window.clearTimeout(minuteur))
</script>

<template>
  <div class="tp-barre" @focusout="(e) => !(e.currentTarget as HTMLElement).contains(e.relatedTarget as Node) && (ouverte = false)">
    <svg class="loupe" viewBox="0 0 24 24" aria-hidden="true"><path d="M11 18a7 7 0 100-14 7 7 0 000 14zM20 20l-3.5-3.5" /></svg>
    <input
      v-model="texte"
      type="search"
      placeholder="Plombier, ménage, un nom…"
      aria-label="Quel service ? Un métier ou le nom d’un prestataire"
      role="combobox"
      :aria-expanded="ouverte && propositions.length > 0"
      aria-controls="tp-propositions"
      autocomplete="off"
      @input="taper"
      @focus="propositions.length && (ouverte = true)"
      @keydown="touche"
    />
    <button v-if="texte" type="button" class="croix" aria-label="Effacer la recherche" @click="effacer">×</button>
    <Transition name="tp-deroule">
      <ul v-if="ouverte && propositions.length" id="tp-propositions" class="tp-propositions" role="listbox">
        <li v-for="(m, i) in propositions" :key="m.id" role="option" :aria-selected="i === rang">
          <button type="button" :class="{ on: i === rang }" @mousedown.prevent="choisir(m.nom)">
            <b>{{ m.nom }}</b><span class="doux petit">{{ m.categorie }}</span>
          </button>
        </li>
      </ul>
    </Transition>
  </div>
</template>
