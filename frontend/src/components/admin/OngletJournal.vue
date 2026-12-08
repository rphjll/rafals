<script setup lang="ts">
// Administration › Journal (lot 19.17, .doc/ihm/RM-ADMINISTRATION-IHM.md) : chaque action enregistrée, la plus récente
// d'abord, 50 par page. Recherche dans l'action, la table ou l'e-mail de l'auteur (ex. « bloquer », « marc@ »).
import { onMounted } from 'vue'
import { useListeAdmin } from '../../composables/useListeAdmin'
import { formaterDateHeure } from '../../outils/dates'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppPages from '../ui/AppPages.vue'

interface LigneJournal {
  fait_le: string
  auteur: string
  action: string
  table_cible: string
  ligne_id: number | null
  avant: Record<string, unknown> | null
  apres: Record<string, unknown> | null
}

const { lignes, total, page, pages, recherche, erreur, charger } = useListeAdmin<LigneJournal>('/api/admin/journal')
onMounted(() => charger())

// {statut: "actif"} → « statut : actif »
const lisible = (valeurs: Record<string, unknown> | null) =>
  valeurs ? Object.entries(valeurs).map(([cle, v]) => `${cle} : ${typeof v === 'object' ? JSON.stringify(v) : v}`).join(' · ') : ''
</script>

<template>
  <div class="flex flex-col gap-3">
    <form class="flex flex-wrap items-end gap-2" @submit.prevent="charger(1)">
      <div class="min-w-[240px] flex-1"><AppChamp v-model="recherche" etiquette="Chercher" aide="ex. « bloquer », « rendez_vous » ou l'e-mail de l'auteur" /></div>
      <AppBouton type="submit">Chercher</AppBouton>
    </form>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <p class="doux petit">{{ total }} action{{ total > 1 ? 's' : '' }}, la plus récente d'abord.</p>
    <div class="carte overflow-x-auto">
      <table class="w-full min-w-[760px] border-collapse text-sm">
        <thead>
          <tr class="text-left text-xs tracking-wide text-texte-doux uppercase">
            <th class="border-b border-bord px-3 py-2.5">Quand</th>
            <th class="border-b border-bord px-3 py-2.5">Qui</th>
            <th class="border-b border-bord px-3 py-2.5">Action</th>
            <th class="border-b border-bord px-3 py-2.5">Sur</th>
            <th class="border-b border-bord px-3 py-2.5">Avant → après</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(j, i) in lignes" :key="i" class="border-b border-bord align-top last:border-0">
            <td class="px-3 py-2 whitespace-nowrap">{{ formaterDateHeure(j.fait_le) }}</td>
            <td class="px-3 py-2">{{ j.auteur }}</td>
            <td class="px-3 py-2 font-semibold">{{ j.action }}</td>
            <td class="px-3 py-2 whitespace-nowrap">{{ j.table_cible }}<template v-if="j.ligne_id"> n° {{ j.ligne_id }}</template></td>
            <td class="px-3 py-2 text-[13px] text-texte-doux">
              <span v-if="j.avant">{{ lisible(j.avant) }} → </span>{{ lisible(j.apres) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <AppPages :page="page" :pages="pages" etiquette="Pages du journal" @aller="charger" />
  </div>
</template>
