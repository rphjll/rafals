<script setup lang="ts">
// « Mon entreprise » › « À faire » (lot 20.3) : les tâches du prestataire, rangées « En retard », « Aujourd'hui »,
// « Cette semaine », « Plus tard », « Faites ». Ajout rapide sur une ligne, détail dans TacheFenetre.
// Cocher : la case se remplit, le titre se barre, puis la tâche glisse dans « Faites ». Fiche : RM-MON-ENTREPRISE-IHM.md
import AppSquelette from '../ui/AppSquelette.vue'
import { computed, onMounted, ref } from 'vue'
import { messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import {
  GROUPES, ajouterTache, cocherTache, dansJours, lireTaches, lundiProchain,
  type ListeTaches, type Priorite, type SaisieTache, type Tache,
} from '../../outils/entreprise_taches'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppIcone from '../ui/AppIcone.vue'
import TacheFenetre from './TacheFenetre.vue'
import TacheLigne from './TacheLigne.vue'

const DUREE_ANIMATION = 550 // le temps de voir la coche avant que la tâche change de rubrique

const { afficherMessage } = useMessage()
const donnees = ref<ListeTaches | null>(null)
const erreur = ref('')
const toutesFaites = ref(false)
const fauxCochees = ref(new Set<number>()) // cochées à l'écran, en attente de changer de rubrique

// Ajout rapide
const titreRapide = ref('')
const jourRapide = ref(dansJours(0))
const urgenteRapide = ref(false)
const erreurRapide = ref('')
const ajoutEnCours = ref(false)
const champRapide = ref<HTMLInputElement | null>(null)

// Fenêtre de détail
const fenetreOuverte = ref(false)
const tacheOuverte = ref<Tache | null>(null)
const depart = ref<SaisieTache | undefined>(undefined)

const joursRapides = computed(() => [
  { texte: "Aujourd'hui", jour: dansJours(0) },
  { texte: 'Demain', jour: dansJours(1) },
  { texte: 'Lundi', jour: lundiProchain() },
])

const rubriques = computed(() =>
  GROUPES.map((g) => ({ ...g, taches: (donnees.value?.taches ?? []).filter((t) => t.groupe === g.id) })).filter(
    (r) => r.taches.length > 0,
  ),
)
const aFaire = computed(() => (donnees.value?.taches ?? []).filter((t) => t.groupe !== 'faites').length)
const resume = computed(() => {
  const c = donnees.value?.compteurs
  if (!c) return ''
  if (aFaire.value === 0) return 'Rien à faire pour le moment.'
  const morceaux = []
  if (c.en_retard) morceaux.push(`${c.en_retard} en retard`)
  if (c.aujourd_hui) morceaux.push(`${c.aujourd_hui} pour aujourd'hui`)
  if (c.a_venir) morceaux.push(`${c.a_venir} à venir`)
  return morceaux.join(' · ')
})

async function charger() {
  try {
    donnees.value = await lireTaches(toutesFaites.value)
    erreur.value = ''
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(charger)

async function ajoutRapide() {
  erreurRapide.value = ''
  if (!titreRapide.value.trim()) {
    erreurRapide.value = "Écrivez ce qu'il y a à faire, puis appuyez sur Entrée."
    champRapide.value?.focus()
    return
  }
  ajoutEnCours.value = true
  try {
    const priorite: Priorite = urgenteRapide.value ? 'urgente' : 'normale'
    await ajouterTache({ titre: titreRapide.value, echeance: jourRapide.value, priorite })
    titreRapide.value = ''
    urgenteRapide.value = false
    afficherMessage('Tâche ajoutée')
    await charger()
    champRapide.value?.focus()
  } catch (e) {
    erreurRapide.value = messageErreur(e)
  } finally {
    ajoutEnCours.value = false
  }
}

function ouvrir(tache: Tache | null) {
  tacheOuverte.value = tache
  depart.value = tache
    ? undefined
    : { titre: titreRapide.value, echeance: jourRapide.value, priorite: urgenteRapide.value ? 'urgente' : 'normale' }
  fenetreOuverte.value = true
}

async function apresFenetre(tache: Tache | null) {
  fenetreOuverte.value = false
  if (tache && !tacheOuverte.value) titreRapide.value = '' // ajoutée depuis l'ajout rapide : la ligne se vide
  await charger()
}

const estCochee = (t: Tache) => (t.faite_le !== null) !== fauxCochees.value.has(t.id)

async function cocher(tache: Tache) {
  const faite = !estCochee(tache)
  fauxCochees.value = new Set(fauxCochees.value).add(tache.id) // l'animation part tout de suite, sans attendre le serveur
  const attente = new Promise((fin) => setTimeout(fin, DUREE_ANIMATION))
  try {
    await cocherTache(tache.id, faite)
    await attente
    await charger()
    if (faite) afficherMessage(`C'est fait · ${tache.titre}`)
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  } finally {
    const reste = new Set(fauxCochees.value)
    reste.delete(tache.id)
    fauxCochees.value = reste
  }
}

async function voirToutesFaites() {
  toutesFaites.value = true
  await charger()
}
</script>

<template>
  <div class="flex flex-col gap-[18px]">
    <!-- Ajout rapide : une ligne, Entrée pour ajouter -->
    <form class="carte rapide" @submit.prevent="ajoutRapide">
      <div class="saisie">
        <AppIcone nom="plus" class="text-primaire" />
        <input
          ref="champRapide"
          v-model="titreRapide"
          type="text"
          maxlength="120"
          placeholder="Ajouter une tâche… ex. Rappeler Mme Dupont"
          aria-label="Nouvelle tâche"
          enterkeyhint="done"
        />
        <AppBouton type="submit" petit :occupe="ajoutEnCours">Ajouter</AppBouton>
      </div>
      <div class="options">
        <div class="chips" role="group" aria-label="Pour quand">
          <button
            v-for="j in joursRapides"
            :key="j.texte"
            type="button"
            class="chip"
            :class="{ on: jourRapide === j.jour }"
            :aria-pressed="jourRapide === j.jour"
            @click="jourRapide = j.jour"
          >{{ j.texte }}</button>
          <button
            type="button"
            class="chip urgent"
            :class="{ on: urgenteRapide }"
            :aria-pressed="urgenteRapide"
            @click="urgenteRapide = !urgenteRapide"
          >Urgent</button>
        </div>
        <button type="button" class="plus-de-details" @click="ouvrir(null)">Autre jour, heure, client… ›</button>
      </div>
      <AppAlerte v-if="erreurRapide">{{ erreurRapide }}</AppAlerte>
    </form>

    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>

    <template v-if="donnees">
      <p class="doux resume">{{ resume }}</p>

      <div v-if="donnees.taches.length === 0" class="carte vide">
        <h3>Aucune tâche</h3>
        <p style="margin-top: 6px">Notez ici ce que vous avez à faire : un client à rappeler, du matériel à acheter, un devis à relancer.</p>
        <AppBouton class="mt-3.5" @click="champRapide?.focus()">Ajouter ma première tâche</AppBouton>
      </div>

      <section v-for="r in rubriques" :key="r.id" class="flex flex-col gap-2.5" :aria-label="r.titre">
        <h3 class="rubrique">
          <span class="point" :class="`t-${r.teinte}`" aria-hidden="true" />
          {{ r.titre }}
          <span class="nombre">{{ r.taches.length }}</span>
        </h3>
        <TransitionGroup tag="div" name="glisse" class="liste">
          <TacheLigne
            v-for="t in r.taches"
            :key="t.id"
            :tache="t"
            :cochee="estCochee(t)"
            @cocher="cocher(t)"
            @ouvrir="ouvrir(t)"
          />
        </TransitionGroup>
      </section>

      <AppBouton v-if="donnees.faites_cachees > 0 && !toutesFaites" variante="secondaire" @click="voirToutesFaites">
        Voir les {{ donnees.faites_cachees }} tâche{{ donnees.faites_cachees > 1 ? 's' : '' }} faite{{ donnees.faites_cachees > 1 ? 's' : '' }} il y a plus de 30 jours
      </AppBouton>
    </template>
    <AppSquelette v-else-if="!erreur" forme="ligne" :nombre="4" etiquette="Chargement des tâches" />

    <TacheFenetre
      :ouverte="fenetreOuverte"
      :tache="tacheOuverte"
      :depart="depart"
      @fermer="fenetreOuverte = false"
      @enregistree="apresFenetre"
      @retiree="apresFenetre(null)"
    />
  </div>
</template>

<style scoped>
.rapide { display: flex; flex-direction: column; gap: 12px; padding: 14px; }
.saisie { display: flex; align-items: center; gap: 10px; }
.saisie input {
  flex: 1;
  min-width: 0;
  min-height: 46px;
  border: 1px solid var(--bord);
  border-radius: 12px;
  background: var(--surface);
  padding: 10px 14px;
  font-size: 16px;
  color: inherit;
}
.saisie input:focus { border-color: var(--primaire); outline: none; box-shadow: 0 0 0 3px var(--primaire-doux); }
.options { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 14px; }
.chip.urgent.on { background: var(--erreur); border-color: var(--erreur); color: var(--sur-etat); }
.plus-de-details {
  background: none;
  border: none;
  color: var(--primaire);
  font-weight: 700;
  cursor: pointer;
  min-height: 42px;
  padding: 0 4px;
}
.resume { margin: -4px 0 -6px; font-weight: 600; }
.rubrique { display: flex; align-items: center; gap: 8px; font-size: 16px; font-weight: 800; margin-top: 4px; }
.point { width: 10px; height: 10px; border-radius: 50%; }
.t-err { background: var(--erreur); }
.t-accent { background: var(--accent); }
.t-ok { background: var(--ok); }
.t-neutre { background: var(--neutre); }
.nombre {
  font-size: 13px;
  font-weight: 700;
  color: var(--texte-doux);
  background: var(--surface2);
  border: 1px solid var(--bord);
  border-radius: 999px;
  padding: 1px 9px;
}

/* La tâche cochée quitte sa rubrique en glissant, les autres se resserrent */
.glisse-move, .glisse-enter-active, .glisse-leave-active { transition: transform 0.3s ease, opacity 0.3s ease; }
.glisse-enter-from { opacity: 0; transform: translateY(-6px); }
.glisse-leave-to { opacity: 0; transform: translateX(24px); }
.glisse-leave-active { position: absolute; width: calc(100% - 2px); }
.liste { position: relative; }
@media (prefers-reduced-motion: reduce) {
  .glisse-move, .glisse-enter-active, .glisse-leave-active { transition: none; }
}
</style>
