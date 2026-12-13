<script setup lang="ts">
// « Mon entreprise » (niveau 20, demande de Raphael du 08/12/2026) : l'espace de gestion du prestataire, en onglets.
// Chaque onglet est un composant de components/entreprise/. Depuis le 10/12/2026 (Raphael : « enlève moi les doubles onglet »),
// le Porte-monnaie disparaît pour qui entre ici : devis, paiements et factures sont des dossiers de « Documents » (pas
// d'onglet en plus, Raphael : « ça doit être des espèces de sous-dossiers ») ; /devis?onglet=… mène au bon dossier
// (outils/devis.ts › ongletEntreprise). Les rendez-vous restent dans « Mon agenda ».
// Fiche : .doc/ihm/RM-MON-ENTREPRISE-IHM.md
// Accès (Raphael, 08/12/2026) : SIRET vérifié ET rafals prémium ; le serveur refuse aussi (routes/entreprise_acces.py).
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import EnteteActivite from '../components/EnteteActivite.vue'
import OngletClientsProspects from '../components/entreprise/OngletClientsProspects.vue'
import OngletConcurrents from '../components/entreprise/OngletConcurrents.vue'
import OngletDocuments from '../components/entreprise/OngletDocuments.vue'
import OngletTableauDeBord from '../components/entreprise/OngletTableauDeBord.vue'
import OngletTaches from '../components/entreprise/OngletTaches.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppOnglets from '../components/ui/AppOnglets.vue'
import AppSquelette from '../components/ui/AppSquelette.vue'
import { useCompte } from '../composables/useCompte'
import { useFormule } from '../composables/useFormule'
import { type Rayon, SORTES } from '../outils/entreprise_documents'
import { VERS_PROPOSER } from '../outils/inscription'
import { VERS_AJOUTER_SIRET } from '../outils/prestataires'

const route = useRoute()
const routeur = useRouter()
const { compte, chargementFait } = useCompte()
const { profilFormule, premium, premiumFerme, chargerFormule } = useFormule()
const charger = () => chargerFormule(compte.value?.prestataire_id ?? null)
onMounted(charger)
watch(compte, charger)
// Ce qui manque pour entrer : d'abord le SIRET (sans lui, le prémium ne suffit pas), puis le prémium
const manque = computed<'siret' | 'premium' | null>(() => {
  if (!profilFormule.value) return null
  if (profilFormule.value.siret_statut !== 'verifie') return 'siret'
  return premium.value ? null : 'premium'
})
const onglets = [
  { id: 'tableau', texte: 'Tableau de bord', picto: 'activite' },
  { id: 'clients', texte: 'Clients', picto: 'clients' },
  { id: 'taches', texte: 'À faire', picto: 'ok' },
  { id: 'documents', texte: 'Documents', picto: 'devis' },
  { id: 'concurrents', texte: 'Concurrents', picto: 'etoile' },
] as const
// ?onglet=documents&dossier=devis : venu d'un ancien lien du Porte-monnaie
const demande = String(route.query.onglet ?? '')
const onglet = ref(onglets.some((o) => o.id === demande) ? demande : 'tableau')
const dossier = ref<Rayon | undefined>(SORTES.find((s) => s.valeur === route.query.dossier)?.valeur)
/** Depuis le tableau de bord : « clients », ou « documents:paiements » pour ouvrir un dossier de Documents */
function aller(cible: string) {
  const [o, d] = cible.split(':')
  dossier.value = SORTES.find((s) => s.valeur === d)?.valeur
  onglet.value = o
}
</script>

<template>
  <AppCarte v-if="chargementFait && !compte" titre="Mon entreprise" intro="Connectez-vous pour gérer votre activité.">
    <AppBouton pleine-largeur @click="routeur.push({ path: '/connexion', query: { retour: '/mon-entreprise' } })">Se connecter</AppBouton>
  </AppCarte>
  <AppCarte v-else-if="compte && !compte.prestataire_id" titre="Mon entreprise" intro="Cet espace est réservé aux prestataires.">
    <AppBouton pleine-largeur @click="routeur.push(VERS_PROPOSER)">Proposer mes services</AppBouton>
  </AppCarte>
  <AppCarte
    v-else-if="manque === 'siret'"
    titre="Mon entreprise"
    intro="Cet espace s'ouvre quand votre SIRET est vérifié. Ajoutez-le dans votre profil : la vérification se fait toute seule."
  >
    <AppBouton pleine-largeur @click="routeur.push(VERS_AJOUTER_SIRET)">Ajouter mon SIRET</AppBouton>
  </AppCarte>
  <AppCarte v-else-if="manque === 'premium' && premiumFerme" titre="Mon entreprise" intro="Cet espace ouvre bientôt.">
    <AppBouton pleine-largeur @click="routeur.push('/mon-activite')">Revenir à Mon activité</AppBouton>
  </AppCarte>
  <AppCarte
    v-else-if="manque === 'premium'"
    titre="Mon entreprise"
    intro="Cet espace fait partie de rafals prémium : tableau de bord, clients, tâches, documents et concurrents."
  >
    <AppBouton pleine-largeur @click="routeur.push({ path: '/parametres', query: { onglet: 'formule' } })">Voir rafals prémium</AppBouton>
  </AppCarte>
  <AppSquelette v-else-if="!profilFormule" forme="bloc" :nombre="3" hauteur="120px" etiquette="Chargement de Mon entreprise" />
  <div v-else-if="compte" class="page">
    <EnteteActivite titre="Mon entreprise" texte="Vos chiffres, vos clients, vos tâches et vos documents, au même endroit." />
    <AppOnglets v-model="onglet" :onglets="onglets" @update:model-value="dossier = undefined" />
    <OngletTableauDeBord v-if="onglet === 'tableau'" @aller="aller" />
    <OngletClientsProspects v-else-if="onglet === 'clients'" />
    <OngletTaches v-else-if="onglet === 'taches'" />
    <OngletDocuments v-else-if="onglet === 'documents'" :key="dossier" :depart="dossier" />
    <OngletConcurrents v-else-if="onglet === 'concurrents'" />
  </div>
</template>
