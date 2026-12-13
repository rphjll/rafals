<script setup lang="ts">
// Formulaire du profil prestataire, pour le créer ou le modifier (.doc/ihm/RM-PROPOSER-IHM.md).
// Règles : RM-PRESTATAIRES.md (100 km, 5 métiers secondaires, 80 / 1 000 caractères, SIRET).
// Refait le 11/12/2026 (Raphael : « c pas compréhensible […] c des trucs qui se suivent ca donne pas envie et c complex ») :
// 4 étapes posées comme des questions, chacune avec ✓ une fois remplie, et à côté l'aperçu de la carte que verront les
// clients, qui se remplit pendant qu'on tape. Distance en boutons ; SIRET rangé dans « Vous avez un SIRET ? ».
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import type { MetierVisible } from '../../composables/useMetiers'
import { useMetiers } from '../../composables/useMetiers'
import {
  type CommuneVisible,
  LIEUX_SERVICE,
  type LieuService,
  type ProfilPrestataire,
  SECONDAIRES_MAX,
  lieuPourUnClient,
  siretLisible,
} from '../../outils/prestataires'
import AppChoixCommune from '../AppChoixCommune.vue'
import AppChoixMetier from '../AppChoixMetier.vue'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppChoix from '../ui/AppChoix.vue'
import AppRecherche from '../ui/AppRecherche.vue'
import AppSegment from '../ui/AppSegment.vue'
import AppZoneTexte from '../ui/AppZoneTexte.vue'
import AlerteMetierSansSiret from './AlerteMetierSansSiret.vue'
import AvatarPrestataire from './AvatarPrestataire.vue'
import AppIcone from '../ui/AppIcone.vue'

const PRESENTATION_MAX = 1000
const DISTANCES = [5, 10, 15, 25, 50, 100]

const props = defineProps<{ existant?: ProfilPrestataire | null }>()
const emit = defineEmits<{ enregistre: [profil: ProfilPrestataire]; annuler: [] }>()
const { rechercherSauf } = useMetiers()
const route = useRoute()

// Préremplissage à partir du profil existant (modification)
const e = props.existant
const nomAffiche = ref(e?.nom_affiche ?? '')
const principal = ref<MetierVisible | null>(e ? { ...e.metier_principal, code: '', categorie: '' } : null)
const secondaires = ref<{ id: number; nom: string }[]>(e ? [...e.metiers_secondaires] : [])
const commune = ref<CommuneVisible | null>(e?.commune ?? null)
const distance = ref(String(e?.distance_km ?? 15))
const lieu = ref<LieuService>(e?.lieu ?? 'chez_client')
const presentation = ref(e?.presentation ?? '')
// Création : le SIRET peut arriver de « Créer mon auto-entreprise » (/profil?siret=91234567800017)
const siretAnnonce = typeof route.query.siret === 'string' ? route.query.siret : null
const siret = ref(siretLisible(e ? e.siret : siretAnnonce))
const siretOuvert = ref(!!siret.value || route.query.modifier === 'siret')
const zoneSiret = ref<HTMLElement | null>(null)
onMounted(() => {
  if (route.query.modifier !== 'siret') return
  zoneSiret.value?.scrollIntoView({ block: 'center' })
  zoneSiret.value?.querySelector('input')?.focus({ preventScroll: true })
})
const siretVerifie = computed(() => e?.siret_statut === 'verifie')
const erreur = ref('')
const envoiEnCours = ref(false)

// Les métiers déjà choisis ne sont plus proposés
const chercherSecondaire = (texte: string) =>
  rechercherSauf(texte, [principal.value?.id, ...secondaires.value.map((m) => m.id)])
const plein = computed(() => secondaires.value.length >= SECONDAIRES_MAX)
const sansSiret = computed(() => !siretVerifie.value)

// La distance en boutons ; une distance déjà enregistrée hors de la liste (ex. 30 km) y est ajoutée
const distances = computed(() =>
  [...new Set([...DISTANCES, Number(distance.value)])]
    .filter((d) => d >= 1 && d <= 100)
    .sort((a, b) => a - b)
    .map((d) => ({ valeur: String(d), texte: `${d} km` })),
)

// Les 4 étapes : ✓ vert quand elle est remplie
const etapes = computed(() => [
  !!nomAffiche.value.trim(),
  !!principal.value,
  !!commune.value,
  !!presentation.value.trim(),
])
const nombreFaites = computed(() => etapes.value.filter(Boolean).length)

