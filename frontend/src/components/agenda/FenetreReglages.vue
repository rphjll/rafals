<script setup lang="ts">
// Mon agenda › Calendrier › [Réglages] (.doc/ihm/RM-AGENDA-IHM.md) : les mêmes réglages pour tous les métiers.
// Audit du 14/11/2026 (accord de Raphael le 15/11) : depuis que le prestataire propose lui-même l'heure, seul le délai
// d'annulation gratuite sert encore. Les 5 autres réglages (confirmation, heures de début, pause, au plus tôt, au plus
// tard) et « chaque calendrier est indépendant » ne sont plus montrés ; leurs valeurs en base sont renvoyées telles quelles.
// Réservation directe (validée par Raphael le 26/11/2026) : le choix « ⚡ Réservation immédiate / Sur demande » revient.
// « ⚡ Immédiat » est réservé à rafals prémium (RM-PAIEMENTS N15) : en gratuit, le choix est grisé avec 🔒.
import { ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import { useMessage } from '../../composables/useMessage'
import { type AgendaVisible } from '../../outils/agenda'
import { ADRESSE_FORMULE } from '../../outils/prestataires'
import { DELAIS_ANNULATION, type ReglagesReservation } from '../../outils/rendez_vous'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppSelection from '../ui/AppSelection.vue'

const props = defineProps<{ ouverte: boolean; agenda: AgendaVisible; plusieursMetiers: boolean }>()
const emit = defineEmits<{ maj: [agenda: AgendaVisible]; fermer: [] }>()
const { afficherMessage } = useMessage()
const { compte } = useCompte()
const { premium, chargerFormule } = useFormule()

const confirmationAutomatique = ref(false) // « ⚡ Immédiat » (vrai) ou « Sur demande » (faux) pour les réservations directes
const delaiAnnulation = ref<number | null>(24)
const erreur = ref('')
const envoiEnCours = ref(false)

// À chaque ouverture : le délai enregistré
watch(
  () => props.ouverte,
  async (ouverte) => {
    if (!ouverte) return
    erreur.value = ''
    try {
      const reservations = await appelerServeur<ReglagesReservation>('/api/moi/prestataire/rendez-vous/reglages')
      await chargerFormule(compte.value?.prestataire_id ?? null)
      // En gratuit, ⚡ ne s'applique pas : on montre ce que voient les clients (« Sur demande »)
      confirmationAutomatique.value = reservations.confirmation_automatique && premium.value
      delaiAnnulation.value = reservations.annulation_delai_heures
    } catch (e) {
      erreur.value = messageErreur(e)
    }
  },
  { immediate: true },
)

async function enregistrer() {
  erreur.value = ''
  envoiEnCours.value = true
  try {
    await appelerServeur('/api/moi/prestataire/rendez-vous/reglages', {
      confirmation_automatique: confirmationAutomatique.value,
      annulation_delai_heures: delaiAnnulation.value,
    })
    emit('maj', props.agenda)
    emit('fermer')
    afficherMessage('Réglages enregistrés.')
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoiEnCours.value = false
  }
}
</script>

<template>
  <AppFenetre :ouverte="ouverte" titre="Réglages" large @fermer="emit('fermer')">
    <div class="flex flex-col gap-3.5 text-texte">
      <fieldset class="resa-reglage">
        <legend>Quand un client réserve un de vos créneaux libres</legend>
        <label :class="{ 'opacity-60': !premium }">
          <input v-model="confirmationAutomatique" type="radio" :value="true" name="confirmation" :disabled="!premium" />
          <span>
            <b>⚡ Réservation immédiate</b>
            <RouterLink v-if="!premium" :to="ADRESSE_FORMULE" class="puce p-neutre ml-2">🔒 Prémium</RouterLink>
            <br /><span class="doux petit">Le rendez-vous est confirmé tout de suite.</span>
          </span>
        </label>
        <label>
          <input v-model="confirmationAutomatique" type="radio" :value="false" name="confirmation" />
          <span><b>Sur demande</b><br /><span class="doux petit">J’accepte chaque réservation (24 h pour répondre ; l’horaire est gardé en attendant).</span></span>
        </label>
        <p class="doux petit">Les clients voient la pastille « ⚡ Immédiat » ou « Sur demande » sur votre fiche et dans « Trouver ». Ils ne peuvent réserver que si vous avez un prix de l’heure et des horaires dans votre semaine type.</p>
      </fieldset>
      <AppSelection
        v-model="delaiAnnulation"
        etiquette="Annulation gratuite par le client jusqu'à"
        obligatoire
        :options="DELAIS_ANNULATION.map((h) => ({ valeur: h, texte: `${h} h avant` }))"
      />
      <p class="-mt-2 text-[13px] text-texte-doux">
        Ex. 24 h avant : un rendez-vous samedi à 15 h s'annule sans frais jusqu'à vendredi 15 h.
      </p>
      <p class="text-[13px] text-texte-doux">
        Ces réglages valent pour tous vos métiers. Deux rendez-vous ne tombent jamais en même temps : un créneau réservé ou
        en attente n'est plus proposé aux autres clients.
      </p>
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    </div>
    <template #pied>
      <AppBouton :occupe="envoiEnCours" @click="enregistrer">Enregistrer les réglages</AppBouton>
      <AppBouton variante="secondaire" @click="emit('fermer')">Annuler</AppBouton>
    </template>
  </AppFenetre>
</template>
