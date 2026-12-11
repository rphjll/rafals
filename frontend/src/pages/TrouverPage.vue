<script setup lang="ts">
// Trouver un prestataire (.doc/ihm/RM-TROUVER-IHM.md ; cahier des charges de Raphael du 26/11/2026) : la liste à
// gauche, le plan à droite (fixé à l'écran ; seule la liste défile). Tout est dans l'adresse de la page, pour
// recharger, partager un lien ou revenir en arrière : /trouver?ville=12575&cat=menage-entretien&dist=10&type=pro
// &note=4&dispo=jour&tri=note&q=vitres (outils/trouver.ts).
// - Sans ville connue : on la demande d'abord (rafals cherche toujours autour d'une ville).
// - /trouver?metier=3&ville=12768 (anciens liens) : les résultats d'un métier, avec tri et filtres (inchangés).
// - Téléphone : la liste prend tout l'écran ; [🗺 Carte] / [☰ Liste] en bas ; une épingle ouvre un panneau en bas.
import AppSquelette from '../components/ui/AppSquelette.vue'
import AppChargement from '../components/ui/AppChargement.vue'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { LatLngBounds } from 'leaflet'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import AppChoixCommune from '../components/AppChoixCommune.vue'
import PlanPrestataires from '../components/recherche/PlanPrestataires.vue'
import ResultatsRecherche from '../components/recherche/ResultatsRecherche.vue'
import BarreRecherche from '../components/trouver/BarreRecherche.vue'
import CartePrestataire from '../components/trouver/CartePrestataire.vue'
import FiltresTrouver from '../components/trouver/FiltresTrouver.vue'
import PanneauApercu from '../components/trouver/PanneauApercu.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import { useAbonnement } from '../composables/useAbonnement'
import { useCompte } from '../composables/useCompte'
import type { CommuneVisible } from '../outils/prestataires'
import { retenirVille, villeRetenue } from '../outils/recherche'
import {
  type CarteAutour, type Dossier, type Filtres, type MetierDeLaCarte, type PageAutour, ecrireFiltres, filtrerEtTrier,
  filtresVides, lireFiltres, metierMontre, moinsDAnimations, prixMinimum,
} from '../outils/trouver'

const PAR_PAQUET = 20 // cartes ajoutées en arrivant en bas de la liste

const route = useRoute()
const routeur = useRouter()
const { compte } = useCompte()
const { basculer } = useAbonnement()

const commune = ref<CommuneVisible | null>(null)
const changerVille = ref(false)
const ville = computed(() => (typeof route.query.ville === 'string' ? route.query.ville : ''))
const parMetier = computed(() => !!route.query.metier && !!ville.value)
const filtres = computed(() => lireFiltres(route.query))

// Ville déjà donnée lors d'une visite précédente : pas besoin de la redemander
watch(
  ville,
  (v) => {
    const retenue = villeRetenue()
    if (!v && retenue) routeur.replace({ query: { ...route.query, ville: String(retenue.id) } })
  },
  { immediate: true },
)
// Nouvelle ville : les filtres sont gardés, la carte s'y déplace en douceur (PlanPrestataires)
watch(commune, (c) => {
  if (!c) return
  retenirVille(c)
  changerVille.value = false
  commune.value = null
  zone.value = null
  routeur.push({ query: ecrireFiltres(filtres.value, String(c.id)) })
})

// ---------- Les données ----------
const page = ref<PageAutour | null>(null)
const dossiers = ref<Dossier[]>([])
const erreur = ref('')
const chargement = ref(false)

async function charger() {
  if (!ville.value || parMetier.value) return
  chargement.value = true
  erreur.value = ''
  try {
    const recu = await appelerServeur<PageAutour>(`/api/recherche/autour?commune_id=${ville.value}`)
    if (String(recu.ville.id) !== ville.value) return // une autre ville a été choisie entre-temps
    page.value = recu
    retenirVille(recu.ville)
  } catch (e) {
    page.value = null
    erreur.value = messageErreur(e)
  } finally {
    chargement.value = false
  }
}
watch(() => [ville.value, parMetier.value], charger, { immediate: true })
onMounted(async () => {
  try {
    dossiers.value = (await appelerServeur<Dossier[]>('/api/metiers/dossiers')).map(({ id, code, nom }) => ({ id, code, nom }))
  } catch {
    dossiers.value = []
  }
  // Ancien lien /trouver?ville=…&dossier=3 : devient &cat=code du service
  const ancien = Number(route.query.dossier)
  if (ancien) {
    const { dossier: _d, page: _p, ...reste } = route.query
    const code = dossiers.value.find((d) => d.id === ancien)?.code
    routeur.replace({ query: code ? { ...reste, cat: code } : reste })
  }
})

