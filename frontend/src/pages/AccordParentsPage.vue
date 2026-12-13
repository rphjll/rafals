<script setup lang="ts">
// Page ouverte par le bandeau « Il faut l'accord de tes parents » (11/12/2026, .doc/ihm/RM-ACCORD-PARENTS-IHM.md).
import { useCompte } from '../composables/useCompte'
import CarteAccordParental from '../components/compte/CarteAccordParental.vue'

const { compte } = useCompte()
</script>

<template>
  <div class="page">
    <CarteAccordParental v-if="compte?.accord_parental_necessaire" :compte="compte" />
    <p v-else-if="compte" class="text-texte-doux">Aucun accord des parents n'est nécessaire pour ton compte.</p>
  </div>
</template>
