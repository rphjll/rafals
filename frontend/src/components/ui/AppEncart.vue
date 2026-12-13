<script setup lang="ts">
// Encadré couleur orangé doux, avec un titre : met en avant une action utile (11/12/2026).
// Ex. « Proposer mes services » (Mon profil d'un client), « Vous êtes prestataire ? » (accueil),
// « Invitez vos clients » (Mon profil d'un prestataire).
defineProps<{ titre?: string }>()
</script>

<template>
  <div class="flex flex-col gap-2.5 rounded-[16px] p-[18px]" style="background: var(--encart)">
    <h2 v-if="titre" class="text-[17px] font-black">{{ titre }}</h2>
    <slot />
  </div>
</template>
