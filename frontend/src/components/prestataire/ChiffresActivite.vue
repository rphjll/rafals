<script setup lang="ts">
// Les chiffres du haut de « Mon activité » et de l'accueil (« Votre journée »), comme la grande maquette : 4 cases
// blanches au plus (l'accueil cache celles à zéro : « cacher-zeros »), le chiffre en grand et en vert, un clic ouvre la page qui le détaille (RM-MON-ACTIVITE.md, lot 10.1).
import { computed } from 'vue'
import { type ActiviteChiffree, chiffresAffiches } from '../../outils/activite'
import { montant } from '../../outils/paiements'
import { monFuseau } from '../../outils/dates'

const props = defineProps<{ chiffres: ActiviteChiffree; cacherZeros?: boolean }>()
const affiches = computed(() =>
  chiffresAffiches(props.chiffres, montant, new Date().toLocaleDateString('fr-FR', { month: 'long', timeZone: monFuseau() }), props.cacherZeros),
)
</script>

<template>
  <div v-if="affiches.length" class="stats" :style="affiches.length < 4 ? 'grid-template-columns: repeat(auto-fit, minmax(150px, 1fr))' : undefined">
    <RouterLink v-for="c in affiches" :key="c.texte" class="stat" :to="c.vers">
      <b>{{ c.valeur }}</b><span>{{ c.texte }}</span>
    </RouterLink>
  </div>
</template>