// ---------- Filtres (dans l'adresse de la page : le bouton Retour revient au filtre d'avant) ----------
function changer(modifs: Partial<Filtres>) {
  const suivants = { ...filtres.value, ...modifs }
  const query = ecrireFiltres(suivants, ville.value)
  // Le texte tapé remplace l'adresse (pas une page d'historique par lettre) ; le reste en ajoute une
  if (Object.keys(modifs).length === 1 && 'q' in modifs) routeur.replace({ query })
  else routeur.push({ query })
}
function toutEffacer() {
  zone.value = null
  routeur.push({ query: ecrireFiltres(filtresVides(), ville.value) })
}
function elargir() {
  zone.value = null
  changer({ dist: 20 })
}

const zone = ref<LatLngBounds | null>(null) // « Rechercher dans cette zone »
const resultats = computed<CarteAutour[]>(() => {
  const tries = filtrerEtTrier(page.value?.resultats ?? [], filtres.value, dossiers.value)
  const z = zone.value
  return z ? tries.filter((c) => z.contains([c.latitude, c.longitude])) : tries
})
const metierDe = computed<Record<number, MetierDeLaCarte>>(() =>
  Object.fromEntries(resultats.value.map((c) => [c.prestataire_id, metierMontre(c, filtres.value, dossiers.value)])),
)
function prixDe(c: CarteAutour) {
  return prixMinimum(c, filtres.value, dossiers.value)
}

// Défilement sans fin : 20 cartes, puis 20 de plus en arrivant en bas
const nombreAffiche = ref(PAR_PAQUET)
const affichees = computed(() => resultats.value.slice(0, nombreAffiche.value))
watch(() => [route.query, zone.value], () => (nombreAffiche.value = PAR_PAQUET))
const bas = ref<HTMLElement | null>(null)
let observateurBas: IntersectionObserver | null = null
watch(bas, (el) => {
  observateurBas?.disconnect()
  if (!el) return
  observateurBas = new IntersectionObserver((entrees) => {
    if (entrees.some((e) => e.isIntersecting) && nombreAffiche.value < resultats.value.length) nombreAffiche.value += PAR_PAQUET
  }, { rootMargin: '300px' })
  observateurBas.observe(el)
})

// ---------- Lien entre la liste et la carte ----------
const survol = ref<number | null>(null)
const choisi = ref<number | null>(null)
const plan = ref<InstanceType<typeof PlanPrestataires> | null>(null)

// Téléphone (760 px ou moins) : liste ou carte en plein écran
const requeteTelephone = window.matchMedia('(max-width: 760px)')
const telephone = ref(requeteTelephone.matches)
const vueTelephone = ref<'liste' | 'carte'>('liste')
function surTelephone(e: MediaQueryListEvent) {
  telephone.value = e.matches
}
requeteTelephone.addEventListener('change', surTelephone)
onBeforeUnmount(() => {
  requeteTelephone.removeEventListener('change', surTelephone)
  observateurBas?.disconnect()
})

function ouvrir(id: number) {
  routeur.push(`/prestataires/${id}`)
}
// Clic sur une carte de la liste : sur ordinateur la carte vole jusqu'à lui ; sur téléphone sa fiche s'ouvre
function choisirDansLaListe(id: number) {
  if (telephone.value) return ouvrir(id)
  if (choisi.value === id) return ouvrir(id) // 2e clic sur la carte déjà choisie : sa fiche
  choisi.value = id
  plan.value?.voler(id)
}
// Clic sur une épingle : la liste défile jusqu'à sa carte (ordinateur) ou le panneau monte (téléphone)
async function choisirSurLaCarte(id: number | null) {
  choisi.value = id
  if (id === null || telephone.value) return
  await nextTick()
  document.querySelector(`.tp-liste [data-prestataire="${id}"]`)?.scrollIntoView({
    behavior: moinsDAnimations() ? 'auto' : 'smooth',
    block: 'center',
  })
}
const choisie = computed(() => resultats.value.find((c) => c.prestataire_id === choisi.value) ?? null)

// Cœur = s'abonner (RM-ABONNEMENTS) : la carte et la bulle se mettent à jour ensemble
function majAbonnement(id: number, abonne: boolean, abonnes: number) {
  const c = page.value?.resultats.find((r) => r.prestataire_id === id)
  if (c) Object.assign(c, { abonne, abonnes })
}
async function favori(id: number) {
  const c = page.value?.resultats.find((r) => r.prestataire_id === id)
  if (!c) return
  const etat = await basculer(id, c.nom_affiche, c.abonne)
  if (etat) majAbonnement(id, etat.abonne, etat.abonnes)
}

const centre = computed(() => {
  const v = page.value?.ville
  return v ? { nom: v.nom, latitude: v.latitude, longitude: v.longitude } : null
})
const modePlan = computed(() => !!ville.value && !parMetier.value)
const titreListe = computed(() => (zone.value ? 'Dans la zone de la carte' : 'Trouver un prestataire'))
</script>

