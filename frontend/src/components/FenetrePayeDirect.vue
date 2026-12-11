<script setup lang="ts">
// Fenêtre « Payé en direct ? » (RM-DEVIS-IHM, RM-RENDEZ-VOUS-IHM) : le prestataire a reçu l'argent hors de rafals et
// dit comment (espèces, chèque, virement) ; rafals crée la facture. Commune aux devis et aux rendez-vous en espèces.
// Sans SIRET (sansFacture, 10/12/2026) : pas de facture, le paiement est noté et le « Reçu de paiement » devient disponible.
import { computed, ref, watch } from 'vue'
import type { MoyenDirect } from '../outils/factures'
import { useCompte } from '../composables/useCompte'
import { useFormule } from '../composables/useFormule'
import { appelerServeur } from '../api'
import { type CommissionEnDirect, montant } from '../outils/paiements'
import { apresCommission } from '../outils/prix'
import AppBouton from './ui/AppBouton.vue'
import AppChoix from './ui/AppChoix.vue'
import AppFenetre from './ui/AppFenetre.vue'

/** `nom` : le client ; `centimes` : la somme reçue */
const props = defineProps<{ demande: { nom: string; centimes: number } | null; sansFacture?: boolean }>()
const emit = defineEmits<{ fermer: []; confirmer: [moyen: MoyenDirect] }>()
const moyen = ref<MoyenDirect>('especes')
/** Le minimum de Stripe (même valeur que PRELEVEMENT_MINIMUM_CENTIMES dans backend/app/reglages.py) */
const MINIMUM_PRELEVEMENT = 50
const directe = ref<CommissionEnDirect | null>(null)
const { compte } = useCompte()
const { premium, chargerFormule } = useFormule()
watch(
  () => props.demande,
  (demande) => {
    moyen.value = 'especes'
    if (!demande) return
    void chargerFormule(compte.value?.prestataire_id ?? null)
    appelerServeur<CommissionEnDirect>('/api/moi/prestataire/commission-directe')
      .then((reponse) => (directe.value = reponse))
      .catch(() => (directe.value = null))
  },
)

/** Ex. 50 € en espèces → « Commission de rafals : 2,50 €, prise maintenant sur votre carte Visa •••• 4242. » */
const commission = computed(() => {
  const d = directe.value
  if (!premium.value || !props.demande || !d) return ''
  const somme = props.demande.centimes - apresCommission(props.demande.centimes)
  const debut = `Commission de rafals : ${montant(somme)}`
  if (!d.ouvert) return `${debut}.`
  if (!d.carte) return `${debut}. Enregistrez votre carte dans « Paramètres › Ma formule » pour la payer.`
  if (d.refusee) return `${debut}. Votre carte ${d.carte} a été refusée : changez-la dans « Paramètres › Ma formule ».`
  if (somme + d.reste_du_centimes < MINIMUM_PRELEVEMENT) return `${debut}, prise avec la suivante sur votre carte ${d.carte} (moins de 0,50 €).`
  return `${debut}, prise maintenant sur votre carte ${d.carte}.`
})
</script>

<template>
  <AppFenetre :ouverte="demande !== null" titre="Payé en direct ?" @fermer="emit('fermer')">
    <div v-if="demande" class="flex flex-col gap-3 text-texte">
      <p class="text-[14px] text-texte-doux">
        {{ demande.nom }} vous a payé {{ montant(demande.centimes) }} hors de rafals.
        {{ sansFacture ? 'rafals prépare un reçu de paiement (ce n’est pas une facture).' : 'rafals crée la facture à votre nom.' }}
      </p>
      <p v-if="commission" class="text-[14px] text-texte-doux">{{ commission }}</p>
      <AppChoix
        v-model="moyen"
        etiquette="Comment ?"
        obligatoire
        :options="[{ valeur: 'especes', texte: 'Espèces' }, { valeur: 'cheque', texte: 'Chèque' }, { valeur: 'virement', texte: 'Virement' }]"
      />
    </div>
    <template #pied>
      <AppBouton @click="emit('confirmer', moyen)">Confirmer</AppBouton>
      <AppBouton variante="secondaire" @click="emit('fermer')">Annuler</AppBouton>
    </template>
  </AppFenetre>
</template>
