<script setup lang="ts">
// Graphique en barres fait main (SVG), une barre par mois, une ou deux parts empilées (lot 20.1, tableau de bord).
// Survol ou touche Tab sur une colonne : une bulle donne les valeurs exactes. Les barres poussent doucement à l'ouverture
// (sauf si l'appareil demande moins d'animations). Un tableau caché reprend les chiffres pour les lecteurs d'écran.
// Ex. 12 mois d'encaissements : vert = sur rafals, orange = encaissé ailleurs.
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { hautDeLAxe, type Serie } from '../../outils/entreprise_tableau'

const props = defineProps<{
  titre: string // lu par les lecteurs d'écran, ex. « Encaissé par mois »
  libelles: string[] // « janv. », « févr. »…
  libellesLongs: string[] // « janvier 2026 »… (titre de la bulle)
  series: Serie[] // la première est posée en bas
  formater: (valeur: number) => string // valeur exacte de la bulle, ex. « 1 240,00 € »
  formaterAxe: (valeur: number) => string // graduations, ex. « 1 500 € »
  hauteur?: number // en pixels, 220 par défaut ; ex. 150 pour le petit graphique de l'onglet « Clients »
}>()

const HAUT = props.hauteur ?? 220
const MARGE = { haut: 12, droite: 8, bas: 28, gauche: 56 }
const ECART = 2 // trait clair entre deux parts empilées

const boite = ref<HTMLElement | null>(null)
const largeur = ref(640)
const survol = ref<number | null>(null)
let observateur: ResizeObserver | undefined
onMounted(() => {
  if (!boite.value) return
  largeur.value = boite.value.clientWidth || 640
  observateur = new ResizeObserver(([entree]) => (largeur.value = Math.max(260, entree.contentRect.width)))
  observateur.observe(boite.value)
})
onBeforeUnmount(() => observateur?.disconnect())

const totaux = computed(() => props.libelles.map((_l, i) => props.series.reduce((s, serie) => s + Math.max(0, serie.valeurs[i] ?? 0), 0)))
const haut = computed(() => hautDeLAxe(Math.max(...totaux.value, 0)))
const zone = computed(() => ({ l: largeur.value - MARGE.gauche - MARGE.droite, h: HAUT - MARGE.haut - MARGE.bas }))
const colonne = computed(() => zone.value.l / Math.max(1, props.libelles.length))
const epaisseur = computed(() => Math.min(34, colonne.value * 0.6))
const graduations = computed(() => [0, 0.25, 0.5, 0.75, 1].map((p) => ({ valeur: haut.value * p, y: MARGE.haut + zone.value.h * (1 - p) })))
// Sur un petit écran, un mois sur deux est écrit sous l'axe
const pasLibelles = computed(() => (colonne.value < 34 ? 2 : 1))

function y(valeur: number): number {
  return MARGE.haut + zone.value.h * (1 - valeur / haut.value)
}

/** Les parts empilées d'une colonne ; seul le haut de la dernière part est arrondi (4 px). */
const barres = computed(() =>
  props.libelles.map((_l, i) => {
    const x = MARGE.gauche + colonne.value * i + (colonne.value - epaisseur.value) / 2
    let cumul = 0
    const parts = props.series
      .map((serie) => ({ serie, valeur: Math.max(0, serie.valeurs[i] ?? 0) }))
      .filter((p) => p.valeur > 0)
      .map((p, rang, toutes) => {
        const bas = y(cumul)
        cumul += p.valeur
        const sommet = y(cumul)
        const hauteur = Math.max(0, bas - sommet - (rang < toutes.length - 1 ? ECART : 0))
        return { cle: p.serie.cle, couleur: p.serie.couleur, chemin: rectangle(x, bas - hauteur, epaisseur.value, hauteur, rang === toutes.length - 1) }
      })
    return { x, parts }
  }),
)

function rectangle(x: number, haut: number, l: number, h: number, arrondi: boolean): string {
  const r = arrondi ? Math.min(4, h, l / 2) : 0
  return `M${x},${haut + h} V${haut + r} Q${x},${haut} ${x + r},${haut} H${x + l - r} Q${x + l},${haut} ${x + l},${haut + r} V${haut + h} Z`
}

const bulle = computed(() => {
  if (survol.value === null) return null
  const i = survol.value
  const centre = MARGE.gauche + colonne.value * (i + 0.5)
  return {
    titre: props.libellesLongs[i],
    lignes: props.series.map((s) => ({ cle: s.cle, nom: s.nom, couleur: s.couleur, texte: props.formater(s.valeurs[i] ?? 0) })),
    total: props.series.length > 1 ? props.formater(totaux.value[i]) : null,
    gauche: Math.min(Math.max(centre, 90), largeur.value - 90),
  }
})
</script>

