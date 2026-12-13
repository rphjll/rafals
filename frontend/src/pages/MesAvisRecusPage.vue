<script setup lang="ts">
// Mes avis reçus (.doc/ihm/RM-AVIS-CLIENTS-IHM.md ; RM-AVIS.md § « Notation dans les deux sens ») : les avis que des
// prestataires m'ont laissés comme client, avec leurs fils de réponses (lot 19.10 : je réponds autant que je veux ;
// plus de signalement). Ouvrir la page remet son compteur rouge à zéro.
import AppSquelette from '../components/ui/AppSquelette.vue'
import EnteteActivite from '../components/EnteteActivite.vue'
import { onMounted, ref, watch } from 'vue'
import { versConnexion } from '../composables/useConnexionRequise'
import { useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import AvisAffiche from '../components/avis/AvisAffiche.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBadge from '../components/ui/AppBadge.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import { useCompte } from '../composables/useCompte'
import type { AvisClientRecu } from '../outils/avis'

const routeur = useRouter()
const { compte, chargementFait } = useCompte()
const avis = ref<AvisClientRecu[] | null>(null)
const erreur = ref('')

async function charger() {
  if (!compte.value) return
  try {
    avis.value = await appelerServeur<AvisClientRecu[]>('/api/moi/avis-recus')
    erreur.value = ''
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(charger)
watch(compte, charger)

</script>

<template>
  <div class="page">
    <EnteteActivite titre="Mes avis reçus" texte="Ce que les prestataires disent de vous, visible par tous avec votre prénom et l'initiale de votre nom.">
      <RouterLink v-if="compte" class="btn btn-2" :to="`/clients/${compte.id}/avis`">Voir ma page publique</RouterLink>
    </EnteteActivite>
    <template v-if="chargementFait && !compte">
      <AppAlerte etat="neutre">Connectez-vous pour voir vos avis reçus.</AppAlerte>
      <div><AppBouton @click="routeur.push(versConnexion('/mes-avis-recus'))">Se connecter</AppBouton></div>
    </template>
    <AppAlerte v-else-if="erreur">{{ erreur }}</AppAlerte>
    <ul v-else-if="avis?.length" class="flex flex-col gap-4">
      <li v-for="a in avis" :key="a.id" class="carte flex flex-col gap-2 p-5">
        <div class="flex flex-wrap items-center gap-2">
          <span class="text-[14px] text-texte-doux">Rendez-vous « {{ a.titre }} »</span>
          <AppBadge v-if="a.cache_motif" etat="neutre">caché par l'administrateur</AppBadge>
        </div>
        <AvisAffiche :avis="a" sorte="client" />
      </li>
    </ul>
    <p v-else-if="avis" class="rounded-carte border-2 border-dashed border-bord p-5 text-texte-doux">Aucun avis pour l'instant.</p>
    <AppSquelette v-else-if="compte" forme="carte" :nombre="3" etiquette="Chargement de vos avis" />
  </div>
</template>
