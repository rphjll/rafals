<script setup lang="ts">
// Administration › À traiter › Comptes suspendus (lot 19.13, .doc/ihm/RM-ADMINISTRATION-IHM.md ; RM-IA.md § 2.1) : les comptes
// suspendus par l'IA de modération, avec les textes refusés, puis la décision : lever ou confirmer.
// Ex. Marc Durand · depuis le 8 déc. 21:04 · Menace · « Je sais où tu habites » → [Lever] [Confirmer la suspension].
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { formaterDateHeure } from '../../outils/dates'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppSection from '../ui/AppSection.vue'

interface TexteRefuse {
  quoi: string
  texte: string
  grave: boolean
  cree_le: string
}
interface CompteEnAttente {
  compte_id: number
  nom: string
  email: string
  prestataire_id: number | null
  suspension_le: string
  motif: string
  textes: TexteRefuse[]
}

const emit = defineEmits<{ maj: [] }>()
const { afficherMessage } = useMessage()
const comptes = ref<CompteEnAttente[]>([])
const erreur = ref('')

async function charger() {
  try {
    comptes.value = await appelerServeur<CompteEnAttente[]>('/api/admin/suspensions')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(charger)

async function decider(c: CompteEnAttente, action: 'lever' | 'confirmer') {
  try {
    await appelerServeur(`/api/admin/suspensions/${c.compte_id}/${action}`, {})
    afficherMessage(action === 'lever'
      ? `${c.nom} peut de nouveau tout faire. Un e-mail l'a prévenu.`
      : `La suspension de ${c.nom} est confirmée. Un e-mail l'a prévenu.`)
    await charger()
    emit('maj')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}
</script>

<template>
  <div class="flex flex-col gap-4">
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <AppSection v-if="!comptes.length">
      <p class="text-texte-doux">Aucun compte à vérifier.</p>
    </AppSection>
    <AppSection v-for="c in comptes" :key="c.compte_id" :titre="c.nom">
      <template #action><AppBadge etat="attente">{{ c.motif }}</AppBadge></template>
      <p class="text-[14px] text-texte-doux">
        {{ c.email }} · en attente depuis le {{ formaterDateHeure(c.suspension_le) }}
        <template v-if="c.prestataire_id">
          · <RouterLink :to="`/prestataires/${c.prestataire_id}`" class="underline hover:text-primaire">prestataire</RouterLink>
          (retiré de la recherche, rendez-vous à venir annulés)
        </template>
      </p>
      <ul class="flex flex-col gap-2">
        <li v-for="(t, i) in c.textes" :key="i" class="rounded-rafals border border-bord p-3 text-[14px]">
          <span class="doux petit">{{ t.quoi }} · {{ formaterDateHeure(t.cree_le) }}</span>
          <AppBadge v-if="t.grave" etat="erreur" class="ml-2">menace</AppBadge>
          <p class="whitespace-pre-line">« {{ t.texte }} »</p>
        </li>
      </ul>
      <div class="flex flex-wrap gap-2">
        <AppBouton variante="secondaire" @click="decider(c, 'lever')">Lever la suspension</AppBouton>
        <AppBouton variante="danger" @click="decider(c, 'confirmer')">Confirmer la suspension</AppBouton>
      </div>
    </AppSection>
  </div>
</template>
