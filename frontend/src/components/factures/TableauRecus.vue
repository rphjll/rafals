<script setup lang="ts">
// Les reçus de paiement d'un prestataire sans SIRET (10/12/2026, Raphael : « pour un prestataire y'a pas de facture donc
// met le nom recu de payement ») : même présentation que TableauFactures. Ni numéro de facture, ni TVA : ce n'est pas une facture.
// Ex. « Promenade de chien · Paul Durand » · « payé par carte le 12/12/2026 » · 15,00 € [PDF].
import { formaterDate } from '../../outils/dates'
import { type RecuVisible, ouvrirRecu } from '../../outils/factures'
import { montant } from '../../outils/paiements'
import AppIcone from '../ui/AppIcone.vue'

defineProps<{ recus: RecuVisible[] }>()
const MOYENS: Record<string, string> = { carte: 'carte', especes: 'espèces', cheque: 'chèque', virement: 'virement' }
</script>

<template>
  <div class="liste">
    <div v-for="r in recus" :key="r.rendez_vous_id" class="ligne argent">
      <span class="ico-rond"><AppIcone nom="devis" /></span>
      <div class="txt">
        <b>{{ r.service }} · {{ r.client }}</b>
        <span>Payé par {{ MOYENS[r.moyen] ?? r.moyen }}<template v-if="r.paye_le"> le {{ formaterDate(r.paye_le) }}</template></span>
      </div>
      <span class="fin">
        <b style="color: var(--texte)" class="tabular-nums">{{ montant(r.montant_centimes) }}</b>
        <button type="button" class="btn btn-2 btn-petit" :aria-label="`Télécharger le reçu de ${r.client}`" @click="ouvrirRecu(r.rendez_vous_id)">
          <AppIcone nom="telecharger" />PDF
        </button>
      </span>
    </div>
  </div>
</template>
