<script setup lang="ts">
// [Signaler un faux diplôme] sur la fiche d'un prestataire sans SIRET (RM-METIERS-SANS-SIRET.md, 10/12/2026).
// Seul un client qui a eu un rendez-vous avec lui peut le faire, une fois ; au 3e client, le diplôme est retiré.
// Ex. « Coiffeur / Coiffeuse (diplômé) » → [Signaler un faux diplôme : Coiffeur / Coiffeuse (diplômé)].
import { ref } from 'vue'
import { messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { signalerDiplome } from '../../outils/diplomes'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'

const props = defineProps<{ diplomeId: number; metier: string; nomPrestataire: string }>()
const { afficherMessage } = useMessage()
const ouverte = ref(false)
const occupe = ref(false)
const erreur = ref('')

async function signaler() {
  occupe.value = true
  erreur.value = ''
  try {
    await signalerDiplome(props.diplomeId)
    ouverte.value = false
    afficherMessage('Merci : votre signalement est enregistré.')
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    occupe.value = false
  }
}
</script>

<template>
  <button type="button" class="lien-discret" @click="ouverte = true; erreur = ''">Signaler un faux diplôme : {{ metier }}</button>
  <AppFenetre :ouverte="ouverte" titre="Signaler un faux diplôme" @fermer="ouverte = false">
    <p>
      Vous pensez que {{ nomPrestataire }} n'a pas le diplôme de « {{ metier }} » ? Après 3 clients qui le signalent, son
      diplôme est retiré.
    </p>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <template #pied>
      <AppBouton variante="secondaire" @click="ouverte = false">Annuler</AppBouton>
      <AppBouton variante="danger" :occupe="occupe" @click="signaler">Signaler</AppBouton>
    </template>
  </AppFenetre>
</template>
