<script setup lang="ts">
// « Mon entreprise » > Documents (lot 20.4) : la bibliothèque du prestataire, en grille de cartes.
// Une seule liste : ses fichiers déposés + ses devis et factures de rafals (automatiques), le plus récent d'abord.
// Recherche par nom (sans accents), filtre par sorte et par dossier, place utilisée, glisser-déposer un fichier sur la page.
// Depuis le 10/12/2026, les dossiers « Devis » et « Paiements » ouvrent l'ancien contenu du Porte-monnaie (OngletDevis,
// OngletPaiements) à la place des cartes : plus de Porte-monnaie pour SIRET + prémium. `depart` : le dossier ouvert d'abord.
// Règles : RM-ENTREPRISE-DOCUMENTS.md ; fiche écran : .doc/ihm/RM-MON-ENTREPRISE-IHM.md.
import { computed, onMounted, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import {
  ADRESSE_DOCUMENTS, RAYONS_ECRAN, SORTES, simplifier, tailleLisible,
  type DocumentVisible, type Rayon, type Reperes,
} from '../../outils/entreprise_documents'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'
import AppPages from '../ui/AppPages.vue'
import AppVide from '../ui/AppVide.vue'
import DocumentCarte from './DocumentCarte.vue'
import DocumentFenetre from './DocumentFenetre.vue'
import OngletDevis from './OngletDevis.vue'
import OngletPaiements from '../porte-monnaie/OngletPaiements.vue'

const props = defineProps<{ depart?: Rayon; vueDevis?: 'recus' | 'demandes' }>()

const PAR_PAGE = 24
const { afficherMessage } = useMessage()

const documents = ref<DocumentVisible[]>([])
const reperes = ref<Reperes | null>(null)
const erreur = ref('')
const charge = ref(false)

const recherche = ref('')
const sorte = ref<Rayon>(props.depart ?? 'tous')
const ecran = computed(() => RAYONS_ECRAN.includes(sorte.value))
const dossier = ref<string | null>(null)
const page = ref(1)

const fenetreOuverte = ref(false)
const aRanger = ref<DocumentVisible | null>(null)
const fichierGlisse = ref<File | null>(null)
const aSupprimer = ref<DocumentVisible | null>(null)
const suppression = ref(false)
const survol = ref(false)

async function charger() {
  erreur.value = ''
  try {
    const [liste, infos] = await Promise.all([
      appelerServeur<DocumentVisible[]>(ADRESSE_DOCUMENTS),
      appelerServeur<Reperes>(`${ADRESSE_DOCUMENTS}/reperes`),
    ])
    documents.value = liste
    reperes.value = infos
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    charge.value = true
  }
}
onMounted(charger)

// Les dossiers qui contiennent au moins un fichier, dans l'ordre proposé (Administratif, Chantiers, Clients, Autre, puis les siens)
const dossiersRemplis = computed(() => {
  const utilises = new Set(documents.value.map((d) => d.dossier).filter((d): d is string => !!d))
  return (reperes.value?.dossiers ?? []).filter((d) => utilises.has(d))
})
const nombreParSorte = computed(() => {
  const nombres: Record<string, number> = { tous: documents.value.length, depose: 0, facture: 0, devis: 0 }
  for (const d of documents.value) nombres[d.sorte] = (nombres[d.sorte] ?? 0) + 1
  return nombres
})
const filtres = computed(() => {
  const mots = simplifier(recherche.value.trim())
  return documents.value.filter(
    (d) =>
      (sorte.value === 'tous' || d.sorte === sorte.value) &&
      (dossier.value === null || d.dossier === dossier.value) &&
      (!mots || simplifier(`${d.nom} ${d.dossier ?? ''} ${d.client_nom ?? ''} ${d.prospect_nom ?? ''} ${d.tache_nom ?? ''}`).includes(mots)),
  )
})
const pages = computed(() => Math.max(1, Math.ceil(filtres.value.length / PAR_PAGE)))
const visibles = computed(() => filtres.value.slice((page.value - 1) * PAR_PAGE, page.value * PAR_PAGE))
watch([recherche, sorte, dossier], () => (page.value = 1))
// Un dossier ne se filtre que parmi « Mes fichiers » ou « Tout »
watch(sorte, (s) => {
  if (s !== 'tous' && s !== 'depose') dossier.value = null
})

const place = computed(() => {
  const r = reperes.value
  if (!r) return null
  const part = Math.min(100, Math.max(r.octets / r.octets_max, r.nombre / r.nombre_max) * 100)
  return {
    texte: `${r.nombre} fichier${r.nombre > 1 ? 's' : ''} · ${tailleLisible(r.octets || 1)} utilisés sur ${tailleLisible(r.octets_max)}`,
    part,
    pleine: r.nombre >= r.nombre_max || r.octets >= r.octets_max,
  }
})

function ajouter(fichier: File | null = null) {
  aRanger.value = null
  fichierGlisse.value = fichier
  fenetreOuverte.value = true
}
function ranger(document: DocumentVisible) {
  aRanger.value = document
  fichierGlisse.value = null
  fenetreOuverte.value = true
}
async function fait() {
  fenetreOuverte.value = false
  await charger()
}

function deposeSurLaPage(evenement: DragEvent) {
  survol.value = false
  const fichier = evenement.dataTransfer?.files?.[0]
  if (fichier) ajouter(fichier)
}

async function supprimer() {
  if (!aSupprimer.value) return
  suppression.value = true
  try {
    await appelerServeur(`${ADRESSE_DOCUMENTS}/${aSupprimer.value.id}/supprimer`, {})
    afficherMessage(`« ${aSupprimer.value.nom} » supprimé`)
    aSupprimer.value = null
    await charger()
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  } finally {
    suppression.value = false
  }
}
</script>

<template>
  <section
    class="section doc-zone"
    :class="{ 'doc-survol': survol }"
    @dragover.prevent="survol = true"
    @dragleave.self="survol = false"
    @drop.prevent="deposeSurLaPage"
  >
    <div v-if="!ecran" class="doc-haut">
      <label class="doc-recherche">
        <AppIcone nom="trouver" class="size-5" />
        <input v-model="recherche" type="search" placeholder="Rechercher un document, un client…" aria-label="Rechercher un document" />
      </label>
      <AppBouton @click="ajouter()"><AppIcone nom="plus" class="size-5" /> Ajouter un document</AppBouton>
    </div>

    <div v-if="place && !ecran" class="doc-place" :class="{ 'doc-pleine': place.pleine }">
      <div class="doc-jauge" role="progressbar" :aria-valuenow="Math.round(place.part)" aria-valuemin="0" aria-valuemax="100"
        aria-label="Place utilisée">
        <span :style="{ width: `${Math.max(place.part, 1)}%` }" />
      </div>
      <small>{{ place.texte }}</small>
    </div>

    <div class="chips" role="group" aria-label="Sorte de document">
      <button v-for="s in SORTES" :key="s.valeur" type="button" class="chip" :class="{ on: sorte === s.valeur }"
        :aria-pressed="sorte === s.valeur" @click="sorte = s.valeur">
        {{ s.texte }} <span v-if="!RAYONS_ECRAN.includes(s.valeur)" class="doc-compte">{{ nombreParSorte[s.valeur] ?? 0 }}</span>
      </button>
    </div>
    <div v-if="dossiersRemplis.length && (sorte === 'tous' || sorte === 'depose')" class="chips" role="group" aria-label="Dossier">
      <button type="button" class="chip" :class="{ on: dossier === null }" :aria-pressed="dossier === null" @click="dossier = null">
        Tous les dossiers
      </button>
      <button v-for="d in dossiersRemplis" :key="d" type="button" class="chip" :class="{ on: dossier === d }"
        :aria-pressed="dossier === d" @click="dossier = d">
        {{ d }}
      </button>
    </div>

    <OngletDevis v-if="sorte === 'devis'" :vue-depart="vueDevis" />
    <OngletPaiements v-else-if="sorte === 'paiements'" />
    <AppAlerte v-else-if="erreur">{{ erreur }}</AppAlerte>
    <template v-else-if="charge">
      <AppVide v-if="!documents.length" titre="Aucun document pour l’instant"
        texte="Ajoutez votre attestation d’assurance, votre Kbis ou vos photos de chantier : vos devis et factures rafals s’afficheront ici aussi." />
      <AppVide v-else-if="!filtres.length" titre="Aucun document ne correspond" texte="Essayez un autre mot ou un autre filtre." />
      <div v-else class="doc-grille">
        <DocumentCarte v-for="d in visibles" :key="d.cle" :document="d" @ranger="ranger(d)" @supprimer="aSupprimer = d" />
      </div>
      <AppPages :page="page" :pages="pages" etiquette="Pages des documents" @aller="page = $event" />
    </template>
    <p v-else class="doux">Chargement…</p>

    <div v-if="survol" class="doc-voile-depot" aria-hidden="true">
      <AppIcone nom="telecharger" class="size-9" />
      <b>Lâchez le fichier pour l’ajouter</b>
    </div>
  </section>

  <DocumentFenetre v-if="reperes" :ouverte="fenetreOuverte" :reperes="reperes" :document="aRanger" :fichier-depart="fichierGlisse"
    @fermer="fenetreOuverte = false" @fait="fait" />

  <AppFenetre :ouverte="!!aSupprimer" titre="Supprimer ce document ?" @fermer="aSupprimer = null">
    <p>« {{ aSupprimer?.nom }} » sera effacé de rafals pour de bon. Pensez à le télécharger avant si vous en avez encore besoin.</p>
    <template #pied>
      <AppBouton variante="danger" :occupe="suppression" @click="supprimer">Supprimer le document</AppBouton>
      <AppBouton variante="secondaire" @click="aSupprimer = null">Garder</AppBouton>
    </template>
  </AppFenetre>
</template>

<style scoped>
.doc-zone {
  position: relative;
  border-radius: 18px;
}
.doc-haut {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}
.doc-recherche {
  flex: 1 1 260px;
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 48px;
  padding: 0 14px;
  border: 1px solid var(--bord);
  border-radius: 12px;
  background: var(--surface);
  color: var(--texte-doux);
}
.doc-recherche:focus-within {
  border-color: var(--primaire);
}
.doc-recherche input {
  flex: 1;
  min-width: 0;
  border: 0;
  background: none;
  outline: none;
  color: var(--texte);
  min-height: 46px;
}
.doc-place {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.doc-place small {
  color: var(--texte-doux);
}
.doc-jauge {
  height: 8px;
  border-radius: 999px;
  background: var(--surface2);
  overflow: hidden;
}
.doc-jauge span {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: var(--primaire);
  transition: width 0.3s;
}
.doc-pleine .doc-jauge span {
  background: var(--erreur);
}
.doc-pleine small {
  color: var(--erreur);
  font-weight: 700;
}
.doc-compte {
  opacity: 0.7;
  font-weight: 700;
  margin-left: 2px;
}
.doc-grille {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 14px;
}
@media (max-width: 480px) {
  .doc-grille {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }
}
.doc-survol {
  outline: 2px dashed var(--primaire);
  outline-offset: 6px;
}
.doc-voile-depot {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: 18px;
  background: color-mix(in srgb, var(--primaire-doux) 85%, transparent);
  color: var(--primaire);
  pointer-events: none;
}
</style>
