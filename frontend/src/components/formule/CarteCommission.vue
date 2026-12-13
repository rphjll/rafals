<script setup lang="ts">
// « Paramètres › Ma formule », en prémium : la carte bancaire du prestataire, sur laquelle rafals prend sa commission dès
// qu'il est payé en espèces, chèque ou virement (RM-PAIEMENTS.md « Lot 19.5 » ; Raphael, 11/12/2026 : « A,
// automatiquement »). Elle s'enregistre une seule fois, sur la page de Stripe ; rafals ne voit jamais le numéro.
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { type CommissionEnDirect, montant } from '../../outils/paiements'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'

defineProps<{ premium: boolean }>()
const route = useRoute()
const routeur = useRouter()
const { afficherMessage } = useMessage()
const etat = ref<CommissionEnDirect | null>(null)
const enCours = ref(false)

onMounted(async () => {
  const { carte, session } = route.query
  if (carte) void routeur.replace({ query: { onglet: 'formule' } }) // l'adresse redevient propre
  try {
    if (carte === 'retour' && typeof session === 'string') {
      etat.value = await appelerServeur<CommissionEnDirect>('/api/moi/prestataire/carte-commission/retour', { session })
      afficherMessage(`Carte ${etat.value.carte} enregistrée.`)
      return
    }
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
  await charger()
})

async function charger() {
  try {
    etat.value = await appelerServeur<CommissionEnDirect>('/api/moi/prestataire/commission-directe')
  } catch {
    etat.value = null // pas de quoi bloquer la page : le bloc ne s'affiche pas
  }
}

/** Vers la page de Stripe, pour enregistrer sa carte ou en changer */
async function enregistrer() {
  enCours.value = true
  try {
    window.location.href = (await appelerServeur<{ adresse: string }>('/api/moi/prestataire/carte-commission', {})).adresse
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
    enCours.value = false
  }
}

/** Juste après le passage en prémium : pas encore de carte → page de Stripe. Faux : il n'y a rien à demander. */
async function demanderLaCarte(): Promise<boolean> {
  if (!etat.value?.ouvert || etat.value.carte) return false
  await enregistrer()
  return enCours.value
}
defineExpose({ demanderLaCarte })
</script>

<template>
  <div v-if="etat?.ouvert && (premium || etat.reste_du_centimes > 0)" class="carte flex flex-col gap-3">
    <h2 class="text-[18px] font-bold">Ma carte pour la commission</h2>
    <AppAlerte v-if="etat.refusee">Votre carte {{ etat.carte }} a été refusée par votre banque.</AppAlerte>
    <p v-else-if="etat.carte"><b>{{ etat.carte }}</b></p>
    <p v-if="premium" class="doux">
      Quand un client vous paie en espèces, chèque ou virement, rafals prend ses 5 % sur cette carte. Ex. 50 € en espèces : 2,50 €.
    </p>
    <p v-if="etat.reste_du_centimes">Reste à payer : <b>{{ montant(etat.reste_du_centimes) }}</b></p>
    <div>
      <AppBouton :variante="etat.carte && !etat.refusee ? 'secondaire' : undefined" petit :occupe="enCours" @click="enregistrer">
        {{ etat.carte ? 'Changer de carte' : 'Enregistrer ma carte' }}
      </AppBouton>
    </div>
  </div>
</template>
