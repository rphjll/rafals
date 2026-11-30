<script setup lang="ts">
// Pastille de la réservation directe (demande de Raphael du 26/11/2026) : « ⚡ Immédiat » (le rendez-vous est confirmé
// dès que le client réserve) ou « Sur demande » (le prestataire accepte chaque réservation, en 24 h au plus).
// Sur les cartes de « Trouver », sur la fiche du prestataire et dans la fenêtre [Réserver].
defineProps<{ immediat: boolean }>()
</script>

<template>
  <span
    v-if="immediat"
    class="puce pastille-resa immediat"
    title="Réservation immédiate : le rendez-vous est confirmé dès que vous réservez"
  >⚡ Immédiat</span>
  <span v-else class="puce pastille-resa demande" title="Sur demande : le prestataire accepte chaque réservation, en 24 h au plus">Sur demande</span>
</template>
