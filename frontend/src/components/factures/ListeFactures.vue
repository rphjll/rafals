<script setup lang="ts">
// Onglet « Factures » de « Devis et factures » (.doc/ihm/RM-FACTURES-IHM.md ; RM-FACTURES.md). Depuis le 25/11/2026,
// l'ancienne page « Mes factures » est rangée ici (demande de Raphael : « Devis » et « Factures » réunis).
// Client : ses factures reçues. Prestataire : 3 vues, « Émises » (faites par rafals à son nom), « Reçues » et
// « Commission de rafals » (seulement en prémium, ou s'il en a déjà reçu une). Prestataire sans SIRET (sansSiret, 10/12/2026) : « Reçus de paiement » au lieu de « Émises ».
import { computed, onMounted, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import type { FactureVisible, RecuVisible } from '../../outils/factures'
import AppAlerte from '../ui/AppAlerte.vue'
import AppSection from '../ui/AppSection.vue'
import AppSegment from '../ui/AppSegment.vue'
import TableauFactures from './TableauFactures.vue'
import TableauRecus from './TableauRecus.vue'

const props = defineProps<{ prestataire: boolean; sansSiret?: boolean }>()
const vue = ref<'emises' | 'recues' | 'commission'>(props.prestataire ? 'emises' : 'recues')
const recusDePaiement = ref<RecuVisible[]>([])
const recues = ref<FactureVisible[] | null>(null)
const duPrestataire = ref<FactureVisible[]>([])
const erreur = ref('')
const { compte } = useCompte()
const { premium, chargerFormule } = useFormule()
watch(() => compte.value?.prestataire_id ?? null, (id) => chargerFormule(id), { immediate: true })

onMounted(async () => {
  try {
    recues.value = await appelerServeur<FactureVisible[]>('/api/moi/factures')
    if (props.prestataire) duPrestataire.value = await appelerServeur<FactureVisible[]>('/api/moi/prestataire/factures')
    if (props.prestataire && props.sansSiret) recusDePaiement.value = await appelerServeur<RecuVisible[]>('/api/moi/prestataire/recus')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
})

const vues = computed(() => [
  { valeur: 'emises' as const, texte: props.sansSiret ? 'Reçus de paiement' : 'Émises' },
  { valeur: 'recues' as const, texte: 'Reçues' },
  ...(premium.value || commissions.value.length ? [{ valeur: 'commission' as const, texte: 'Commission de rafals' }] : []),
])
const emises = computed(() => duPrestataire.value.filter((f) => f.sorte !== 'commission'))
const commissions = computed(() => duPrestataire.value.filter((f) => f.sorte === 'commission'))
</script>

<template>
  <AppSegment v-if="prestataire" v-model="vue" etiquette="Quelles factures" :options="vues" en-ligne />
  <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>

  <AppSection v-if="recues && vue === 'emises' && prestataire && sansSiret">
    <TableauRecus v-if="recusDePaiement.length" :recus="recusDePaiement" />
    <p v-else class="text-texte-doux">Aucun reçu pour l'instant : il est prêt dès qu'un rendez-vous est payé.</p>
    <p class="text-[13.5px] text-texte-doux">
      Sans SIRET, vous ne faites pas de facture : le reçu de paiement prouve que votre client a payé. Il n'a ni TVA ni numéro de facture.
    </p>
  </AppSection>
  <AppSection v-else-if="recues && vue === 'emises' && prestataire">
    <TableauFactures v-if="emises.length" :factures="emises" autre="acheteur" />
    <p v-else class="text-texte-doux">Aucune facture pour l'instant : elles se créent toutes seules à chaque paiement.</p>
    <p class="text-[13.5px] text-texte-doux">
      rafals fait ces factures à votre place, à votre nom (mandat de facturation). Un avoir est une facture « en moins »,
      après un remboursement.
    </p>
  </AppSection>
  <AppSection v-else-if="recues && vue === 'commission' && prestataire">
    <TableauFactures v-if="commissions.length" :factures="commissions" autre="vendeur" />
    <p v-else class="text-texte-doux">
      Pas encore de facture de commission : en prémium, rafals vous en envoie une le 1er de chaque mois, avec la liste des commissions de vos paiements.
    </p>
  </AppSection>
  <AppSection v-else-if="recues">
    <TableauFactures v-if="recues.length" :factures="recues" autre="vendeur" />
    <p v-else class="text-texte-doux">Aucune facture pour l'instant.</p>
    <p class="text-[13.5px] text-texte-doux">
      Les numéros sont ceux de chaque prestataire. Un avoir est une facture « en moins », après un remboursement.
    </p>
  </AppSection>
</template>
