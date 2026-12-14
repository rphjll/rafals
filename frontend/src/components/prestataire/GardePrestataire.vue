<script setup lang="ts">
// Pages réservées aux prestataires (Mon agenda…) : pas connecté → se connecter ; pas prestataire → proposer ses
// services ; « premium » : page réservée au prémium, « Cet espace ouvre bientôt. » tant qu'il est fermé (RM-PAIEMENTS N19) ;
// sinon le contenu de la page.
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCompte } from '../../composables/useCompte'
import { versConnexion } from '../../composables/useConnexionRequise'
import { useFormule } from '../../composables/useFormule'
import { VERS_PROPOSER } from '../../outils/inscription'
import AppBouton from '../ui/AppBouton.vue'
import AppCarte from '../ui/AppCarte.vue'
import AppSquelette from '../ui/AppSquelette.vue'
import EspaceBientot from './EspaceBientot.vue'

// « large » : gardé pour les anciens appels ; la largeur de la colonne vient d'App.vue (grande maquette)
const props = defineProps<{ titre: string; large?: boolean; premium?: boolean }>()
const routeur = useRouter()
const route = useRoute()
const { compte, chargementFait } = useCompte()
const { premiumFerme, chargerFormule } = useFormule()
// Page prémium : on attend la formule, pour ne pas montrer la page une seconde (serveur muet : on la montre quand même)
const formuleEssayee = ref(false)
watch(
  () => compte.value?.prestataire_id,
  async (id) => {
    if (!props.premium || !id) return
    await chargerFormule(id)
    formuleEssayee.value = true
  },
  { immediate: true },
)
</script>

<template>
  <AppCarte v-if="chargementFait && !compte" :titre="titre" intro="Connectez-vous pour gérer votre activité.">
    <AppBouton pleine-largeur @click="routeur.push(versConnexion(route.fullPath))">Se connecter</AppBouton>
  </AppCarte>
  <AppCarte v-else-if="compte && !compte.prestataire_id" :titre="titre" intro="Créez d'abord votre profil de prestataire.">
    <AppBouton pleine-largeur @click="routeur.push(VERS_PROPOSER)">Proposer mes services</AppBouton>
  </AppCarte>
  <AppSquelette v-else-if="compte && premium && !formuleEssayee" forme="bloc" :nombre="2" hauteur="120px" :etiquette="`Chargement : ${titre}`" />
  <EspaceBientot v-else-if="compte && premium && premiumFerme" :titre="titre" />
  <div v-else-if="compte" class="page">
    <slot />
  </div>
</template>
