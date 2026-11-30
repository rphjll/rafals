<script setup lang="ts">
// Une page ou une liste vide (26/11/2026, demande de Raphael : idée « une page vide montre le bon bouton ») :
// un titre, une phrase courte au plus, puis le bouton de ce qu'il y a à faire.
// Ex. Messages vide : « Aucune conversation » + [Publier une demande].
defineProps<{ titre: string; texte?: string; bouton?: string; vers?: string }>()
</script>

<template>
  <div class="carte vide">
    <h3>{{ titre }}</h3>
    <p v-if="texte" style="margin-top: 6px">{{ texte }}</p>
    <RouterLink v-if="bouton && vers" class="btn btn-1" :to="vers" style="margin-top: 14px">{{ bouton }}</RouterLink>
  </div>
</template>
