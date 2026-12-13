<script setup lang="ts">
// Administration › Promotions (lot 18.4, 11/12/2026 ; .doc/ihm/RM-ADMINISTRATION-IHM.md ; RM-PROMOTIONS.md § 3.6) :
// toutes les réductions en cours des prestataires. L'administrateur peut arrêter une réduction trompeuse (ex. prix de
// l'heure gonflé juste avant « −50 % ») avec un motif ; le prestataire est prévenu.
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { formaterDate } from '../../outils/dates'
import { euros } from '../../outils/prix'
import { type Reduction, texteUtilisations } from '../../outils/promotions'
import FenetreTexte, { type DemandeTexte } from '../FenetreTexte.vue'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppSection from '../ui/AppSection.vue'

interface ReductionAdministree extends Reduction {
  prestataire_id: number
  prestataire: string
  prix_heure_centimes: number | null
}

const liste = ref<ReductionAdministree[]>([])
const erreur = ref('')
async function charger() {
  try {
    liste.value = await appelerServeur<ReductionAdministree[]>('/api/admin/promotions')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(charger)

const aArreter = ref<DemandeTexte | null>(null)
function arreter(r: ReductionAdministree) {
  aArreter.value = {
    titre: `Arrêter la réduction de ${r.prestataire}`,
    explication: `${r.metier} · ${r.texte}. Elle disparaît tout de suite ; les réservations déjà faites gardent leur prix. Le prestataire reçoit le motif.`,
    etiquette: 'Motif',
    aide: 'Ex. « Prix de l’heure augmenté juste avant la réduction : réduction trompeuse. »',
    chemin: `/api/admin/promotions/${r.id}/arreter`,
    cle: 'motif',
    bouton: 'Arrêter la réduction',
    danger: true,
    reussite: 'Réduction arrêtée ; le prestataire est prévenu.',
  }
}
</script>

<template>
  <div class="flex flex-col gap-4">
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <AppSection v-if="!liste.length"><p class="text-texte-doux">Aucune réduction en cours.</p></AppSection>
    <AppSection v-for="r in liste" :key="r.id" :titre="`${r.prestataire} · ${r.metier}`">
      <dl class="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-[14px]">
        <dt class="text-texte-doux">Réduction</dt>
        <dd><b>{{ r.texte }}</b><template v-if="!r.commencee"> (commence le {{ formaterDate(r.debut_le ?? '') }})</template></dd>
        <dt class="text-texte-doux">Prix de l’heure</dt>
        <dd>{{ r.prix_heure_centimes ? euros(r.prix_heure_centimes) : 'pas de prix' }}</dd>
        <dt class="text-texte-doux">Utilisée</dt>
        <dd>{{ texteUtilisations(r) }}</dd>
      </dl>
      <div class="flex flex-wrap gap-2">
        <RouterLink class="btn btn-2 btn-petit" :to="`/prestataires/${r.prestataire_id}`">Voir sa page</RouterLink>
        <AppBouton variante="secondaire" @click="arreter(r)">Arrêter…</AppBouton>
      </div>
    </AppSection>
    <FenetreTexte :demande="aArreter" @fermer="aArreter = null" @fait="(aArreter = null), charger()" />
  </div>
</template>
