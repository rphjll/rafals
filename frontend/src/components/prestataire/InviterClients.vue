<script setup lang="ts">
// « Invitez vos clients » (demande de Raphael du 11/12/2026 ; .doc/ihm/RM-PROFIL-IHM.md ; RM-PRESTATAIRES.md,
// « Inviter ses clients ») : le prestataire envoie sa page à ses clients habituels, par WhatsApp, SMS, e-mail ou
// en copiant le lien. Gratuit pour tous. Rien n'est enregistré : c'est son propre téléphone qui envoie.
// Ex. Léa, coiffeuse, envoie à ses 40 clientes : « Bonjour, vous pouvez maintenant réserver vos rendez-vous avec moi
// sur rafals… https://rafals.fr/prestataires/12?invitation=1 — Léa ».
import { computed } from 'vue'
import { useMessage } from '../../composables/useMessage'
import { messageInvitation } from '../../outils/prestataires'
import AppEncart from '../ui/AppEncart.vue'
import AppIcone from '../ui/AppIcone.vue'

const props = defineProps<{ prestataireId: number; prenom: string }>()
const { afficherMessage } = useMessage()

// ?invitation=1 : la page publique accueille le client invité par son nom (PrestatairePage)
const lien = computed(() => `${window.location.origin}/prestataires/${props.prestataireId}?invitation=1`)
// Tant que rafals tourne sur un seul ordinateur (« localhost »), ce lien ne s'ouvre pas chez les clients : on le dit
const pasEnLigne = ['localhost', '127.0.0.1'].includes(window.location.hostname)
const message = computed(() => messageInvitation(props.prenom, lien.value))
const sujet = computed(() => `${props.prenom} est sur rafals`)
const code = encodeURIComponent
const partagePossible = typeof navigator !== 'undefined' && typeof navigator.share === 'function'

async function partager() {
  try {
    await navigator.share({ title: sujet.value, text: message.value })
  } catch {
    // fenêtre du téléphone fermée sans rien choisir : rien à faire
  }
}

async function copier() {
  try {
    await navigator.clipboard.writeText(lien.value)
    afficherMessage('Lien copié : collez-le dans un message à vos clients.')
  } catch {
    afficherMessage(`Copie impossible ici. Votre lien : ${lien.value}`, 'erreur')
  }
}
</script>

<template>
  <AppEncart titre="Invitez vos clients">
    <p>
      Envoyez votre page à vos clients habituels : ils réservent avec vous sur rafals et laissent un avis après le
      rendez-vous. Plus vous avez d’avis, plus les nouveaux clients vous choisissent.
    </p>
    <p class="doux petit whitespace-pre-line rounded-[12px] bg-surface p-3">{{ messageInvitation(prenom, '[lien vers votre page]') }}</p>
    <p v-if="pasEnLigne" class="petit text-attente">rafals n’est pas encore en ligne : ce lien ne s’ouvre que sur cet ordinateur.</p>
    <div class="flex flex-wrap gap-2">
      <button v-if="partagePossible" type="button" class="btn btn-1" @click="partager"><AppIcone nom="envoyer" />Partager</button>
      <a class="btn" :class="partagePossible ? 'btn-2' : 'btn-1'" :href="`https://wa.me/?text=${code(message)}`" target="_blank" rel="noopener">WhatsApp</a>
      <a class="btn btn-2" :href="`sms:?&body=${code(message)}`"><AppIcone nom="telephone" />SMS</a>
      <a class="btn btn-2" :href="`mailto:?subject=${code(sujet)}&body=${code(message)}`"><AppIcone nom="mail" />E-mail</a>
      <button type="button" class="btn btn-2" @click="copier">Copier le lien</button>
    </div>
  </AppEncart>
</template>