// L'aperçu : ce que verront les clients
const apercuNom = computed(() => nomAffiche.value.trim() || 'Votre nom')
const apercuMetiers = computed(() => {
  if (!principal.value) return 'Votre métier'
  const autres = secondaires.value.map((m) => m.nom)
  return autres.length ? `${principal.value.nom} · aussi ${autres.join(', ')}` : principal.value.nom
})
const apercuLieu = computed(() =>
  commune.value
    ? lieuPourUnClient({ lieu: lieu.value, ville: commune.value.nom, distance_km: Number(distance.value) })
    : 'Votre ville',
)
const apercuPresentation = computed(() => {
  const texte = presentation.value.trim()
  return texte.length > 140 ? `${texte.slice(0, 140)}…` : texte
})

async function enregistrer() {
  erreur.value = ''
  if (!nomAffiche.value.trim() || !principal.value || !commune.value) {
    erreur.value = !nomAffiche.value.trim()
      ? 'Étape 1 : écrivez le nom que verront les clients.'
      : !principal.value
        ? 'Étape 2 : choisissez votre métier.'
        : 'Étape 3 : choisissez votre ville.'
    return
  }
  envoiEnCours.value = true
  try {
    const profil = await appelerServeur<ProfilPrestataire>(e ? '/api/moi/prestataire/modifier' : '/api/moi/prestataire', {
      nom_affiche: nomAffiche.value,
      metier_principal_id: principal.value.id,
      metiers_secondaires: secondaires.value.map((m) => m.id),
      commune_id: commune.value.id,
      distance_km: Number(distance.value),
      lieu: lieu.value,
      presentation: presentation.value,
      siret: siret.value,
    })
    emit('enregistre', profil)
  } catch (err) {
    erreur.value = messageErreur(err)
  } finally {
    envoiEnCours.value = false
  }
}
</script>

