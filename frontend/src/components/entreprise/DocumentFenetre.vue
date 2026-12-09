<script setup lang="ts">
// Fenêtre « Ajouter un document » (avec le fichier) ou « Ranger le document » (sans fichier : nom, dossier, liens) — lot 20.4.
// Dossier : un des dossiers proposés ou déjà créés, ou « Nouveau dossier… » (texte libre).
// Liens facultatifs : un client rafals, un prospect, une tâche (listes données par /reperes).
import { computed, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import {
  ADRESSE_DOCUMENTS, FICHIERS_ACCEPTES, formulaireDepot, tailleLisible,
  type DocumentVisible, type Rangement, type Reperes,
} from '../../outils/entreprise_documents'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppChampFichier from '../ui/AppChampFichier.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppSelection from '../ui/AppSelection.vue'

const props = defineProps<{
  ouverte: boolean
  reperes: Reperes
  /** null : ajout d'un nouveau fichier ; sinon : le document déposé à ranger */
  document: DocumentVisible | null
  /** Fichier déjà choisi (glissé sur la page) */
  fichierDepart?: File | null
}>()
const emit = defineEmits<{ fermer: []; fait: [document: DocumentVisible] }>()
const { afficherMessage } = useMessage()

const NOUVEAU = -1
const fichier = ref<File | null>(null)
const nom = ref('')
const dossierChoisi = ref<number | null>(0)
const nouveauDossier = ref('')
// 0 = « Aucun » (la case vide d'AppSelection ne se re-choisit pas) ; les numéros commencent à 1
const clientId = ref<number | null>(0)
const prospectId = ref<number | null>(0)
const tacheId = ref<number | null>(0)
const erreur = ref('')
const envoi = ref(false)

const dossiers = computed(() => [
  ...props.reperes.dossiers.map((d, i) => ({ valeur: i, texte: d })),
  { valeur: NOUVEAU, texte: 'Nouveau dossier…' },
])
const choix = (liste: { id: number; nom: string }[], aucun = 'Aucun') => [
  { valeur: 0, texte: aucun },
  ...liste.map((c) => ({ valeur: c.id, texte: c.nom })),
]
const lien = (valeur: number | null) => valeur || null
const aide = computed(() => `${props.reperes.formats} · ${tailleLisible(props.reperes.taille_max_fichier)} au maximum`)

// À chaque ouverture : les valeurs du document à ranger, ou une fiche vide (dossier « Autre ») pour un ajout
watch(
  () => props.ouverte,
  (ouverte) => {
    if (!ouverte) return
    const d = props.document
    fichier.value = props.fichierDepart ?? null
    nom.value = d?.nom ?? ''
    const position = props.reperes.dossiers.indexOf(d?.dossier ?? 'Autre')
    dossierChoisi.value = position >= 0 ? position : NOUVEAU
    nouveauDossier.value = position >= 0 ? '' : (d?.dossier ?? '')
    clientId.value = d?.client_compte_id ?? 0
    prospectId.value = d?.prospect_id ?? 0
    tacheId.value = d?.tache_id ?? 0
    erreur.value = ''
  },
)

function rangement(): Rangement {
  const dossier = dossierChoisi.value === NOUVEAU ? nouveauDossier.value : props.reperes.dossiers[dossierChoisi.value ?? 0]
  return { nom: nom.value, dossier: dossier ?? 'Autre', client_compte_id: lien(clientId.value), prospect_id: lien(prospectId.value),
    tache_id: lien(tacheId.value) }
}

async function valider() {
  erreur.value = ''
  if (!props.document && !fichier.value) {
    erreur.value = 'Choisissez d’abord le fichier à ajouter.'
    return
  }
  if (fichier.value && fichier.value.size > props.reperes.taille_max_fichier) {
    erreur.value = `Ce fichier pèse ${tailleLisible(fichier.value.size)} : ${tailleLisible(props.reperes.taille_max_fichier)} au maximum.`
    return
  }
  envoi.value = true
  try {
    const resultat = props.document
      ? await appelerServeur<DocumentVisible>(`${ADRESSE_DOCUMENTS}/${props.document.id}`, rangement(), 'PUT')
      : await appelerServeur<DocumentVisible>(ADRESSE_DOCUMENTS, formulaireDepot(fichier.value!, rangement()))
    afficherMessage(props.document ? `« ${resultat.nom} » rangé dans ${resultat.dossier}` : `« ${resultat.nom} » ajouté à vos documents`)
    emit('fait', resultat)
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoi.value = false
  }
}
</script>

<template>
  <AppFenetre :ouverte="ouverte" :titre="document ? 'Ranger le document' : 'Ajouter un document'" @fermer="emit('fermer')">
    <AppChampFichier v-if="!document" v-model="fichier" etiquette="Fichier *" :aide="aide" :accepte="FICHIERS_ACCEPTES" />
    <AppChamp
      v-model="nom"
      etiquette="Nom du document"
      :obligatoire="!!document"
      maxlength="120"
      :aide="document ? '' : 'Laissez vide pour garder le nom du fichier.'"
      placeholder="Ex. Attestation décennale 2026"
    />
    <AppSelection v-model="dossierChoisi" etiquette="Dossier" :options="dossiers" obligatoire />
    <AppChamp v-if="dossierChoisi === NOUVEAU" v-model="nouveauDossier" etiquette="Nom du nouveau dossier" obligatoire maxlength="40"
      placeholder="Ex. Véhicule, Comptabilité" />
    <details class="doc-liens" :open="!!(clientId || prospectId || tacheId)">
      <summary>Relier à un client, un prospect ou une tâche <span class="doux">(facultatif)</span></summary>
      <div class="flex flex-col gap-3 pt-3">
        <AppSelection v-if="reperes.clients.length" v-model="clientId" etiquette="Client rafals" :options="choix(reperes.clients)" />
        <AppSelection v-if="reperes.prospects.length" v-model="prospectId" etiquette="Prospect" :options="choix(reperes.prospects)" />
        <AppSelection v-if="reperes.taches.length" v-model="tacheId" etiquette="Tâche" :options="choix(reperes.taches, 'Aucune')" />
        <p v-if="!reperes.clients.length && !reperes.prospects.length && !reperes.taches.length" class="doux">
          Vous n’avez encore ni client, ni prospect, ni tâche.
        </p>
      </div>
    </details>
    <AppAlerte v-if="erreur" etat="erreur">{{ erreur }}</AppAlerte>
    <template #pied>
      <AppBouton :occupe="envoi" @click="valider">{{ document ? 'Enregistrer' : 'Ajouter le document' }}</AppBouton>
      <AppBouton variante="secondaire" @click="emit('fermer')">Annuler</AppBouton>
    </template>
  </AppFenetre>
</template>

<style scoped>
.doc-liens summary {
  cursor: pointer;
  font-weight: 700;
  min-height: 42px;
  display: flex;
  align-items: center;
  gap: 6px;
}
</style>
