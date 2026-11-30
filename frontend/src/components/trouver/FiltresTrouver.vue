<script setup lang="ts">
// Pastilles des services et petits menus de filtres de « Trouver » (cahier des charges du 26/11/2026, § 2) :
// Distance, Type, Note minimale, Disponible, Tri ; puis les étiquettes des filtres actifs (× pour en retirer un) et
// « Tout effacer ». Un seul menu ouvert à la fois ; un clic ailleurs ou Échap le ferme.
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import {
  DISPOS, DISTANCES, type Dossier, type Filtres, NOTES, TRIS, TYPES, etiquettesActives,
} from '../../outils/trouver'
import AppPicto from '../ui/AppPicto.vue'

const props = defineProps<{ filtres: Filtres; dossiers: Dossier[] }>()
const emit = defineEmits<{ changer: [modifs: Partial<Filtres>]; effacer: [] }>()

type Menu = 'dist' | 'type' | 'note' | 'dispo' | 'tri'
const ouvert = ref<Menu | null>(null)
const zone = ref<HTMLElement | null>(null)
const etiquettes = computed(() => etiquettesActives(props.filtres, props.dossiers))

const MENUS = computed(() => [
  { cle: 'dist' as Menu, titre: 'Distance', valeur: props.filtres.dist ? `${props.filtres.dist} km` : '',
    choix: [{ valeur: 0, texte: 'Toutes' }, ...DISTANCES.map((d) => ({ valeur: d, texte: `${d} km` }))] },
  { cle: 'type' as Menu, titre: 'Type', valeur: TYPES.find((t) => t.valeur === props.filtres.type && t.valeur)?.texte ?? '',
    choix: TYPES.map((t) => ({ valeur: t.valeur, texte: t.texte })) },
  { cle: 'note' as Menu, titre: 'Note', valeur: props.filtres.note ? `${props.filtres.note.toLocaleString('fr-FR')} ★ +` : '',
    choix: [{ valeur: 0, texte: 'Toutes' }, ...NOTES.map((n) => ({ valeur: n, texte: `${n.toLocaleString('fr-FR')} ★ et plus` }))] },
  { cle: 'dispo' as Menu, titre: 'Disponible', valeur: DISPOS.find((d) => d.valeur === props.filtres.dispo && d.valeur)?.texte ?? '',
    choix: DISPOS.map((d) => ({ valeur: d.valeur, texte: d.texte })) },
  { cle: 'tri' as Menu, titre: 'Tri', valeur: TRIS.find((t) => t.valeur === props.filtres.tri)!.texte,
    choix: TRIS.map((t) => ({ valeur: t.valeur, texte: t.texte })) },
])

function choisir(cle: Menu, valeur: string | number) {
  emit('changer', { [cle]: valeur } as Partial<Filtres>)
  ouvert.value = null
}

function retirer(cle: keyof Filtres) {
  const vides: Partial<Filtres> = { cat: '', dist: 0, type: '', note: 0, dispo: '', tri: 'proche', q: '' }
  emit('changer', { [cle]: vides[cle] } as Partial<Filtres>)
}

function dehors(e: Event) {
  if (ouvert.value && zone.value && !zone.value.contains(e.target as Node)) ouvert.value = null
}
function echap(e: KeyboardEvent) {
  if (e.key === 'Escape' && ouvert.value) ouvert.value = null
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
  <div class="tp-filtres">
    <!-- Services : défilent de côté ; la pastille choisie en vert clair -->
    <div class="tp-pastilles" role="group" aria-label="Services">
      <button type="button" class="chip" :class="{ on: !filtres.cat }" :aria-pressed="!filtres.cat" @click="emit('changer', { cat: '' })">
        <AppPicto code="tous" :taille="16" />Tous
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

    <!-- Petits menus -->
    <div ref="zone" class="tp-menus">
      <div v-for="m in MENUS" :key="m.cle" class="tp-menu">
        <button
          type="button"
          class="tp-menu-btn"
          :class="{ actif: m.valeur && (m.cle !== 'tri' || filtres.tri !== 'proche'), ouvert: ouvert === m.cle }"
          :aria-expanded="ouvert === m.cle"
          aria-haspopup="listbox"
          @click="ouvert = ouvert === m.cle ? null : m.cle"
        >
          {{ m.titre }}<template v-if="m.valeur && m.cle !== 'tri'"> : {{ m.valeur }}</template><template v-else-if="m.cle === 'tri'"> : {{ m.valeur.toLowerCase() }}</template>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" /></svg>
        </button>
        <Transition name="tp-deroule">
          <ul v-if="ouvert === m.cle" class="tp-menu-liste" role="listbox" :aria-label="m.titre">
            <li v-for="c in m.choix" :key="String(c.valeur)">
              <button
                type="button"
                role="option"
                :aria-selected="filtres[m.cle] === c.valeur"
                :class="{ on: filtres[m.cle] === c.valeur }"
                @click="choisir(m.cle, c.valeur)"
              >
                {{ c.texte }}
              </button>
            </li>
          </ul>
        </Transition>
      </div>
    </div>

    <!-- Filtres actifs -->
    <TransitionGroup v-if="etiquettes.length" tag="div" name="tp-etiquette" class="tp-etiquettes">
      <button v-for="e in etiquettes" :key="e.cle" type="button" class="tp-etiquette" :aria-label="`Retirer le filtre ${e.texte}`" @click="retirer(e.cle)">
        {{ e.texte }}<span aria-hidden="true">×</span>
      </button>
      <button key="tout" type="button" class="lien" @click="emit('effacer')">Tout effacer</button>
    </TransitionGroup>
  </div>
</template>
