<script setup lang="ts">
// Rond de la personne connectée (demande de Raphael du 08/12/2026) : sa photo de profil si elle en a une
// (seuls les prestataires en ont, « Mon profil » › photo), sinon le rond coloré avec l'initiale.
// En-tête (à côté du prénom) et page « Moi ». « taille » : classe de la grande maquette (« g » = 64 px).
import { useCompte } from '../../composables/useCompte'
import AppInitiales from '../ui/AppInitiales.vue'

withDefaults(defineProps<{ taille?: string }>(), { taille: '' })
const { compte } = useCompte()
</script>

<template>
  <template v-if="compte">
    <img
      v-if="compte.prestataire_id && compte.photo_id"
      :src="`/api/prestataires/${compte.prestataire_id}/photo?v=${compte.photo_id}`"
      alt=""
      class="av object-cover"
      :class="taille"
    />
    <AppInitiales v-else :nom="`${compte.prenom} ${compte.nom}`" :taille="taille" />
  </template>
</template>
