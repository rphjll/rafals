<script setup lang="ts">
// Sans SIRET vérifié, ce que devient le métier choisi (RM-METIERS-SANS-SIRET.md, 10/12/2026) :
// - « Plombier » (petits travaux) → « Vos clients verront « Plombier (petits dépannages) » » ;
// - « Coiffeur » (diplôme) → 🔒 « Ajoutez votre diplôme dans « Mon profil › Mes diplômes » » ;
// - « Jardinier » (libre) → rien.
// Servi dans « Ajouter un métier » et dans le formulaire du profil.
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { appelerServeur } from '../../api'
import type { SansSiret } from '../../outils/diplomes'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppIcone from '../ui/AppIcone.vue'

const props = defineProps<{ metier: { id: number; nom: string } | null }>()
const routeur = useRouter()
const info = ref<SansSiret | null>(null)

watch(
  () => props.metier?.id,
  async (id) => {
    info.value = null
    if (id) info.value = await appelerServeur<SansSiret>(`/api/metiers/${id}/sans-siret`).catch(() => null)
  },
  { immediate: true },
)
</script>

<template>
  <AppAlerte v-if="metier && info?.acces === 'petits_travaux'" etat="neutre">
    <p class="m-0 basis-full">
      Sans SIRET, vos clients verront « {{ info.nom_non_pro }} », avec la pastille « Non pro ».
    </p>
  </AppAlerte>
  <AppAlerte v-else-if="metier && info?.acces === 'diplome'" etat="attente">
    <p class="m-0 basis-full">
      <AppIcone nom="cadenas" class="i-t" /> « {{ metier.nom }} » demande un diplôme. Ajoutez-le dans « Mon profil › Mes diplômes » (sur l'honneur, avec une
      photo) pour répondre à ses demandes, ou créez votre auto-entreprise.
    </p>
    <AppBouton variante="secondaire" @click="routeur.push('/creer-mon-auto-entreprise')">Créer mon auto-entreprise</AppBouton>
  </AppAlerte>
</template>
