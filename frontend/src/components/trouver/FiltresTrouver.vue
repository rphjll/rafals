<script setup lang="ts">
// Filtres de « Trouver » (refonte du 08/12/2026, inspirée de Getaround) : à gauche un seul bouton [Filtres] (avec le
// nombre de filtres choisis, ex. « Filtres · 2 »), puis les services en pastilles qui défilent de côté.
// [Filtres] ouvre un panneau avec 4 questions simples, des réponses en boutons et un effet immédiat :
// « À quelle distance ? », « Qui ? », « Note minimale », « Disponible quand ? » ; en bas [Tout effacer] et
// [Voir les 12 prestataires] qui ferme le panneau. Un clic à côté ou Échap le ferment aussi.
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { DISPOS, DISTANCES, type Dossier, type Filtres, NOTES, TYPES } from '../../outils/trouver'
import AppPicto from '../ui/AppPicto.vue'

const props = defineProps<{ filtres: Filtres; dossiers: Dossier[]; nombre: number }>()
const emit = defineEmits<{ changer: [modifs: Partial<Filtres>]; effacer: [] }>()

const ouvert = ref(false)
const zone = ref<HTMLElement | null>(null)

// Les filtres du panneau qui ne sont pas à « peu importe »
const actifs = computed(() => [props.filtres.dist, props.filtres.type, props.filtres.note, props.filtres.dispo].filter(Boolean).length)

const QUESTIONS = computed(() => [
  {
    cle: 'dist' as const, titre: 'À quelle distance ?',
    choix: [{ valeur: 0, texte: 'Peu importe' }, ...DISTANCES.map((d) => ({ valeur: d, texte: `${d} km` }))],
  },
  {
    cle: 'type' as const, titre: 'Qui ?',
    choix: TYPES.map((t) => ({ valeur: t.valeur, texte: t.valeur ? t.texte : 'Tout le monde' })),
  },
  {
    cle: 'note' as const, titre: 'Note minimale',
    choix: [{ valeur: 0, texte: 'Peu importe' }, ...NOTES.map((n) => ({ valeur: n, texte: `${n.toLocaleString('fr-FR')} ★ et +` }))],
  },
  {
    cle: 'dispo' as const, titre: 'Disponible quand ?',
    choix: DISPOS.map((d) => ({ valeur: d.valeur, texte: d.texte })),
  },
])

function choisir(cle: 'dist' | 'type' | 'note' | 'dispo', valeur: string | number) {
  emit('changer', { [cle]: valeur } as Partial<Filtres>)
}
function effacerPanneau() {
  emit('changer', { dist: 0, type: '', note: 0, dispo: '' })
}

function dehors(e: Event) {
  if (ouvert.value && zone.value && !zone.value.contains(e.target as Node)) ouvert.value = false
}
function echap(e: KeyboardEvent) {
  if (e.key === 'Escape' && ouvert.value) ouvert.value = false
}
onMounted(() => {
  document.addEventListener('pointerdown', dehors)
  document.addEventListener('keydown', echap)
})
onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', dehors)
  document.removeEventListener('keydown', echap)
})
</script>

<template>
  <div ref="zone" class="tp-filtres">
    <div class="tp-pastilles" role="group" aria-label="Services">
      <button
        type="button"
        class="tp-btn-filtres"
        :class="{ actif: actifs, ouvert }"
        :aria-expanded="ouvert"
        aria-controls="tp-panneau-filtres"
        @click="ouvert = !ouvert"
      >
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16" /><circle cx="16" cy="6" r="2" /><circle cx="10" cy="12" r="2" /><circle cx="18" cy="18" r="2" /></svg>
        Filtres<template v-if="actifs"> · {{ actifs }}</template>
      </button>
      <span class="tp-separe" aria-hidden="true"></span>
      <button type="button" class="chip" :class="{ on: !filtres.cat }" :aria-pressed="!filtres.cat" @click="emit('changer', { cat: '' })">
        Tous les services
      </button>
      <button
        v-for="d in dossiers"
        :key="d.id"
        type="button"
        class="chip"
        :class="{ on: filtres.cat === d.code }"
        :aria-pressed="filtres.cat === d.code"
        @click="emit('changer', { cat: filtres.cat === d.code ? '' : d.code })"
      >
        <AppPicto :code="d.code" :taille="16" />{{ d.nom }}
      </button>
    </div>

    <Transition name="tp-deroule">
      <div v-if="ouvert" id="tp-panneau-filtres" class="tp-panneau-filtres" role="dialog" aria-label="Filtres">
        <fieldset v-for="q in QUESTIONS" :key="q.cle">
          <legend>{{ q.titre }}</legend>
          <div class="tp-reponses">
            <button
              v-for="c in q.choix"
              :key="String(c.valeur)"
              type="button"
              :class="{ on: filtres[q.cle] === c.valeur }"
              :aria-pressed="filtres[q.cle] === c.valeur"
              @click="choisir(q.cle, c.valeur)"
            >
              {{ c.texte }}
            </button>
          </div>
        </fieldset>
        <div class="tp-panneau-pied">
          <button type="button" class="btn btn-2" :disabled="!actifs" @click="effacerPanneau">Tout effacer</button>
          <button type="button" class="btn" @click="ouvert = false">
            Voir {{ nombre > 1 ? `les ${nombre} prestataires` : nombre === 1 ? 'le prestataire' : 'la liste' }}
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>
