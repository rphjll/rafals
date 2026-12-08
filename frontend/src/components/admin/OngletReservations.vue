<script setup lang="ts">
// Administration › Réservations (lot 19.17, .doc/ihm/RM-ADMINISTRATION-IHM.md) : toutes les réservations, la plus
// récente d'abord, 50 par page, en lecture seule. Recherche : numéro (« 128 »), titre, prestataire ou client.
import { onMounted } from 'vue'
import { useListeAdmin } from '../../composables/useListeAdmin'
import { formaterDateHeure } from '../../outils/dates'
import { euros } from '../../outils/prix'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppPages from '../ui/AppPages.vue'

interface RendezVousAdministre {
  id: number
  titre: string
  debut: string
  prestataire_id: number
  prestataire: string
  client: string
  client_email: string
  prix_centimes: number | null
  statut: string
  absent: string | null
}

const { lignes, total, page, pages, recherche, erreur, charger } = useListeAdmin<RendezVousAdministre>('/api/admin/rendez-vous')
onMounted(() => charger())

const ETATS: Record<string, { texte: string; etat: 'ok' | 'attente' | 'erreur' | 'neutre' }> = {
  confirme: { texte: 'confirmé', etat: 'ok' },
  en_attente: { texte: 'en attente', etat: 'attente' },
  annule_client: { texte: 'annulé par le client', etat: 'neutre' },
  annule_prestataire: { texte: 'annulé par le prestataire', etat: 'neutre' },
  refuse: { texte: 'refusé', etat: 'neutre' },
  expire: { texte: 'expiré', etat: 'neutre' },
}
const etat = (statut: string) => ETATS[statut] ?? { texte: statut, etat: 'neutre' as const }
</script>

<template>
  <div class="flex flex-col gap-3">
    <form class="flex flex-wrap items-end gap-2" @submit.prevent="charger(1)">
      <div class="min-w-[240px] flex-1"><AppChamp v-model="recherche" etiquette="Chercher" aide="ex. « 128 », « coupe », « Léa » ou l'e-mail du client" /></div>
      <AppBouton type="submit">Chercher</AppBouton>
    </form>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <p class="doux petit">{{ total }} réservation{{ total > 1 ? 's' : '' }}, la plus récente d'abord.</p>
    <div class="carte overflow-x-auto">
      <table class="w-full min-w-[760px] border-collapse text-sm">
        <thead>
          <tr class="text-left text-xs tracking-wide text-texte-doux uppercase">
            <th class="border-b border-bord px-3 py-2.5">N°</th>
            <th class="border-b border-bord px-3 py-2.5">Quand</th>
            <th class="border-b border-bord px-3 py-2.5">Quoi</th>
            <th class="border-b border-bord px-3 py-2.5">Prestataire</th>
            <th class="border-b border-bord px-3 py-2.5">Client</th>
            <th class="border-b border-bord px-3 py-2.5">Prix</th>
            <th class="border-b border-bord px-3 py-2.5">État</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in lignes" :key="r.id" class="border-b border-bord last:border-0">
            <td class="px-3 py-2">{{ r.id }}</td>
            <td class="px-3 py-2 whitespace-nowrap">{{ formaterDateHeure(r.debut) }}</td>
            <td class="px-3 py-2">{{ r.titre }}</td>
            <td class="px-3 py-2"><RouterLink :to="`/prestataires/${r.prestataire_id}`" class="underline hover:text-primaire">{{ r.prestataire }}</RouterLink></td>
            <td class="px-3 py-2">{{ r.client }}<br /><span class="doux petit">{{ r.client_email }}</span></td>
            <td class="px-3 py-2 whitespace-nowrap">{{ r.prix_centimes !== null ? euros(r.prix_centimes) : '—' }}</td>
            <td class="px-3 py-2">
              <AppBadge :etat="etat(r.statut).etat">{{ etat(r.statut).texte }}</AppBadge>
              <AppBadge v-if="r.absent" etat="erreur" class="ml-1">{{ r.absent }} absent</AppBadge>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <AppPages :page="page" :pages="pages" etiquette="Pages des réservations" @aller="charger" />
  </div>
</template>
