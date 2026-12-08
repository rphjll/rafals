<script setup lang="ts">
// Un avis affiché (.doc/ihm/RM-AVIS-IHM.md) : étoiles, auteur et mois (ou « Votre avis »), texte, puis le fil des
// réponses (lot 19.10) ; supprimé mais avec des réponses : « Avis supprimé » à sa place. Pour son auteur ou le
// prestataire : ancien avis caché par l'administrateur. Boutons : slot « actions ».
import { type AvisClientPublic, type AvisClientRecu, type AvisDetaille, type AvisPublic, etoiles } from '../../outils/avis'
import AppAlerte from '../ui/AppAlerte.vue'
import AppInitiales from '../ui/AppInitiales.vue'
import FilReponses from './FilReponses.vue'

type UnAvis = AvisPublic | AvisDetaille | AvisClientPublic | AvisClientRecu
/** sorte « client » : un avis laissé par un prestataire sur un client (page /clients/12/avis, « Mes avis reçus ») */
const props = withDefaults(defineProps<{ avis: UnAvis; titre?: string; sorte?: 'prestataire' | 'client' }>(), { sorte: 'prestataire' })
const detaille = (a: UnAvis): a is AvisDetaille | AvisClientRecu => 'retire' in a
const chemin = () => `/api/${props.sorte === 'client' ? 'avis-clients' : 'avis'}/${props.avis.id}/reponses`
</script>

<template>
  <!-- Comme un avis de la grande maquette : rond, nom et étoiles sur une ligne, le texte, puis le mois -->
  <div class="flex flex-col gap-1">
    <template v-if="avis.supprime">
      <p class="doux italic">Avis supprimé</p>
      <span class="doux petit">{{ avis.mois }}</span>
    </template>
    <template v-else>
      <span class="pp-qui">
        <AppInitiales v-if="!titre" :nom="avis.auteur" />
        <b>{{ titre ?? avis.auteur }}</b>
        <span class="etoile" :aria-label="`${avis.note} étoile${avis.note > 1 ? 's' : ''} sur 5`">{{ etoiles(avis.note) }}</span>
      </span>
      <p class="whitespace-pre-line">{{ avis.texte }}</p>
      <span v-if="!titre" class="doux petit">{{ avis.mois }}</span>
    </template>
    <AppAlerte v-if="detaille(avis) && avis.cache_motif">Avis caché par rafals : « {{ avis.cache_motif }} ».</AppAlerte>
    <FilReponses v-else :reponses="avis.reponses" :chemin="chemin()" :avis-ouvert="!avis.supprime" class="mt-1" />
    <div class="btns pt-1 empty:hidden"><slot name="actions" /></div>
  </div>
</template>
