<script setup lang="ts">
// Lot 18.5 (11/12/2026) : sous mon heure (en gras, écrite par le parent), l'heure de l'autre personne, pas en gras,
// seulement si elle est différente. Ex. sous « Jeudi 17/12 à 15 h 00 » : « 18 h 00 pour Karim B. (heure de La Réunion) ».
import { computed } from 'vue'
import { heureDeLAutre } from '../../outils/dates'

const props = defineProps<{
  iso: string
  /** Fuseau de l'autre, envoyé par le serveur : { code: « Indian/Reunion », nom: « La Réunion » } */
  fuseau: { code: string; nom: string } | null | undefined
  /** Ex. « Karim B. » */
  avec: string
}>()

const texte = computed(() => {
  const heure = props.fuseau ? heureDeLAutre(props.iso, props.fuseau.code) : null
  return heure ? `${heure} pour ${props.avec} (heure de ${props.fuseau?.nom})` : ''
})
</script>

<template>
  <span v-if="texte" class="block text-[14px] font-normal opacity-80">{{ texte }}</span>
</template>
