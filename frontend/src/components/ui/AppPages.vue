<script setup lang="ts">
// Numéros de page sous une longue liste : [‹ Précédente] [1] [2] [3] [Suivante ›], la page en cours en bouton principal.
// Rien n'est affiché s'il n'y a qu'une page. Au-delà de 9 pages (ex. le journal de l'administration, lot 19.17) :
// la première, la dernière et 2 de chaque côté de la page en cours. Ex. page 12 sur 40 : 1 … 10 11 12 13 14 … 40.
import { computed } from 'vue'
import AppBouton from './AppBouton.vue'
import AppIcone from './AppIcone.vue'

const props = defineProps<{ page: number; pages: number; etiquette: string }>()
const emit = defineEmits<{ aller: [numero: number] }>()

const numeros = computed<(number | '…')[]>(() => {
  const { page, pages } = props
  if (pages <= 9) return Array.from({ length: pages }, (_, i) => i + 1)
  const autour = Array.from({ length: 5 }, (_, i) => page - 2 + i).filter((n) => n > 1 && n < pages)
  return [1, ...(autour[0]! > 2 ? ['…' as const] : []), ...autour, ...(autour.at(-1)! < pages - 1 ? ['…' as const] : []), pages]
})
</script>

<template>
  <nav v-if="pages > 1" class="flex flex-wrap justify-center gap-1.5" :aria-label="etiquette">
    <AppBouton v-if="page > 1" variante="secondaire" @click="emit('aller', page - 1)"><AppIcone nom="retour" />Précédente</AppBouton>
    <template v-for="(n, i) in numeros" :key="i">
      <span v-if="n === '…'" class="self-center px-1 text-texte-doux">…</span>
      <AppBouton v-else :variante="n === page ? 'principal' : 'secondaire'" @click="emit('aller', n)">{{ n }}</AppBouton>
    </template>
    <AppBouton v-if="page < pages" variante="secondaire" @click="emit('aller', page + 1)">Suivante<AppIcone nom="suite" /></AppBouton>
  </nav>
</template>
