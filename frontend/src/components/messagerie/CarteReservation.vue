<script setup lang="ts">
// Une réservation directe ([Réserver]) dans le fil d'une conversation (demande de Raphael du 11/12/2026 ;
// .doc/ihm/RM-MESSAGES-IHM.md ; RM-RESERVATION-DIRECTE). Ex. « Réservation de Marion · Ménage · mardi 01/12 à 14 h ·
// 2 h · chez le client · 110,00 € ». Sur demande : le prestataire [Accepter] / [Proposer un autre prix…] / [Refuser] ;
// le client attend sa réponse.
import { computed, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { prix, quandEtOu, type Fuseau, type ReservationDuFil } from '../../outils/messagerie'
import AppHeureAutre from '../ui/AppHeureAutre.vue'
import { badgeRendezVous, momentCourt } from '../../outils/rendez_vous'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'

// fuseauAutre : l'heure de la personne en face, montrée sous la mienne si elle diffère (lot 18.5)
const props = defineProps<{ reservation: ReservationDuFil; cote: 'client' | 'prestataire'; avec: string; fuseauAutre?: Fuseau }>()
// autrePrix : le prestataire répond par sa propre proposition (la page ouvre « Faire une proposition », 11/12/2026)
const emit = defineEmits<{ change: []; autrePrix: [reservation: ReservationDuFil] }>()
const { afficherMessage } = useMessage()

const enAttente = computed(() => props.reservation.statut === 'en_attente')
const badge = computed(() => badgeRendezVous({ ...props.reservation, absence: null }))
const paiement = computed(() => (props.reservation.mode_paiement === 'carte' ? 'carte, déjà payé' : 'espèces, le jour même'))
const erreur = ref('')
const occupe = ref(false)
const fenetreRefus = ref(false)
const motif = ref('')

async function repondre(action: 'accepter' | 'refuser') {
  erreur.value = ''
  occupe.value = true
  try {
    await appelerServeur(`/api/moi/prestataire/rendez-vous/${props.reservation.id}/${action}`, action === 'refuser' ? { motif: motif.value } : {})
    fenetreRefus.value = false
    afficherMessage(action === 'accepter' ? `Réservation acceptée : ${props.avec} est prévenu.` : `Réservation refusée : ${props.avec} est prévenu.`)
    emit('change')
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    occupe.value = false
  }
}
</script>

<template>
  <div class="flex flex-col gap-2 rounded-carte p-4" :class="enAttente ? 'bg-teinte-vert text-teinte-vert-texte' : 'bg-fond opacity-80'">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <span class="text-[13px] font-bold"><AppIcone nom="agenda" class="i-t" /> {{ cote === 'client' ? 'Votre réservation' : `Réservation de ${avec}` }} · {{ reservation.titre }}</span>
      <AppBadge :etat="badge.etat">{{ badge.texte }}</AppBadge>
    </div>
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-col">
        <b class="text-[17px]">{{ quandEtOu(reservation, cote) }}</b>
        <AppHeureAutre :iso="reservation.debut" :fuseau="fuseauAutre" :avec="avec" />
      </div>
      <b v-if="reservation.prix_centimes" class="rounded-full bg-primaire px-4 py-1 text-xl whitespace-nowrap text-primaire-texte tabular-nums">{{ prix(reservation.prix_centimes) }}</b>
    </div>
    <span class="text-[13px]">Paiement : {{ paiement }}</span>
    <span v-if="reservation.motif" class="text-[13px]">Motif : « {{ reservation.motif }} »</span>

    <template v-if="enAttente">
      <div v-if="cote === 'prestataire'" class="flex flex-wrap gap-2">
        <AppBouton :occupe="occupe" @click="repondre('accepter')">Accepter</AppBouton>
        <AppBouton variante="secondaire" @click="emit('autrePrix', reservation)">Proposer un autre prix…</AppBouton>
        <AppBouton variante="secondaire" @click="fenetreRefus = true">Refuser…</AppBouton>
      </div>
      <span v-if="reservation.reponse_avant" class="text-[13px]">
        {{ cote === 'prestataire' ? 'Répondez avant le' : `En attente de la réponse de ${avec}, au plus tard le` }} {{ momentCourt(reservation.reponse_avant) }}.
      </span>
      <AppAlerte v-if="erreur && !fenetreRefus">{{ erreur }}</AppAlerte>
    </template>

    <AppFenetre :ouverte="fenetreRefus" titre="Refuser cette réservation ?" @fermer="fenetreRefus = false">
      <p>{{ avec }} est prévenu et l'horaire redevient libre. Payé par carte : remboursé en entier.</p>
      <AppChamp v-model="motif" etiquette="Motif (facultatif)" aide="Ex. « Je suis déjà pris ce jour-là. »" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <template #pied>
        <AppBouton variante="danger" :occupe="occupe" @click="repondre('refuser')">Refuser la réservation</AppBouton>
        <AppBouton variante="secondaire" @click="fenetreRefus = false">Annuler</AppBouton>
      </template>
    </AppFenetre>
  </div>
</template>
