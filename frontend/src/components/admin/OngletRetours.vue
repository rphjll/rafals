<script setup lang="ts">
// Administration › Retours (lot 19.17, .doc/ihm/RM-ADMINISTRATION-IHM.md ; RM-RETOURS.md) : les messages
// « Un problème ? Une idée ? », le plus récent d'abord, en lecture seule (la routine du soir les traitera).
import { onMounted } from 'vue'
import { useListeAdmin } from '../../composables/useListeAdmin'
import { formaterDateHeure } from '../../outils/dates'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppPages from '../ui/AppPages.vue'
import AppSection from '../ui/AppSection.vue'

interface RetourAdministre {
  id: number
  cree_le: string
  auteur: string
  email: string
  sorte: string
  texte: string
  page: string
  appareil: string
  navigateur: string
  statut: string
  capture: boolean
}

const { lignes, total, page, pages, erreur, charger } = useListeAdmin<RetourAdministre>('/api/admin/retours')
onMounted(() => charger())
</script>

<template>
  <div class="flex flex-col gap-3">
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <AppSection v-if="!lignes.length"><p class="text-texte-doux">Aucun retour pour l'instant.</p></AppSection>
    <p v-else class="doux petit">{{ total }} retour{{ total > 1 ? 's' : '' }}, le plus récent d'abord.</p>
    <AppSection v-for="r in lignes" :key="r.id" :titre="`${r.auteur} · ${formaterDateHeure(r.cree_le)}`">
      <template #action>
        <AppBadge :etat="r.sorte === 'probleme' ? 'attente' : 'ok'">{{ r.sorte === 'probleme' ? 'problème' : 'idée' }}</AppBadge>
        <AppBadge v-if="r.statut === 'injurieux'" etat="erreur" class="ml-1">injurieux</AppBadge>
      </template>
      <p class="whitespace-pre-line text-[14.5px]">« {{ r.texte }} »</p>
      <p class="doux petit">{{ r.email }} · page {{ r.page }} · {{ r.appareil }}, {{ r.navigateur }}<template v-if="r.capture"> · capture jointe</template></p>
    </AppSection>
    <AppPages :page="page" :pages="pages" etiquette="Pages des retours" @aller="charger" />
  </div>
</template>
