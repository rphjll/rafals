<script setup lang="ts">
// Téléphone, mode carte (cahier des charges du 26/11/2026, § 1) : un clic sur une épingle fait monter ce petit
// panneau depuis le bas, avec l'aperçu du prestataire. On le fait glisser vers le bas (plus de 80 px) pour le fermer ;
// moins : il revient à sa place. Échap ou le petit trait le ferment aussi.
import { onBeforeUnmount, onMounted, ref } from 'vue'
import type { CarteAutour, MetierDeLaCarte } from '../../outils/trouver'
import CartePrestataire from './CartePrestataire.vue'

defineProps<{ carte: CarteAutour; metier: MetierDeLaCarte; prix: number | null; aMoi: boolean }>()
const emit = defineEmits<{ fermer: []; ouvrir: [id: number]; abonnement: [abonne: boolean, abonnes: number] }>()

const decalage = ref(0)
let depart: number | null = null

function appuyer(e: PointerEvent) {
  if ((e.target as HTMLElement).closest('button')) return
  depart = e.clientY
  ;(e.currentTarget as HTMLElement).setPointerCapture(e.pointerId)
}
function glisser(e: PointerEvent) {
  if (depart === null) return
  decalage.value = Math.max(0, e.clientY - depart)
}
function lacher() {
  if (depart === null) return
  depart = null
  if (decalage.value > 80) emit('fermer')
  decalage.value = 0
}
function echap(e: KeyboardEvent) {
  if (e.key === 'Escape') emit('fermer')
}
onMounted(() => document.addEventListener('keydown', echap))
onBeforeUnmount(() => document.removeEventListener('keydown', echap))
</script>

<template>
  <div
    class="tp-panneau"
    role="dialog"
    :aria-label="`Aperçu de ${carte.nom_affiche}`"
    :class="{ glisse: decalage > 0 }"
    :style="{ transform: decalage ? `translateY(${decalage}px)` : undefined }"
    @pointerdown="appuyer"
    @pointermove="glisser"
    @pointerup="lacher"
    @pointercancel="lacher"
  >
    <button type="button" class="tp-poignee" aria-label="Fermer l’aperçu" @click="emit('fermer')"><i></i></button>
    <CartePrestataire
      :carte="carte"
      :metier="metier"
      :prix="prix"
      :allumee="false"
      :choisie="false"
      :rang="0"
      :a-moi="aMoi"
      @choisir="emit('ouvrir', carte.prestataire_id)"
      @abonnement="(a, n) => emit('abonnement', a, n)"
    />
    <button type="button" class="btn" @click="emit('ouvrir', carte.prestataire_id)">Voir le profil</button>
  </div>
</template>
