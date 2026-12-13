<script setup lang="ts">
// Pastilles de comportement (lot 19.11, RM-AVIS.md § « Pastilles ») : positives seulement, calculées par le serveur.
// Ex. « ✓ Répond rapidement » « ✓ Respecte ses rendez-vous ». Rien quand il n'y en a pas.
import AppIcone from '../ui/AppIcone.vue'

defineProps<{ pastilles: string[] | undefined }>()
</script>

<template>
  <span v-if="pastilles?.length" class="flex flex-wrap gap-1.5">
    <span v-for="p in pastilles" :key="p" class="puce p-ok"><AppIcone nom="ok" class="size-3.5" />{{ p }}</span>
  </span>
</template>
