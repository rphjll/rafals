<script setup lang="ts">
// Pages réservées aux prestataires (Mon agenda…) : pas connecté → se connecter ; pas prestataire → proposer ses
// services ; sinon le contenu de la page.
import { useRoute, useRouter } from 'vue-router'
import { useCompte } from '../../composables/useCompte'
import { versConnexion } from '../../composables/useConnexionRequise'
import { VERS_PROPOSER } from '../../outils/inscription'
import AppBouton from '../ui/AppBouton.vue'
import AppCarte from '../ui/AppCarte.vue'

// « large » : gardé pour les anciens appels ; la largeur de la colonne vient d'App.vue (grande maquette)
defineProps<{ titre: string; large?: boolean }>()
const routeur = useRouter()
const route = useRoute()
const { compte, chargementFait } = useCompte()
</script>

<template>
  <AppCarte v-if="chargementFait && !compte" :titre="titre" intro="Connectez-vous pour gérer votre activité.">
    <AppBouton pleine-largeur @click="routeur.push(versConnexion(route.fullPath))">Se connecter</AppBouton>
  </AppCarte>
  <AppCarte v-else-if="compte && !compte.prestataire_id" :titre="titre" intro="Créez d'abord votre profil de prestataire.">
    <AppBouton pleine-largeur @click="routeur.push(VERS_PROPOSER)">Proposer mes services</AppBouton>
  </AppCarte>
  <div v-else-if="compte" class="page">
    <slot />
  </div>
</template>