<template>
  <div v-if="modePlan" class="page trouver-plein" :class="{ 'vue-carte': telephone && vueTelephone === 'carte' }">
    <section class="tp-liste" aria-label="Liste des prestataires">
      <div class="tete">
        <h1>{{ titreListe }}</h1>
        <p v-if="zone">
          Seulement les prestataires visibles sur la carte.
          <button type="button" class="lien" @click="zone = null">Revenir à toute la ville</button>
        </p>
        <p v-else-if="page && !changerVille">
          Autour de {{ page.ville.nom }}, triés du plus proche au plus loin.
          <button type="button" class="lien" @click="changerVille = true">Changer de ville</button>
        </p>
      </div>
      <Transition name="tp-deroule">
        <div v-if="changerVille" class="tp-ville">
          <AppChoixCommune v-model="commune" etiquette="Nouvelle ville" />
          <button type="button" class="btn btn-2 btn-petit" @click="changerVille = false">Annuler</button>
        </div>
      </Transition>

      <!-- Collé en haut de la liste pendant le défilement -->
      <div class="tp-colle">
        <BarreRecherche :model-value="filtres.q" @update:model-value="(q) => changer({ q })" />
        <FiltresTrouver :filtres="filtres" :dossiers="dossiers" @changer="changer" @effacer="toutEffacer" />
      </div>

      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <!-- Chargement : des cartes grises qui brillent -->
      <AppSquelette v-else-if="chargement && !page" forme="carte" :nombre="6" :empile="false" class="tp-cartes" etiquette="Chargement des prestataires" />
      <template v-else-if="page">
        <p class="doux petit tp-compte" aria-live="polite">{{ resultats.length }} prestataire{{ resultats.length > 1 ? 's' : '' }}</p>
        <TransitionGroup v-if="resultats.length" tag="div" name="tp-liste-anim" class="tp-cartes">
          <CartePrestataire
            v-for="(c, i) in affichees"
            :key="c.prestataire_id"
            :carte="c"
            :metier="metierDe[c.prestataire_id]"
            :prix="prixDe(c)"
            :allumee="survol === c.prestataire_id"
            :choisie="choisi === c.prestataire_id"
            :rang="i"
            :a-moi="compte?.prestataire_id === c.prestataire_id"
            @survol="(id) => (survol = id)"
            @choisir="choisirDansLaListe"
            @abonnement="(a, n) => majAbonnement(c.prestataire_id, a, n)"
          />
        </TransitionGroup>
        <div v-if="nombreAffiche < resultats.length" ref="bas" class="tp-encore"><AppChargement taille="petit" texte="Chargement de la suite" /></div>
        <div v-if="!resultats.length" class="carte vide tp-vide">
          <h3>Personne pour l’instant dans cette zone 🙁</h3>
          <p>Essayez plus loin ou retirez des filtres. Vous pouvez aussi <RouterLink to="/demandes/nouvelle">publier une demande</RouterLink> : les prestataires viendront à vous.</p>
          <div class="tp-vide-btns">
            <button type="button" class="btn" @click="elargir">Élargir à 20 km</button>
            <button type="button" class="btn btn-2" @click="toutEffacer">Effacer les filtres</button>
          </div>
        </div>
      </template>
    </section>

    <PlanPrestataires
      v-if="centre"
      ref="plan"
      class="tp-plan"
      :centre="centre"
      :points="resultats"
      :metier-de="metierDe"
      :survol="survol"
      :choisi="choisi"
      :rayon-km="filtres.dist"
      :chargement="chargement"
      :telephone="telephone"
      :zone-active="!!zone"
      @survol="(id) => (survol = id)"
      @choisir="choisirSurLaCarte"
      @ouvrir="ouvrir"
      @favori="favori"
      @zone="(z) => (zone = z)"
    />
    <div v-else class="tp-plan tp-plan-vide" aria-hidden="true"></div>

    <!-- Téléphone : passer de la liste à la carte -->
    <button v-if="telephone" type="button" class="tp-bascule" @click="vueTelephone = vueTelephone === 'liste' ? 'carte' : 'liste'; choisi = null">
      {{ vueTelephone === 'liste' ? '🗺 Carte' : '☰ Liste' }}
    </button>
    <Transition name="tp-monte">
      <PanneauApercu
        v-if="telephone && vueTelephone === 'carte' && choisie"
        :key="choisie.prestataire_id"
        :carte="choisie"
        :metier="metierDe[choisie.prestataire_id]"
        :prix="prixDe(choisie)"
        :a-moi="compte?.prestataire_id === choisie.prestataire_id"
        @fermer="choisi = null"
        @ouvrir="ouvrir"
        @abonnement="(a, n) => majAbonnement(choisie!.prestataire_id, a, n)"
      />
    </Transition>
  </div>

  <!-- Pas encore de ville, ou recherche d'un métier précis (anciens liens) -->
  <div v-else class="page tp-centre">
    <div class="tete">
      <h1>Trouver un prestataire</h1>
      <p v-if="!parMetier">Indiquez votre ville : rafals vous montre les prestataires autour, du plus proche au plus loin.</p>
    </div>
    <div v-if="!parMetier" class="carte form p-[18px]">
      <AppChoixCommune v-model="commune" etiquette="Votre ville" />
    </div>
    <ResultatsRecherche v-else />
  </div>
</template>
