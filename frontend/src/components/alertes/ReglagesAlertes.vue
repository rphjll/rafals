<script setup lang="ts">
// Notifications d'un prestataire, dans « Paramètres » (.doc/ihm/RM-ALERTES-IHM.md ; RM-ALERTES.md) : être prévenu des
// nouvelles demandes. Ancienne page « Alertes » de « Mon activité », déplacée le 21/10/2026 (demande de Raphael). Écrit en questions
// complètes, avec la conséquence de chaque réponse : pour quels métiers, et comment (un mail à chaque demande, un seul
// mail le soir, aucun mail). Chaque clic est enregistré tout de suite.
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import AppAlerte from '../ui/AppAlerte.vue'
import AppInterrupteur from '../ui/AppInterrupteur.vue'
import AppSegment from '../ui/AppSegment.vue'
import CarteNotifications from './CarteNotifications.vue'

interface Alertes {
  alerte_mail: 'chaque_demande' | 'resume' | 'aucun'
  metiers: { id: number; nom: string; prevenu: boolean }[]
  distance_km: number
  ville: string
}

const MAILS = [
  { valeur: 'chaque_demande' as const, texte: 'Chaque demande' },
  { valeur: 'resume' as const, texte: 'Le soir à 18 h' },
  { valeur: 'aucun' as const, texte: 'Jamais' },
]

const { afficherMessage } = useMessage()
const alertes = ref<Alertes | null>(null)
const erreur = ref('')

onMounted(async () => {
  try {
    alertes.value = await appelerServeur<Alertes>('/api/moi/prestataire/alertes')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
})

async function enregistrer(suivant: Alertes) {
  try {
    alertes.value = await appelerServeur<Alertes>('/api/moi/prestataire/alertes', {
      alerte_mail: suivant.alerte_mail,
      metiers_coupes: suivant.metiers.filter((m) => !m.prevenu).map((m) => m.id),
    })
    afficherMessage('Alertes enregistrées.')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}

function choisirMetier(id: number, reponse: string) {
  if (!alertes.value) return
  enregistrer({ ...alertes.value, metiers: alertes.value.metiers.map((m) => (m.id === id ? { ...m, prevenu: reponse === 'oui' } : m)) })
}
function choisirMail(mail: Alertes['alerte_mail']) {
  if (alertes.value && mail !== alertes.value.alerte_mail) enregistrer({ ...alertes.value, alerte_mail: mail })
}
</script>

<template>
  <section id="notifications" class="section">
    <h2>Nouvelles demandes près de chez vous</h2>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <div v-if="alertes" class="carte py-1 px-[18px]">
      <div v-for="metier in alertes.metiers" :key="metier.id" class="ligne-reglage">
        <div class="txt">
          <b>{{ metier.nom }}</b>
          <span>{{ metier.prevenu ? `Dans ${alertes.distance_km} km autour de ${alertes.ville}` : 'Rien reçu ; les demandes restent dans « Demandes »' }}</span>
        </div>
        <AppInterrupteur :model-value="metier.prevenu" :etiquette="`Être prévenu des demandes « ${metier.nom} »`" @update:model-value="(oui) => choisirMetier(metier.id, oui ? 'oui' : 'non')" />
      </div>
      <div class="reglage">
        <b>Par e-mail</b>
        <AppSegment :model-value="alertes.alerte_mail" etiquette="Par e-mail" :options="MAILS" @update:model-value="choisirMail" />
        <p class="doux petit">
          <template v-if="alertes.alerte_mail === 'chaque_demande'">Un e-mail pour chaque nouvelle demande (au-delà de 20 dans la journée, les suivantes arrivent ensemble à 18 h).</template>
          <template v-else-if="alertes.alerte_mail === 'resume'">Un seul e-mail par jour, à 18 h, avec toutes les demandes.</template>
          <template v-else>Aucun e-mail pour les demandes. Ceux des conversations et des rendez-vous continuent.</template>
        </p>
      </div>
      <CarteNotifications titre="Sur ce téléphone" exemple="Le téléphone sonne à chaque nouvelle demande." simple />
    </div>
  </section>
</template>
