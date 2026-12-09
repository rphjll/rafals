<script setup lang="ts">
// Une barre coupée en parts (lot 20.1) : ex. les devis des 12 derniers mois, acceptés / en attente / refusés / sans suite.
// Survol ou Tab sur une part : sa valeur et sa part en %. La légende sous la barre redit chaque nom et chaque nombre :
// la couleur n'est jamais la seule façon de lire.
import { computed, ref } from 'vue'

const props = defineProps<{
  titre: string
  parts: { cle: string; nom: string; couleur: string; valeur: number }[]
}>()

const survol = ref<string | null>(null)
const total = computed(() => props.parts.reduce((s, p) => s + p.valeur, 0))
const visibles = computed(() => props.parts.filter((p) => p.valeur > 0))
function pourCent(valeur: number): number {
  return total.value ? Math.round((valeur * 100) / total.value) : 0
}
</script>

<template>
  <div class="gr">
    <div class="gr-barre" role="img" :aria-label="`${titre} : ${parts.map((p) => `${p.nom} ${p.valeur}`).join(', ')}`" @mouseleave="survol = null">
      <div
        v-for="p in visibles"
        :key="p.cle"
        class="gr-part"
        :class="{ 'gr-pale': survol !== null && survol !== p.cle }"
        :style="{ flexGrow: p.valeur, background: p.couleur }"
        tabindex="0"
        @mouseenter="survol = p.cle"
        @focus="survol = p.cle"
        @blur="survol = null"
      >
        <span v-if="survol === p.cle" class="gr-bulle">{{ p.nom }} : <b>{{ p.valeur }}</b> ({{ pourCent(p.valeur) }} %)</span>
      </div>
    </div>
    <ul class="gr-legende">
      <li v-for="p in parts" :key="p.cle" :class="{ 'gr-pale': survol !== null && survol !== p.cle }">
        <i :style="{ background: p.couleur }" />{{ p.nom }}<b>{{ p.valeur }}</b>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.gr-barre { display: flex; gap: 2px; height: 14px; border-radius: 999px; overflow: visible; }
.gr-part { position: relative; min-width: 8px; outline: none; transition: opacity 0.15s; animation: gr-entre 0.6s ease-out both; transform-origin: left; }
.gr-part:first-child { border-radius: 999px 0 0 999px; }
.gr-part:last-child { border-radius: 0 999px 999px 0; }
.gr-part:only-child { border-radius: 999px; }
.gr-part:focus-visible { box-shadow: 0 0 0 2px var(--surface), 0 0 0 4px var(--accent); }
.gr-bulle {
  position: absolute; bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%); white-space: nowrap; z-index: 2;
  padding: 6px 10px; background: var(--surface); border: 1px solid var(--bord); border-radius: 10px; box-shadow: var(--ombre-carte); font-size: 13px;
}
.gr-legende { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px 16px; margin-top: 14px; font-size: 14px; color: var(--texte-doux); }
.gr-legende li { display: flex; align-items: center; gap: 8px; transition: opacity 0.15s; }
.gr-legende i { width: 10px; height: 10px; border-radius: 3px; flex: none; }
.gr-legende b { margin-left: auto; color: var(--texte); font-variant-numeric: tabular-nums; }
.gr-pale { opacity: 0.45; }
@keyframes gr-entre { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@media (prefers-reduced-motion: reduce) { .gr-part { animation: none; } }
</style>
