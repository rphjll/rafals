<script setup lang="ts">
// « Mon entreprise › Devis » (10/12/2026, Raphael : « enlève moi les doubles onglet ») : ce qui était dans le Porte-monnaie.
// « Reçus » : les demandes de ses clients, il y répond et écrit ses devis ; « Demandés » : les devis qu'il demande lui-même
// comme client. Mêmes composants que le Porte-monnaie (components/devis/), données lues par useDevis.
import { computed, onMounted, ref } from 'vue'
import { useDevis } from '../../composables/useDevis'
import OngletDevisRecus from '../devis/OngletDevisRecus.vue'
import OngletMesDemandes from '../devis/OngletMesDemandes.vue'
import AppAlerte from '../ui/AppAlerte.vue'
import AppSegment from '../ui/AppSegment.vue'

const props = defineProps<{ vueDepart?: 'recus' | 'demandes' }>()
const vue = ref<'recus' | 'demandes'>(props.vueDepart ?? 'recus')
const { mesDemandes, recues, profil, erreur, charger, compteurs } = useDevis()
const recharger = () => charger(true)
onMounted(recharger)

// Le nombre en attente d'une action, à côté de chaque choix : « Reçus (2) »
const avecNombre = (texte: string, n: number) => (n ? `${texte} (${n})` : texte)
const vues = computed(() => [
  { valeur: 'recus' as const, texte: avecNombre('Reçus', compteurs.value.recus) },
  { valeur: 'demandes' as const, texte: avecNombre('Demandés', compteurs.value.demandes) },
])
</script>

<template>
  <AppSegment v-model="vue" etiquette="Quels devis" :options="vues" en-ligne />
  <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
  <template v-if="mesDemandes">
    <OngletDevisRecus
      v-if="vue === 'recus'"
      :demandes="recues"
      :facture-tva="profil?.facture_tva ?? false"
      :nom-prestataire="profil?.nom_affiche ?? ''"
      @maj="recharger"
    />
    <OngletMesDemandes v-else :demandes="mesDemandes" @maj="recharger" />
  </template>
</template>