<template>
  <!-- Deux colonnes seulement si la place le permet (container query) : dans la boîte « Proposer mes services », une seule -->
  <div class="@container">
  <form class="grid items-start gap-5 @3xl:grid-cols-[minmax(0,1fr)_300px]" @submit.prevent="enregistrer">
    <!-- L'aperçu : en haut sur téléphone, collé à droite sur ordinateur -->
    <aside class="carte flex flex-col gap-3 @3xl:sticky @3xl:top-24 @3xl:order-2">
      <p class="text-[12.5px] font-bold tracking-wide text-texte-doux uppercase">Ce que verront les clients</p>
      <div class="flex items-center gap-3">
        <AvatarPrestataire :id="e?.id ?? 0" :nom="apercuNom" :a-une-photo="!!e?.a_une_photo" taille="petite" />
        <div class="min-w-0">
          <p class="truncate text-[17px] font-black" :class="{ 'text-texte-doux': !nomAffiche.trim() }">{{ apercuNom }}</p>
          <p class="text-[14px] font-semibold text-primaire" :class="{ 'text-texte-doux!': !principal }">{{ apercuMetiers }}</p>
        </div>
      </div>
      <p class="text-[14px]" :class="commune ? 'text-texte' : 'text-texte-doux'"><AppIcone nom="lieu" class="i-t" /> {{ apercuLieu }}</p>
      <p class="text-[14px]" :class="apercuPresentation ? 'text-texte' : 'text-texte-doux italic'">
        {{ apercuPresentation || 'Votre présentation apparaîtra ici.' }}
      </p>
      <div class="flex items-center gap-2 text-[13px] text-texte-doux">
        <span class="h-2 grow overflow-hidden rounded-full bg-primaire-doux">
          <span class="block h-full rounded-full bg-primaire transition-all" :style="{ width: `${nombreFaites * 25}%` }" />
        </span>
        {{ nombreFaites }}/4
      </div>
    </aside>

    <div class="flex flex-col gap-4 @3xl:order-1">
      <!-- 1. Le nom -->
      <section class="carte flex flex-col gap-3">
        <h2 class="etape-titre"><span class="etape-num" :class="{ fait: etapes[0] }"><AppIcone v-if="etapes[0]" nom="ok" class="i-t" /><template v-else>1</template></span>Comment vous appeler ?</h2>
        <AppChamp v-model="nomAffiche" etiquette="Votre nom ou celui de votre entreprise" obligatoire aide="Ex. « Julie Martin » ou « Net & Clair »." />
      </section>

      <!-- 2. Les métiers -->
      <section class="carte flex flex-col gap-3">
        <h2 class="etape-titre"><span class="etape-num" :class="{ fait: etapes[1] }"><AppIcone v-if="etapes[1]" nom="ok" class="i-t" /><template v-else>2</template></span>Que faites-vous ?</h2>
        <AppChoixMetier v-model="principal" :avec-dossiers="false" etiquette="Votre métier" obligatoire />
        <AlerteMetierSansSiret v-if="sansSiret" :metier="principal" />
        <div v-if="principal" class="flex flex-col gap-2">
          <p class="font-bold">Vous faites autre chose ? <span class="font-normal text-texte-doux">(facultatif, {{ SECONDAIRES_MAX }} au plus)</span></p>
          <div v-if="secondaires.length" class="flex flex-wrap gap-2">
            <span
              v-for="metier in secondaires"
              :key="metier.id"
              class="inline-flex items-center gap-2 rounded-full bg-primaire-doux py-1 pr-1.5 pl-3 text-sm font-semibold text-primaire"
            >
              {{ metier.nom }}
              <button
                type="button"
                class="size-6 rounded-full bg-surface font-bold"
                :aria-label="`Retirer ${metier.nom}`"
                @click="secondaires = secondaires.filter((m) => m.id !== metier.id)"
              >
                ×
              </button>
            </span>
          </div>
          <AppRecherche
            v-if="!plein"
            etiquette="Ajouter un métier"
            :chercher="chercherSecondaire"
            :libelle="(m: MetierVisible) => m.nom"
            :detail="(m: MetierVisible) => m.categorie"
            :cle="(m: MetierVisible) => m.id"
            placeholder="Tapez les premières lettres, ex. « jard »"
            @choisir="(m: MetierVisible) => secondaires.push({ id: m.id, nom: m.nom })"
          />
          <template v-if="sansSiret">
            <AlerteMetierSansSiret v-for="metier in secondaires" :key="metier.id" :metier="metier" />
          </template>
        </div>
      </section>

      <!-- 3. Où -->
      <section class="carte flex flex-col gap-3">
        <h2 class="etape-titre"><span class="etape-num" :class="{ fait: etapes[2] }"><AppIcone v-if="etapes[2]" nom="ok" class="i-t" /><template v-else>3</template></span>Où travaillez-vous ?</h2>
        <AppChoixCommune v-model="commune" etiquette="Votre ville" obligatoire />
        <div class="flex flex-col gap-1.5">
          <span class="font-bold">Jusqu'à quelle distance ?</span>
          <AppSegment v-model="distance" etiquette="Distance" :options="distances" en-ligne />
        </div>
        <AppChoix v-model="lieu" etiquette="Où se passe le travail ?" :options="LIEUX_SERVICE" />
        <p v-if="lieu !== 'chez_client'" class="text-[13px] text-texte-doux">
          Pensez à remplir « Mon adresse » dans « Mon profil › Mon compte ». Votre rue n'est montrée à un client qu'après un rendez-vous.
        </p>
      </section>

      <!-- 4. Présentation -->
      <section class="carte flex flex-col gap-3">
        <h2 class="etape-titre">
          <span class="etape-num" :class="{ fait: etapes[3] }"><AppIcone v-if="etapes[3]" nom="ok" class="i-t" /><template v-else>4</template></span>Présentez-vous
          <span class="text-[14px] font-normal text-texte-doux">(facultatif)</span>
        </h2>
        <AppZoneTexte
          v-model="presentation"
          etiquette="Quelques mots pour vos clients"
          :maximum="PRESENTATION_MAX"
          aide="Ex. « Plombière depuis 8 ans, je viens avec mon matériel. Devis gratuit. »"
        />
      </section>

      <!-- SIRET : vérifié → une ligne ; sinon replié -->
      <section ref="zoneSiret" class="carte flex flex-col gap-3">
        <p v-if="siretVerifie" class="m-0"><AppIcone nom="ok" class="i-t text-ok" /> <b>SIRET vérifié</b> · {{ siret }}</p>
        <template v-else>
          <button v-if="!siretOuvert" type="button" class="lien-plus" @click="siretOuvert = true">Vous avez un SIRET ? Ajoutez-le ›</button>
          <AppChamp
            v-else
            v-model="siret"
            etiquette="Votre SIRET"
            inputmode="numeric"
            placeholder="14 chiffres, ex. 443 061 841 00047"
            aide="Avec un SIRET vérifié : factures, devis et plus de limites."
          />
        </template>
      </section>

      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <div class="flex flex-wrap gap-2.5">
        <AppBouton type="submit" :occupe="envoiEnCours">{{ e ? 'Enregistrer' : 'Proposer mes services' }}</AppBouton>
        <AppBouton v-if="e" variante="secondaire" @click="emit('annuler')">Annuler</AppBouton>
      </div>
    </div>
  </form>
  </div>
</template>

<style scoped>
.etape-titre {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 900;
}
.etape-num {
  display: inline-grid;
  place-items: center;
  flex: none;
  width: 30px;
  height: 30px;
  border-radius: 999px;
  background: var(--primaire-doux);
  color: var(--primaire);
  font-size: 14px;
  font-weight: 900;
  transition: background 0.2s;
}
.etape-num.fait {
  background: var(--primaire);
  color: var(--primaire-texte);
}
</style>
