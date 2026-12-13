<script setup lang="ts">
// Le comparatif d'un métier (lot 20.5) : 4 chiffres, une phrase, le petit graphique des prix, le conseil, puis les
// concurrents les plus proches (lien vers leur page publique). Sous 3 prix ou 3 notes : « — », jamais une moyenne
// qui dévoilerait une personne. Règles : RM-ENTREPRISE-CONCURRENTS.md
import { computed } from 'vue'
import { kilometres } from '../../outils/trouver'
import { note, parHeure, place, resume, type ComparatifVisible } from '../../outils/entreprise_concurrents'
import { pluriel } from '../../outils/recherche'
import AvatarPrestataire from '../prestataire/AvatarPrestataire.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppChiffre from '../ui/AppChiffre.vue'
import AppIcone from '../ui/AppIcone.vue'
import ConcurrentGraphiquePrix from './ConcurrentGraphiquePrix.vue'

const props = defineProps<{ comparatif: ComparatifVisible; rayon: number; ville: string; seuil: number }>()
const c = computed(() => props.comparatif)

const chiffres = computed(() => [
  {
    titre: 'Concurrents',
    valeur: String(c.value.nombre_concurrents),
    detail: c.value.immediats ? `dont ${c.value.immediats} en réservation immédiate` : `à moins de ${props.rayon} km`,
  },
  {
    titre: 'Prix de l’heure',
    valeur: c.value.prix ? `${parHeure(c.value.prix.plus_bas).replace('/h', '')} à ${parHeure(c.value.prix.plus_haut)}` : '—',
    detail: c.value.prix ? `${c.value.nombre_avec_prix} prix affichés` : `moins de ${props.seuil} prix affichés`,
  },
  {
    titre: 'Prix du milieu',
    valeur: c.value.prix ? parHeure(c.value.prix.median) : '—',
    detail: c.value.prix ? 'la moitié demandent moins' : 'pas assez de prix',
  },
  {
    titre: 'Note moyenne',
    valeur: c.value.note_moyenne !== null ? `${note(c.value.note_moyenne)} ★` : '—',
    detail: c.value.note_moyenne !== null ? `${pluriel(c.value.nombre_notes, 'concurrent')} noté${c.value.nombre_notes > 1 ? 's' : ''}` : `moins de ${props.seuil} concurrents notés`,
  },
])
const phrase = computed(() => resume(c.value, props.rayon))
const maPlace = computed(() => place(c.value))
const autres = computed(() => c.value.nombre_concurrents - c.value.concurrents.length)
</script>

<template>
  <section class="carte p-[18px] metier">
    <header class="tete-metier">
      <div>
        <h3>{{ c.metier }}</h3>
        <p class="doux">
          {{ c.nombre_concurrents ? pluriel(c.nombre_concurrents, 'autre prestataire') : 'Aucun autre prestataire' }} sur rafals à moins de
          {{ rayon }} km de {{ ville }}
        </p>
      </div>
      <AppBadge v-if="c.principal" etat="ok">Métier principal</AppBadge>
    </header>

    <template v-if="c.nombre_concurrents">
      <div class="chiffres">
        <AppChiffre v-for="ch in chiffres" :key="ch.titre" :titre="ch.titre" :valeur="ch.valeur" :detail="ch.detail" />
      </div>

      <div v-if="c.prix" class="prix">
        <p class="phrase">{{ phrase }}<span v-if="maPlace" class="doux"> {{ maPlace }}.</span></p>
        <ConcurrentGraphiquePrix :prix="c.prix.tous" :mon-prix="c.mon_prix_centimes" :metier="c.metier" />
      </div>
    </template>

    <p class="bandeau conseil" :class="c.prix ? 'b-ok' : 'b-neutre'"><AppIcone nom="idee" />{{ c.conseil }}</p>

    <div v-if="c.concurrents.length" class="section">
      <h4 class="sous-titre">Les plus proches</h4>
      <div class="liste">
        <RouterLink v-for="x in c.concurrents" :key="x.prestataire_id" class="ligne" :to="`/prestataires/${x.prestataire_id}`">
          <AvatarPrestataire :id="x.prestataire_id" :nom="x.nom_affiche" :a-une-photo="x.a_une_photo" taille="mini" />
          <div class="txt">
            <b>{{ x.nom_affiche }}</b>
            <span>
              {{ x.ville }} · {{ kilometres(x.distance_km) }} ·
              {{ x.nombre_avis && x.note !== null ? `${note(x.note)} ★ (${x.nombre_avis})` : 'Nouveau' }}
            </span>
          </div>
          <div class="fin">
            <span v-if="x.reservation_immediate" class="puce p-accent" title="Réservation immédiate" aria-label="Réservation immédiate"><AppIcone nom="eclair" class="size-4" /></span>
            <span class="prix-ligne">{{ x.prix_centimes !== null ? parHeure(x.prix_centimes) : 'Prix non affiché' }}</span>
            <span aria-hidden="true">›</span>
          </div>
        </RouterLink>
      </div>
      <p v-if="autres > 0" class="doux petit">et {{ pluriel(autres, 'autre') }} plus loin, à voir dans « Trouver ».</p>
    </div>
  </section>
</template>

<style scoped>
.metier { display: flex; flex-direction: column; gap: 16px; }
.tete-metier { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
.tete-metier h3 { font-family: var(--police-titre); font-size: 20px; font-weight: 800; }
.doux { color: var(--texte-doux); }
.petit { font-size: 13.5px; }
.chiffres { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(150px, 100%), 1fr)); gap: 10px; }
.prix { display: flex; flex-direction: column; gap: 12px; }
.phrase { font-weight: 600; }
.conseil { margin: 0; display: flex; align-items: flex-start; gap: 10px; }
.conseil .i { flex: none; }
.sous-titre { font-weight: 700; font-size: 15px; }
.prix-ligne { color: var(--primaire); font-weight: 800; font-variant-numeric: tabular-nums; white-space: nowrap; }
</style>