<template>
  <div ref="boite" class="gb" @mouseleave="survol = null">
    <svg :width="largeur" :height="HAUT" role="img" :aria-label="titre">
      <g class="gb-grille">
        <template v-for="g in graduations" :key="g.valeur">
          <line :x1="MARGE.gauche" :x2="largeur - MARGE.droite" :y1="g.y" :y2="g.y" :class="{ 'gb-zero': g.valeur === 0 }" />
          <text :x="MARGE.gauche - 8" :y="g.y + 4" text-anchor="end">{{ formaterAxe(g.valeur) }}</text>
        </template>
      </g>
      <rect
        v-if="survol !== null"
        class="gb-bande"
        :x="MARGE.gauche + colonne * survol + 2"
        :y="MARGE.haut"
        :width="colonne - 4"
        :height="zone.h"
        rx="8"
      />
      <g v-for="(b, i) in barres" :key="libelles[i]" class="gb-colonne" :style="{ animationDelay: `${i * 35}ms` }">
        <path v-for="p in b.parts" :key="p.cle" :d="p.chemin" :fill="p.couleur" :class="{ 'gb-pale': survol !== null && survol !== i }" />
      </g>
      <text
        v-for="(l, i) in libelles"
        v-show="i % pasLibelles === (libelles.length - 1) % pasLibelles"
        :key="`l${i}`"
        class="gb-mois"
        :class="{ 'gb-mois-fort': i === libelles.length - 1 || survol === i }"
        :x="MARGE.gauche + colonne * (i + 0.5)"
        :y="HAUT - 8"
        text-anchor="middle"
      >
        {{ l }}
      </text>
      <!-- Zones de survol plus larges que les barres : toute la colonne -->
      <rect
        v-for="(_l, i) in libelles"
        :key="`z${i}`"
        class="gb-zone"
        :x="MARGE.gauche + colonne * i"
        :y="MARGE.haut"
        :width="colonne"
        :height="zone.h + MARGE.bas"
        tabindex="0"
        :aria-label="`${libellesLongs[i]} : ${series.map((s) => `${s.nom} ${formater(s.valeurs[i] ?? 0)}`).join(', ')}`"
        @mouseenter="survol = i"
        @focus="survol = i"
        @blur="survol = null"
        @touchstart.passive="survol = i"
      />
    </svg>
    <div v-if="bulle" class="gb-bulle" :style="{ left: `${bulle.gauche}px` }" aria-hidden="true">
      <b>{{ bulle.titre }}</b>
      <span v-for="l in bulle.lignes" :key="l.cle" class="gb-ligne">
        <i :style="{ background: l.couleur }" />{{ l.nom }}<strong>{{ l.texte }}</strong>
      </span>
      <span v-if="bulle.total" class="gb-ligne gb-total">Total<strong>{{ bulle.total }}</strong></span>
    </div>
    <div class="sr-only"><table>
      <caption>{{ titre }}</caption>
      <thead>
        <tr><th>Mois</th><th v-for="s in series" :key="s.cle">{{ s.nom }}</th></tr>
      </thead>
      <tbody>
        <tr v-for="(l, i) in libellesLongs" :key="l"><td>{{ l }}</td><td v-for="s in series" :key="s.cle">{{ formater(s.valeurs[i] ?? 0) }}</td></tr>
      </tbody>
    </table></div>
  </div>
</template>

<style scoped>
.gb { position: relative; width: 100%; }
.gb svg { display: block; overflow: visible; }
.gb-grille line { stroke: var(--bord); stroke-width: 1; stroke-dasharray: 3 4; }
.gb-grille line.gb-zero { stroke-dasharray: none; }
.gb-grille text, .gb-mois { fill: var(--texte-doux); font-size: 12px; font-variant-numeric: tabular-nums; }
.gb-mois-fort { fill: var(--texte); font-weight: 700; }
.gb-bande { fill: var(--surface2); }
.gb-colonne { transform-box: fill-box; transform-origin: bottom; animation: gb-pousse 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) both; }
.gb-colonne path { transition: opacity 0.15s; }
.gb-pale { opacity: 0.45; }
.gb-zone { fill: transparent; cursor: pointer; outline: none; }
.gb-bulle {
  position: absolute; top: -6px; transform: translate(-50%, -100%); pointer-events: none; z-index: 2;
  display: flex; flex-direction: column; gap: 4px; min-width: 170px; padding: 10px 12px;
  background: var(--surface); border: 1px solid var(--bord); border-radius: 12px; box-shadow: var(--ombre-carte); font-size: 13px;
}
.gb-bulle b { font-weight: 700; }
.gb-ligne { display: flex; align-items: center; gap: 8px; color: var(--texte-doux); }
.gb-ligne i { width: 10px; height: 10px; border-radius: 3px; flex: none; }
.gb-ligne strong { margin-left: auto; color: var(--texte); font-variant-numeric: tabular-nums; }
.gb-total { border-top: 1px solid var(--bord); padding-top: 4px; }
@keyframes gb-pousse { from { transform: scaleY(0); } to { transform: scaleY(1); } }
@media (prefers-reduced-motion: reduce) { .gb-colonne { animation: none; } }
</style>
