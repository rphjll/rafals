<script setup lang="ts">
// Fenêtre « Payé en direct ? » (RM-DEVIS-IHM, RM-RENDEZ-VOUS-IHM) : le prestataire a reçu l'argent hors de rafals et
// dit comment (espèces, chèque, virement) ; rafals crée la facture. Commune aux devis et aux rendez-vous en espèces.
// Sans SIRET (sansFacture, 10/12/2026) : pas de facture, le paiement est noté et le « Reçu de paiement » devient disponible.
import { ref, watch } from 'vue'
import type { MoyenDirect } from '../outils/factures'
import { useCompte } from '../composables/useCompte'
import { useFormule } from '../composables/useFormule'
import { montant } from '../outils/paiements'
import { apresCommission } from '../outils/prix'
import AppBouton from './ui/AppBouton.vue'
import AppChoix from './ui/AppChoix.vue'
import AppFenetre from './ui/AppFenetre.vue'

/** `nom` : le client ; `centimes` : la somme reçue */
const props = defineProps<{ demande: { nom: string; centimes: number } | null; sansFacture?: boolean }>()
const emit = defineEmits<{ fermer: []; confirmer: [moyen: MoyenDirect] }>()
const moyen = ref<MoyenDirect>('especes')
const { compte } = useCompte()
const { premium, chargerFormule } = useFormule()
watch(
  () => props.demande,
  (demande) => {
    moyen.value = 'especes'
    if (demande) void chargerFormule(compte.value?.prestataire_id ?? null)
  },
)
</script>

<template>
  <AppFenetre :ouverte="demande !== null" titre="Payé en direct ?" @fermer="emit('fermer')">
    <div v-if="demande" class="flex flex-col gap-3 text-texte">
      <p class="text-[14px] text-texte-doux">
        {{ demande.nom }} vous a payé {{ montant(demande.centimes) }} hors de rafals.
        {{ sansFacture ? 'rafals prépare un reçu de paiement (ce n’est pas une facture).' : 'rafals crée la facture à votre nom.' }}
      </p>
      <p v-if="premium" class="text-[14px] text-texte-doux">
        Commission de rafals : {{ montant(demande.centimes - apresCommission(demande.centimes)) }}, prise automatiquement sur votre prochain paiement par carte.
      </p>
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
