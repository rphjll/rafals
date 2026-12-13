<script setup lang="ts">
// Onglets d'une page (Administration, Mon agenda, Mon profil). L'onglet choisi est dans l'adresse (ex. ?onglet=semaine) :
// un lien ou le bouton « retour » ramène au bon onglet. Le 1er onglet n'a pas besoin de ?onglet.
// « egaux » (Mon profil, façon Instagram) : onglets de même largeur, trait en haut, petit dessin (« picto »).
// « cote » (Paramètres, 08/12/2026) : menu à gauche sur ordinateur, onglets côte à côte en haut sur téléphone ;
// « picto » : nom d'une icône de outils/icones.ts.
// 12/12/2026 : quand les onglets dépassent l'écran, une flèche à droite montre la suite ; et l'adresse suit toujours
// l'onglet, même quand c'est la page qui en change (avant : [Mes clients] puis « Tableau de bord » ne faisait plus rien).
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { NomIcone } from '../../outils/icones'
import AppIcone from './AppIcone.vue'

const props = defineProps<{
  onglets: readonly { id: string; texte: string; picto?: NomIcone }[]
  compteurs?: Record<string, number>
  egaux?: boolean
  cote?: boolean
  /** Écrire aussi le 1er onglet dans l'adresse (Administration : les onglets changent avec la partie choisie) */
  adresseComplete?: boolean
}>()
const route = useRoute()
const routeur = useRouter()
const actif = defineModel<string>({ required: true })

const premier = computed(() => props.onglets[0]?.id ?? '')
const demande = computed(() => props.onglets.find((o) => o.id === route.query.onglet)?.id ?? premier.value)
function choisir(id: string) {
  actif.value = id
}
// L'adresse décide de l'onglet montré (lien, bouton « retour »)…
watch(
  demande,
  () => {
    if (actif.value !== demande.value) actif.value = demande.value
  },
  { immediate: true },
)
// … et l'onglet choisi s'écrit dans l'adresse
watch(actif, (id) => {
  if (id && id !== demande.value) routeur.replace({ query: id === premier.value && !props.adresseComplete ? {} : { onglet: id } })
})

// ---------- Reste-t-il des onglets à droite ? ----------
const barre = ref<HTMLElement | null>(null)
const reste = ref(false)
function mesurer() {
  const b = barre.value
  reste.value = !!b && b.scrollWidth - b.clientWidth - b.scrollLeft > 8
}
function voirLaSuite() {
  barre.value?.scrollBy({ left: barre.value.clientWidth * 0.7, behavior: 'smooth' })
}
/** L'onglet choisi est toujours visible en entier (ex. « Apparence », le dernier, sur téléphone) */
function montrerActif() {
  const b = barre.value
  const bouton = b?.querySelector<HTMLElement>('[aria-selected="true"]')
  if (b && bouton && b.scrollWidth > b.clientWidth) b.scrollTo({ left: bouton.offsetLeft - (b.clientWidth - bouton.offsetWidth) / 2 })
  mesurer()
}
let guetteur: ResizeObserver | undefined
onMounted(() => {
  montrerActif()
  guetteur = new ResizeObserver(mesurer)
  if (barre.value) guetteur.observe(barre.value)
})
onBeforeUnmount(() => guetteur?.disconnect())
watch([actif, () => props.onglets.length], () => nextTick(montrerActif))
</script>

<template>
  <!-- Onglets de la grande maquette : trait vert sous l'onglet choisi ; « egaux » : ceux du profil (trait en haut) -->
  <div class="onglets-cadre" :class="{ reste }">
    <div
      ref="barre"
      :class="egaux ? 'ig-onglets' : cote ? 'onglets-cote' : 'onglets'"
      role="tablist"
      :aria-orientation="cote ? 'vertical' : undefined"
      @scroll.passive="mesurer"
    >
      <button v-for="o in onglets" :key="o.id" type="button" role="tab" :aria-selected="actif === o.id" @click="choisir(o.id)">
        <AppIcone v-if="o.picto" :nom="o.picto" />
        <span>{{ o.texte }}</span>
        <span v-if="compteurs?.[o.id]" class="badge">{{ compteurs[o.id] }}</span>
      </button>
    </div>
    <button v-if="reste" type="button" class="onglets-suite" aria-label="Voir les onglets suivants" tabindex="-1" @click="voirLaSuite">
      <AppIcone nom="suite" />
    </button>
  </div>
</template>
