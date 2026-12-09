<script setup lang="ts">
// Fenêtre d'une tâche : l'ajouter en détail ou la modifier (titre, détail, jour, heure, priorité, lien), ou la retirer.
// « tache » vide = nouvelle tâche ; « depart » pré-remplit une nouvelle tâche avec ce qui a été tapé dans l'ajout rapide.
import { computed, ref, watch } from 'vue'
import { messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import {
  ajouterTache, dansJours, lireChoix, lundiProchain, modifierTache, retirerTache,
  type ChoixDeLiens, type Priorite, type SaisieTache, type SorteLien, type Tache,
} from '../../outils/entreprise_taches'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppChoix from '../ui/AppChoix.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppSegment from '../ui/AppSegment.vue'
import AppZoneTexte from '../ui/AppZoneTexte.vue'

const props = defineProps<{ ouverte: boolean; tache: Tache | null; depart?: SaisieTache }>()
const emit = defineEmits<{ fermer: []; enregistree: [tache: Tache]; retiree: [id: number] }>()
const { afficherMessage } = useMessage()

const titre = ref('')
const detail = ref('')
const echeance = ref(dansJours(0))
const heure = ref('')
const priorite = ref<Priorite>('normale')
const sorteLien = ref<SorteLien | 'aucun'>('aucun')
const lienId = ref<number | null>(null)
const choix = ref<ChoixDeLiens | null>(null)
const erreur = ref('')
const occupe = ref(false)
const confirmerRetrait = ref(false)

const raccourcis = computed(() => [
  { texte: "Aujourd'hui", jour: dansJours(0) },
  { texte: 'Demain', jour: dansJours(1) },
  { texte: 'Lundi prochain', jour: lundiProchain() },
])

const optionsLien = computed(() => [
  { valeur: 'aucun' as const, texte: 'Aucun' },
  { valeur: 'client' as const, texte: 'Un client' },
  ...(choix.value?.prospects_disponibles ? [{ valeur: 'prospect' as const, texte: 'Un prospect' }] : []),
  { valeur: 'devis' as const, texte: 'Un devis' },
])
const listeLien = computed(() => {
  if (!choix.value || sorteLien.value === 'aucun') return []
  return { client: choix.value.clients, prospect: choix.value.prospects, devis: choix.value.devis }[sorteLien.value]
})
const listeVide = computed(() => ({
  client: "Vous n'avez pas encore de client sur rafals (un rendez-vous ou un devis avec vous).",
  prospect: "Vous n'avez pas encore de prospect : ajoutez-en dans l'onglet « Clients ».",
  devis: "Vous n'avez pas encore envoyé de devis.",
}))

// À chaque ouverture : on remplit avec la tâche (ou le départ), et on charge les listes une fois
watch(
  () => props.ouverte,
  async (ouverte) => {
    if (!ouverte) return
    const t = props.tache
    const d = props.depart
    titre.value = t?.titre ?? d?.titre ?? ''
    detail.value = t?.detail ?? ''
    echeance.value = t?.echeance ?? d?.echeance ?? dansJours(0)
    heure.value = t?.heure?.slice(0, 5) ?? ''
    priorite.value = t?.priorite ?? d?.priorite ?? 'normale'
    sorteLien.value = t?.lien_sorte ?? 'aucun'
    lienId.value = t?.lien_id ?? null
    erreur.value = ''
    confirmerRetrait.value = false
    if (!choix.value) {
      try {
        choix.value = await lireChoix()
      } catch (e) {
        erreur.value = messageErreur(e)
      }
    }
  },
  { immediate: true },
)
watch(sorteLien, (sorte, avant) => {
  if (avant !== undefined && sorte !== (props.tache?.lien_sorte ?? 'aucun')) lienId.value = null
})

// Un lien déjà posé mais absent des listes (ex. ancien client) : on le garde visible dans la liste
const optionsListe = computed(() => {
  const liste = listeLien.value
  const t = props.tache
  if (t && t.lien_sorte === sorteLien.value && t.lien_id && !liste.some((c) => c.id === t.lien_id)) {
    return [{ id: t.lien_id, texte: t.lien_texte ?? '' }, ...liste]
  }
  return liste
})

async function enregistrer() {
  erreur.value = ''
  if (!titre.value.trim()) {
    erreur.value = "Écrivez ce qu'il y a à faire."
    return
  }
  if (sorteLien.value !== 'aucun' && lienId.value === null) {
    erreur.value = 'Choisissez dans la liste, ou mettez « Aucun ».'
    return
  }
  const saisie: SaisieTache = {
    titre: titre.value,
    detail: detail.value.trim() || null,
    echeance: echeance.value,
    heure: heure.value || null,
    priorite: priorite.value,
    client_compte_id: sorteLien.value === 'client' ? lienId.value : null,
    prospect_id: sorteLien.value === 'prospect' ? lienId.value : null,
    devis_id: sorteLien.value === 'devis' ? lienId.value : null,
  }
  occupe.value = true
  try {
    const tache = props.tache ? await modifierTache(props.tache.id, saisie) : await ajouterTache(saisie)
    afficherMessage(props.tache ? 'Tâche enregistrée' : 'Tâche ajoutée')
    emit('enregistree', tache)
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    occupe.value = false
  }
}

async function retirer() {
  if (!props.tache) return
  occupe.value = true
  try {
    await retirerTache(props.tache.id)
    afficherMessage('Tâche retirée')
    emit('retiree', props.tache.id)
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    occupe.value = false
  }
}
</script>

<template>
  <AppFenetre :ouverte="ouverte" :titre="tache ? 'La tâche' : 'Nouvelle tâche'" @fermer="emit('fermer')">
    <form class="form" @submit.prevent="enregistrer">
      <AppChamp v-model="titre" etiquette="Ce qu'il y a à faire" obligatoire maxlength="120" placeholder="Ex. Rappeler Mme Dupont pour le muret" />

      <div class="champ">
        <label>Quand<span class="text-erreur" aria-hidden="true"> *</span></label>
        <div class="chips">
          <button
            v-for="r in raccourcis"
            :key="r.texte"
            type="button"
            class="chip"
            :class="{ on: echeance === r.jour }"
            @click="echeance = r.jour"
          >{{ r.texte }}</button>
        </div>
        <div class="quand">
          <input v-model="echeance" type="date" required aria-label="Le jour" />
          <input v-model="heure" type="time" aria-label="L'heure (facultative)" />
        </div>
        <small>L'heure est facultative.</small>
      </div>

      <AppChoix
        v-model="priorite"
        etiquette="Priorité"
        :options="[{ valeur: 'normale', texte: 'Normale' }, { valeur: 'urgente', texte: 'Urgente', detail: 'En haut de la liste, en rouge' }]"
      />

      <div class="flex flex-col gap-2">
        <AppSegment v-model="sorteLien" etiquette="Lier à" :options="optionsLien" en-ligne />
        <template v-if="sorteLien !== 'aucun' && choix">
          <p v-if="optionsListe.length === 0" class="doux petit">{{ listeVide[sorteLien] }}</p>
          <div v-else class="champ">
            <label :for="`lien-${sorteLien}`" class="sr-only">Lequel</label>
            <select :id="`lien-${sorteLien}`" v-model="lienId">
              <option :value="null" disabled>Choisir…</option>
              <option v-for="c in optionsListe" :key="c.id" :value="c.id">{{ c.texte }}</option>
            </select>
          </div>
        </template>
      </div>

      <AppZoneTexte v-model="detail" etiquette="Détail" :maximum="2000" aide="Facultatif : adresse, matériel, numéro à rappeler…" />

      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <AppAlerte v-if="confirmerRetrait" etat="attente">
        Retirer « {{ tache?.titre }} » pour de bon ?
        <span class="mt-2 flex gap-2">
          <AppBouton variante="danger" petit :occupe="occupe" @click="retirer">Oui, retirer la tâche</AppBouton>
          <AppBouton variante="secondaire" petit @click="confirmerRetrait = false">Non, la garder</AppBouton>
        </span>
      </AppAlerte>
    </form>
    <template #pied>
      <AppBouton :occupe="occupe" @click="enregistrer">{{ tache ? 'Enregistrer' : 'Ajouter la tâche' }}</AppBouton>
      <AppBouton variante="secondaire" @click="emit('fermer')">Fermer</AppBouton>
      <AppBouton v-if="tache && !confirmerRetrait" variante="danger" class="ml-auto" @click="confirmerRetrait = true">Retirer</AppBouton>
    </template>
  </AppFenetre>
</template>

<style scoped>
.quand { display: grid; grid-template-columns: 1fr 140px; gap: 8px; }
.quand input { min-height: 48px; border-radius: 12px; border: 1px solid var(--bord); background: var(--surface); padding: 10px 14px; color: inherit; }
@media (max-width: 420px) { .quand { grid-template-columns: 1fr; } }
</style>
