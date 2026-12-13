<script setup lang="ts">
// Un rendez-vous dans une liste (.doc/ihm/RM-RENDEZ-VOUS-IHM.md) : titre, état, plage horaire, l'autre personne
// (et son téléphone quand c'est permis), lieu, prix ; les boutons viennent de la page (slot « actions »).
import { computed } from 'vue'
import { euros } from '../../outils/prix'
import { aParis, heure, jourCourt } from '../../outils/agenda'
import { MOYENS_DIRECTS } from '../../outils/devis'
import { prixPayeClient, prixPayePrestataire } from '../../outils/paiements'
import { type RendezVousVisible, badgeRendezVous, momentCourt, plage } from '../../outils/rendez_vous'
import { formaterTelephone, lienTelephone } from '../../outils/telephone'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import PastillesComportement from '../avis/PastillesComportement.vue'

const props = defineProps<{ rdv: RendezVousVisible; libelleAutre: 'Avec' | 'Client' }>()
// « 14 h », « 9 h 30 »
const heureDebut = computed(() => heure(aParis(props.rdv.debut).heure))

// L'absence vue par chacun (RM-RENDEZ-VOUS) : « moi » = celui qui regarde
const moi = computed(() => (props.libelleAutre === 'Avec' ? 'client' : 'prestataire'))

// « 50 € · espèces », ou l'état du paiement par carte (lot 5.2)
const prix = computed(() => {
  const r = props.rdv
  if (r.paiement) return (moi.value === 'client' ? prixPayeClient : prixPayePrestataire)(r.prix_centimes, r.paiement)
  const prix = r.prix_centimes ? euros(r.prix_centimes) : '—'
  if (r.paye_direct_le && r.paye_direct_moyen) {
    const facture = r.facture_numero ? ` · facture ${r.facture_numero}` : ''
    const moyen = r.paye_direct_moyen === 'especes' ? 'en espèces' : `par ${MOYENS_DIRECTS[r.paye_direct_moyen]}`
    return `${prix} · payé ${moyen} le ${jourCourt(aParis(r.paye_direct_le).jour)}${facture}`
  }
  return `${prix} · ${r.mode_paiement === 'carte' ? 'carte' : 'espèces'}`
})
const absence = computed(() => {
  const a = props.rdv.absence
  if (!a) return null
  const visee = a.absent === moi.value
  const signalement = visee
    ? `${props.libelleAutre === 'Avec' ? props.rdv.autre.nom : 'Le client'} indique que vous n'êtes pas venu.`
    : `Vous avez signalé : ${props.rdv.autre.nom} n'est pas venu.`
  let suite = ''
  if (a.decision) suite = a.decision === 'compte' ? "Décision de rafals : l'absence compte." : "Décision de rafals : l'absence ne compte pas."
  else if (a.contestee_le) suite = `Contestée : « ${a.contestation} ». rafals va trancher.`
  else if (new Date() >= new Date(a.contestable_jusqu_au)) suite = visee ? "Le délai pour contester est passé : l'absence compte." : "Pas de contestation : l'absence compte."
  else if (visee) suite = `Si c'est faux, contestez avant le ${momentCourt(a.contestable_jusqu_au)}.`
  else suite = `Elle comptera le ${momentCourt(a.contestable_jusqu_au)}, sauf contestation.`
  return { visee, texte: `${signalement} ${suite}` }
})
</script>

<template>
  <!-- La ligne de la grande maquette : l'heure en grand à gauche, ce qu'on fait et chez qui, l'état et les boutons à droite -->
  <div class="ligne ligne-rdv">
    <span class="heure">{{ heureDebut }}</span>
    <div class="txt">
      <b>{{ rdv.titre }}<template v-if="rdv.heures"> · {{ rdv.heures }} h</template></b>
      <!-- Une information par ligne (audit du 12/12/2026) : quand, avec qui, où, combien -->
      <span class="info">{{ plage(rdv) }}</span>
      <span class="info">
        <RouterLink v-if="rdv.autre.prestataire_id" :to="`/prestataires/${rdv.autre.prestataire_id}`" class="lien">{{ rdv.autre.nom }}</RouterLink>
        <template v-else>{{ libelleAutre === 'Client' ? '' : 'avec ' }}{{ rdv.autre.nom }}</template>
        <template v-if="rdv.autre.telephone"> · <a :href="lienTelephone(rdv.autre.telephone)" class="lien">{{ formaterTelephone(rdv.autre.telephone) }}</a></template>
      </span>
      <span v-if="rdv.adresse" class="info">{{ rdv.lieu === 'chez_client' && libelleAutre === 'Avec' ? 'Chez vous : ' : '' }}{{ rdv.adresse }}</span>
      <span class="info">{{ prix }}</span>
      <span v-if="rdv.motif" class="info">Motif : « {{ rdv.motif }} »</span>
      <!-- Les qualités du client aident à décider : seulement sur une demande à accepter -->
      <PastillesComportement v-if="rdv.statut === 'en_attente'" class="mt-1" :pastilles="rdv.autre.pastilles" />
    </div>
    <span class="fin">
      <AppBadge :etat="badgeRendezVous(rdv).etat">{{ badgeRendezVous(rdv).texte }}</AppBadge>
      <slot name="actions" />
    </span>
    <AppAlerte v-if="absence" class="w-full" :etat="absence.visee ? 'attente' : 'ok'">{{ absence.texte }}</AppAlerte>
  </div>
</template>
