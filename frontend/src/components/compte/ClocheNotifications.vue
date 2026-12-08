<script setup lang="ts">
// La cloche de l'en-tête (lot 19.3, .doc/ihm/RM-NOTIFICATIONS-IHM.md) : ouvre « Notifications » ; pastille orange
// avec le nombre de non lues (ex. « 3 »). Hors du menu principal, qui garde les 5 entrées de la grande maquette.
import { watch } from 'vue'
import { useCompte } from '../../composables/useCompte'
import { useCloche } from '../../composables/useCloche'
import AppIcone from '../ui/AppIcone.vue'

const { compte } = useCompte()
const { nonLues, actualiserNotifications } = useCloche()
watch(compte, actualiserNotifications, { immediate: true })
</script>

<template>
  <RouterLink v-if="compte" to="/notifications" class="pastille-appareils ml-0!"
    :aria-label="nonLues ? `Notifications : ${nonLues} non lue${nonLues > 1 ? 's' : ''}` : 'Notifications'">
    <AppIcone nom="cloche" />
    <span v-if="nonLues" class="badge">{{ nonLues }}</span>
  </RouterLink>
</template>
