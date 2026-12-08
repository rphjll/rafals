<script setup lang="ts">
// Petite zone pour écrire ou modifier une réponse sous un avis (lot 19.10) : [Publier] [Annuler].
import { ref } from 'vue'
import { REPONSE_TEXTE_MAX } from '../../outils/avis'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppZoneTexte from '../ui/AppZoneTexte.vue'

const props = defineProps<{ texte?: string; erreur?: string; bouton?: string }>()
const emit = defineEmits<{ envoyer: [texte: string]; annuler: [] }>()
const valeur = ref(props.texte ?? '')
</script>

<template>
  <form class="flex flex-col gap-2" @submit.prevent="emit('envoyer', valeur)">
    <AppZoneTexte v-model="valeur" etiquette="Votre réponse" :maximum="REPONSE_TEXTE_MAX" aide="Visible par tous, avec votre prénom et l'initiale de votre nom." />
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <div class="btns">
      <AppBouton type="submit" petit>{{ bouton ?? 'Publier' }}</AppBouton>
      <AppBouton variante="secondaire" petit @click="emit('annuler')">Annuler</AppBouton>
    </div>
  </form>
</template>
