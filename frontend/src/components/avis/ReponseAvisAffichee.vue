<script setup lang="ts">
// Une réponse du fil sous un avis, puis ses propres réponses en retrait (lot 19.10, .doc/ihm/RM-AVIS-IHM.md).
// Sans limite de profondeur ; le retrait s'arrête au 4e niveau pour rester lisible sur un téléphone.
// Supprimée : « Réponse supprimée » à sa place, ses réponses restent.
import { computed, inject, ref } from 'vue'
import { messageErreur } from '../../api'
import { type ReponseAvis, REPONSES_AFFICHEES, libelleRole } from '../../outils/avis'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppInitiales from '../ui/AppInitiales.vue'
import { CLASSE_LIEN, CLE_FIL } from './fil'
import FormulaireReponse from './FormulaireReponse.vue'

const props = withDefaults(defineProps<{ reponse: ReponseAvis; profondeur?: number }>(), { profondeur: 0 })
const fil = inject(CLE_FIL)!
const enfants = computed(() => fil.arbre.value.get(props.reponse.id) ?? [])
const montrees = ref(REPONSES_AFFICHEES)
const mienne = computed(() => !props.reponse.supprimee && props.reponse.auteur_id === fil.monId.value)
const mode = ref<'repondre' | 'modifier' | 'supprimer' | null>(null)
const erreur = ref('')
const le = computed(() => new Date(props.reponse.cree_le).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }))

function ouvrir(quoi: typeof mode.value) {
  mode.value = quoi
  erreur.value = ''
}

async function faire(action: () => Promise<void>) {
  erreur.value = ''
  try {
    await action()
    if (mode.value === 'repondre') montrees.value = Math.max(montrees.value, enfants.value.length + 1)
    mode.value = null
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
</script>

<template>
  <li class="flex flex-col gap-1">
    <div class="rounded-[12px] bg-surface2 px-3 py-2">
      <p v-if="reponse.supprimee" class="doux petit italic">Réponse supprimée</p>
      <template v-else>
        <span class="pp-qui text-[14px]">
          <AppInitiales :nom="reponse.auteur" />
          <b>{{ reponse.auteur }}</b>
          <AppBadge v-if="reponse.role" etat="neutre">{{ libelleRole(reponse.role) }}</AppBadge>
          <span class="doux petit">{{ le }}{{ reponse.modifiee ? ' · modifiée' : '' }}</span>
        </span>
        <FormulaireReponse v-if="mode === 'modifier'" :texte="reponse.texte" :erreur="erreur" bouton="Enregistrer"
          @envoyer="(t) => faire(() => fil.modifier(reponse.id, t))" @annuler="mode = null" />
        <p v-else class="whitespace-pre-line text-[14px]">{{ reponse.texte }}</p>
      </template>
    </div>
    <div v-if="!reponse.supprimee && mode !== 'modifier'" class="flex flex-wrap gap-3 pl-3">
      <button v-if="fil.peutEcrire.value" type="button" :class="CLASSE_LIEN" @click="ouvrir('repondre')">Répondre</button>
      <template v-if="mienne">
        <button type="button" :class="CLASSE_LIEN" @click="ouvrir('modifier')">Modifier</button>
        <button type="button" :class="CLASSE_LIEN" @click="ouvrir('supprimer')">Supprimer</button>
      </template>
    </div>
    <div v-if="mode === 'supprimer'" class="flex flex-wrap items-center gap-3 pl-3 text-[14px]">
      <span>Supprimer cette réponse ? Les réponses en dessous resteront.</span>
      <button type="button" :class="CLASSE_LIEN" class="text-erreur!" @click="faire(() => fil.supprimer(reponse.id))">Oui, supprimer</button>
      <button type="button" :class="CLASSE_LIEN" @click="mode = null">Non</button>
    </div>
    <AppAlerte v-if="erreur && mode !== 'modifier' && mode !== 'repondre'">{{ erreur }}</AppAlerte>
    <div v-if="mode === 'repondre'" class="pl-3">
      <FormulaireReponse :erreur="erreur" @envoyer="(t) => faire(() => fil.repondre(reponse.id, t))" @annuler="mode = null" />
    </div>
    <ul v-if="enfants.length" class="flex flex-col gap-2" :class="profondeur < 3 ? 'ml-3 border-l-2 border-bord pl-3' : ''">
      <ReponseAvisAffichee v-for="e in enfants.slice(0, montrees)" :key="e.id" :reponse="e" :profondeur="profondeur + 1" />
      <li v-if="enfants.length > montrees">
        <button type="button" :class="CLASSE_LIEN" @click="montrees += 10">Afficher plus ({{ enfants.length - montrees }})</button>
      </li>
    </ul>
  </li>
</template>
