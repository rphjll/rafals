<script setup lang="ts">
// Administration › Signalements › [Lire la conversation] (lot 19.17, .doc/ihm/RM-ADMINISTRATION-IHM.md) : le fil
// entier, en clair, même les messages supprimés par leur auteur (preuve pour juger le signalement).
// Ex. « Marie Dupont · 08/12/2026 à 21 h 04 : Bonjour… » ; « rafals : Rendez-vous confirmé ».
import { ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { formaterDateHeure } from '../../outils/dates'
import AppAlerte from '../ui/AppAlerte.vue'
import AppFenetre from '../ui/AppFenetre.vue'

interface MessageAdministre {
  auteur: string
  genre: string
  texte: string
  cree_le: string
  supprime_le: string | null
}
interface ConversationAdministree {
  id: number
  client: string
  prestataire: string
  messages: MessageAdministre[]
}

const props = defineProps<{ conversationId: number | null }>()
defineEmits<{ fermer: [] }>()
const conversation = ref<ConversationAdministree | null>(null)
const erreur = ref('')

watch(() => props.conversationId, async (id) => {
  conversation.value = null
  erreur.value = ''
  if (id === null) return
  try {
    conversation.value = await appelerServeur<ConversationAdministree>(`/api/admin/conversations/${id}`)
  } catch (e) {
    erreur.value = messageErreur(e)
  }
})
</script>

<template>
  <AppFenetre :ouverte="conversationId !== null"
    :titre="conversation ? `${conversation.client} et ${conversation.prestataire}` : 'Conversation signalée'" @fermer="$emit('fermer')">
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <p v-else-if="conversation && !conversation.messages.length" class="doux">Aucun message.</p>
    <ul v-else-if="conversation" class="flex max-h-[60vh] flex-col gap-2 overflow-y-auto">
      <li v-for="(m, i) in conversation.messages" :key="i" class="rounded-[12px] bg-surface2 px-3 py-2 text-[14px]">
        <span class="doux petit"><b>{{ m.auteur }}</b> · {{ formaterDateHeure(m.cree_le) }}</span>
        <span v-if="m.supprime_le" class="doux petit italic"> · supprimé par son auteur le {{ formaterDateHeure(m.supprime_le) }}</span>
        <p class="whitespace-pre-line">{{ m.texte }}</p>
      </li>
    </ul>
  </AppFenetre>
</template>
