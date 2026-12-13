<script setup lang="ts">
// Petit graphique fait main (lot 20.5) : combien de concurrents par tranche de prix de l'heure, et où est le prestataire.
// Barres vertes, tranche du prestataire en orange avec un repère « Vous ». Survol d'une barre : « 2 entre 50 et 55 €/h ».
// Aucun chiffre sous le seuil de 3 prix : ce composant n'est montré que si la zone a assez de prix.
import { computed } from 'vue'
import { euros, parHeure, tranches } from '../../outils/entreprise_concurrents'

const props = defineProps<{ prix: number[]; monPrix: number | null; metier: string }>()

const LARGEUR = 320
const HAUT_BARRES = 96 // hauteur de la plus grande barre
const HAUT = 24 // place du repère « Vous » au-dessus
const BAS = HAUT + HAUT_BARRES // ligne de base
const ECART = 2 // trait de fond entre deux barres

const liste = computed(() => tranches(props.prix, props.monPrix))
const plusGrand = computed(() => Math.max(1, ...liste.value.map((t) => t.nombre)))
const largeurTranche = computed(() => LARGEUR / Math.max(1, liste.value.length))

/** Une barre arrondie en haut (4 px), posée sur la ligne de base */
function barre(i: number, nombre: number): string {
  const x = i * largeurTranche.value + ECART / 2
  const l = largeurTranche.value - ECART
  const h = Math.max(nombre ? 6 : 0, (nombre / plusGrand.value) * HAUT_BARRES)
  if (!h) return ''
  const r = Math.min(4, l / 2, h)
  const y = BAS - h
  return `M${x},${BAS} V${y + r} Q${x},${y} ${x + r},${y} H${x + l - r} Q${x + l},${y} ${x + l},${y + r} V${BAS} Z`
}

// Le repère « Vous » à l'endroit exact de son prix
const xMoi = computed(() => {
  const t = liste.value
  if (props.monPrix === null || !t.length) return null
  const debut = t[0]!.de
  const fin = t[t.length - 1]!.a
  return ((props.monPrix - debut) / (fin - debut)) * LARGEUR
})

const description = computed(
  () =>
    `Répartition des prix de l'heure des ${props.metier.toLowerCase()}s de votre zone : ` +
    liste.value.filter((t) => t.nombre).map((t) => `${t.nombre} entre ${euros(t.de)} et ${euros(t.a)}`).join(', ') +
    (props.monPrix !== null ? `. Vous êtes à ${parHeure(props.monPrix)}.` : '.'),
)
</script>

<template>
  <figure class="graphique">
    <svg :viewBox="`0 0 ${LARGEUR} ${BAS + 22}`" role="img" :aria-label="description" preserveAspectRatio="xMidYMid meet">
      <line :x1="0" :x2="LARGEUR" :y1="BAS" :y2="BAS" class="base" />
      <g v-for="(t, i) in liste" :key="t.de" class="tranche">
        <rect :x="i * largeurTranche" :y="HAUT - 4" :width="largeurTranche" :height="HAUT_BARRES + 8" class="zone" />
        <path v-if="t.nombre" :d="barre(i, t.nombre)" :class="t.moi ? 'b-moi' : 'b-zone'" />
        <text v-if="t.nombre" :x="i * largeurTranche + largeurTranche / 2" :y="BAS - Math.max(6, (t.nombre / plusGrand) * HAUT_BARRES) - 5" class="compte">
          {{ t.nombre }}
        </text>
        <title>{{ t.nombre }} {{ t.nombre > 1 ? 'prestataires' : 'prestataire' }} entre {{ euros(t.de) }} et {{ euros(t.a) }} de l'heure{{ t.moi ? ' · votre tranche' : '' }}</title>
      </g>
      <text v-for="(t, i) in liste" :key="`e${t.de}`" :x="i * largeurTranche + 2" :y="BAS + 15" class="echelle">{{ euros(t.de) }}</text>
      <g v-if="xMoi !== null" class="repere">
        <line :x1="xMoi" :x2="xMoi" :y1="HAUT - 2" :y2="BAS" />
        <text :x="Math.min(Math.max(xMoi, 22), LARGEUR - 22)" :y="HAUT - 8">Vous</text>
      </g>
    </svg>
    <figcaption class="legende-graphique">
      <span><i class="pastille vert" />Concurrents par tranche de prix</span>
      <span v-if="monPrix !== null"><i class="pastille orange" />Votre tranche · {{ parHeure(monPrix) }}</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.graphique { margin: 0; }
svg { display: block; width: 100%; max-width: 520px; height: auto; overflow: visible; font-family: inherit; }
.base { stroke: var(--bord); stroke-width: 1; }
.zone { fill: transparent; }
.tranche:hover .zone { fill: var(--surface2); }
.b-zone { fill: var(--primaire); opacity: 0.85; }
.b-moi { fill: var(--accent); }
.tranche:hover .b-zone { opacity: 1; }
.compte { font-size: 11px; font-weight: 700; fill: var(--texte); text-anchor: middle; font-variant-numeric: tabular-nums; }
.echelle { font-size: 10px; fill: var(--texte-doux); font-variant-numeric: tabular-nums; }
.repere line { stroke: var(--accent); stroke-width: 2; stroke-dasharray: 3 3; }
.repere text { font-size: 11px; font-weight: 800; fill: var(--accent-texte); text-anchor: middle; }
.legende-graphique { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 8px; font-size: 13px; color: var(--texte-doux); }
.legende-graphique span { display: inline-flex; align-items: center; gap: 6px; }
.pastille { display: inline-block; width: 10px; height: 10px; border-radius: 3px; }
.pastille.vert { background: var(--primaire); }
.pastille.orange { background: var(--accent); }
</style>
