<script setup lang="ts">
// Pastilles de comportement (lot 19.11, RM-AVIS.md § « Pastilles ») : positives seulement, calculées par le serveur.
// Ex. « ✓ Répond rapidement » « ✓ Respecte ses rendez-vous ». Rien quand il n'y en a pas.
defineProps<{ pastilles: string[] | undefined }>()
</script>

<template>
  <span v-if="pastilles?.length" class="flex flex-wrap gap-1.5">
    <span v-for="p in pastilles" :key="p" class="puce p-ok">✓ {{ p }}</span>
  </span>
</template>
