<script setup lang="ts">
// Structure commune, comme la grande maquette : l'en-tête en haut, la page dans une colonne centrée de 880 px
// (1100 px pour « Mon agenda » et « Paramètres › Ma formule », 680 px pour un profil ou une page publique), la barre du bas sur téléphone.
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppBarreBas from './components/AppBarreBas.vue'
import AppEntete from './components/AppEntete.vue'
import AppAlerte from './components/ui/AppAlerte.vue'
import AppBouton from './components/ui/AppBouton.vue'
import AppMessage from './components/ui/AppMessage.vue'
import { useCompte } from './composables/useCompte'
import AppIcone from './components/ui/AppIcone.vue'

const { compte, chargerCompte } = useCompte()
onMounted(chargerCompte)

const route = useRoute()
const routeur = useRouter()
const bandeauParents = computed(
  () => !!compte.value?.accord_parental_attendu && !['accord-parents', 'autorisation-parentale'].includes(String(route.name)),
)
const largeur = computed(() => {
  if (route.name === 'trouver') return 'plein' // la page pose elle-même ses marges (liste + plan, 26/11/2026)
  if (route.name === 'mon-agenda' || route.name === 'administration') return 'large'
  if (route.name === 'parametres' && route.query.onglet === 'formule') return 'large' // tableau comparatif (08/12/2026)
  if (route.name === 'profil' || route.name === 'prestataire' || route.name === 'connexion') return 'etroit'
  return ''
})
</script>

<template>
  <!-- Formes douces qui flottent derrière les pages (style dans style.css) -->
  <div class="deco" aria-hidden="true"><span class="d1" /><span class="d2" /><span class="d3" /><span class="d4" /></div>
  <AppEntete />
  <main class="colonne" :class="largeur">
    <!-- Compte suspendu par l'IA de modération (lot 19.13, RM-IA.md § 2.1) : rappel sur chaque page -->
    <AppAlerte v-if="compte?.suspension" etat="attente" class="mb-4"><AppIcone nom="horloge" class="i-t" /><span class="flex-1">{{ compte.suspension }}</span></AppAlerte>
    <!-- Mineur sans l'accord de ses parents (11/12/2026) : rappel sur chaque page, avec le bouton pour le demander -->
    <AppAlerte v-if="bandeauParents" etat="attente" class="mb-4">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <span v-if="compte?.en_attente_des_parents"><AppIcone nom="cadenas" class="i-t" /> Ton compte attend l'accord de tes parents : en attendant, tu peux seulement regarder.</span>
        <span v-else>Pour écrire aux prestataires ou réserver, il faut l'accord de tes parents.</span>
        <AppBouton petit @click="routeur.push('/accord-parents')">Demander l'accord</AppBouton>
      </div>
    </AppAlerte>
    <!-- Chaque page pose elle-même la classe « page » (colonne de 22 px d'écart, petite entrée animée) -->
    <RouterView :key="route.path" />
  </main>
  <AppBarreBas />
  <AppMessage />
</template>
