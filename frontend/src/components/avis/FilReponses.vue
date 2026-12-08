<script setup lang="ts">
// Le fil des réponses sous un avis (lot 19.10, .doc/ihm/RM-AVIS-IHM.md ; RM-AVIS.md « Décisions du 03/12/2026 ») :
// tout le monde lit ; un compte connecté et vérifié répond à l'avis ou à n'importe quelle réponse, sans limite ;
// chacun modifie ou supprime les siennes. 2 réponses par niveau, puis [Afficher plus].
// Ex. sous l'avis de Thomas B. : « Karim B. · Prestataire : Bouchon sur la rocade » → « Thomas B. · Client : Merci ».
import { computed, provide, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { type ReponseAvis, REPONSES_AFFICHEES, enfantsParParent } from '../../outils/avis'
import { CLASSE_LIEN, CLE_FIL, type ContexteFil } from './fil'
import FormulaireReponse from './FormulaireReponse.vue'
import ReponseAvisAffichee from './ReponseAvisAffichee.vue'

const props = defineProps<{
  reponses: ReponseAvis[]
  /** l'adresse où écrire : /api/avis/12/reponses (avis sur un prestataire) ou /api/avis-clients/12/reponses */
  chemin: string
  /** faux pour un « Avis supprimé » : on ne répond plus qu'aux réponses déjà là */
  avisOuvert?: boolean
}>()

const route = useRoute()
const { compte } = useCompte()
const liste = ref<ReponseAvis[]>([...props.reponses])
watch(() => props.reponses, (r) => (liste.value = [...r]))
const arbre = computed(() => enfantsParParent(liste.value))
const premieres = computed(() => arbre.value.get(0) ?? [])
const montrees = ref(REPONSES_AFFICHEES)
const ecrire = ref(false)

async function envoyer(chemin: string, donnees: object) {
  liste.value = await appelerServeur<ReponseAvis[]>(chemin, donnees)
}

const contexte: ContexteFil = {
  arbre,
  monId: computed(() => compte.value?.id ?? null),
  peutEcrire: computed(() => !!compte.value?.email_verifie),
  repondre: (parentId, texte) => envoyer(props.chemin, { texte, parent_id: parentId }),
  modifier: (id, texte) => envoyer(`/api/reponses-avis/${id}/modifier`, { texte }),
  supprimer: (id) => envoyer(`/api/reponses-avis/${id}/supprimer`, {}),
}
provide(CLE_FIL, contexte)

const erreur = ref('')
async function repondreAlAvis(texte: string) {
  erreur.value = ''
  try {
    await contexte.repondre(null, texte)
    ecrire.value = false
    montrees.value = Math.max(montrees.value, premieres.value.length)
  } catch (e) {
    erreur.value = messageErreur(e) // ex. « Votre réponse contient des mots injurieux. Veuillez modifier… »
  }
}
</script>

<template>
  <div class="flex flex-col gap-2 empty:hidden">
    <ul v-if="premieres.length" class="flex flex-col gap-2">
      <ReponseAvisAffichee v-for="r in premieres.slice(0, montrees)" :key="r.id" :reponse="r" />
    </ul>
    <button v-if="premieres.length > montrees" type="button" :class="CLASSE_LIEN" @click="montrees += 10">
      Afficher plus ({{ premieres.length - montrees }})
    </button>
    <template v-if="avisOuvert !== false">
      <FormulaireReponse v-if="ecrire" :erreur="erreur" @envoyer="repondreAlAvis" @annuler="ecrire = false" />
      <template v-else-if="contexte.peutEcrire.value">
        <button type="button" :class="CLASSE_LIEN" @click="(ecrire = true), (erreur = '')">Répondre</button>
      </template>
      <RouterLink v-else-if="!compte" :class="CLASSE_LIEN" :to="`/connexion?retour=${encodeURIComponent(route.fullPath)}`">
        Connectez-vous pour répondre
      </RouterLink>
      <span v-else class="doux petit">Confirmez votre adresse e-mail pour répondre.</span>
    </template>
  </div>
</template>
