<script setup lang="ts">
// « Mon entreprise » (niveau 20, demande de Raphael du 08/12/2026) : l'espace de gestion du prestataire, en onglets.
// Chaque onglet est un composant de components/entreprise/. Depuis le 10/12/2026 (Raphael : « enlève moi les doubles onglet »),
// le Porte-monnaie disparaît pour qui entre ici : ses devis et ses paiements ont leur onglet, ses factures sont dans Documents ;
// /devis?onglet=… mène ici (outils/devis.ts › ongletEntreprise). Les rendez-vous restent dans « Mon agenda ».
// Fiche : .doc/ihm/RM-MON-ENTREPRISE-IHM.md
// Accès (Raphael, 08/12/2026) : SIRET vérifié ET rafals prémium ; le serveur refuse aussi (routes/entreprise_acces.py).
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import EnteteActivite from '../components/EnteteActivite.vue'
import OngletClientsProspects from '../components/entreprise/OngletClientsProspects.vue'
import OngletConcurrents from '../components/entreprise/OngletConcurrents.vue'
import OngletDevis from '../components/entreprise/OngletDevis.vue'
import OngletDocuments from '../components/entreprise/OngletDocuments.vue'
import OngletTableauDeBord from '../components/entreprise/OngletTableauDeBord.vue'
import OngletTaches from '../components/entreprise/OngletTaches.vue'
import OngletPaiements from '../components/porte-monnaie/OngletPaiements.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppOnglets from '../components/ui/AppOnglets.vue'
import { useCompte } from '../composables/useCompte'
import { useFormule } from '../composables/useFormule'

const route = useRoute()
const routeur = useRouter()
const { compte, chargementFait } = useCompte()
const { profilFormule, premium, chargerFormule } = useFormule()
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
  { id: 'devis', texte: 'Devis', picto: 'devis' },
  { id: 'paiements', texte: 'Paiements', picto: 'euro' },
  { id: 'taches', texte: 'À faire', picto: 'ok' },
  { id: 'documents', texte: 'Documents', picto: 'devis' },
  { id: 'concurrents', texte: 'Concurrents', picto: 'etoile' },
] as const
// ?onglet=devis&vue=demandes : venu d'un ancien lien du Porte-monnaie ou d'un document
const demande = String(route.query.onglet ?? '')
const onglet = ref(onglets.some((o) => o.id === demande) ? demande : 'tableau')
const vueDevis = route.query.vue === 'demandes' ? 'demandes' : 'recus'
</script>

<template>
  <AppCarte v-if="chargementFait && !compte" titre="Mon entreprise" intro="Connectez-vous pour gérer votre activité.">
    <AppBouton pleine-largeur @click="routeur.push({ path: '/connexion', query: { retour: '/mon-entreprise' } })">Se connecter</AppBouton>
  </AppCarte>
  <AppCarte v-else-if="compte && !compte.prestataire_id" titre="Mon entreprise" intro="Cet espace est réservé aux prestataires.">
    <AppBouton pleine-largeur @click="routeur.push('/profil')">Proposer mes services</AppBouton>
  </AppCarte>
  <AppCarte
    v-else-if="manque === 'siret'"
    titre="Mon entreprise"
    intro="Cet espace s'ouvre quand votre SIRET est vérifié. Ajoutez-le dans votre profil : la vérification se fait toute seule."
  >
    <AppBouton pleine-largeur @click="routeur.push('/profil')">Ajouter mon SIRET</AppBouton>
  </AppCarte>
  <AppCarte
    v-else-if="manque === 'premium'"
    titre="Mon entreprise"
    intro="Cet espace fait partie de rafals prémium : tableau de bord, clients, tâches, documents et concurrents."
  >
    <AppBouton pleine-largeur @click="routeur.push({ path: '/parametres', query: { onglet: 'formule' } })">Voir rafals prémium</AppBouton>
  </AppCarte>
  <div v-else-if="compte && profilFormule" class="page">
    <EnteteActivite titre="Mon entreprise" texte="Vos chiffres, vos clients, vos devis, vos paiements et vos documents, au même endroit." />
    <AppOnglets v-model="onglet" :onglets="onglets" />
    <OngletTableauDeBord v-if="onglet === 'tableau'" @aller="onglet = $event" />
    <OngletClientsProspects v-else-if="onglet === 'clients'" />
    <OngletDevis v-else-if="onglet === 'devis'" :vue-depart="vueDevis" />
    <OngletPaiements v-else-if="onglet === 'paiements'" />
    <OngletTaches v-else-if="onglet === 'taches'" />
    <OngletDocuments v-else-if="onglet === 'documents'" />
    <OngletConcurrents v-else-if="onglet === 'concurrents'" />
  </div>
</template>
