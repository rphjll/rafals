<script setup lang="ts">
// « Mon entreprise » > Documents (lot 20.4) : la bibliothèque du prestataire, en grille de cartes.
// Une seule liste : ses fichiers déposés + ses devis et factures de rafals (automatiques), le plus récent d'abord.
// Recherche par nom (sans accents, petites fautes pardonnées), filtre par sorte et par dossier, place utilisée, glisser-déposer un fichier sur la page.
// Depuis le 10/12/2026 (plus de Porte-monnaie pour SIRET + prémium) : dossier « Devis » = les mêmes cartes que « Tout »
// (ses devis et ceux reçus comme client), avec au-dessus les demandes à répondre ; clic sur un devis = fenêtre avec le devis
// et ses boutons. Dossier « Paiements » = le tableau des paiements, filtré par la recherche. `depart` : le dossier ouvert d'abord.
// Règles : RM-ENTREPRISE-DOCUMENTS.md ; fiche écran : .doc/ihm/RM-MON-ENTREPRISE-IHM.md.
import AppSquelette from '../ui/AppSquelette.vue'
import AppChargement from '../ui/AppChargement.vue'
import { computed, onMounted, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import {
  ADRESSE_DOCUMENTS, RAYONS_ECRAN, SORTES, tailleLisible,
  type DocumentVisible, type Rayon, type Reperes,
} from '../../outils/entreprise_documents'
import { correspondSouple } from '../../outils/recherche_souple'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'
import AppPages from '../ui/AppPages.vue'
import AppVide from '../ui/AppVide.vue'
import DocumentCarte from './DocumentCarte.vue'
import DocumentFenetre from './DocumentFenetre.vue'
import OngletPaiements from '../porte-monnaie/OngletPaiements.vue'
import OngletDevisRecus from '../devis/OngletDevisRecus.vue'
import OngletMesDemandes from '../devis/OngletMesDemandes.vue'
import { useDevis } from '../../composables/useDevis'
import { aFaire } from '../../outils/devis'

const props = defineProps<{ depart?: Rayon }>()

// Les devis avec leurs boutons (répondre, accepter, payer…) : lus comme dans le Porte-monnaie
const { mesDemandes, recues, profil, charger: chargerDevis } = useDevis()
const rechargerDevis = () => chargerDevis(true)
onMounted(rechargerDevis)
/** Demandes de ses clients qui attendent encore son devis : en haut du dossier « Devis » */
const aRepondre = computed(() => recues.value.filter((d) => !d.devis && aFaire(d, 'prestataire')))
/** Le devis ouvert en fenêtre : la demande qui le porte, reçue (il est le prestataire) ou demandée (il est le client) */
const devisOuvert = ref<DocumentVisible | null>(null)
const demandeOuverte = computed(() => {
  const id = devisOuvert.value?.id
  if (id === undefined) return null
  const recue = recues.value.find((d) => d.devis?.id === id)
  if (recue) return { cote: 'prestataire' as const, demande: recue }
  const demandee = mesDemandes.value?.find((d) => d.devis?.id === id)
  return demandee ? { cote: 'client' as const, demande: demandee } : null
})
async function majDevis() {
  await Promise.all([rechargerDevis(), charger()])
}

const PAR_PAGE = 24
const { afficherMessage } = useMessage()

const documents = ref<DocumentVisible[]>([])
const reperes = ref<Reperes | null>(null)
const erreur = ref('')
const charge = ref(false)

const recherche = ref('')
const sorte = ref<Rayon>(props.depart ?? 'tous')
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
  return documents.value.filter(
    (d) =>
      (sorte.value === 'tous' || d.sorte === sorte.value) &&
      (dossier.value === null || d.dossier === dossier.value) &&
      // Petites fautes pardonnées : « devie » trouve les devis, « juli » trouve Julie (outils/recherche_souple.ts)
      correspondSouple(`${d.nom} ${d.dossier ?? ''} ${d.client_nom ?? ''} ${d.prospect_nom ?? ''} ${d.tache_nom ?? ''}`, recherche.value),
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
    <div class="doc-haut">
      <label class="doc-recherche">
        <AppIcone nom="trouver" class="size-5" />
        <input v-model="recherche" type="search" placeholder="Rechercher un document, un client…" aria-label="Rechercher un document" />
      </label>
      <AppBouton @click="ajouter()"><AppIcone nom="plus" class="size-5" /> Ajouter un document</AppBouton>
    </div>

    <div v-if="place" class="doc-place" :class="{ 'doc-pleine': place.pleine }">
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

    <OngletPaiements v-if="sorte === 'paiements'" :recherche="recherche" />
    <AppAlerte v-else-if="erreur">{{ erreur }}</AppAlerte>
    <template v-else-if="charge">
      <div v-if="sorte === 'devis' && aRepondre.length && !recherche.trim()" class="doc-a-repondre">
        <h3>À répondre ({{ aRepondre.length }})</h3>
        <OngletDevisRecus :demandes="aRepondre" :facture-tva="profil?.facture_tva ?? false" :nom-prestataire="profil?.nom_affiche ?? ''"
          @maj="majDevis" />
      </div>
      <AppVide v-if="!documents.length" titre="Aucun document pour l’instant"
        texte="Ajoutez votre attestation d’assurance, votre Kbis ou vos photos de chantier : vos devis et factures rafals s’afficheront ici aussi." />
      <AppVide v-else-if="!filtres.length && recherche.trim()" titre="Aucun document ne correspond" texte="Essayez un autre mot ou un autre filtre." />
      <AppVide v-else-if="!filtres.length" :titre="`Rien dans « ${SORTES.find((s) => s.valeur === sorte)?.texte} » pour l’instant`"
        texte="Vos devis et factures rafals arrivent ici tout seuls." />
      <div v-else class="doc-grille">
        <DocumentCarte v-for="d in visibles" :key="d.cle" :document="d" @ranger="ranger(d)" @supprimer="aSupprimer = d" @voir="devisOuvert = d" />
      </div>
      <AppPages :page="page" :pages="pages" etiquette="Pages des documents" @aller="page = $event" />
    </template>
    <AppSquelette v-else forme="ligne" :nombre="4" etiquette="Chargement des documents" />

    <div v-if="survol" class="doc-voile-depot" aria-hidden="true">
      <AppIcone nom="telecharger" class="size-9" />
      <b>Lâchez le fichier pour l’ajouter</b>
    </div>
  </section>

  <DocumentFenetre v-if="reperes" :ouverte="fenetreOuverte" :reperes="reperes" :document="aRanger" :fichier-depart="fichierGlisse"
    @fermer="fenetreOuverte = false" @fait="fait" />

  <AppFenetre :ouverte="!!devisOuvert" :titre="devisOuvert?.nom ?? ''" large @fermer="devisOuvert = null">
    <OngletDevisRecus v-if="demandeOuverte?.cote === 'prestataire'" :demandes="[demandeOuverte.demande]"
      :facture-tva="profil?.facture_tva ?? false" :nom-prestataire="profil?.nom_affiche ?? ''" @maj="majDevis" />
    <OngletMesDemandes v-else-if="demandeOuverte" :demandes="[demandeOuverte.demande]" @maj="majDevis" />
    <AppChargement v-else texte="Chargement du devis" />
  </AppFenetre>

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
.doc-a-repondre {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.doc-a-repondre h3 {
  font-weight: 800;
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
