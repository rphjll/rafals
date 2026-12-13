<script setup lang="ts">
// Mon compte › Mes paiements par carte (.doc/ihm/RM-COMPTE-IHM.md ; RM-PAIEMENTS.md, lot 5.2) : ce que le client a payé
// par carte, et ses remboursements. Sans paiement par carte : la carte ne s'affiche pas.
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { appelerServeur } from '../../api'
import { aParis, jourCourt } from '../../outils/agenda'
import { type PaiementVisible, montant } from '../../outils/paiements'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppSection from '../ui/AppSection.vue'

// « dansOnglet » : Porte-monnaie › Paiements (26/11/2026) : toujours affichée (« Aucun paiement… »), sans le bouton des factures
const props = defineProps<{ dansOnglet?: boolean }>()
const routeur = useRouter()
const paiements = ref<PaiementVisible[]>([])
onMounted(async () => {
  // Une page de paiement fermée sans payer n'a rien coûté : elle n'est pas listée
  paiements.value = (await appelerServeur<PaiementVisible[]>('/api/moi/paiements')).filter((p) => p.paye_le)
})
const date = (iso: string) => jourCourt(aParis(iso).jour)
</script>

<template>
  <AppSection v-if="paiements.length || props.dansOnglet" titre="Mes paiements par carte">
    <p v-if="!paiements.length" class="text-texte-doux">Aucun paiement par carte pour l'instant.</p>
    <div v-else class="overflow-x-auto">
      <table class="tableau">
        <thead>
          <tr>
            <th>Rendez-vous</th>
            <th>Payé le</th>
            <th class="droite">Montant</th>
            <th>Remboursement</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in paiements" :key="p.id">
            <td>
              {{ p.titre }} · {{ p.avec }}<br />
              <span class="text-[13px] text-texte-doux">{{ date(p.debut) }}</span>
            </td>
            <td data-nom="Payé le">{{ p.paye_le ? date(p.paye_le) : '—' }}</td>
            <td class="droite" data-nom="Montant">{{ montant(p.montant_centimes) }}</td>
            <td data-nom="Remboursement" :class="{ 'vide-tel': !p.rembourse_le }">
              <AppBadge v-if="p.rembourse_le" etat="ok">{{ montant(p.rembourse_centimes ?? 0) }} le {{ date(p.rembourse_le).slice(0, 5) }}</AppBadge>
              <template v-else>—</template>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-if="!props.dansOnglet"><AppBouton variante="secondaire" @click="routeur.push('/devis?onglet=factures')">Voir mes factures</AppBouton></div>
  </AppSection>
</template>
