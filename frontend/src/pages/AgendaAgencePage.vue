<script setup lang="ts">
// « Agenda de l'agence » (lot 19.18 ; .doc/ihm/RM-PARAMETRES-IHM.md § « Mes agences » ; RM-PRESTATAIRES.md « Lot 19.18 ») :
// pour un employé (ou le responsable). Les rendez-vous à venir de l'agence, les créneaux fermés ([Rouvrir]) et
// « Fermer un créneau ». Un rendez-vous déjà pris pendant un créneau fermé est gardé : un employé n'annule jamais un client.
// Ex. Sarah, employée à « Coiffure Léa Talence », ferme le samedi 12/12 de 14 h à 16 h (« Formation »).
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBadge from '../components/ui/AppBadge.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppChamp from '../components/ui/AppChamp.vue'
import { useMessage } from '../composables/useMessage'
import { aujourdhuiIso, formaterDateHeure, monFuseau } from '../outils/dates'
import AppIcone from '../components/ui/AppIcone.vue'

interface RendezVousAgence { id: number; debut: string; fin: string; statut: string; client: string }
interface CreneauFerme { id: number; debut: string; fin: string; motif: string | null }
interface AgendaAgence { agence_id: number; agence: string; rendez_vous: RendezVousAgence[]; creneaux_fermes: CreneauFerme[] }

const route = useRoute()
const { afficherMessage } = useMessage()
const agenceId = computed(() => Number(route.params.id))
const agenda = ref<AgendaAgence | null>(null)
const erreur = ref('')
const jour = ref(aujourdhuiIso())
const de = ref('14:00')
const a = ref('16:00')
const motif = ref('')
const enCours = ref(false)

const heure = (iso: string) => new Date(iso).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', timeZone: monFuseau() })
// « 2026-12-12 » + « 14:00 » → le moment, à l'heure de Paris (le navigateur est en France)
const moment = (j: string, h: string) => new Date(`${j}T${h}:00`).toISOString()

async function appeler(chemin: string, envoi?: object, reussite?: string) {
  try {
    agenda.value = await appelerServeur<AgendaAgence>(chemin, envoi)
    erreur.value = ''
    if (reussite) afficherMessage(reussite)
    return true
  } catch (e) {
    erreur.value = messageErreur(e)
    return false
  }
}
onMounted(() => appeler(`/api/agences/${agenceId.value}/agenda`))

async function fermer() {
  enCours.value = true
  const ok = await appeler(`/api/agences/${agenceId.value}/creneaux-fermes`, {
    debut: moment(jour.value, de.value), fin: moment(jour.value, a.value), motif: motif.value || null,
  }, 'Créneau fermé : plus aucune réservation possible pendant ce temps.')
  if (ok) motif.value = ''
  enCours.value = false
}
</script>

<template>
  <div class="page">
    <RouterLink class="retour" to="/parametres?onglet=agences"><AppIcone nom="retour" />Mes agences</RouterLink>
    <div class="tete"><h1>Agenda · {{ agenda?.agence ?? '…' }}</h1></div>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <template v-if="agenda">
      <section class="section">
        <h2>Rendez-vous à venir</h2>
        <p v-if="!agenda.rendez_vous.length" class="doux">Aucun rendez-vous à venir.</p>
        <div v-else class="carte flex flex-col gap-2 p-[18px]">
          <div v-for="r in agenda.rendez_vous" :key="r.id" class="flex flex-wrap items-center gap-2">
            <b class="mr-auto">{{ formaterDateHeure(r.debut) }} – {{ heure(r.fin) }} · {{ r.client }}</b>
            <AppBadge :etat="r.statut === 'confirme' ? 'ok' : 'neutre'">{{ r.statut === 'confirme' ? 'confirmé' : 'en attente' }}</AppBadge>
          </div>
        </div>
      </section>

      <section class="section">
        <h2>Fermer un créneau</h2>
        <form class="carte flex flex-col gap-3 p-[18px]" @submit.prevent="fermer">
          <div class="flex flex-wrap gap-3">
            <AppChamp v-model="jour" etiquette="Jour" type="date" obligatoire />
            <AppChamp v-model="de" etiquette="De" type="time" obligatoire />
            <AppChamp v-model="a" etiquette="À" type="time" obligatoire />
          </div>
          <AppChamp v-model="motif" etiquette="Motif (facultatif)" aide="ex. « Formation » : vu seulement par l'agence" />
          <p class="doux petit">Les rendez-vous déjà pris pendant ce créneau sont gardés.</p>
          <div><AppBouton type="submit" :occupe="enCours">Fermer ce créneau</AppBouton></div>
        </form>
      </section>

      <section class="section">
        <h2>Créneaux fermés</h2>
        <p v-if="!agenda.creneaux_fermes.length" class="doux">Aucun créneau fermé à venir.</p>
        <div v-else class="carte flex flex-col gap-2 p-[18px]">
          <div v-for="c in agenda.creneaux_fermes" :key="c.id" class="flex flex-wrap items-center gap-2">
            <span class="mr-auto">{{ formaterDateHeure(c.debut) }} – {{ heure(c.fin) }}<template v-if="c.motif"> · {{ c.motif }}</template></span>
            <AppBouton petit variante="secondaire" @click="appeler(`/api/agences/${agenceId}/creneaux-fermes/${c.id}/rouvrir`, {}, 'Créneau rouvert.')">Rouvrir</AppBouton>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>
