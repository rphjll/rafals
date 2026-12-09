<script setup lang="ts">
// « Mon entreprise › Clients » : petit encadré repliable au-dessus de la liste. 3 chiffres (clients en tout, nouveaux ce
// mois-ci, fidèles) et un graphique 12 mois : nouveaux clients (vert) et clients déjà venus qui reviennent (orange).
// Replié ou ouvert : retenu sur cet appareil. Caché tant qu'il n'y a aucun client rafals (la liste dit déjà quoi faire).
// Règles : RM-ENTREPRISE-PROSPECTS.md § « Évolution des clients » ; adresse : GET /api/moi/entreprise/clients/evolution.
import { computed, onMounted, ref, watch } from 'vue'
import { appelerServeur } from '../../api'
import { ADRESSE_EVOLUTION_CLIENTS, type EvolutionClients } from '../../outils/entreprise_prospects'
import { pluriel, type Serie } from '../../outils/entreprise_tableau'
import GraphiqueBarres from './GraphiqueBarres.vue'

const CLE_REPLIE = 'rafals.clients.evolution.replie'

const evolution = ref<EvolutionClients | null>(null)
const replie = ref(localStorage.getItem(CLE_REPLIE) === '1')
watch(replie, (valeur) => localStorage.setItem(CLE_REPLIE, valeur ? '1' : '0'))

onMounted(async () => {
  try {
    evolution.value = await appelerServeur<EvolutionClients>(ADRESSE_EVOLUTION_CLIENTS)
  } catch {
    evolution.value = null // l'encadré n'est qu'un plus : en cas d'erreur, la liste reste seule
  }
})

const moisEnCours = computed(() => evolution.value?.mois.at(-1)?.libelle_long.split(' ')[0] ?? '')
const moisAvant = computed(() => evolution.value?.mois.at(-2)?.libelle_long.split(' ')[0] ?? '')

/** Ex. « 12 clients · +3 en décembre · 5 fidèles » : la ligne visible même replié. */
const resume = computed(() => {
  const e = evolution.value
  if (!e) return ''
  return `${pluriel(e.total, 'client')} · +${e.nouveaux_mois} en ${moisEnCours.value} · ${pluriel(e.fideles, 'fidèle')}`
})

const series = computed<Serie[]>(() => {
  const mois = evolution.value?.mois ?? []
  return [
    { cle: 'nouveaux', nom: 'Nouveaux clients', couleur: 'var(--primaire)', valeurs: mois.map((m) => m.nouveaux) },
    { cle: 'revenus', nom: 'Clients qui reviennent', couleur: 'var(--accent)', valeurs: mois.map((m) => m.revenus) },
  ]
})
const formater = (n: number) => pluriel(n, 'client')
const formaterAxe = (n: number) => (Number.isInteger(n) ? String(n) : '')
</script>

<template>
  <section v-if="evolution && evolution.total > 0" class="carte ce">
    <button type="button" class="ce-tete" :aria-expanded="!replie" aria-controls="clients-evolution" @click="replie = !replie">
      <span class="ce-titre">
        <b>Évolution de mes clients</b>
        <span class="doux petit">{{ resume }}</span>
      </span>
      <span class="ce-chev" :class="{ ouvert: !replie }" aria-hidden="true">›</span>
    </button>

    <div v-if="!replie" id="clients-evolution" class="ce-corps">
      <dl class="ce-chiffres">
        <div><dt>Clients en tout</dt><dd>{{ evolution.total }}</dd></div>
        <div>
          <dt>Nouveaux en {{ moisEnCours }}</dt>
          <dd>{{ evolution.nouveaux_mois }}<small> ({{ evolution.nouveaux_mois_precedent }} en {{ moisAvant }})</small></dd>
        </div>
        <div><dt>Fidèles (venus 2 fois ou plus)</dt><dd>{{ evolution.fideles }}</dd></div>
      </dl>
      <ul class="ce-legende">
        <li v-for="s in series" :key="s.cle"><i :style="{ background: s.couleur }" />{{ s.nom }}</li>
      </ul>
      <GraphiqueBarres
        titre="Clients par mois"
        :libelles="evolution.mois.map((m) => m.libelle)"
        :libelles-longs="evolution.mois.map((m) => m.libelle_long)"
        :series="series"
        :formater="formater"
        :formater-axe="formaterAxe"
        :hauteur="150"
      />
    </div>
  </section>
</template>

<style scoped>
.ce { padding: 0; }
.ce-tete {
  width: 100%; display: flex; align-items: center; gap: 12px; padding: 14px 18px;
  background: none; border: 0; text-align: left; cursor: pointer; color: inherit; font: inherit;
}
.ce-titre { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.ce-titre b { font-weight: 800; }
.ce-chev { font-size: 22px; color: var(--texte-doux); transition: transform 0.15s; }
.ce-chev.ouvert { transform: rotate(90deg); }
.ce-corps { padding: 0 18px 16px; display: flex; flex-direction: column; gap: 12px; }
.ce-chiffres { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin: 0; }
.ce-chiffres div { background: var(--surface2); border-radius: 12px; padding: 10px 12px; }
.ce-chiffres dt { font-size: 12px; color: var(--texte-doux); }
.ce-chiffres dd { margin: 2px 0 0; font-size: 20px; font-weight: 800; font-variant-numeric: tabular-nums; }
.ce-chiffres small { font-size: 12px; font-weight: 400; color: var(--texte-doux); }
.ce-legende { display: flex; flex-wrap: wrap; gap: 14px; list-style: none; margin: 0; padding: 0; font-size: 13px; color: var(--texte-doux); }
.ce-legende li { display: flex; align-items: center; gap: 6px; }
.ce-legende i { width: 10px; height: 10px; border-radius: 3px; }
@media (max-width: 560px) {
  .ce-chiffres { grid-template-columns: 1fr 1fr; }
  .ce-chiffres div:last-child { grid-column: span 2; }
}
</style>
