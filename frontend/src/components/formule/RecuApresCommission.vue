<script setup lang="ts">
// « Vous recevrez 99,75 € (5 % pour rafals) » sous un prix que le prestataire tape (demande de Raphael du 08/12/2026 ;
// RM-PAIEMENTS N15). Seulement en rafals prémium : en gratuit, rafals ne prend rien, il n'y a rien à écrire.
// On donne soit le texte tapé (saisie, ex. « 105 » ou « 45,50 »), soit une somme déjà calculée (centimes).
import { computed, watch } from 'vue'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import { COMMISSION_POURCENT, apresCommission, euros, versCentimes } from '../../outils/prix'

const props = defineProps<{ saisie?: string; centimes?: number | null }>()
const { compte } = useCompte()
const { premium, chargerFormule } = useFormule()
watch(() => compte.value?.prestataire_id ?? null, (id) => chargerFormule(id), { immediate: true })

const montant = computed(() => (props.saisie !== undefined ? versCentimes(props.saisie) : (props.centimes ?? null)))
</script>

<template>
  <p v-if="premium && montant && montant > 0" class="text-[13px] text-texte-doux">
    Vous recevrez <b class="text-texte">{{ euros(apresCommission(montant)) }}</b> ({{ COMMISSION_POURCENT }} % pour rafals)
  </p>
</template>
