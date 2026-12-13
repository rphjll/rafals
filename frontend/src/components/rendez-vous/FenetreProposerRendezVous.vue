<script setup lang="ts">
// [Proposer un rendez-vous] du client dans « Messages » (décision de Raphael du 11/12/2026 ; RM-RENDEZ-VOUS.md,
// fin) : pour un prestataire qu'on ne peut pas réserver directement (pas de prix de l'heure ou pas d'horaires).
// Le client choisit le métier, le jour, l'heure, la durée, le lieu, le paiement et SON prix ; c'est toujours « Sur
// demande » : le prestataire accepte, refuse ou propose un autre prix. Ex. Marion propose à Julien, chauffagiste,
// jeudi 17/12 à 15 h, 2 h, chez elle, 80 € en espèces.
import { computed, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { aujourdhuiIso } from '../../outils/dates'
import { versCentimes, versSaisie } from '../../outils/prix'
import type { PrestatairePublic } from '../../outils/recherche'
import { DUREES, type Disponibilites, type Reservee, texteDuree } from '../../outils/reservations'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppCase from '../ui/AppCase.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppSegment from '../ui/AppSegment.vue'
import AppSelection from '../ui/AppSelection.vue'

const props = defineProps<{ ouverte: boolean; prestataire: PrestatairePublic; prenom: string }>()
const emit = defineEmits<{ fermer: []; reservee: [r: Reservee] }>()

const LIEUX = { chez_client: 'Chez moi', chez_moi: 'Chez le prestataire' } as const
const PAIEMENTS = { especes: 'Espèces, le jour même', carte: 'Carte, maintenant' } as const
const metierId = ref<number | null>(null)
const duree = ref(120)
const jour = ref('')
const heure = ref('')
const prix = ref('')
const lieu = ref<'chez_client' | 'chez_moi'>('chez_client')
const paiement = ref<'especes' | 'carte'>('especes')
const dispo = ref<Disponibilites | null>(null)
const risquesAcceptes = ref(false)
const erreur = ref('')
const envoi = ref(false)

const optionsMetiers = computed(() => props.prestataire.metiers.map((m) => ({ valeur: m.id, texte: m.nom })))
const optionsDurees = DUREES.map((minutes) => ({ valeur: minutes, texte: texteDuree(minutes) }))
const optionsLieux = computed(() => (dispo.value?.lieux ?? ['chez_client']).map((v) => ({ valeur: v as 'chez_client' | 'chez_moi', texte: LIEUX[v as keyof typeof LIEUX] })))
const optionsPaiements = computed(() => (dispo.value?.modes_paiement ?? ['especes']).map((v) => ({ valeur: v as 'especes' | 'carte', texte: PAIEMENTS[v as keyof typeof PAIEMENTS] })))

watch(
  () => props.ouverte,
  (ouverte) => {
    if (!ouverte) return
    erreur.value = ''
    jour.value = ''
    heure.value = ''
    risquesAcceptes.value = false
    metierId.value = props.prestataire.metiers[0]?.id ?? null
    charger()
  },
  { immediate: true },
)
watch([metierId, duree], () => props.ouverte && charger())

// Les lieux et les paiements qu'il accepte ; son prix de l'heure s'il en a un, pour pré-remplir le prix
async function charger() {
  if (metierId.value === null) return
  try {
    dispo.value = await appelerServeur<Disponibilites>(`/api/prestataires/${props.prestataire.id}/reservation?metier_id=${metierId.value}&duree=${duree.value}`)
    if (!dispo.value.lieux.includes(lieu.value)) lieu.value = (dispo.value.lieux[0] as 'chez_client' | 'chez_moi') ?? 'chez_client'
    if (!dispo.value.modes_paiement.includes(paiement.value)) paiement.value = 'especes'
    if (dispo.value.prix_centimes) prix.value = versSaisie(dispo.value.prix_centimes)
  } catch {
    dispo.value = null
  }
}

async function envoyer() {
  erreur.value = ''
  const centimes = versCentimes(prix.value)
  if (metierId.value === null) erreur.value = 'Choisissez le métier.'
  else if (!jour.value || !heure.value) erreur.value = 'Indiquez le jour et l’heure.'
  else if (!centimes || centimes <= 0) erreur.value = 'Indiquez votre prix en euros (ex. 60).'
  else if (props.prestataire.case_client && !risquesAcceptes.value) erreur.value = 'Cochez d’abord la case.'
  if (erreur.value) return
  envoi.value = true
  try {
    const r = await appelerServeur<Reservee>(`/api/prestataires/${props.prestataire.id}/reserver`, {
      metier_id: metierId.value, debut: `${jour.value}T${heure.value}`, duree_minutes: duree.value, lieu: lieu.value,
      mode_paiement: paiement.value, risques_acceptes: risquesAcceptes.value, prix_propose_centimes: centimes,
    })
    if (r.adresse_paiement) {
      window.location.href = r.adresse_paiement // par carte : la page de paiement de Stripe
      return
    }
    emit('reservee', r)
  } catch (e) {
    erreur.value = messageErreur(e) // ex. « Karim a déjà un rendez-vous à cette heure-là : choisissez-en une autre. »
  } finally {
    envoi.value = false
  }
}
</script>

<template>
  <AppFenetre :ouverte="ouverte" :titre="`Proposer un rendez-vous à ${prenom}`" @fermer="emit('fermer')">
    <div class="flex flex-col gap-3 text-texte">
      <p class="text-[14px] text-texte-doux">
        Choisissez le jour, l’heure et votre prix. {{ prenom }} accepte, refuse ou vous propose un autre prix.
      </p>
      <AppSelection v-if="optionsMetiers.length > 1" v-model="metierId" etiquette="Pour quel métier ?" :options="optionsMetiers" obligatoire />
      <div class="grid gap-3 sm:grid-cols-2">
        <AppChamp v-model="jour" etiquette="Jour" type="date" obligatoire :min="aujourdhuiIso()" />
        <AppChamp v-model="heure" etiquette="Heure de début" type="time" obligatoire step="900" />
        <AppSelection v-model="duree" etiquette="Durée" :options="optionsDurees" obligatoire />
        <AppChamp v-model="prix" etiquette="Votre prix (€)" obligatoire inputmode="decimal" placeholder="ex. 60" />
      </div>
      <AppSegment v-if="optionsLieux.length > 1" v-model="lieu" etiquette="Où ?" :options="optionsLieux" />
      <AppSegment v-if="optionsPaiements.length > 1" v-model="paiement" etiquette="Paiement" :options="optionsPaiements" />
      <AppCase v-if="prestataire.case_client" v-model="risquesAcceptes" :texte="prestataire.case_client" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    </div>
    <template #pied>
      <AppBouton variante="secondaire" @click="emit('fermer')">Annuler</AppBouton>
      <AppBouton :occupe="envoi" @click="envoyer">Envoyer la proposition</AppBouton>
    </template>
  </AppFenetre>
</template>
